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

FUNNEL = ["new", "drafted", "approved", "sent", "replied", "meeting", "invested"]
FIELDS = ("accounts", "share_with_problem", "annual_price", "serviceable_share", "obtainable_share")
# Validated categorical slots 1-3 (light and dark steps), assigned by scenario, never by rank.
SCENARIO = {"downside": "var(--s2)", "base": "var(--s1)", "upside": "var(--s3)"}
STATUS = {"good": ("●", "On track"), "watch": ("▲", "Watch"), "risk": ("■", "Risk"), "info": ("◆", "Note")}

CSS = """
:root{--page:#f3f5f8;--paper:#ffffff;--ink:#18202b;--ink-2:#4d5866;--ink-3:#8792a1;--rule:#e2e6ec;
--s1:#257de0;--s2:#f47230;--s3:#00b894;--good:#0b8a4f;--watch:#a86400;--risk:#c4362f;--info:#4d5866;
--hero:#18202b;--hero-2:#222c3a;--hero-ink:#f2f5f9;--hero-ink-2:#a9b4c3;--hero-rule:#334052;
--display:"Avenir Next","Avenir","Segoe UI Variable Display","Segoe UI",system-ui,sans-serif;
--text:-apple-system,"Segoe UI",system-ui,Roboto,sans-serif}
.dark{--s1:#338ced;--s2:#e76624;--s3:#00a888}
*{box-sizing:border-box}html{background:var(--page)}body{margin:0;color:var(--ink);font:15px/1.6 var(--text)}
.wrap{max-width:1120px;margin:0 auto;padding:0 40px}
.hero{background:var(--hero);color:var(--hero-ink);padding:44px 0 34px}
.hero .meta{display:flex;justify-content:space-between;color:var(--hero-ink-2);font-size:13px}
.hero h1{font:600 22px/1.2 var(--display);letter-spacing:-.01em;margin:0;color:var(--hero-ink)}
.verdict{font:500 clamp(28px,3.6vw,42px)/1.15 var(--display);letter-spacing:-.02em;margin:26px 0 8px;max-width:22ch}
.verdict-sub{color:var(--hero-ink-2);max-width:62ch;margin:0 0 22px}
.hero svg text{fill:var(--hero-ink-2)}.hero .axis{stroke:var(--hero-rule)}.hero .ground{stroke:var(--hero-ink-2)}
.hero .ann{fill:var(--hero-ink);font-weight:600}.hero .annline{stroke:var(--hero-ink-2)}
.strip{display:grid;grid-template-columns:repeat(4,1fr);margin-top:26px;border-top:1px solid var(--hero-rule)}
.strip div{padding:16px 18px 0 0}.strip div+div{border-left:1px solid var(--hero-rule);padding-left:18px}
.strip b{display:block;font:600 26px/1.1 var(--display);font-variant-numeric:tabular-nums;letter-spacing:-.01em}
.strip span{color:var(--hero-ink-2);font-size:13px}
.brief{background:var(--paper);border-bottom:1px solid var(--rule)}
.brief .wrap{display:grid;grid-template-columns:220px 1fr;gap:40px;padding-top:34px;padding-bottom:34px}
.brief h2{font:600 19px/1.3 var(--display);margin:2px 0 0}.brief p.h{color:var(--ink-3);font-size:13px;margin:6px 0 0}
.brief ol{list-style:none;margin:0;padding:0;display:grid;gap:12px}
.brief li{display:grid;grid-template-columns:86px 1fr;gap:14px;align-items:baseline}
.tag{font-size:12px;font-weight:600;white-space:nowrap}.tag.good{color:var(--good)}.tag.watch{color:var(--watch)}.tag.risk{color:var(--risk)}.tag.info{color:var(--info)}
main.wrap{padding-top:18px;padding-bottom:64px}
.panel{display:grid;grid-template-columns:220px 1fr;gap:40px;padding:38px 0;border-bottom:1px solid var(--rule);break-inside:avoid}
.panel:last-of-type{border-bottom:0}
.panel>header h2{font:600 19px/1.3 var(--display);margin:0}.panel>header p{color:var(--ink-2);font-size:14px;margin:8px 0 0}
.panel>header .src{color:var(--ink-3);font-size:12px;margin-top:12px}
.panel h3{font:600 16px/1.35 var(--display);margin:0 0 4px;letter-spacing:-.005em}
.panel .sub{color:var(--ink-2);font-size:14px;margin:0 0 14px;max-width:70ch}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:36px}
svg{display:block;width:100%;height:auto;overflow:visible}svg text{fill:var(--ink-2);font:12px var(--text)}
.axis{stroke:var(--rule)}.ground{stroke:var(--ink-3);stroke-dasharray:2 4}.lab{font-weight:600}
.hit{fill:transparent}.hit:hover{fill:currentColor;fill-opacity:.05}
.legend{display:flex;gap:20px;font-size:13px;color:inherit;opacity:.85;margin:0 0 8px}
.legend i{display:inline-block;width:16px;height:3px;border-radius:2px;margin-right:7px;vertical-align:middle}
.gauge{margin:0 0 22px}.gauge .row{display:flex;justify-content:space-between;align-items:baseline}
.gauge b{font:600 30px/1 var(--display);font-variant-numeric:tabular-nums}.gauge .verdict-tag{font-size:12px;font-weight:600}
.gauge .track{position:relative;height:10px;border-radius:5px;background:var(--rule);margin:12px 0 6px}
.gauge .fill{position:absolute;left:0;top:0;bottom:0;border-radius:5px}
.gauge .tick{position:absolute;top:-4px;bottom:-4px;width:2px;background:var(--ink)}
.gauge .scale{display:flex;justify-content:space-between;color:var(--ink-3);font-size:12px}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:14px}
th,td{padding:9px 10px;border-bottom:1px solid var(--rule);text-align:right}th:first-child,td:first-child{text-align:left}
thead th{color:var(--ink-3);font-weight:600;font-size:12px}
details{margin-top:14px;font-size:13px}summary{cursor:pointer;color:var(--ink-2)}summary:focus-visible,input:focus-visible{outline:2px solid var(--s1);outline-offset:3px}
.dots td{border:0;text-align:center;padding:4px}.dots th{border:0}.dots tbody th{font-weight:500;color:var(--ink-2);text-align:left;padding-right:16px}
.dots thead th{text-align:center;color:var(--ink);font-size:13px}.dots thead th small{display:block;color:var(--ink-3);font-weight:400}
.dot{display:inline-grid;place-items:center;border-radius:50%;font-size:11px;font-weight:600;color:#fff}
.dot.low{color:var(--ink-2)}
.openings{list-style:none;padding:0;margin:20px 0 0;display:grid;gap:10px}
.openings li{border-left:3px solid var(--risk);padding:2px 0 2px 14px}.openings li.shared{border-color:var(--s1)}
.slider{display:flex;align-items:center;gap:16px;margin:18px 0 8px;font-size:14px}
.slider input{flex:1;accent-color:var(--ink)}.slider output{font:600 18px var(--display);min-width:9ch;text-align:right;font-variant-numeric:tabular-nums}
.rounds{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:20px;margin-top:8px}
.round{border-top:3px solid var(--ink);padding-top:12px}.round b{display:block;font:600 28px/1.1 var(--display);font-variant-numeric:tabular-nums}
.noraise{border-top:3px solid var(--s3,#00b894);padding-top:12px;max-width:60ch}.noraise b{display:block;font:600 28px/1.1 var(--display)}
.round .dil{font:600 18px var(--display);color:var(--s1)}.round p{margin:6px 0 0;color:var(--ink-2);font-size:13px}
.foot{color:var(--ink-3);font-size:12px;padding:26px 0 0;border-top:1px solid var(--rule)}
.empty{padding:60px 0;max-width:60ch}
@media (max-width:860px){.wrap{padding:0 20px}.brief .wrap,.panel{grid-template-columns:1fr;gap:14px}.pair{grid-template-columns:1fr}
.strip{grid-template-columns:1fr 1fr}.strip div:nth-child(3){border-left:0;padding-left:0}}
@media print{html{background:#fff}.hero{-webkit-print-color-adjust:exact;print-color-adjust:exact}details,.slider{display:none}}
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



# --- small helpers -----------------------------------------------------------

def table(head: list[str], rows: list[list], label: str = "Show the numbers") -> str:
    return (f"<details><summary>{esc(label)}</summary><table><thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in head)
            + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
            + "</tbody></table></details>")


def pct(x: float) -> str:
    return f"{x:.0%}" if x >= 0.1 else f"{x:.1%}"


# --- charts ------------------------------------------------------------------

def runway_chart(model: dict[str, list[dict]], cur: str, events: list[tuple[int, str]]) -> str:
    """The hero: cash by month per scenario, the zero line as the ground, annotated."""
    W, H, L, R, T, B = 1040, 340, 70, 100, 24, 36
    xs = [r["month"] for rows in model.values() for r in rows]
    ys = [r["cash_end"] for rows in model.values() for r in rows] + [0.0]
    x0, x1 = min(xs), max(xs)
    ticks = nice_ticks(min(ys), max(ys))
    y0, y1 = min(ticks[0], min(ys)), max(ticks[-1], max(ys))
    sx = lambda x: L + (x - x0) / ((x1 - x0) or 1) * (W - L - R)
    sy = lambda y: T + (1 - (y - y0) / ((y1 - y0) or 1)) * (H - T - B)
    p = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Cash by month for each scenario" id="runway">']
    for t in ticks:
        if abs(t) > 1e-9:
            p.append(f'<line class="axis" x1="{L}" x2="{W - R}" y1="{sy(t):.1f}" y2="{sy(t):.1f}"/>'
                     f'<text x="{L - 10}" y="{sy(t) + 4:.1f}" text-anchor="end">{esc(money(t, cur))}</text>')
    p.append(f'<line class="ground" x1="{L}" x2="{W - R}" y1="{sy(0):.1f}" y2="{sy(0):.1f}"/>'
             f'<text x="{L - 10}" y="{sy(0) + 4:.1f}" text-anchor="end">0</text>')
    for m in (1, 6, 12, 18, 24, 30, 36):
        if x0 <= m <= x1:
            p.append(f'<text x="{sx(m):.1f}" y="{H - 8}" text-anchor="middle">{"Month " if m == 1 else ""}{m}</text>')
    base = model.get("base") or next(iter(model.values()))
    if "base" in model or len(model) == 1:  # soft area under the base case
        d = f"M{sx(base[0]['month']):.1f},{sy(0):.1f} " + " ".join(f"L{sx(r['month']):.1f},{sy(max(r['cash_end'], 0)):.1f}" for r in base) \
            + f" L{sx(base[-1]['month']):.1f},{sy(0):.1f} Z"
        p.append(f'<path d="{d}" fill="var(--s1)" fill-opacity=".12"/>')
    ends = []
    for name, rows in model.items():
        c = SCENARIO.get(name, "var(--s1)")
        d = " ".join(f"{'M' if i == 0 else 'L'}{sx(r['month']):.1f},{sy(r['cash_end']):.1f}" for i, r in enumerate(rows))
        w = 3 if name == "base" else 2
        p.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
        ends.append([sy(rows[-1]["cash_end"]), name, c])
        out = next((r for r in rows if r["cash_end"] < 0), None)
        if out:
            p.append(f'<circle cx="{sx(out["month"]):.1f}" cy="{sy(0):.1f}" r="5" fill="{c}" stroke="var(--hero)" stroke-width="2"/>'
                     f'<text class="ann" x="{sx(out["month"]):.1f}" y="{sy(0) - 12:.1f}" text-anchor="middle">{esc(name)} runs out, month {int(out["month"])}</text>')
    low = min(base, key=lambda r: r["cash_end"])
    if low["cash_end"] >= 0 and low["month"] not in (base[0]["month"],):
        p.append(f'<line class="annline" x1="{sx(low["month"]):.1f}" x2="{sx(low["month"]):.1f}" y1="{sy(low["cash_end"]) + 6:.1f}" y2="{sy(low["cash_end"]) + 30:.1f}"/>'
                 f'<text class="ann" x="{sx(low["month"]):.1f}" y="{sy(low["cash_end"]) + 44:.1f}" text-anchor="middle">low point {esc(money(low["cash_end"], cur))}</text>')
    for m, label in events:
        r = next((r for r in base if int(r["month"]) == m), None)
        if r:
            p.append(f'<line class="annline" x1="{sx(m):.1f}" x2="{sx(m):.1f}" y1="{T - 6}" y2="{sy(r["cash_end"]) - 8:.1f}" stroke-dasharray="2 3"/>'
                     f'<text class="ann" x="{sx(m) + 8:.1f}" y="{T + 4}">{esc(label)}</text>')
    ends.sort()
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 18)
    for y, name, c in ends:
        p.append(f'<circle cx="{W - R + 2:.1f}" cy="{y:.1f}" r="4" fill="{c}"/><text class="lab" x="{W - R + 12:.1f}" y="{y + 4:.1f}" style="fill:{c}">{esc(name)}</text>')
    step = (W - L - R) / max(len(base) - 1, 1)
    for r in base:
        m = int(r["month"])
        vals = "; ".join(f"{n} {money(next((x['cash_end'] for x in rows if int(x['month']) == m), None), cur)}" for n, rows in model.items())
        p.append(f'<rect class="hit" x="{sx(m) - step / 2:.1f}" y="{T}" width="{step:.1f}" height="{H - T - B}"><title>Month {m}: {esc(vals)}</title></rect>')
    p.append("</svg>")
    return "".join(p)


def arr_chart(model: dict[str, list[dict]], cur: str) -> str:
    W, H, L, R, T, B = 420, 240, 58, 78, 12, 28
    pts = {n: [(r["month"], r["revenue"] * 12) for r in rows] for n, rows in model.items()}
    ys = [y for s in pts.values() for _, y in s] + [0.0]
    ticks = nice_ticks(0, max(ys))
    y1 = max(ticks[-1], max(ys))
    x0, x1 = min(x for s in pts.values() for x, _ in s), max(x for s in pts.values() for x, _ in s)
    sx = lambda x: L + (x - x0) / ((x1 - x0) or 1) * (W - L - R)
    sy = lambda y: T + (1 - y / (y1 or 1)) * (H - T - B)
    p = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="ARR by month">']
    for t in ticks:
        p.append(f'<line class="axis" x1="{L}" x2="{W - R}" y1="{sy(t):.1f}" y2="{sy(t):.1f}"/><text x="{L - 8}" y="{sy(t) + 4:.1f}" text-anchor="end">{esc(money(t, cur))}</text>')
    for m in (1, 12, 24, 36):
        if x0 <= m <= x1:
            p.append(f'<text x="{sx(m):.1f}" y="{H - 6}" text-anchor="middle">{m}</text>')
    ends = []
    for n, s in pts.items():
        c = SCENARIO.get(n, "var(--s1)")
        d = " ".join(f"{'M' if i == 0 else 'L'}{sx(x):.1f},{sy(y):.1f}" for i, (x, y) in enumerate(s))
        p.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{3 if n == "base" else 2}" stroke-linecap="round" stroke-linejoin="round"/>')
        ends.append([sy(s[-1][1]), n, c, s[-1][1]])
    ends.sort()
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 30)
    for y, n, c, v in ends:
        p.append(f'<text class="lab" x="{W - R + 8}" y="{y:.1f}" style="fill:{c}">{esc(n)}</text><text x="{W - R + 8}" y="{y + 14:.1f}">{esc(money(v, cur))}</text>')
    p.append("</svg>")
    return "".join(p)


def nested_squares(cases: dict, cur: str) -> str:
    """TAM, SAM and SOM as nested squares whose areas are to scale."""
    S = 210
    tam = cases["TAM"] or 1
    sides = {k: S * (max(cases[k], 0) / tam) ** 0.5 for k in ("TAM", "SAM", "SOM")}
    fills = {"TAM": ("var(--s1)", ".10"), "SAM": ("var(--s1)", ".25"), "SOM": ("var(--s1)", "1")}
    p = [f'<svg viewBox="0 0 {S + 180} {S + 4}" role="img" aria-label="Market size, areas to scale">']
    for k in ("TAM", "SAM", "SOM"):
        s = max(sides[k], 3)
        c, o = fills[k]
        p.append(f'<rect x="2" y="{S + 2 - s:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{min(6, s / 4):.1f}" fill="{c}" fill-opacity="{o}" '
                 f'stroke="var(--s1)" stroke-opacity=".5"><title>{k}: {esc(money(cases[k], cur))}</title></rect>')
    for i, k in enumerate(("TAM", "SAM", "SOM")):
        y = 20 + i * 50
        p.append(f'<text class="lab" x="{S + 24}" y="{y}" style="font-size:13px;fill:var(--ink)">{k} · {esc(money(cases[k], cur))}</text>'
                 f'<text x="{S + 24}" y="{y + 18}">{["everyone with the problem", "who you can serve", "what you can win"][i]}</text>')
    p.append("</svg>")
    return "".join(p)


def tornado(sens: list[tuple[str, float, float]], base: float, cur: str) -> str:
    W, row, L = 420, 32, 128
    H = row * len(sens) + 28
    lo = min([s[1] for s in sens] + [base])
    hi = max([s[2] for s in sens] + [base])
    sx = lambda v: L + (v - lo) / ((hi - lo) or 1) * (W - L - 50)
    p = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="What moves the obtainable market most">']
    for i, (name, a, b) in enumerate(sens):
        y = i * row + 4
        weight = "600" if i == 0 else "400"
        p.append(f'<text x="0" y="{y + 17}" style="font-weight:{weight};fill:var(--ink{"" if i == 0 else "-2"})">{esc(name)}</text>'
                 f'<rect x="{sx(a):.1f}" y="{y + 5}" width="{max(sx(base) - sx(a) - 1, 1):.1f}" height="18" rx="4" fill="var(--s2)"><title>{esc(name)} low: {esc(money(a, cur))}</title></rect>'
                 f'<rect x="{sx(base) + 1:.1f}" y="{y + 5}" width="{max(sx(b) - sx(base) - 1, 1):.1f}" height="18" rx="4" fill="var(--s1)"><title>{esc(name)} high: {esc(money(b, cur))}</title></rect>')
    p.append(f'<line x1="{sx(base):.1f}" x2="{sx(base):.1f}" y1="0" y2="{H - 20}" stroke="var(--ink)"/>'
             f'<text x="{sx(base):.1f}" y="{H - 4}" text-anchor="middle">base {esc(money(base, cur))}</text></svg>')
    return "".join(p)


def funnel_chart(reached: dict[str, int]) -> str:
    stages = [s for s in FUNNEL if s not in ("drafted", "approved")]
    W, row = 640, 46
    H = row * len(stages)
    top = max(reached[stages[0]], 1)
    p = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Investor pipeline">']
    cx = 340
    for i, s in enumerate(stages):
        n = reached[s]
        w = max(440 * n / top, 6)
        nxt = reached[stages[i + 1]] if i + 1 < len(stages) else n
        w2 = max(440 * nxt / top, 6)
        y = i * row
        p.append(f'<path d="M{cx - w / 2:.1f},{y + 4} L{cx + w / 2:.1f},{y + 4} L{cx + w2 / 2:.1f},{y + row - 4} L{cx - w2 / 2:.1f},{y + row - 4} Z" '
                 f'fill="var(--s1)" fill-opacity="{0.9 - i * 0.13:.2f}"><title>{esc(s)}: {n}</title></path>'
                 f'<text x="0" y="{y + row / 2 + 4}" style="fill:var(--ink);font-weight:600">{esc(s)}</text>'
                 f'<text x="{W}" y="{y + row / 2 + 4}" text-anchor="end" style="fill:var(--ink);font-weight:600">{n}</text>')
        if i > 0 and reached[stages[i - 1]]:
            conv = n / reached[stages[i - 1]]
            p.append(f'<text x="{W - 40}" y="{y + row / 2 + 4}" text-anchor="end">{pct(conv)} of previous</text>')
    p.append("</svg>")
    return "".join(p)


def dot_matrix(t: dict) -> str:
    names = list(t)
    signals = list(next(iter(t.values()))["rate"])
    top = max([t[n]["rate"][s] for n in names for s in signals] + [1.0])
    head = "".join(f"<th>{esc(n)}<small>{t[n]['posts']} posts</small></th>" for n in names)
    rows = ""
    for s in signals:
        cells = ""
        for n in names:
            r = t[n]["rate"][s]
            d = 12 + 30 * (r / top) ** 0.5
            hot = r >= 0.55 * top
            cells += (f'<td><span class="dot{"" if hot else " low"}" title="{esc(n)}, {esc(s)}: {r:.0f} per 100 posts" '
                      f'style="width:{d:.0f}px;height:{d:.0f}px;background:{"var(--risk)" if hot else "var(--rule)"}">{r:.0f}</span></td>')
        rows += f"<tr><th scope=row>{esc(s)}</th>{cells}</tr>"
    return f'<table class="dots"><thead><tr><th></th>{head}</tr></thead><tbody>{rows}</tbody></table>'


def gauge(value: float, label: str, fmt: str, lo: float, hi: float, good_at: float, higher_is_better: bool, note: str) -> str:
    pos = max(0.0, min((value - lo) / ((hi - lo) or 1), 1.0))
    tick = (good_at - lo) / ((hi - lo) or 1)
    ok = value >= good_at if higher_is_better else value <= good_at
    colour = "var(--good)" if ok else "var(--watch)"
    tag = "healthy" if ok else "below the usual bar" if higher_is_better else "slower than the usual bar"
    return (f'<div class="gauge"><div class="row"><h3>{esc(label)}</h3><span class="verdict-tag" style="color:{colour}">{tag}</span></div>'
            f'<b>{esc(fmt)}</b><div class="track"><div class="fill" style="width:{pos * 100:.1f}%;background:{colour}"></div>'
            f'<div class="tick" style="left:{tick * 100:.1f}%"></div></div><div class="scale"><span>{lo:g}</span><span>{esc(note)}</span><span>{hi:g}</span></div></div>')


# --- reading the numbers -----------------------------------------------------

def insights(model, assumptions, mkt, wm, rp, pipe, cur) -> tuple[str, str, list[tuple[str, str]]]:
    """A verdict headline, a sub-line and a ranked list of (status, sentence) findings."""
    items: list[tuple[str, str]] = []
    verdict, sub = "Here is where the company stands.", "Built from the files in founder/."
    base = (model.get("base") or next(iter(model.values()))) if model else None
    if base:
        out = next((r for r in base if r["cash_end"] < 0), None)
        funded = sum(r.get("funding", 0) for r in base)
        cum, unfunded_out = 0.0, None
        for r in base:
            cum += r.get("funding", 0)
            if unfunded_out is None and r["cash_end"] - cum < 0:
                unfunded_out = int(r["month"])
        last = int(base[-1]["month"])
        if out:
            verdict = f"Cash runs out in month {int(out['month'])} on the base case."
            items.append(("risk", f"The base case runs out of cash in month {int(out['month'])}. Cut burn, raise sooner, or both."))
        elif funded > 0 and unfunded_out:
            first_m = int(next(r for r in base if r.get("funding", 0) > 0)["month"])
            verdict = f"Cash lasts {last} months if the month-{first_m} raise closes. Without it, month {unfunded_out}."
        elif funded <= 0 and all(r["net_burn"] <= 0 for r in base):
            verdict = (f"Profitable every month, cash grows to {money(base[-1]['cash_end'], cur)} "
                       f"by month {last}.")
        else:
            verdict = f"Cash lasts all {last} months on the base case."
        down = model.get("downside")
        if down:
            dout = next((r for r in down if r["cash_end"] < 0), None)
            items.append(("watch", f"In the downside case cash runs out in month {int(dout['month'])}: that is the plan if growth comes in at the low end.")
                         if dout else ("good", "Even the downside case keeps cash above zero for the whole model."))
        if funded > 0:
            first = next(r for r in base if r.get("funding", 0) > 0)
            msg = (f"The plan assumes {money(funded, cur)} of new money in month {int(first['month'])}. "
                   + (f"Without it, cash runs out in month {unfunded_out}." if unfunded_out else "Without it, cash still lasts the model."))
            items.append(("risk" if unfunded_out else "info", msg))
        arr12 = base[11]["revenue"] * 12 if len(base) >= 12 else None
        arr_end = base[-1]["revenue"] * 12
        if arr12:
            sub = (f"ARR grows from {money(base[0]['revenue'] * 12, cur)} to {money(arr12, cur)} in a year and "
                   f"{money(arr_end, cur)} by month {last}. Every figure here is an Estimate from your model.")
        if down and down[-1]["revenue"] < down[0]["revenue"]:
            items.append(("watch", f"In the downside case ARR shrinks from {money(down[0]['revenue'] * 12, cur)} to "
                                   f"{money(down[-1]['revenue'] * 12, cur)}: new sign-ups no longer replace the customers who leave."))
        burn_end = base[-1]["net_burn"]
        items.append(("good", f"By month {last} the base case makes more than it spends.") if burn_end <= 0
                     else ("watch", f"Still burning {money(burn_end, cur)} a month at month {last}: another round or a path to break-even is needed."))
    if assumptions:
        try:
            price, margin, churn, cac = (float(assumptions[k]) for k in ("price_per_customer_month", "gross_margin", "monthly_churn", "cac"))
            ltv_cac = price * margin / churn / cac if churn > 0 and cac > 0 else None
            payback = cac / (price * margin) if price * margin > 0 else None
            if ltv_cac is not None and ltv_cac < 3:
                items.append(("watch", f"Each customer is worth {ltv_cac:.1f} times what it costs to win; 3 or more is the usual bar."))
            if payback is not None and payback > 12:
                items.append(("watch", f"It takes {payback:.0f} months of margin to earn back what a customer cost to win."))
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            pass
    if mkt:
        som = mkt["cases"]["base"]["SOM"]
        top_driver = mkt["sens"][0][0] if mkt["sens"] else None
        if base and som > 0:
            share = base[-1]["revenue"] * 12 / som
            if share > 1:
                items.append(("risk", f"The model's month-{int(base[-1]['month'])} ARR is {share:.1f} times the obtainable market. "
                                      "Either the model is too hopeful or the market is sized too narrowly."))
            elif share > 0.5:
                items.append(("watch", f"By the end of the model you would hold {pct(share)} of the obtainable market: plan the next segment early."))
        if top_driver:
            items.append(("info", f"The market estimate depends most on {top_driver}: firm that input up first."))
    if wm and wm.get("openings"):
        o = wm["openings"][0]
        items.append(("info", f"Best opening found: {o['type']} on {o['signal']} ({o['detail']}). A lead for interviews, not proof."))
    if rp and rp.get("options") and all(o["raise"] <= 0 for o in rp["options"]):
        items.append(("good", "The model needs no outside money: raising would be a choice to grow faster, not a need."))
    elif rp and rp.get("options"):
        o = rp["options"][0]
        items.append(("info", f"For {o['runway']} months of runway after closing, the model says raise about {money(o['raise'], rp.get('currency', cur))}."))
    if pipe and pipe.get("sent"):
        rr = pipe["replied"] / pipe["sent"]
        items.append(("good" if rr >= 0.15 else "watch", f"{pct(rr)} of investors contacted have replied" + ("." if rr >= 0.15 else "; sharpen the list or the first line.")))
    order = {"risk": 0, "watch": 1, "info": 2, "good": 3}
    items.sort(key=lambda it: order[it[0]])
    return verdict, sub, items[:7]


# --- page --------------------------------------------------------------------

def build(ws: Path, title: str | None) -> tuple[str, list[str]]:
    shown: list[str] = []
    model = load_model(ws)
    assumptions = load_json(ws / "model" / "assumptions.json") or {}
    cur = assumptions.get("currency", "USD")
    company = title or assumptions.get("company") or "Founder dashboard"
    mkt = market(load_json(ws / "research" / "market-size.json") or {})
    wm = load_json(ws / "research" / "weakness-map" / "weakness-map.json")
    wm = wm if wm and wm.get("table") else None
    rp = load_json(ws / "raise" / "raise-plan.json")
    rp = rp if rp and rp.get("options") else None
    pipe = load_pipeline(ws)
    comm = None if wm else load_community(ws)
    verdict, sub, items = insights(model, assumptions, mkt, wm, rp, pipe, cur)
    today = dt.date.today().isoformat()
    as_of = assumptions.get("as_of") if assumptions.get("as_of", "").startswith("20") else today

    hero = ""
    if model:
        shown.append("model")
        base = model.get("base") or next(iter(model.values()))
        events = [(int(r["month"]), f"{money(r['funding'], cur)} planned raise") for r in base if r.get("funding", 0) > 0][:2]
        legend = "".join(f'<span><i style="background:{SCENARIO.get(n, "var(--s1)")}"></i>{esc(n)}</span>' for n in model)
        low = min(base, key=lambda r: r["cash_end"])
        arr12 = base[11]["revenue"] * 12 if len(base) >= 12 else base[-1]["revenue"] * 12
        strip = [(money(arr12, cur), "ARR at month 12"), (money(base[-1]["revenue"] * 12, cur), f"ARR at month {int(base[-1]['month'])}"),
                 (money(low["cash_end"], cur), f"Lowest cash, month {int(low['month'])}"),
                 (f"{base[-1]['customers_end']:.0f}", f"Customers at month {int(base[-1]['month'])}")]
        hero = (f'<div class="legend">{legend}</div>{runway_chart(model, cur, events)}'
                + '<div class="strip">' + "".join(f"<div><b>{esc(v)}</b><span>{esc(l)}</span></div>" for v, l in strip) + "</div>")
    head = (f'<header class="hero dark"><div class="wrap"><div class="meta"><h1>{esc(company)}</h1><span>As of {esc(as_of)}</span></div>'
            f'<p class="verdict">{esc(verdict)}</p><p class="verdict-sub">{esc(sub)}</p>{hero}</div></header>')

    brief = ""
    if items:
        lis = "".join(f'<li><span class="tag {k}">{STATUS[k][0]} {STATUS[k][1]}</span><span>{esc(t)}</span></li>' for k, t in items)
        brief = (f'<section class="brief"><div class="wrap"><div><h2>What this says</h2><p class="h">Read from the numbers below, '
                 f'most urgent first.</p></div><ol>{lis}</ol></div></section>')

    panels = []
    if model:
        base = model.get("base") or next(iter(model.values()))
        g = ""
        try:
            price, margin, churn, cac = (float(assumptions[k]) for k in ("price_per_customer_month", "gross_margin", "monthly_churn", "cac"))
            ltv_cac = price * margin / churn / cac
            payback = cac / (price * margin)
            g = (gauge(ltv_cac, "Customer value vs cost to win", f"{ltv_cac:.1f}×", 0, 6, 3, True, "usual bar 3×")
                 + gauge(payback, "Months to earn back a customer", f"{payback:.0f} months", 0, 24, 12, False, "usual bar 12 months"))
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            pass
        months = [int(r["month"]) for r in base]
        panels.append(
            '<section class="panel"><header><h2>Growth and unit economics</h2><p>How revenue builds, and whether each customer pays back.</p>'
            '<p class="src">Estimate · founder/model/</p></header><div><div class="pair">'
            f'<div><h3>Annual recurring revenue</h3><p class="sub">Monthly revenue × 12.</p>{arr_chart(model, cur)}</div>'
            f'<div>{g or "<p class=sub>Add assumptions.json to see unit economics.</p>"}</div></div>'
            + table(["Month"] + list(model), [[m] + [money(next(x["cash_end"] for x in model[n] if int(x["month"]) == m), cur) + " cash · "
                                                     + money(next(x["revenue"] for x in model[n] if int(x["month"]) == m) * 12, cur) + " ARR"
                                                     for n in model] for m in months if m in (1, 6, 12, 18, 24, 30, 36)],
                    "Show cash and ARR by month")
            + "</div></section>")
    if mkt:
        shown.append("market")
        c, mcur = mkt["cases"], mkt["currency"]
        panels.append(
            '<section class="panel"><header><h2>Market</h2><p>How big the prize is, and which guess decides it.</p>'
            '<p class="src">Estimate · founder/research/market-size.json</p></header><div><div class="pair">'
            f'<div><h3>Base case, areas to scale</h3><p class="sub">Range for what you can win: {esc(money(c["low"]["SOM"], mcur))} to {esc(money(c["high"]["SOM"], mcur))}.</p>{nested_squares(c["base"], mcur)}</div>'
            f'<div><h3>What moves the obtainable market most</h3><p class="sub">Each input at its low (orange) and high (blue) value.</p>{tornado(mkt["sens"], c["base"]["SOM"], mcur)}</div>'
            "</div>" + table(["", "low", "base", "high"], [[k] + [money(c[w][k], mcur) for w in ("low", "base", "high")] for k in ("TAM", "SAM", "SOM")])
            + "</div></section>")
    if wm:
        shown.append("weakness map")
        opens = "".join(f'<li class="{"shared" if o["type"] == "shared pain" else ""}"><b>{esc(o["type"].capitalize())}, {esc(o["signal"])}.</b> {esc(o["detail"])}</li>'
                        for o in wm.get("openings", [])) or "<li>No clear opening at this sample size.</li>"
        panels.append(
            '<section class="panel"><header><h2>Where rivals fail their users</h2><p>Complaints per 100 public posts about each competitor. Bigger and red is worse.</p>'
            f'<p class="src">Claim · public posts, built {esc(wm.get("built", ""))}</p></header><div>{dot_matrix(wm["table"])}'
            f'<ul class="openings">{opens}</ul></div></section>')
    elif comm:
        shown.append("community")
        rows = "".join(f"<tr><td>{esc(k)}</td><td>{v['_posts']}</td><td>{esc(', '.join(f'{s} {n}' for s, n in list(v.items()) if s != '_posts'))}</td></tr>"
                       for k, v in comm.items())
        panels.append('<section class="panel"><header><h2>What people complain about</h2><p class="src">Claim · public posts</p></header>'
                      f'<div><table><thead><tr><th>Search</th><th>Posts</th><th>Pain signals</th></tr></thead><tbody>{rows}</tbody></table></div></section>')
    if rp and all(o["raise"] <= 0 for o in rp.get("options", [])):
        shown.append("raise plan")
        base_r = rp["results"].get("base") or next(iter(rp["results"].values()))
        r = base_r[-1]
        panels.append(
            '<section class="panel"><header><h2>How much to raise</h2>'
            f'<p>Base case, closing in month {rp["close_month"]}, with a {rp["buffer"]:.0%} buffer on top of the cash gap.</p>'
            '<p class="src">Estimate · founder/raise/raise-plan.json</p></header><div class="noraise">'
            '<b>No raise needed</b><p>In every scenario cash stays above zero without new money. '
            f'After {r["runway"]} months the base case reaches {esc(money(r["arr_at_end"], rp.get("currency", cur)))} ARR and '
            f'{r["customers_at_end"]:,.0f} customers on its own revenue. Raise only if the money buys something revenue cannot.</p></div></section>')
    elif rp:
        shown.append("raise plan")
        rcur = rp.get("currency", cur)
        base_r = rp["results"].get("base") or next(iter(rp["results"].values()))
        cards = "".join(
            f'<div class="round" data-raise="{o["raise"]:.0f}"><span>{o["runway"]} months of runway</span><b>{esc(money(o["raise"], rcur))}</b>'
            f'<span class="dil">–</span> <span>dilution</span><p>Leaves you with {esc(money(r["arr_at_end"], rcur))} ARR and '
            f'{r["customers_at_end"]:.0f} customers when it runs out{"" if not r["default_alive"] else ", already making more than you spend"}.</p></div>'
            for o, r in zip(rp["options"], base_r))
        v0 = float(list(rp["options"][0]["dilution"])[len(rp["options"][0]["dilution"]) // 2]) if rp["options"][0]["dilution"] else 5e6
        panels.append(
            '<section class="panel"><header><h2>How much to raise</h2>'
            f'<p>Base case, closing in month {rp["close_month"]}, with a {rp["buffer"]:.0%} buffer on top of the cash gap.</p>'
            '<p class="src">Estimate · founder/raise/raise-plan.json</p></header><div>'
            f'<div class="slider"><label for="pre">Pre-money valuation</label><input id="pre" type="range" min="1000000" max="30000000" step="250000" value="{v0:.0f}">'
            f'<output id="preout" for="pre">{esc(money(v0, rcur))}</output></div><div class="rounds">{cards}</div>'
            "<script>(function(){var s=document.getElementById('pre'),o=document.getElementById('preout'),c='" + esc(rcur) + "';"
            "function m(x){return x>=1e6?c+' '+(x/1e6).toFixed(1)+'m':c+' '+(x/1e3).toFixed(0)+'k'}"
            "function u(){var v=+s.value;o.textContent=m(v);document.querySelectorAll('.round').forEach(function(r){var a=+r.dataset.raise;"
            "r.querySelector('.dil').textContent=(a/(v+a)*100).toFixed(1)+'%'})}s.addEventListener('input',u);u()})();</script>"
            "</div></section>")
    if pipe:
        shown.append("pipeline")
        panels.append('<section class="panel"><header><h2>Investor pipeline</h2><p>How many investors reached each stage, and how many moved on.</p>'
                      f'<p class="src">Observed · founder/raise/investors.csv</p></header><div>{funnel_chart(pipe)}</div></section>')

    body = "".join(panels)
    if not (model or panels):
        body = ('<section class="empty"><h2>Nothing to show yet</h2><p>Run the financial model, market sizing, weakness map, raise planner '
                'or investor pipeline first. Their files in founder/ feed this page.</p></section>')
    page = (f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(company)}</title><style>{CSS}</style><body>{head}{brief}<main class="wrap">{body}'
            '<p class="foot">Made with Founder Skills from the files in founder/. Model and market figures are Estimates, community data are Claims, '
            'pipeline counts are Observed. Hover any chart for values. Print to PDF from your browser to share, and check what you share first.</p>'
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
