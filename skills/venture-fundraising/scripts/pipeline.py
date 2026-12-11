#!/usr/bin/env python3
"""Keep the investor pipeline honest: who to contact next, who is due a
follow-up, and the daily sending limit.

Standard library only. Works on founder/raise/investors.csv (columns in
templates/investor-list.csv). It never sends anything: it tells you and the
agent which drafts to prepare, and records what the founder actually did.

Rules it enforces:
  - at most --daily-limit first emails per day (default 20), counting any
    already marked sent today;
  - nobody marked passed, opted_out or bounced is ever picked again;
  - at most 2 follow-ups, at least --gap days (default 6) apart, and only
    when there has been no reply;
  - every investor in a batch needs a source link for why they fit.

Commands:
  python3 pipeline.py check                 # validate the file
  python3 pipeline.py next                  # first-contact batch for today
  python3 pipeline.py followups             # follow-ups due today
  python3 pipeline.py mark ID sent          # record what happened
  python3 pipeline.py stats                 # funnel counts
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import sys
from pathlib import Path

COLUMNS = ["id", "name", "firm", "email", "stage", "cheque", "thesis_fit", "source_url", "warm_intro", "status",
           "first_sent", "last_sent", "followups", "replied", "notes"]
STATUSES = {"new", "drafted", "approved", "sent", "replied", "meeting", "passed", "opted_out", "bounced", "invested"}
CLOSED = {"passed", "opted_out", "bounced", "invested"}


def load(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return [dict(r) for r in csv.DictReader(f)]


def save(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def check(rows: list[dict]) -> list[str]:
    problems, ids = [], set()
    for i, r in enumerate(rows, start=2):
        rid = r.get("id", "").strip()
        if not rid:
            problems.append(f"line {i}: missing id")
        elif rid in ids:
            problems.append(f"line {i}: duplicate id {rid}")
        ids.add(rid)
        status = (r.get("status") or "new").strip()
        if status not in STATUSES:
            problems.append(f"line {i}: unknown status '{status}'")
        if status not in CLOSED and not r.get("source_url", "").startswith("http"):
            problems.append(f"line {i} ({r.get('name')}): no source link for why they fit")
    return problems


def today() -> str:
    return dt.date.today().isoformat()


def next_batch(rows: list[dict], limit: int, day: str) -> list[dict]:
    sent_today = sum(1 for r in rows if r.get("first_sent") == day)
    room = max(limit - sent_today, 0)
    eligible = [r for r in rows if (r.get("status") or "new") in {"new", "drafted", "approved"}
                and r.get("source_url", "").startswith("http") and r.get("email")]
    eligible.sort(key=lambda r: (r.get("warm_intro", "").lower() not in {"yes", "y", "true"}, r.get("id")))
    return eligible[:room]


def followups_due(rows: list[dict], gap: int, day: str) -> list[dict]:
    d = dt.date.fromisoformat(day)
    due = []
    for r in rows:
        if r.get("status") != "sent" or r.get("replied", "").lower() in {"yes", "y", "true"}:
            continue
        n = int(r.get("followups") or 0)
        last = r.get("last_sent") or r.get("first_sent")
        if n < 2 and last and (d - dt.date.fromisoformat(last)).days >= gap:
            due.append(r)
    return due


def mark(rows: list[dict], rid: str, status: str, day: str) -> dict:
    if status not in STATUSES and status != "followup":
        raise SystemExit(f"unknown status {status}; use one of {sorted(STATUSES)} or followup")
    for r in rows:
        if r.get("id") == rid:
            if status == "sent":
                r["first_sent"] = r.get("first_sent") or day
                r["last_sent"] = day
                r["status"] = "sent"
            elif status == "followup":
                if int(r.get("followups") or 0) >= 2:
                    raise SystemExit(f"{rid} already had 2 follow-ups; stop here.")
                r["followups"] = str(int(r.get("followups") or 0) + 1)
                r["last_sent"] = day
            else:
                r["status"] = status
                if status in {"replied", "meeting"}:
                    r["replied"] = "yes"
            return r
    raise SystemExit(f"no investor with id {rid}")


def stats(rows: list[dict]) -> str:
    counts = {s: 0 for s in sorted(STATUSES)}
    for r in rows:
        counts[(r.get("status") or "new")] = counts.get((r.get("status") or "new"), 0) + 1
    contacted = sum(1 for r in rows if r.get("first_sent"))
    replied = sum(1 for r in rows if r.get("replied", "").lower() in {"yes", "y", "true"})
    lines = [f"{k}: {v}" for k, v in counts.items() if v]
    lines.append(f"contacted: {contacted}, replied: {replied}" + (f" ({replied / contacted:.0%})" if contacted else ""))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["check", "next", "followups", "mark", "stats"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--file", type=Path, default=Path("founder/raise/investors.csv"))
    ap.add_argument("--daily-limit", type=int, default=20)
    ap.add_argument("--gap", type=int, default=6)
    ap.add_argument("--today", default=today())
    a = ap.parse_args(argv)
    rows = load(a.file)
    if a.command == "check":
        p = check(rows)
        print("OK" if not p else "\n".join(p))
        return 0 if not p else 1
    if a.command == "next":
        batch = next_batch(rows, a.daily_limit, a.today)
        print(f"{len(batch)} investor(s) for today's first-contact batch (limit {a.daily_limit}/day). "
              "Draft only; the founder approves and sends.")
        for r in batch:
            print(f"{r['id']}\t{r['name']}\t{r['firm']}\t{r['source_url']}")
        return 0
    if a.command == "followups":
        due = followups_due(rows, a.gap, a.today)
        print(f"{len(due)} follow-up(s) due (max 2 each, {a.gap}+ days apart, no reply yet).")
        for r in due:
            print(f"{r['id']}\t{r['name']}\t{r['firm']}\tfollow-up {int(r.get('followups') or 0) + 1}")
        return 0
    if a.command == "mark":
        if len(a.args) != 2:
            raise SystemExit("usage: mark ID STATUS")
        r = mark(rows, a.args[0], a.args[1], a.today)
        save(a.file, rows)
        print(f"{r['id']} {r['name']}: {r['status']} (follow-ups {r.get('followups') or 0})")
        return 0
    print(stats(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
