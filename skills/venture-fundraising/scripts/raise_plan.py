#!/usr/bin/env python3
"""How much should we raise? Size a round from the model, not from habit.

Standard library only. Reads the same assumptions file as financial_model.py,
removes any planned funding, and runs each scenario to find how much cash the
company needs to reach a target month (default 18 and 24 months after the
round closes) with a safety buffer. Then it shows what each round size would
cost in dilution across a range of pre-money valuations, and what the company
looks like when the money runs out (customers, ARR), so the founder can check
the round reaches a fundable milestone.

  python3 raise_plan.py founder/model/assumptions.json --close-month 3 \
      --runway 18 --runway 24 --buffer 0.2 --valuation 4000000 --valuation 6000000 \
      --out founder/raise/raise-plan

Everything here is an Estimate built on the model's assumptions. The planner
recommends a range, not a number to put in a deck: the round size is the
founder's decision (R3 for terms; ask a lawyer).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import financial_model as fm  # noqa: E402  (same folder)


def need(a: dict, scenario: dict, close_month: int, runway: int, buffer: float) -> dict:
    """Cash needed at close so cash never drops below zero before close + runway, plus a buffer."""
    base = dict(a, funding=[])
    months = close_month + runway
    rows = fm.run(base, scenario, months=max(months, 36))
    cash_at_close = rows[close_month - 1]["cash_end"] if close_month >= 1 else fm._num(a, "starting_cash")
    window = rows[close_month:months]
    lowest = min([cash_at_close] + [r["cash_end"] for r in window])
    gap = max(0.0, -lowest)
    pre_close_low = min([fm._num(a, "starting_cash")] + [r["cash_end"] for r in rows[:close_month]])
    end = rows[months - 1]
    return {"runway": runway, "gap": gap, "raise": gap * (1 + buffer), "lowest_cash_without_raise": lowest,
            "runs_out_before_close": pre_close_low < 0, "arr_at_end": end["revenue"] * 12,
            "customers_at_end": end["customers_end"], "burn_at_end": end["net_burn"],
            "default_alive": end["net_burn"] <= 0}


def round_up(x: float, step: float) -> float:
    return math.ceil(x / step) * step if x > 0 else 0.0


def dilution(raise_amt: float, pre: float) -> float:
    return raise_amt / (pre + raise_amt) if raise_amt > 0 else 0.0


def plan(a: dict, close_month: int, runways: list[int], buffer: float, valuations: list[float], step: float) -> dict:
    scenarios = a.get("scenarios") or {"base": {"growth_factor": 1, "churn_factor": 1}}
    results = {name: [need(a, sc, close_month, r, buffer) for r in runways] for name, sc in scenarios.items()}
    base = results.get("base") or next(iter(results.values()))
    options = []
    for r in base:
        amt = round_up(r["raise"], step)
        options.append({"runway": r["runway"], "raise": amt,
                        "dilution": {str(int(v)): dilution(amt, v) for v in valuations}})
    downside = results.get("downside")
    return {"close_month": close_month, "buffer": buffer, "results": results, "options": options,
            "downside_cover": [round_up(r["raise"], step) for r in downside] if downside else None}


def money(x: float, cur: str) -> str:
    return fm.money(x, cur)


def burn_text(x: float, cur: str) -> str:
    """Burn as a positive number, or the monthly surplus when the company makes money."""
    return money(x, cur) if x >= 0 else f"none (surplus {money(-x, cur)})"


def report(a: dict, p: dict) -> str:
    cur = a.get("currency", "USD")
    lines = [f"# Raise plan: {a.get('company', 'company')}", "",
             f"Round assumed to close in month {p['close_month']}, with a {p['buffer']:.0%} buffer on top of the cash gap. "
             "Planned funding in the assumptions file is ignored. Every figure is an Estimate from the model.", ""]
    no_need = all(r["raise"] <= 0 for rs in p["results"].values() for r in rs)
    if no_need:
        lines += ["## No raise needed", "",
                  "In every scenario the model keeps cash above zero for the longest runway without new money. "
                  "Raising would be a choice (to grow faster or hire ahead of revenue), not a need. "
                  "If you still want to raise, write down what the money buys that revenue cannot.", ""]
    lines += ["## Round size by runway", "", "| Runway after close | " + " | ".join(p["results"]) + " |",
              "|---|" + "---:|" * len(p["results"])]
    for i, opt in enumerate(p["options"]):
        lines.append(f"| {opt['runway']} months | " + " | ".join(
            money(round_up(p["results"][s][i]["raise"], 50_000), cur) for s in p["results"]) + " |")
    lines += ["", "## What the money buys (base case, at the end of the runway)", "",
              "| Runway | Raise | ARR | Customers | Monthly burn | Default alive? |", "|---|---:|---:|---:|---:|---|"]
    base = p["results"].get("base") or next(iter(p["results"].values()))
    for opt, r in zip(p["options"], base):
        lines.append(f"| {r['runway']} months | {money(opt['raise'], cur)} | {money(r['arr_at_end'], cur)} | "
                     f"{r['customers_at_end']:.0f} | {burn_text(r['burn_at_end'], cur)} | {'yes' if r['default_alive'] else 'no'} |")
    vals = list(p["options"][0]["dilution"]) if p["options"] and not no_need else []
    if vals:
        lines += ["", "## Dilution (new investors' share after the round)", "",
                  "| Raise | " + " | ".join(f"pre-money {money(float(v), cur)}" for v in vals) + " |",
                  "|---|" + "---:|" * len(vals)]
        for opt in p["options"]:
            lines.append(f"| {money(opt['raise'], cur)} | " + " | ".join(f"{opt['dilution'][v]:.1%}" for v in vals) + " |")
    lines += ["", "## Read this before choosing", ""]
    if any(r["runs_out_before_close"] for r in base):
        lines.append(f"- **Cash runs out before month {p['close_month']} in the base case.** Close sooner, cut burn, or bridge.")
    if p.get("downside_cover") and any(x > 0 for x in p["downside_cover"]):
        lines.append(f"- The downside case would need {', '.join(money(x, cur) for x in p['downside_cover'])} "
                     "for the same runways. If that is far above the base, the plan depends on growth you have not proven.")
    if base and not base[-1]["default_alive"]:
        lines.append("- At the end of the longest runway the company still burns cash: the next round must be raised "
                     "on the milestones above. Check that ARR and customers there are what the next investors look for.")
    lines.append("- Dilution above about 20–25% in one early round is commonly treated as heavy; check current norms for your stage and market.")
    lines.append("- Raise for the next proof point plus a buffer, not the most you can get.")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", type=Path)
    ap.add_argument("--close-month", type=int, default=3, help="month the round closes (default 3)")
    ap.add_argument("--runway", type=int, action="append", help="months of runway after close (repeatable; default 18 and 24)")
    ap.add_argument("--buffer", type=float, default=0.2, help="safety margin on top of the gap (default 0.2 = 20%%)")
    ap.add_argument("--valuation", type=float, action="append", help="pre-money valuation to test (repeatable)")
    ap.add_argument("--step", type=float, default=50_000, help="round sizes are rounded up to this (default 50,000)")
    ap.add_argument("--out", type=Path, help="write PATH.md and PATH.json (for the founder dashboard)")
    a = ap.parse_args(argv)
    inputs = json.loads(a.inputs.read_text(encoding="utf-8"))
    errors = fm.validate(inputs)
    if errors:
        print("Input problems:\n- " + "\n- ".join(errors), file=sys.stderr)
        return 2
    runways = a.runway or [18, 24]
    vals = a.valuation or [3_000_000, 5_000_000, 8_000_000]
    p = plan(inputs, a.close_month, runways, a.buffer, vals, a.step)
    text = report(inputs, p)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.with_suffix(".md").write_text(text, encoding="utf-8")
        a.out.with_suffix(".json").write_text(json.dumps(dict(p, currency=inputs.get("currency", "USD")), indent=2),
                                              encoding="utf-8")
        print(f"Wrote {a.out.with_suffix('.md')} and .json")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
