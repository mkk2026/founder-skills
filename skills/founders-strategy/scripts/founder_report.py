#!/usr/bin/env python3
"""Founder dashboard: one printable HTML page from everything in founder/.

Standard library only. Reads whatever the other founder skills have written
into the shared workspace (operating contract section 8) and draws it:

  founder/model/model-*.csv          cash runway and ARR, per scenario
  founder/research/market-size.json  TAM / SAM / SOM and what moves it most
  founder/research/weakness-map/weakness-map.json   competitor x pain heatmap
  founder/research/community/*/posts.csv            pain signals per search
  founder/raise/raise-plan.json      round size by runway, dilution
  founder/raise/investors.csv        investor pipeline funnel

Sections without data are skipped. Charts are inline SVG with hover values
and a data table under each, so the page works offline, prints to PDF from any
browser, and survives a colour-blind reader. Every number keeps the class it
had at its source (mostly Estimates and Claims): the page says so.

  python3 founder_report.py                     # reads ./founder, writes founder/dashboard.html
  python3 founder_report.py --workspace path/to/founder --title "Acme, December"
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import html
import json
import sys
from pathlib import Path

# Categorical slots 1-3 (validated together for any pairing), assigned by entity, never by rank.
SCENARIO = {"downside": "var(--s2)", "base": "var(--s1)", "upside": "var(--s3)"}
FUNNEL = ["new", "drafted", "approved", "sent", "replied", "meeting", "invested"]
FIELDS = ("accounts", "share_with_problem", "annual_price", "serviceable_share", "obtainable_share")

CSS = """
.viz-root{color-scheme:light;--surface-0:#faf7f2;--surface-1:#ffffff;--ink:#1f1d1a;--ink-2:#5e584f;--ink-3:#8a8276;
--rule:#e7e1d7;--s1:#257de0;--s2:#f47230;--s3:#00b894;--heat-lo:#faf7f2;--heat-hi:#c0392b;--accent:#c0392b}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--surface-0:#141311;
--surface-1:#1d1b19;--ink:#efebe4;--ink-2:#b4ada2;--ink-3:#8a8276;--rule:#34302b;--s1:#338ced;--s2:#e76624;--s3:#00a888;--accent:#eb6263}}
*{box-sizing:border-box}body{margin:0;background:var(--surface-0)}
.viz-root{font:15px/1.55 -apple-system,"Inter","Segoe UI",Roboto,sans-serif;color:var(--ink);background:var(--surface-0);
max-width:1080px;margin:0 auto;padding:56px 32px 80px}
h1{font:600 36px/1.15 Georgia,"Iowan Old Style","Times New Roman",serif;letter-spacing:-.01em;margin:0}
h2{font:600 22px/1.25 Georgia,"Iowan Old Style",serif;margin:0 0 4px}
.kicker{text-transform:uppercase;letter-spacing:.12em;font-size:12px;color:var(--accent);font-weight:600;margin-bottom:10px}
.lede{color:var(--ink-2);max-width:720px;margin:12px 0 0}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin:36px 0 8px}
.tile{background:var(--surface-1);border:1px solid var(--rule);border-radius:14px;padding:18px 20px}
.tile .v{font:600 30px/1.1 Georgia,serif;font-variant-numeric:tabular-nums}.tile .l{color:var(--ink-2);font-size:13px;margin-top:6px}
.tile .c{color:var(--ink-3);font-size:11px;text-transform:uppercase;letter-spacing:.08em;margin-top:8px}
section{background:var(--surface-1);border:1px solid var(--rule);border-radius:18px;padding:28px 30px;margin-top:22px;break-inside:avoid}
.sub{color:var(--ink-2);font-size:14px;margin:0 0 18px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:22px}@media (max-width:820px){.grid2{grid-template-columns:1fr}}
svg{display:block;width:100%;height:auto;overflow:visible}svg text{fill:var(--ink-2);font-size:12px}
svg .axis{stroke:var(--rule);stroke-width:1}svg .zero{stroke:var(--ink-3);stroke-width:1;stroke-dasharray:3 3}
svg .lbl{font-weight:600}svg .hit{fill:transparent}svg .hit:hover{fill:var(--ink);fill-opacity:.06}
.legend{display:flex;gap:18px;font-size:13px;color:var(--ink-2);margin:6px 0 4px}.legend i{display:inline-block;width:14px;height:3px;border-radius:2px;margin-right:6px;vertical-align:middle}
details{margin-top:14px;font-size:13px}summary{cursor:pointer;color:var(--ink-2)}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;margin-top:10px}
th,td{padding:7px 10px;border-bottom:1px solid var(--rule);text-align:right}th:first-child,td:first-child{text-align:left}
th{color:var(--ink-2);font-weight:600}
table.heat{border-collapse:separate;border-spacing:4px}table.heat td{border:0;border-radius:8px;text-align:center;font-weight:600;padding:11px 8px}
table.heat th{border:0;text-align:center}table.heat tbody th{text-align:left;font-weight:500}
.openings li{margin:6px 0}.note{color:var(--ink-3);font-size:12px;margin-top:40px}
@media print{.viz-root{padding:0}section{break-inside:avoid}details{display:none}}
"""


def esc(x) -> str:
    return html.escape(str(x))


def money(x: float | None, cur: str = "USD") -> str:
    if x is None:
        return "not reached"
    sign, x = ("-" if x < 0 else ""), abs(x)
    for div, suf in ((1e9, "bn"), (1e6, "m"), (1e3, "k")):
        if x >= div:
            return f"{sign}{cur} {x / div:,.1f}{suf}"
    return f"{sign}{cur} {x:,.0f}"


def nice_ticks(lo: float, hi: float, n: int = 4) -> list[float]:
    span = hi - lo or 1.0
    raw = span / n
    mag = 10 ** len(str(int(raw))) / 10 if raw >= 1 else 1
    step = min((m * mag for m in (1, 2, 2.5, 5, 10)), key=lambda s: abs(span / s - n))
    start = (lo // step) * step
    ticks, t = [], start
    while t <= hi + step * 0.001:
        if t >= lo - step * 0.001:
            ticks.append(t)
        t += step
    return ticks


# --- loaders ---------------------------------------------------------------

def load_model(ws: Path) -> dict[str, list[dict]]:
    out = {}
    for p in sorted((ws / "model").glob("model-*.csv")):
        with p.open(newline="", encoding="utf-8") as f:
            rows = [{k: float(v) for k, v in r.items() if v not in ("", None)} for r in csv.DictReader(f)]
        if rows:
            out[p.stem.replace("model-", "")] = rows
    order = ["downside", "base", "upside"]
    return dict(sorted(out.items(), key=lambda kv: order.index(kv[0]) if kv[0] in order else 9))


def load_json(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    except json.JSONDecodeError:
        return None


def market(inputs: dict) -> dict | None:
    try:
        def calc(which):
            v = {f: float(inputs[f][which]) for f in FIELDS}
            tam = v["accounts"] * v["share_with_problem"] * v["annual_price"]
            sam = tam * v["serviceable_share"]
            return {"TAM": tam, "SAM": sam, "SOM": sam * v["obtainable_share"]}
        cases = {w: calc(w) for w in ("low", "base", "high")}
        base = {f: float(inputs[f]["base"]) for f in FIELDS}
        sens = []
        for f in FIELDS:
            vals = []
            for w in ("low", "high"):
                v = dict(base, **{f: float(inputs[f][w])})
                vals.append(v["accounts"] * v["share_with_problem"] * v["annual_price"] * v["serviceable_share"] * v["obtainable_share"])
            sens.append((f.replace("_", " "), vals[0], vals[1]))
        sens.sort(key=lambda r: -(r[2] - r[1]))
        return {"cases": cases, "sens": sens, "currency": inputs.get("currency", "USD")}
    except (KeyError, TypeError, ValueError):
        return None


def load_pipeline(ws: Path) -> dict[str, int] | None:
    p = ws / "raise" / "investors.csv"
    if not p.exists():
        return None
    with p.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return None
    reached = {s: 0 for s in FUNNEL}
    rank = {s: i for i, s in enumerate(FUNNEL)}
    for r in rows:
        st = (r.get("status") or "new").strip()
        if st == "passed":
            st = "replied" if (r.get("replied") or "").lower() in {"yes", "y", "true"} else "sent"
        if st in {"opted_out", "bounced"}:
            st = "sent"
        for s in FUNNEL[: rank.get(st, 0) + 1]:
            reached[s] += 1
    return reached


def load_community(ws: Path) -> dict[str, dict[str, int]]:
    out = {}
    for p in sorted((ws / "research" / "community").glob("*/posts.csv")):
        with p.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        counts: dict[str, int] = {}
        for r in rows:
            for s in (r.get("signals") or "").split(";"):
                if s.strip():
                    counts[s.strip()] = counts.get(s.strip(), 0) + 1
        if rows:
            out[p.parent.name] = dict(sorted(counts.items(), key=lambda kv: -kv[1]), _posts=len(rows))
    return out


# --- charts ----------------------------------------------------------------

def line_chart(series: dict[str, list[tuple[float, float]]], cur: str, title: str, zero: bool = True) -> str:
    W, H, L, R, T, B = 640, 300, 64, 92, 12, 34
    xs = [x for s in series.values() for x, _ in s]
    ys = [y for s in series.values() for _, y in s] + ([0.0] if zero else [])
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    ticks = nice_ticks(y0, y1)
    y0, y1 = min(ticks[0], y0), max(ticks[-1], y1)
    sx = lambda x: L + (x - x0) / ((x1 - x0) or 1) * (W - L - R)
    sy = lambda y: T + (1 - (y - y0) / ((y1 - y0) or 1)) * (H - T - B)
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}">']
    for t in ticks:
        parts.append(f'<line class="axis" x1="{L}" x2="{W - R}" y1="{sy(t):.1f}" y2="{sy(t):.1f}"/>'
                     f'<text x="{L - 8}" y="{sy(t) + 4:.1f}" text-anchor="end">{esc(money(t, cur))}</text>')
    if zero and y0 < 0 < y1:
        parts.append(f'<line class="zero" x1="{L}" x2="{W - R}" y1="{sy(0):.1f}" y2="{sy(0):.1f}"/>')
    for m in (1, 6, 12, 18, 24, 30, 36):
        if x0 <= m <= x1:
            parts.append(f'<text x="{sx(m):.1f}" y="{H - 10}" text-anchor="middle">m{m}</text>')
    ends = []
    for name, pts in series.items():
        c = SCENARIO.get(name, "var(--s1)")
        d = " ".join(f"{'M' if i == 0 else 'L'}{sx(x):.1f},{sy(y):.1f}" for i, (x, y) in enumerate(pts))
        parts.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
        ends.append([sy(pts[-1][1]), name, c, pts[-1][1]])
    ends.sort()
    for i in range(1, len(ends)):  # keep end labels apart
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 16)
    for y, name, c, v in ends:
        parts.append(f'<circle cx="{W - R:.1f}" cy="{y:.1f}" r="4" fill="{c}"/>'
                     f'<text class="lbl" x="{W - R + 9:.1f}" y="{y + 4:.1f}">{esc(name)}</text>')
    # hover: one column per x with every series' value
    xs_sorted = sorted({x for s in series.values() for x, _ in s})
    step = (W - L - R) / max(len(xs_sorted) - 1, 1)
    for x in xs_sorted:
        vals = ", ".join(f"{n} {money(dict(p).get(x), cur)}" for n, p in series.items())
        parts.append(f'<rect class="hit" x="{sx(x) - step / 2:.1f}" y="{T}" width="{step:.1f}" height="{H - T - B}">'
                     f'<title>Month {int(x)}: {esc(vals)}</title></rect>')
    parts.append("</svg>")
    return "".join(parts)


def hbars(items: list[tuple[str, float]], fmt, colour: str = "var(--s1)", label_w: int = 150) -> str:
    W, row = 640, 30
    H = row * len(items) + 6
    top = max([v for _, v in items] + [1e-9])
    parts = [f'<svg viewBox="0 0 {W} {H}">']
    for i, (name, v) in enumerate(items):
        y = i * row + 4
        w = max((W - label_w - 120) * v / top, 2)
        parts.append(f'<text x="0" y="{y + 15}">{esc(name)}</text>'
                     f'<rect x="{label_w}" y="{y + 3}" width="{w:.1f}" height="16" rx="4" fill="{colour}"><title>{esc(name)}: {esc(fmt(v))}</title></rect>'
                     f'<text class="lbl" x="{label_w + w + 8:.1f}" y="{y + 15}">{esc(fmt(v))}</text>')
    parts.append("</svg>")
    return "".join(parts)


def tornado(sens: list[tuple[str, float, float]], base: float, cur: str) -> str:
    W, row, L = 640, 32, 150
    H = row * len(sens) + 30
    lo = min([s[1] for s in sens] + [base])
    hi = max([s[2] for s in sens] + [base])
    sx = lambda v: L + (v - lo) / ((hi - lo) or 1) * (W - L - 90)
    parts = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="What moves the obtainable market most">',
             f'<line class="zero" x1="{sx(base):.1f}" x2="{sx(base):.1f}" y1="0" y2="{H - 22}"/>',
             f'<text x="{sx(base):.1f}" y="{H - 6}" text-anchor="middle">base {esc(money(base, cur))}</text>']
    for i, (name, a, b) in enumerate(sens):
        y = i * row + 4
        parts.append(f'<text x="0" y="{y + 16}">{esc(name)}</text>'
                     f'<rect x="{sx(a):.1f}" y="{y + 4}" width="{max(sx(base) - sx(a) - 1, 0):.1f}" height="18" rx="4" fill="var(--s2)">'
                     f'<title>{esc(name)} at low: {esc(money(a, cur))}</title></rect>'
                     f'<rect x="{sx(base) + 1:.1f}" y="{y + 4}" width="{max(sx(b) - sx(base) - 1, 0):.1f}" height="18" rx="4" fill="var(--s1)">'
                     f'<title>{esc(name)} at high: {esc(money(b, cur))}</title></rect>')
    parts.append("</svg>")
    return "".join(parts)


def heat_colour(t: float) -> str:
    lo, hi = (250, 247, 242), (192, 57, 43)
    r, g, b = (round(lo[i] + (hi[i] - lo[i]) * max(0.0, min(t, 1.0))) for i in range(3))
    return f"rgb({r},{g},{b})"


def table(head: list[str], rows: list[list]) -> str:
    return ("<details><summary>Show the numbers</summary><table><thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in head)
            + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
            + "</tbody></table></details>")


# --- page ------------------------------------------------------------------

def build(ws: Path, title: str | None) -> tuple[str, list[str]]:
    shown: list[str] = []
    model = load_model(ws)
    assumptions = load_json(ws / "model" / "assumptions.json") or {}
    cur = assumptions.get("currency", "USD")
    company = title or assumptions.get("company") or "Founder dashboard"
    tiles, sections = [], []

    if model:
        shown.append("model")
        base = model.get("base") or next(iter(model.values()))
        low = min(base, key=lambda r: r["cash_end"])
        out_m = next((r["month"] for r in base if r["cash_end"] < 0), None)
        arr12 = base[11]["revenue"] * 12 if len(base) >= 12 else None
        arr_end = base[-1]["revenue"] * 12
        tiles += [(money(arr12, cur), "ARR at month 12, base case", "Estimate"),
                  (money(arr_end, cur), f"ARR at month {int(base[-1]['month'])}, base case", "Estimate"),
                  (money(low["cash_end"], cur), f"Lowest cash, month {int(low['month'])}", "Estimate"),
                  (f"month {int(out_m)}" if out_m else "not in model", "Cash runs out, base case", "Estimate")]
        cash = {n: [(r["month"], r["cash_end"]) for r in rows] for n, rows in model.items()}
        arr = {n: [(r["month"], r["revenue"] * 12) for r in rows] for n, rows in model.items()}
        legend = "".join(f'<span><i style="background:{SCENARIO.get(n, "var(--s1)")}"></i>{esc(n)}</span>' for n in model)
        months = [int(r["month"]) for r in base]
        sections.append(
            '<section><div class="kicker">Runway</div><h2>How long the cash lasts</h2>'
            '<p class="sub">Cash at the end of each month, by scenario. Below the dashed line the company is out of money.</p>'
            f'<div class="legend">{legend}</div>{line_chart(cash, cur, "Cash by month")}'
            + table(["Month"] + list(model), [[m] + [money(dict(cash[n]).get(m), cur) for n in model] for m in months if m in (1, 6, 12, 18, 24, 30, 36)])
            + '</section>')
        sections.append(
            '<section><div class="kicker">Growth</div><h2>Annual recurring revenue</h2>'
            '<p class="sub">Monthly revenue x 12, by scenario.</p>'
            f'<div class="legend">{legend}</div>{line_chart(arr, cur, "ARR by month", zero=False)}'
            + table(["Month"] + list(model), [[m] + [money(dict(arr[n]).get(m), cur) for n in model] for m in months if m in (6, 12, 18, 24, 30, 36)])
            + '</section>')

    mkt = market(load_json(ws / "research" / "market-size.json") or {})
    if mkt:
        shown.append("market")
        c, mcur = mkt["cases"], mkt["currency"]
        tiles.append((money(c["base"]["SOM"], mcur), "Obtainable market (SOM), base", "Estimate"))
        funnel = hbars([(k, c["base"][k]) for k in ("TAM", "SAM", "SOM")], lambda v: money(v, mcur), "var(--s1)", 60)
        sections.append(
            '<section><div class="kicker">Market</div><h2>How big, and what decides it</h2>'
            '<p class="sub">Base case sizes, and how the obtainable market moves when each input goes to its low or high value.</p>'
            f'<h2 style="font-size:17px;margin-top:6px">Base case</h2>{funnel}'
            f'<h2 style="font-size:17px;margin-top:22px">What moves the obtainable market most</h2>'
            '<p class="sub">Orange: that input at its low value. Blue: at its high value. Firm up the top row first.</p>'
            f'{tornado(mkt["sens"], c["base"]["SOM"], mcur)}'
            + table(["", "low", "base", "high"], [[k] + [money(c[w][k], mcur) for w in ("low", "base", "high")] for k in ("TAM", "SAM", "SOM")])
            + '</section>')

    wm = load_json(ws / "research" / "weakness-map" / "weakness-map.json")
    if wm and wm.get("table"):
        shown.append("weakness map")
        t = wm["table"]
        names = list(t)
        signals = list(next(iter(t.values()))["rate"])
        top = max([t[n]["rate"][s] for n in names for s in signals] + [1.0])
        head = "".join(f"<th>{esc(n)}<br><span class=sub style='font-weight:400'>{t[n]['posts']} posts</span></th>" for n in names)
        body = "".join(
            f"<tr><th scope=row>{esc(s)}</th>" + "".join(
                f'<td title="{esc(n)} · {esc(s)}: {t[n]["rate"][s]:.0f} per 100 posts" style="background:{heat_colour(t[n]["rate"][s] / top)};'
                f'color:{"#fff" if t[n]["rate"][s] > 0.6 * top else "#1f1d1a"}">{t[n]["rate"][s]:.0f}</td>' for n in names) + "</tr>"
            for s in signals)
        opens = "".join(f"<li><b>{esc(o['type'].capitalize())} · {esc(o['signal'])}</b>: {esc(o['detail'])}</li>"
                        for o in wm.get("openings", [])) or "<li>No clear opening at this sample size.</li>"
        sections.append(
            '<section><div class="kicker">Competition</div><h2>Where rivals fail their users</h2>'
            '<p class="sub">Posts showing each pain per 100 posts about that competitor (Claim: public posts, not customer evidence). Darker is worse.</p>'
            f'<table class="heat"><thead><tr><th></th>{head}</tr></thead><tbody>{body}</tbody></table>'
            f'<h2 style="margin-top:22px;font-size:18px">Openings</h2><ul class="openings">{opens}</ul></section>')
    else:
        comm = load_community(ws)
        if comm:
            shown.append("community")
            blocks = "".join(f"<div><h2 style='font-size:17px'>{esc(k)}</h2><p class='sub'>{v['_posts']} posts</p>"
                             + hbars([(s, n) for s, n in v.items() if s != "_posts"][:8], lambda x: f"{x:.0f}", "var(--s2)", 120) + "</div>"
                             for k, v in comm.items())
            sections.append('<section><div class="kicker">Voice of the market</div><h2>What people complain about</h2>'
                            '<p class="sub">Posts showing each pain signal (Claim: public posts, not customer evidence).</p>'
                            f'<div class="grid2">{blocks}</div></section>')

    rp = load_json(ws / "raise" / "raise-plan.json")
    if rp and rp.get("options"):
        shown.append("raise plan")
        rcur = rp.get("currency", cur)
        vals = list(rp["options"][0]["dilution"])
        rows = "".join(f"<tr><td>{o['runway']} months</td><td>{esc(money(o['raise'], rcur))}</td>"
                       + "".join(f"<td>{o['dilution'][v]:.1%}</td>" for v in vals) + "</tr>" for o in rp["options"])
        tiles.append((money(rp["options"][0]["raise"], rcur), f"Raise for {rp['options'][0]['runway']} months, base", "Estimate"))
        sections.append('<section><div class="kicker">The round</div><h2>How much to raise</h2>'
                        f'<p class="sub">Base case, closing in month {rp["close_month"]}, with a {rp["buffer"]:.0%} buffer. '
                        'Dilution is the new investors\' share after the round, by pre-money valuation.</p>'
                        '<table><thead><tr><th>Runway</th><th>Raise</th>'
                        + "".join(f"<th>at {esc(money(float(v), rcur))}</th>" for v in vals)
                        + f'</tr></thead><tbody>{rows}</tbody></table></section>')

    pipe = load_pipeline(ws)
    if pipe:
        shown.append("pipeline")
        sections.append('<section><div class="kicker">Investors</div><h2>Pipeline</h2>'
                        '<p class="sub">How many investors reached each stage (Observed, from your list).</p>'
                        + hbars([(s, pipe[s]) for s in FUNNEL], lambda x: f"{x:.0f}", "var(--s1)", 90) + '</section>')

    today = dt.date.today().isoformat()
    tiles_html = "".join(f'<div class="tile"><div class="v">{esc(v)}</div><div class="l">{esc(l)}</div><div class="c">{esc(c)}</div></div>'
                         for v, l, c in tiles[:6])
    empty = "" if sections else ('<section><h2>Nothing to show yet</h2><p class="sub">Run the financial model, market sizing, '
                                 'weakness map, raise plan or investor pipeline first; their files in founder/ feed this page.</p></section>')
    page = (f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(company)}</title><style>{CSS}</style><body><main class="viz-root">'
            f'<div class="kicker">Founder dashboard · {today}</div><h1>{esc(company)}</h1>'
            '<p class="lede">Built from the files in founder/. Model and market figures are Estimates; community data are Claims; '
            'pipeline counts are Observed. Hover a chart for values; open "Show the numbers" for the table.</p>'
            f'<div class="tiles">{tiles_html}</div>{"".join(sections)}{empty}'
            '<p class="note">Made with Founder Skills. Print to PDF from your browser to share; check what you share first.</p>'
            '</main></body></html>\n')
    return page, shown


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workspace", type=Path, default=Path("founder"))
    ap.add_argument("--out", type=Path, help="default: WORKSPACE/dashboard.html")
    ap.add_argument("--title")
    a = ap.parse_args(argv)
    if not a.workspace.is_dir():
        print(f"No workspace at {a.workspace}. Run the other tools first, or pass --workspace.", file=sys.stderr)
        return 2
    page, shown = build(a.workspace, a.title)
    out = a.out or a.workspace / "dashboard.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"Wrote {out} ({', '.join(shown) or 'no data yet'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
