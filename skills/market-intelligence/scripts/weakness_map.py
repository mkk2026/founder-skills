#!/usr/bin/env python3
"""Competitor weakness map: which competitor fails users on what, side by side.

Standard library only. Builds a competitor x pain-signal table from
community_pain.py output, colour-codes it, and names the openings:
  - shared pain: a problem most competitors' users complain about
    (a market-wide opening, if you can solve it);
  - a soft spot: one competitor is far worse than the rest on one thing
    (their unhappy users are your first segment).

Two ways in:
  1. Fetch now:  --competitor "Jira=jira" --competitor "Linear=linear app"
     (NAME=search words; uses community_pain.py's sources and settings).
  2. Reuse folders you already made with community_pain.py:
     --folder "Jira=founder/research/community/jira"

Each cell is the share of that competitor's posts showing the signal (per 100
posts), so a competitor that is talked about more does not look worse just for
being popular. Under 30 posts for a competitor is flagged as thin.

Everything is a Claim from public posts, not Customer evidence: use the map to
choose whom to interview and what to ask.

  python3 weakness_map.py --competitor "Jira=jira" --competitor "Linear=linear app" \
      --competitor "Asana=asana" --out founder/research/weakness-map
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import html
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import community_pain as cp  # noqa: E402  (same folder)

SIGNAL_NAMES = [label for label, _ in cp.SIGNALS]
THIN = 30


def load_posts(folder: Path) -> list[dict]:
    with (folder / "posts.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["signals"] = [s.strip() for s in (r.get("signals") or "").split(";") if s.strip()]
    return rows


def build(data: dict[str, list[dict]]) -> dict:
    table = {}
    for name, posts in data.items():
        n = len(posts)
        counts = {s: sum(1 for p in posts if s in p["signals"]) for s in SIGNAL_NAMES}
        table[name] = {"posts": n, "pain_posts": sum(1 for p in posts if p["signals"]), "counts": counts,
                       "rate": {s: (100 * c / n if n else 0.0) for s, c in counts.items()}}
    return table


def openings(table: dict, min_rate: float = 15.0, top: int = 3) -> list[dict]:
    """The few openings worth acting on: up to `top` soft spots and `top` shared pains."""
    names = [n for n in table if table[n]["posts"]]
    if len(names) < 2:
        return []
    soft, shared = [], []
    for s in SIGNAL_NAMES:
        rates = {n: table[n]["rate"][s] for n in names}
        high = sorted((n for n, r in rates.items() if r >= min_rate), key=lambda n: -rates[n])
        worst = max(rates, key=rates.get)
        avg_others = sum(r for n, r in rates.items() if n != worst) / (len(names) - 1)
        if rates[worst] >= min_rate and rates[worst] >= 2 * max(avg_others, 1.0):
            soft.append({"type": "soft spot", "signal": s, "competitors": [worst], "score": rates[worst] / max(avg_others, 1.0),
                         "detail": f"{worst} {rates[worst]:.0f} per 100 posts vs the others' average {avg_others:.0f}"})
        elif s != "frustration" and len(high) >= max(2, round(0.6 * len(names))):
            shared.append({"type": "shared pain", "signal": s, "competitors": high,
                           "score": sum(rates[n] for n in high) / len(high),
                           "detail": ", ".join(f"{n} {rates[n]:.0f}" for n in high) + " per 100 posts"})
    soft.sort(key=lambda o: -o["score"])
    shared.sort(key=lambda o: -o["score"])
    return soft[:top] + shared[:top]


def colour(rate: float, top: float) -> str:
    """Warm scale from paper to deep coral; text stays readable."""
    t = 0 if top <= 0 else min(rate / top, 1.0)
    lo, hi = (250, 247, 242), (214, 69, 65)
    r, g, b = (round(lo[i] + (hi[i] - lo[i]) * t) for i in range(3))
    return f"rgb({r},{g},{b})"


def to_markdown(table: dict, opens: list[dict], fetched: str) -> str:
    names = list(table)
    lines = [f"# Competitor weakness map", "",
             f"Built {fetched} from public posts. Cells: posts showing the signal per 100 posts about that competitor. "
             "Evidence class: Claim (public posts by self-selected people), not Customer evidence.", ""]
    lines.append("| Pain | " + " | ".join(names) + " |")
    lines.append("|---|" + "---:|" * len(names))
    for s in SIGNAL_NAMES:
        lines.append(f"| {s} | " + " | ".join(f"{table[n]['rate'][s]:.0f}" for n in names) + " |")
    lines.append("| posts found | " + " | ".join(str(table[n]["posts"]) for n in names) + " |")
    thin = [n for n in names if table[n]["posts"] < THIN]
    if thin:
        lines += ["", f"Thin evidence (under {THIN} posts): {', '.join(thin)}. Treat those columns as hints."]
    lines += ["", "## Openings", ""]
    if not opens:
        lines.append("No clear opening at this sample size. Widen the search words or add sources.")
    for o in opens:
        if o["type"] == "soft spot":
            lines.append(f"- **Soft spot, {o['signal']}**: {o['detail']}. Their unhappy users are a first segment to interview.")
        else:
            lines.append(f"- **Shared pain, {o['signal']}**: {o['detail']}. A market-wide opening if you can solve it better.")
    lines += ["", "## Next steps", "",
              "- Read the posts behind each opening (the per-competitor summary.md files link them).",
              "- Interview five people from the strongest opening before building for it.",
              "- Rerun in a month: a fading signal may mean the competitor fixed it."]
    return "\n".join(lines) + "\n"


def to_html(table: dict, opens: list[dict], fetched: str) -> str:
    names = list(table)
    top = max([table[n]["rate"][s] for n in names for s in SIGNAL_NAMES] + [1.0])
    head = "".join(f"<th>{html.escape(n)}<span>{table[n]['posts']} posts</span></th>" for n in names)
    body = ""
    for s in SIGNAL_NAMES:
        cells = "".join(f'<td style="background:{colour(table[n]["rate"][s], top)};color:'
                        f'{"#fff" if table[n]["rate"][s] > 0.6 * top else "#1f1d1a"}">{table[n]["rate"][s]:.0f}</td>'
                        for n in names)
        body += f"<tr><th scope=row>{html.escape(s)}</th>{cells}</tr>"
    items = "".join(f"<li><b>{html.escape(o['type'].capitalize())} · {html.escape(o['signal'])}</b> {html.escape(o['detail'])}</li>"
                    for o in opens) or "<li>No clear opening at this sample size.</li>"
    return f"""<!doctype html><html lang=en><meta charset=utf-8><title>Competitor weakness map</title>
<style>
body{{font:15px/1.5 -apple-system,"Inter","Segoe UI",sans-serif;background:#faf7f2;color:#1f1d1a;margin:48px auto;max-width:980px;padding:0 24px}}
h1{{font:600 30px/1.2 Georgia,"Times New Roman",serif;margin:0 0 6px}} .sub{{color:#6b645a;margin:0 0 28px}}
table{{border-collapse:separate;border-spacing:4px;width:100%}} th{{text-align:left;font-weight:600;padding:8px 10px}}
thead th{{text-align:center;font-size:14px}} thead th span{{display:block;font-weight:400;color:#8a8276;font-size:12px}}
tbody th{{color:#4a453e;white-space:nowrap}} td{{text-align:center;padding:12px 10px;border-radius:8px;font-variant-numeric:tabular-nums;font-weight:600}}
h2{{font:600 20px Georgia,serif;margin:36px 0 10px}} li{{margin:6px 0}} .foot{{color:#8a8276;font-size:13px;margin-top:32px}}
</style>
<h1>Competitor weakness map</h1>
<p class=sub>Posts showing each pain, per 100 posts about that competitor. Built {fetched} from public posts. Claim, not Customer evidence.</p>
<table><thead><tr><th></th>{head}</tr></thead><tbody>{body}</tbody></table>
<h2>Openings</h2><ul>{items}</ul>
<p class=foot>Darker means more of that competitor's posts complain about it. Read the linked posts before acting; interview before building.</p>
</html>
"""


def write(out: Path, table: dict, opens: list[dict], fetched: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with (out / "weakness-map.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["signal"] + list(table))
        for s in SIGNAL_NAMES:
            w.writerow([s] + [f"{table[n]['rate'][s]:.1f}" for n in table])
        w.writerow(["posts"] + [table[n]["posts"] for n in table])
    (out / "weakness-map.json").write_text(json.dumps({"built": fetched, "table": table, "openings": opens}, indent=2),
                                           encoding="utf-8")
    (out / "weakness-map.md").write_text(to_markdown(table, opens, fetched), encoding="utf-8")
    (out / "weakness-map.html").write_text(to_html(table, opens, fetched), encoding="utf-8")


def pair(text: str) -> tuple[str, str]:
    if "=" not in text:
        raise argparse.ArgumentTypeError("use NAME=value")
    name, value = text.split("=", 1)
    return name.strip(), value.strip()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--competitor", type=pair, action="append", default=[], help='NAME=search words (fetches now)')
    ap.add_argument("--folder", type=pair, action="append", default=[], help="NAME=existing community_pain output folder")
    ap.add_argument("--sources", default=cp.DEFAULT_SOURCES)
    ap.add_argument("--max", type=int, default=100)
    ap.add_argument("--since", help="YYYY-MM-DD (default: one year ago)")
    ap.add_argument("--out", type=Path, default=Path("founder/research/weakness-map"))
    a = ap.parse_args(argv)
    if len(a.competitor) + len(a.folder) < 2:
        ap.error("give at least two competitors (--competitor or --folder)")
    data: dict[str, list[dict]] = {}
    for name, folder in a.folder:
        data[name] = load_posts(Path(folder))
    for name, words in a.competitor:
        sub = a.out / "competitors" / "".join(c if c.isalnum() else "-" for c in name.lower())
        args = ["--query", words, "--sources", a.sources, "--max", str(a.max), "--out", str(sub)]
        if a.since:
            args += ["--since", a.since]
        cp.main(args)
        data[name] = load_posts(sub)
    table = build(data)
    opens = openings(table)
    fetched = dt.date.today().isoformat()
    write(a.out, table, opens, fetched)
    print(f"Wrote {a.out}/weakness-map.html, .md, .csv and .json ({len(opens)} openings)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
