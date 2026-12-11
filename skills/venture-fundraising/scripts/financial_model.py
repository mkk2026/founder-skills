#!/usr/bin/env python3
"""A driver-based 36-month financial model with downside, base and upside.

Standard library only. Reads an assumptions JSON file (see
templates/model-assumptions.example.json), writes one CSV per scenario that
opens in any spreadsheet, and a Markdown summary with runway, break-even,
unit economics and cross-checks.

Model, per month:
  new customers   = paid new (marketing / CAC) + organic new, x scenario factor
  churned         = customers at start x monthly churn
  revenue         = customers x price per customer per month (+ yearly increase)
  gross profit    = revenue x gross margin
  costs           = payroll (team + hires) + marketing + other costs (growing)
  cash            = previous cash + gross profit - costs + funding

Every output is an Estimate. Cross-checks fail loudly: cash must reconcile,
customers can never go negative, and margins must stay between 0 and 1.

  python3 financial_model.py assumptions.json --out founder/model
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

MONTHS_DEFAULT = 36
COLUMNS = ["month", "customers_start", "new_paid", "new_organic", "churned", "customers_end", "price", "revenue",
           "cogs", "gross_profit", "payroll", "marketing", "other_costs", "total_costs", "net_burn", "funding", "cash_end"]


def _num(d: dict, key: str, default: float | None = None) -> float:
    if key not in d:
        if default is None:
            raise ValueError(f"missing '{key}'")
        return default
    return float(d[key])


def validate(a: dict) -> list[str]:
    errs = []
    for key in ("starting_cash", "starting_customers", "price_per_customer_month", "gross_margin", "monthly_churn",
                "marketing_per_month", "cac", "organic_new_per_month", "team_cost_per_month", "other_costs_per_month"):
        if key not in a:
            errs.append(f"missing '{key}'")
    if errs:
        return errs
    if not 0 <= float(a["gross_margin"]) <= 1:
        errs.append("gross_margin must be between 0 and 1")
    if not 0 <= float(a["monthly_churn"]) < 1:
        errs.append("monthly_churn must be between 0 and 1")
    if float(a["cac"]) <= 0:
        errs.append("cac must be above 0")
    for h in a.get("hires", []):
        if not {"role", "month", "monthly_cost"} <= set(h):
            errs.append(f"hire needs role, month, monthly_cost: {h}")
    for f in a.get("funding", []):
        if not {"month", "amount"} <= set(f):
            errs.append(f"funding needs month and amount: {f}")
    for name, sc in (a.get("scenarios") or {}).items():
        if not {"growth_factor", "churn_factor"} <= set(sc):
            errs.append(f"scenario {name} needs growth_factor and churn_factor")
    return errs


def run(a: dict, scenario: dict, months: int = MONTHS_DEFAULT) -> list[dict]:
    g, cf = float(scenario.get("growth_factor", 1)), float(scenario.get("churn_factor", 1))
    cash = _num(a, "starting_cash")
    customers = _num(a, "starting_customers")
    price0 = _num(a, "price_per_customer_month")
    increase = _num(a, "yearly_price_increase", 0.0)
    margin = _num(a, "gross_margin")
    churn = min(_num(a, "monthly_churn") * cf, 0.99)
    cac = _num(a, "cac")
    organic = _num(a, "organic_new_per_month")
    organic_growth = _num(a, "organic_growth_per_month", 0.0)
    marketing0 = _num(a, "marketing_per_month")
    marketing_growth = _num(a, "marketing_growth_per_month", 0.0)
    team = _num(a, "team_cost_per_month")
    other0 = _num(a, "other_costs_per_month")
    other_growth = _num(a, "other_costs_growth_per_month", 0.0)
    hires = a.get("hires", [])
    funding = {}
    for f in a.get("funding", []):
        funding[int(f["month"])] = funding.get(int(f["month"]), 0.0) + float(f["amount"])

    rows = []
    for m in range(1, months + 1):
        start = customers
        marketing = marketing0 * (1 + marketing_growth) ** (m - 1)
        new_paid = marketing / cac * g
        new_org = organic * (1 + organic_growth) ** (m - 1) * g
        churned = start * churn
        customers = max(start + new_paid + new_org - churned, 0.0)
        price = price0 * (1 + increase) ** ((m - 1) // 12)
        revenue = customers * price
        cogs = revenue * (1 - margin)
        gp = revenue - cogs
        payroll = team + sum(float(h["monthly_cost"]) for h in hires if int(h["month"]) <= m)
        other = other0 * (1 + other_growth) ** (m - 1)
        total = payroll + marketing + other
        net = gp - total
        fund = funding.get(m, 0.0)
        cash = cash + net + fund
        rows.append({"month": m, "customers_start": start, "new_paid": new_paid, "new_organic": new_org,
                     "churned": churned, "customers_end": customers, "price": price, "revenue": revenue,
                     "cogs": cogs, "gross_profit": gp, "payroll": payroll, "marketing": marketing,
                     "other_costs": other, "total_costs": total, "net_burn": -net, "funding": fund, "cash_end": cash})
    return rows


def checks(a: dict, rows: list[dict]) -> list[str]:
    problems = []
    expected = _num(a, "starting_cash") + sum(r["gross_profit"] - r["total_costs"] + r["funding"] for r in rows)
    if abs(expected - rows[-1]["cash_end"]) > 0.01:
        problems.append("cash does not reconcile")
    if any(r["customers_end"] < 0 for r in rows):
        problems.append("negative customers")
    for r in rows:
        if abs(r["customers_end"] - max(r["customers_start"] + r["new_paid"] + r["new_organic"] - r["churned"], 0)) > 1e-6:
            problems.append(f"customer roll-forward breaks in month {r['month']}")
            break
    return problems


def metrics(a: dict, rows: list[dict]) -> dict:
    out = {}
    out["arr_m12"] = rows[11]["revenue"] * 12 if len(rows) >= 12 else None
    out["arr_m24"] = rows[23]["revenue"] * 12 if len(rows) >= 24 else None
    out["arr_m36"] = rows[35]["revenue"] * 12 if len(rows) >= 36 else None
    out["min_cash"] = min(r["cash_end"] for r in rows)
    out["min_cash_month"] = min(rows, key=lambda r: r["cash_end"])["month"]
    out["cash_out_month"] = next((r["month"] for r in rows if r["cash_end"] < 0), None)
    out["breakeven_month"] = next((r["month"] for r in rows if r["net_burn"] <= 0), None)
    churn = _num(a, "monthly_churn")
    price, margin, cac = _num(a, "price_per_customer_month"), _num(a, "gross_margin"), _num(a, "cac")
    out["ltv"] = price * margin / churn if churn > 0 else None
    out["ltv_cac"] = out["ltv"] / cac if out["ltv"] else None
    out["payback_months"] = cac / (price * margin) if price * margin > 0 else None
    return out


def money(x, cur):
    if x is None:
        return "not reached"
    sign = "-" if x < 0 else ""
    x = abs(x)
    for div, suf in ((1e6, "m"), (1e3, "k")):
        if x >= div:
            return f"{sign}{cur} {x / div:,.1f}{suf}"
    return f"{sign}{cur} {x:,.0f}"


def summary(a: dict, results: dict[str, list[dict]]) -> str:
    cur = a.get("currency", "USD")
    lines = [f"# Financial model: {a.get('company', 'company')}", "",
             f"Built {a.get('as_of', 'unstated date')} from the assumptions file. Every figure is an Estimate; "
             "the assumptions table says where each input comes from.", "",
             "| | " + " | ".join(results) + " |", "|---|" + "---|" * len(results)]
    ms = {k: metrics(a, v) for k, v in results.items()}
    def row(label, key, fmt):
        lines.append(f"| {label} | " + " | ".join(fmt(ms[k][key]) for k in results) + " |")
    row("ARR at month 12", "arr_m12", lambda v: money(v, cur))
    row("ARR at month 24", "arr_m24", lambda v: money(v, cur))
    row("ARR at month 36", "arr_m36", lambda v: money(v, cur))
    row("Lowest cash", "min_cash", lambda v: money(v, cur))
    row("Month of lowest cash", "min_cash_month", lambda v: str(v))
    row("Cash runs out", "cash_out_month", lambda v: f"month {v}" if v else "not within the model")
    row("First month cash-flow positive", "breakeven_month", lambda v: f"month {v}" if v else "not within the model")
    base = ms.get("base") or next(iter(ms.values()))
    lines += ["", "## Unit economics (base inputs)", "",
              f"- Lifetime value (price × margin ÷ churn): {money(base['ltv'], cur)}",
              f"- LTV / CAC: {base['ltv_cac']:.1f}" if base["ltv_cac"] else "- LTV / CAC: not defined",
              f"- CAC payback: {base['payback_months']:.1f} months" if base["payback_months"] else "- CAC payback: not defined",
              "", "## Assumptions", "", "| Input | Value | Class | Source |", "|---|---|---|---|"]
    for k, v in (a.get("sources") or {}).items():
        lines.append(f"| {k} | {a.get(k, '')} | {v.get('class', 'Assumption')} | {v.get('source', '')} |")
    lines += ["", "## Cross-checks", ""]
    for name, rows in results.items():
        p = checks(a, rows)
        lines.append(f"- {name}: " + ("all passed (cash reconciles, customers never negative, roll-forward holds)" if not p else "FAILED: " + ", ".join(p)))
    lines += ["", "## Read this before showing anyone", "",
              "- Replace every Assumption you can with your own data before an investor sees it.",
              "- Show downside as well as base. A plan that only works in upside is not a plan.",
              "- If cash runs out inside the model, the raise has to cover that month plus a buffer."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("assumptions", type=Path)
    ap.add_argument("--out", type=Path, default=Path("founder/model"))
    ap.add_argument("--months", type=int, default=MONTHS_DEFAULT)
    args = ap.parse_args(argv)
    a = json.loads(args.assumptions.read_text(encoding="utf-8"))
    errs = validate(a)
    if errs:
        print("Assumption problems:\n- " + "\n- ".join(errs), file=sys.stderr)
        return 2
    scenarios = a.get("scenarios") or {"base": {"growth_factor": 1, "churn_factor": 1}}
    results = {name: run(a, sc, args.months) for name, sc in scenarios.items()}
    failed = {n: checks(a, r) for n, r in results.items() if checks(a, r)}
    args.out.mkdir(parents=True, exist_ok=True)
    for name, rows in results.items():
        with (args.out / f"model-{name}.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS)
            w.writeheader()
            for r in rows:
                w.writerow({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
    (args.out / "summary.md").write_text(summary(a, results), encoding="utf-8")
    print(f"Wrote {len(results)} scenario CSVs and summary.md to {args.out}")
    if failed:
        print(f"Cross-checks failed: {failed}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
