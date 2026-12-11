#!/usr/bin/env python3
"""Bottom-up market sizing with low / base / high and a sensitivity check.

Standard library only. Reads a JSON file of inputs, each with a low, base and
high value plus its evidence class and source, and writes a Markdown table.

  TAM = accounts x share_with_problem x annual_price
  SAM = TAM x serviceable_share        (your product, geography and channel)
  SOM = SAM x obtainable_share         (what you could win in the stated period)

Every result is an Estimate. The sensitivity check moves one input at a time
from low to high (others at base) and ranks inputs by how much SOM moves.

  python3 market_size.py inputs.json            # prints Markdown
  python3 market_size.py inputs.json --out founder/research/market-size.md

See templates/market-size-inputs.example.json for the input format.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

FIELDS = ("accounts", "share_with_problem", "annual_price", "serviceable_share", "obtainable_share")
CLASSES = {"Observed", "Customer evidence", "External source", "Claim", "Assumption", "Estimate"}


def validate(inputs: dict) -> list[str]:
    errors = []
    for f in FIELDS:
        v = inputs.get(f)
        if not isinstance(v, dict):
            errors.append(f"{f}: missing")
            continue
        try:
            lo, base, hi = float(v["low"]), float(v["base"]), float(v["high"])
        except (KeyError, TypeError, ValueError):
            errors.append(f"{f}: needs numeric low, base and high")
            continue
        if not lo <= base <= hi:
            errors.append(f"{f}: needs low <= base <= high")
        if f.endswith("share") and not (0 <= lo and hi <= 1):
            errors.append(f"{f}: shares are fractions between 0 and 1")
        if lo < 0:
            errors.append(f"{f}: cannot be negative")
        if v.get("class") not in CLASSES:
            errors.append(f"{f}: class must be one of {sorted(CLASSES)}")
        if v.get("class") in {"External source", "Observed", "Customer evidence"} and not v.get("source"):
            errors.append(f"{f}: a sourced input needs its source")
    return errors


def compute(vals: dict[str, float]) -> dict[str, float]:
    tam = vals["accounts"] * vals["share_with_problem"] * vals["annual_price"]
    sam = tam * vals["serviceable_share"]
    som = sam * vals["obtainable_share"]
    return {"TAM": tam, "SAM": sam, "SOM": som}


def scenario(inputs: dict, which: str) -> dict[str, float]:
    return compute({f: float(inputs[f][which]) for f in FIELDS})


def sensitivity(inputs: dict) -> list[tuple[str, float, float]]:
    base = {f: float(inputs[f]["base"]) for f in FIELDS}
    rows = []
    for f in FIELDS:
        lo = dict(base, **{f: float(inputs[f]["low"])})
        hi = dict(base, **{f: float(inputs[f]["high"])})
        rows.append((f, compute(lo)["SOM"], compute(hi)["SOM"]))
    rows.sort(key=lambda r: -(r[2] - r[1]))
    return rows


def money(x: float, cur: str) -> str:
    for div, suf in ((1e9, "bn"), (1e6, "m"), (1e3, "k")):
        if abs(x) >= div:
            return f"{cur} {x / div:,.1f}{suf}"
    return f"{cur} {x:,.0f}"


def report(inputs: dict) -> str:
    cur = inputs.get("currency", "USD")
    title = inputs.get("market", "Market")
    period = inputs.get("som_period", "the stated period")
    out = [f"# Market size: {title}", "", f"As of {inputs.get('as_of', 'unstated date')}. Every figure below is an Estimate built from the inputs listed.", ""]
    out += ["| | Low | Base | High |", "|---|---|---|---|"]
    lo, base, hi = scenario(inputs, "low"), scenario(inputs, "base"), scenario(inputs, "high")
    for k in ("TAM", "SAM", "SOM"):
        out.append(f"| {k} | {money(lo[k], cur)} | {money(base[k], cur)} | {money(hi[k], cur)} |")
    out += ["", f"SOM is what could realistically be won in {period}.", "", "## Inputs", "",
            "| Input | Low | Base | High | Class | Source |", "|---|---|---|---|---|---|"]
    for f in FIELDS:
        v = inputs[f]
        out.append(f"| {f.replace('_', ' ')} | {v['low']} | {v['base']} | {v['high']} | {v['class']} | {v.get('source', '')} |")
    out += ["", "Formula: accounts × share with the problem × annual price = TAM; × serviceable share = SAM; × obtainable share = SOM.", "",
            "## Sensitivity (one input low→high, others at base)", "", "| Input | SOM at low | SOM at high |", "|---|---|---|"]
    for f, a, b in sensitivity(inputs):
        out.append(f"| {f.replace('_', ' ')} | {money(a, cur)} | {money(b, cur)} |")
    top = sensitivity(inputs)[0][0].replace("_", " ")
    out += ["", f"The answer depends most on **{top}**. Firm that input up first."]
    if float(inputs["obtainable_share"]["base"]) >= 0.1:
        out.append("A base obtainable share of 10% or more needs a specific reason (a channel you control, a contract, a regulation).")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", type=Path)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    inputs = json.loads(a.inputs.read_text(encoding="utf-8"))
    errors = validate(inputs)
    if errors:
        print("Input problems:\n- " + "\n- ".join(errors), file=sys.stderr)
        return 2
    text = report(inputs)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(text, encoding="utf-8")
        print(f"Wrote {a.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
