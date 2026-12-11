"""Offline tests for the Python tools shipped inside the skills (no network)."""
from __future__ import annotations

import csv
import importlib.util
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = Path(__file__).resolve().parent / "fixtures" / "tools"
MI = ROOT / "skills" / "market-intelligence"
VF = ROOT / "skills" / "venture-fundraising"


def load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = mod
    spec.loader.exec_module(mod)
    return mod


ms = load(MI / "scripts" / "market_size.py")
ar = load(MI / "scripts" / "app_reviews.py")
cp = load(MI / "scripts" / "community_pain.py")
wm = load(MI / "scripts" / "weakness_map.py")
fm = load(VF / "scripts" / "financial_model.py")
pl = load(VF / "scripts" / "pipeline.py")
sd = load(VF / "scripts" / "sec_form_d.py")
rp = load(VF / "scripts" / "raise_plan.py")
FS = ROOT / "skills" / "founders-strategy"
fr = load(FS / "scripts" / "founder_report.py")


def run(script: Path, *args: str, cwd: Path | None = None, env: dict | None = None):
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, cwd=cwd,
                          env={**os.environ, **(env or {})}, timeout=60)


class MarketSize(unittest.TestCase):
    def setUp(self):
        self.inputs = json.loads((MI / "templates" / "market-size-inputs.example.json").read_text())

    def test_example_is_valid(self):
        self.assertEqual(ms.validate(self.inputs), [])

    def test_math(self):
        r = ms.compute({"accounts": 1000, "share_with_problem": 0.5, "annual_price": 100,
                        "serviceable_share": 0.4, "obtainable_share": 0.1})
        self.assertAlmostEqual(r["TAM"], 50000)
        self.assertAlmostEqual(r["SAM"], 20000)
        self.assertAlmostEqual(r["SOM"], 2000)

    def test_low_le_base_le_high(self):
        lo, base, hi = (ms.scenario(self.inputs, k)["SOM"] for k in ("low", "base", "high"))
        self.assertLessEqual(lo, base)
        self.assertLessEqual(base, hi)

    def test_rejects_bad_inputs(self):
        bad = json.loads(json.dumps(self.inputs))
        bad["serviceable_share"].update(low=0.2, base=1.5, high=2)
        bad["accounts"]["class"] = "Vibes"
        bad["annual_price"].update({"class": "External source", "source": ""})
        errs = " | ".join(ms.validate(bad))
        self.assertIn("serviceable_share", errs)
        self.assertIn("accounts: class", errs)
        self.assertIn("annual_price: a sourced input needs its source", errs)

    def test_cli(self):
        p = run(MI / "scripts" / "market_size.py", str(MI / "templates" / "market-size-inputs.example.json"))
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("SOM", p.stdout)


class FinancialModel(unittest.TestCase):
    def setUp(self):
        self.a = json.loads((VF / "templates" / "model-assumptions.example.json").read_text())

    def test_example_valid_and_reconciles(self):
        self.assertEqual(fm.validate(self.a), [])
        rows = fm.run(self.a, {"growth_factor": 1, "churn_factor": 1})
        self.assertEqual(len(rows), 36)
        self.assertEqual(fm.checks(self.a, rows), [])

    def test_metrics(self):
        a = dict(self.a, price_per_customer_month=100, gross_margin=0.8, monthly_churn=0.04, cac=400)
        m = fm.metrics(a, fm.run(a, {"growth_factor": 1, "churn_factor": 1}))
        self.assertAlmostEqual(m["ltv"], 2000)
        self.assertAlmostEqual(m["ltv_cac"], 5)
        self.assertAlmostEqual(m["payback_months"], 5)

    def test_downside_not_better_than_upside(self):
        down = fm.metrics(self.a, fm.run(self.a, {"growth_factor": 0.6, "churn_factor": 1.5}))
        up = fm.metrics(self.a, fm.run(self.a, {"growth_factor": 1.4, "churn_factor": 0.75}))
        self.assertLess(down["arr_m36"], up["arr_m36"])
        self.assertLess(down["min_cash"], up["min_cash"])

    def test_missing_key_rejected(self):
        a = dict(self.a)
        a.pop("cac")
        self.assertTrue(any("cac" in e for e in fm.validate(a)))

    def test_cli_writes_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            p = run(VF / "scripts" / "financial_model.py",
                    str(VF / "templates" / "model-assumptions.example.json"), "--out", d)
            self.assertEqual(p.returncode, 0, p.stderr)
            names = sorted(x.name for x in Path(d).iterdir())
            self.assertIn("summary.md", names)
            self.assertIn("model-base.csv", names)


def inv(i, **kw):
    row = {c: "" for c in pl.COLUMNS}
    row.update(id=str(i), name=f"Investor {i}", email=f"i{i}@example.com",
               source_url="https://example.com/fit", status="new")
    row.update(kw)
    return row


class Pipeline(unittest.TestCase):
    DAY = "2026-12-11"

    def test_check_flags_missing_source_and_bad_status(self):
        rows = [inv(1, source_url=""), inv(2, status="spammed"), inv(2)]
        probs = " | ".join(pl.check(rows))
        self.assertIn("no source link", probs)
        self.assertIn("unknown status", probs)
        self.assertIn("duplicate id", probs)

    def test_daily_limit_counts_sent_today(self):
        rows = [inv(i) for i in range(1, 31)] + [inv(100 + i, status="sent", first_sent=self.DAY) for i in range(5)]
        self.assertEqual(len(pl.next_batch(rows, 20, self.DAY)), 15)

    def test_warm_intros_first_and_unsourced_skipped(self):
        rows = [inv(1), inv(2, warm_intro="yes"), inv(3, source_url=""), inv(4, email="")]
        ids = [r["id"] for r in pl.next_batch(rows, 20, self.DAY)]
        self.assertEqual(ids, ["2", "1"])

    def test_closed_never_returned(self):
        rows = [inv(1, status="opted_out"), inv(2, status="bounced"), inv(3, status="passed")]
        self.assertEqual(pl.next_batch(rows, 20, self.DAY), [])
        self.assertEqual(pl.followups_due(rows, 6, self.DAY), [])

    def test_followups_gap_and_cap(self):
        rows = [inv(1, status="sent", first_sent="2026-12-01", last_sent="2026-12-01"),
                inv(2, status="sent", first_sent="2026-12-09", last_sent="2026-12-09"),
                inv(3, status="sent", first_sent="2026-11-01", last_sent="2026-11-20", followups="2"),
                inv(4, status="sent", first_sent="2026-12-01", replied="yes")]
        self.assertEqual([r["id"] for r in pl.followups_due(rows, 6, self.DAY)], ["1"])
        with self.assertRaises(SystemExit):
            pl.mark(rows, "3", "followup", self.DAY)

    def test_mark_sent_and_reply(self):
        rows = [inv(1)]
        pl.mark(rows, "1", "sent", self.DAY)
        self.assertEqual((rows[0]["status"], rows[0]["first_sent"]), ("sent", self.DAY))
        pl.mark(rows, "1", "meeting", self.DAY)
        self.assertEqual(rows[0]["replied"], "yes")
        with self.assertRaises(SystemExit):
            pl.mark(rows, "1", "nonsense", self.DAY)

    def test_template_header_matches(self):
        with (VF / "templates" / "investor-list.csv").open(newline="") as f:
            self.assertEqual(next(csv.reader(f)), pl.COLUMNS)


class AppReviews(unittest.TestCase):
    def test_parse_rss_skips_app_entry(self):
        payload = {"feed": {"entry": [
            {"title": {"label": "The app"}},
            {"im:rating": {"label": "1"}, "title": {"label": "Crashes"}, "content": {"label": "Crashes on login"},
             "updated": {"label": "2026-12-01T10:00:00-07:00"}, "im:version": {"label": "2.1"}}]}}
        rows = ar.parse_rss(payload)
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["rating"], rows[0]["date"]), (1, "2026-12-01"))

    def test_parse_store_page(self):
        data = {"data": [{"data": {"shelf": {"$kind": "Ratings", "ratingCounts": [50, 10, 5, 3, 7],
                                             "ratingAverage": 4.2},
                                   "items": [{"review": {"$kind": "Review", "id": "1", "rating": 2, "title": "Slow",
                                                         "contents": "Sync is slow", "reviewerName": "x",
                                                         "date": "2026-11-30T00:00:00Z"}},
                                             {"review": {"$kind": "Review", "id": "1", "rating": 2, "title": "Slow",
                                                         "contents": "Sync is slow", "reviewerName": "x",
                                                         "date": "2026-11-30T00:00:00Z"}}]}}]}
        html = ('<html><script type="application/json" id="serialized-server-data">'
                + json.dumps(data) + "</script></html>")
        counts, reviews = ar.parse_store_page(html)
        self.assertEqual(counts, [50, 10, 5, 3, 7])
        self.assertEqual(len(reviews), 1)
        self.assertNotIn("reviewerName", reviews[0])
        self.assertEqual(ar.parse_store_page("<html></html>"), (None, []))

    def test_phrases_counted_once_per_review(self):
        texts = ["sync keeps failing, sync keeps failing", "sync keeps failing again", "love it"]
        top = dict(ar.phrases(texts))
        self.assertEqual(top.get("keeps failing"), 2)

    def test_csv_mode_offline(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "in.csv"
            src.write_text("rating,title,text,date\n1,Bad,export keeps crashing,2026-12-01\n"
                           "2,Meh,export keeps crashing sometimes,2026-12-02\n5,Great,works,2026-12-03\n"
                           "x,skip,not a rating,\n", encoding="utf-8")
            out = Path(d) / "out"
            p = run(MI / "scripts" / "app_reviews.py", "--from-csv", str(src), "--out", str(out))
            self.assertEqual(p.returncode, 0, p.stderr)
            summary = (out / "summary.md").read_text()
            self.assertIn("keeps crashing", summary)
            self.assertIn("Claim", summary)


class CommunityPain(unittest.TestCase):
    def test_clean_strips_templates_links_and_markup(self):
        t = cp.clean("### Steps\n- [x] I have searched [existing](https://x.y/z) issues\nExport is **slow** <b>again</b>")
        self.assertEqual(t, "Steps Export is slow again")

    def test_signals(self):
        p = cp.post("hn", "2026-12-01", "Looking for an alternative to Acme",
                    "Pricing is too expensive and we export to a spreadsheet manually", "u", 3)
        self.assertEqual(set(cp.signals(p)), {"switching", "price", "workaround"})
        calm = cp.post("hn", "2026-12-01", "Acme 2.0 released", "New dashboard and themes", "u2", 1)
        self.assertEqual(cp.signals(calm), [])

    def test_templated_posts_count_once(self):
        body = "Dear plugin author, we are excited that version six is on the horizon and would appreciate your help keeping this plugin compatible"
        posts = [cp.post("github", "2026-12-01", "Version 6 compatibility", body, f"u{i}", 0) for i in range(5)]
        posts.append(cp.post("github", "2026-12-01", "Export is slow", "Export takes ten minutes for a small site and times out", "v", 0))
        out, notes = cp.collapse_templates(posts)
        self.assertEqual(len(out), 2)
        self.assertIn("5 copies", notes[0])

    def test_hn_parsing_without_network(self):
        page = {"nbPages": 1, "hits": [
            {"objectID": "1", "title": "Ask HN: Acme is slow", "story_text": "It crashes daily", "points": 12,
             "created_at": "2026-11-01T00:00:00Z", "author": "someone"},
            {"objectID": "2", "comment_text": "<p>We switched from Acme</p>", "story_title": "Acme",
             "created_at": "2026-11-02T00:00:00Z", "author": "else"}]}
        old = cp.get_json
        cp.get_json = lambda url, headers=None: page
        try:
            rows = cp.from_hn("acme", cp.dt.date(2026, 1, 1), 50)
        finally:
            cp.get_json = old
        self.assertEqual([r["url"] for r in rows], ["https://news.ycombinator.com/item?id=1",
                                                    "https://news.ycombinator.com/item?id=2"])
        self.assertEqual(rows[1]["text"], "We switched from Acme")
        self.assertNotIn("author", rows[0])

    def test_reddit_skipped_without_credentials(self):
        saved = {k: os.environ.pop(k, None) for k in ("REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET")}
        try:
            self.assertEqual(cp.from_reddit("acme", cp.dt.date(2026, 1, 1), 10, []), [])
        finally:
            for k, v in saved.items():
                if v is not None:
                    os.environ[k] = v

    def test_csv_mode_and_dedupe(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "in.csv"
            src.write_text("source,date,title,text,url\n"
                           "g2,2026-11-01,Too clunky,Setup is confusing and support never answers,https://e.com/1\n"
                           "g2,2026-11-01,Too clunky,Setup is confusing and support never answers,https://e.com/1\n"
                           "g2,2026-11-03,Fine,Does the job,https://e.com/2\n", encoding="utf-8")
            out = Path(d) / "out"
            p = run(MI / "scripts" / "community_pain.py", "--from-csv", str(src), "--out", str(out))
            self.assertEqual(p.returncode, 0, p.stderr)
            with (out / "posts.csv").open(newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 2)
            summary = (out / "summary.md").read_text()
            self.assertIn("complexity", summary)
            self.assertIn("https://e.com/1", summary)
            self.assertIn("Claim", summary)

    def test_rejects_unknown_source(self):
        p = run(MI / "scripts" / "community_pain.py", "--query", "x", "--sources", "hn,twitter")
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("twitter", p.stderr)


def posts_folder(root: Path, name: str, signal_rows: list[str]) -> Path:
    d = root / name
    d.mkdir(parents=True)
    with (d / "posts.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cp.COLUMNS)
        for i, sig in enumerate(signal_rows):
            w.writerow(["hn", "2026-11-01", f"t{i}", "x", f"https://e.com/{name}/{i}", 1, sig])
    return d


class WeaknessMap(unittest.TestCase):
    def test_rates_and_openings(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            a = posts_folder(root, "a", ["price; missing feature"] * 40 + ["missing feature"] * 20 + [""] * 40)
            b = posts_folder(root, "b", ["missing feature"] * 50 + [""] * 50)
            c = posts_folder(root, "c", ["missing feature; reliability"] * 30 + [""] * 70)
            table = wm.build({"A": wm.load_posts(a), "B": wm.load_posts(b), "C": wm.load_posts(c)})
            self.assertAlmostEqual(table["A"]["rate"]["price"], 40.0)
            opens = wm.openings(table)
            kinds = {(o["type"], o["signal"]) for o in opens}
            self.assertIn(("soft spot", "price"), kinds)
            self.assertIn(("soft spot", "reliability"), kinds)
            self.assertIn(("shared pain", "missing feature"), kinds)
            self.assertLessEqual(len(opens), 6)

    def test_cli_needs_two_and_writes_html(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            a = posts_folder(root, "a", ["price"] * 10)
            b = posts_folder(root, "b", [""] * 10)
            self.assertNotEqual(run(MI / "scripts" / "weakness_map.py", "--folder", f"A={a}").returncode, 0)
            out = root / "out"
            p = run(MI / "scripts" / "weakness_map.py", "--folder", f"A={a}", "--folder", f"B={b}", "--out", str(out))
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("<table>", (out / "weakness-map.html").read_text())
            self.assertIn("Thin evidence", (out / "weakness-map.md").read_text())


class RaisePlan(unittest.TestCase):
    def setUp(self):
        self.a = json.loads((VF / "templates" / "model-assumptions.example.json").read_text())

    def test_raise_closes_the_gap(self):
        r = rp.need(self.a, {"growth_factor": 1, "churn_factor": 1}, 3, 18, 0.0)
        funded = dict(self.a, funding=[{"month": 3, "amount": r["gap"] + 1}])
        rows = fm.run(funded, {"growth_factor": 1, "churn_factor": 1}, months=36)
        self.assertGreaterEqual(min(x["cash_end"] for x in rows[:21]), 0)
        self.assertEqual(rp.need(self.a, {}, 3, 18, 0.2)["raise"], r["gap"] * 1.2)

    def test_downside_needs_more_and_dilution(self):
        p = rp.plan(self.a, 3, [18, 24], 0.2, [4_000_000], 50_000)
        self.assertGreaterEqual(p["results"]["downside"][0]["raise"], p["results"]["base"][0]["raise"])
        self.assertLessEqual(p["options"][0]["raise"], p["options"][1]["raise"])
        self.assertAlmostEqual(rp.dilution(1_000_000, 4_000_000), 0.2)
        self.assertEqual(p["options"][0]["raise"] % 50_000, 0)

    def test_cli_writes_json(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "raise-plan"
            p = run(VF / "scripts" / "raise_plan.py", str(VF / "templates" / "model-assumptions.example.json"), "--out", str(out))
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("options", json.loads(out.with_suffix(".json").read_text()))

    def test_profitable_company_needs_no_raise(self):
        a = dict(self.a, starting_cash=100_000, starting_customers=5_000, price_per_customer_month=20,
                 team_cost_per_month=20_000, hires=[], funding=[])
        p = rp.plan(a, 3, [18, 24], 0.2, [4_000_000], 50_000)
        self.assertTrue(all(o["raise"] == 0 for o in p["options"]))
        text = rp.report(a, p)
        self.assertIn("No raise needed", text)
        self.assertIn("surplus", text)
        self.assertNotIn("## Dilution", text)
        with tempfile.TemporaryDirectory() as d:
            ws = Path(d) / "founder"
            (ws / "raise").mkdir(parents=True)
            (ws / "raise" / "raise-plan.json").write_text(json.dumps(p))
            page, shown = fr.build(ws, None)
            self.assertIn("No raise needed", page)


class FounderReport(unittest.TestCase):
    def test_empty_workspace_still_renders(self):
        with tempfile.TemporaryDirectory() as d:
            ws = Path(d) / "founder"
            ws.mkdir()
            page, shown = fr.build(ws, None)
            self.assertEqual(shown, [])
            self.assertIn("Nothing to show yet", page)

    def test_full_workspace(self):
        with tempfile.TemporaryDirectory() as d:
            ws = Path(d) / "founder"
            (ws / "research").mkdir(parents=True)
            (ws / "raise").mkdir()
            assumptions = VF / "templates" / "model-assumptions.example.json"
            self.assertEqual(run(VF / "scripts" / "financial_model.py", str(assumptions), "--out", str(ws / "model")).returncode, 0)
            (ws / "research" / "market-size.json").write_text((MI / "templates" / "market-size-inputs.example.json").read_text())
            run(VF / "scripts" / "raise_plan.py", str(assumptions), "--out", str(ws / "raise" / "raise-plan"))
            pl.save(ws / "raise" / "investors.csv", [inv(1, status="meeting", replied="yes"), inv(2)])
            a = posts_folder(Path(d), "a", ["price"] * 5)
            b = posts_folder(Path(d), "b", [""] * 5)
            run(MI / "scripts" / "weakness_map.py", "--folder", f"A={a}", "--folder", f"B={b}",
                "--out", str(ws / "research" / "weakness-map"))
            p = run(FS / "scripts" / "founder_report.py", "--workspace", str(ws), "--title", "Test <Co>")
            self.assertEqual(p.returncode, 0, p.stderr)
            page = (ws / "dashboard.html").read_text()
            for part in ("What this says", "What moves the obtainable market most", "Where rivals fail",
                         "How much to raise", "Investor pipeline", "Test &lt;Co&gt;"):
                self.assertIn(part, page)
            self.assertEqual(page.count("<svg"), page.count("</svg>"))


class FormD(unittest.TestCase):
    def test_hit_summary(self):
        hit = {"_source": {"ciks": ["0001234567"], "display_names": ["Example Seed Fund I, L.P.  (CIK 0001234567)"],
                           "adsh": "0001234567-26-000001", "form": "D", "file_date": "2026-12-01",
                           "biz_locations": ["Austin, TX"]}}
        s = sd.hit_summary(hit)
        self.assertEqual(s["name"], "Example Seed Fund I, L.P.")
        self.assertEqual(s["cik"], "1234567")
        self.assertTrue(s["filing_url"].endswith("/1234567/000123456726000001/primary_doc.xml"))

    def test_parse_form_d(self):
        row = sd.parse_form_d((FIX / "form_d.xml").read_bytes())
        self.assertEqual(row["entity"], "Example Seed Fund I, L.P.")
        self.assertEqual(row["fund_type"], "Venture Capital Fund")
        self.assertEqual(row["total_offering"], "25000000")
        self.assertEqual(row["investors_so_far"], "31")
        self.assertIn("Alex Example (Executive Officer, Promoter)", row["related_persons"])
        self.assertTrue(sd.is_fund(row))

    def test_industry_filter_and_empty_hint(self):
        hit = {"_source": {"ciks": ["0001234567"], "display_names": ["Example Seed Fund I, L.P."],
                           "adsh": "0001234567-26-000001", "form": "D", "file_date": "2026-12-01"}}
        xml = (FIX / "form_d.xml").read_bytes()
        old_search, old_get = sd.search, sd.get
        sd.search, sd.get = (lambda *a, **k: [hit]), (lambda *a, **k: xml)
        try:
            with tempfile.TemporaryDirectory() as d:
                out = Path(d) / "f.csv"
                base = ["--funds", "--user-agent", "Test Person test@example.com", "--out", str(out)]
                sd.main(base + ["--industry", "pooled"])
                self.assertEqual(len(out.read_text().strip().splitlines()), 2)
                err = io.StringIO()
                with contextlib.redirect_stderr(err):
                    sd.main(base + ["--industry", "Biotechnology", "--query", "analytics software"])
                self.assertEqual(len(out.read_text().strip().splitlines()), 1)
                self.assertIn("--industry", err.getvalue())
        finally:
            sd.search, sd.get = old_search, old_get

    def test_user_agent_required(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = Path(d) / "config.json"
            old = os.environ.pop("SEC_USER_AGENT", None)
            try:
                with self.assertRaises(SystemExit):
                    sd.user_agent(None, cfg)
                with self.assertRaises(SystemExit):
                    sd.user_agent("just a name", cfg)
                cfg.write_text(json.dumps({"sec_user_agent": "Test Person test@example.com"}))
                self.assertIn("@", sd.user_agent(None, cfg))
            finally:
                if old is not None:
                    os.environ["SEC_USER_AGENT"] = old


if __name__ == "__main__":
    unittest.main()
