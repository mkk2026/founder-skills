#!/usr/bin/env python3
"""Search SEC Form D filings for funds and startups that raised recently.

Standard library only. Form D is the notice a US company or fund files after
selling securities without registering them. It is public. Use it to find:
  --funds      venture and other pooled funds that filed recently (new funds
               are often actively investing), with their managers' names;
  --companies  operating companies in your space that raised recently, with
               amounts and the people named on the filing.

The SEC requires automated tools to identify themselves. Give your name and
email once, by --user-agent, the SEC_USER_AGENT environment variable, or
"sec_user_agent" in founder/config.json, e.g. "Jane Doe jane@example.com".
The tool sends at most 5 requests per second (the SEC limit is 10).

Every row links to the filing it came from. A Form D shows that money was
raised, not who invested: find the investors themselves in other public
sources, and check before you contact anyone. Contacting investors is R2.

Examples:
  python3 sec_form_d.py --funds --query "seed fund" --since 2026-06-01
  python3 sec_form_d.py --companies --industry "Other Technology" --state CA
  python3 sec_form_d.py --companies --query analytics --since 2026-09-01

A Form D has no product description: --query matches names and other filing
text, so use one word likely to appear in a company's name, or --industry.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

SEARCH = "https://efts.sec.gov/LATEST/search-index"
ARCHIVE = "https://www.sec.gov/Archives/edgar/data"
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
_last = 0.0



def ssl_context() -> ssl.SSLContext:
    """Default certificates, or the system bundle when this Python ships none (python.org builds on macOS)."""
    ctx = ssl.create_default_context()
    if not ctx.get_ca_certs():
        for bundle in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt"):
            if Path(bundle).exists():
                ctx.load_verify_locations(bundle)
                break
    return ctx


def user_agent(cli: str | None, config: Path) -> str:
    ua = cli or os.environ.get("SEC_USER_AGENT")
    if not ua and config.exists():
        try:
            ua = json.loads(config.read_text(encoding="utf-8")).get("sec_user_agent")
        except json.JSONDecodeError:
            ua = None
    if not ua or not EMAIL_RE.search(ua):
        raise SystemExit("The SEC requires a name and email in the User-Agent. Pass --user-agent \"Your Name you@example.com\", "
                         "set SEC_USER_AGENT, or add \"sec_user_agent\" to founder/config.json.")
    return ua


def get(url: str, ua: str) -> bytes:
    global _last
    wait = 0.2 - (time.monotonic() - _last)
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=30, context=ssl_context()) as r:  # noqa: S310 (fixed sec.gov hosts)
        _last = time.monotonic()
        body = r.read()
    if b"Undeclared Automated Tool" in body[:2000]:
        raise SystemExit("SEC refused the request: check that your User-Agent has your real name and email.")
    return body


def search(query: str, since: str, until: str, state: str | None, ua: str, max_hits: int) -> list[dict]:
    hits: list[dict] = []
    start = 0
    while len(hits) < max_hits:
        params = {"forms": "D", "dateRange": "custom", "startdt": since, "enddt": until, "from": start}
        if query:
            params["q"] = f'"{query}"' if " " in query and not query.startswith('"') else query
        data = json.loads(get(f"{SEARCH}?{urllib.parse.urlencode(params)}", ua))
        page = (data.get("hits") or {}).get("hits") or []
        if not page:
            break
        if state:
            hits.extend(h for h in page if state.upper() in (h.get("_source", {}).get("biz_states") or []))
        else:
            hits.extend(page)
        start += len(page)
        if start >= ((data.get("hits") or {}).get("total") or {}).get("value", 0):
            break
    return hits[:max_hits]


def hit_summary(hit: dict) -> dict:
    s = hit.get("_source", {})
    adsh = s.get("adsh", "")
    cik = (s.get("ciks") or [""])[0].lstrip("0")
    name = re.sub(r"\s*\(CIK \d+\)\s*$", "", (s.get("display_names") or [""])[0]).strip()
    return {"name": name, "cik": cik, "adsh": adsh, "form": s.get("form", ""), "file_date": s.get("file_date", ""),
            "location": "; ".join(s.get("biz_locations") or []),
            "filing_url": f"{ARCHIVE}/{cik}/{adsh.replace('-', '')}/primary_doc.xml" if cik and adsh else ""}


def _text(el: ET.Element | None, path: str) -> str:
    if el is None:
        return ""
    found = el.find(path)
    return (found.text or "").strip() if found is not None and found.text else ""


def strip_ns(root: ET.Element) -> ET.Element:
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    return root


def parse_form_d(xml: bytes) -> dict:
    root = strip_ns(ET.fromstring(xml))
    issuer = root.find("primaryIssuer")
    offering = root.find("offeringData")
    people = []
    for p in root.findall("relatedPersonsList/relatedPersonInfo"):
        first, last = _text(p, "relatedPersonName/firstName"), _text(p, "relatedPersonName/lastName")
        roles = [r.text.strip() for r in p.findall("relatedPersonRelationshipList/relationship") if r.text]
        people.append(f"{first} {last}".strip() + (f" ({', '.join(roles)})" if roles else ""))
    return {
        "entity": _text(issuer, "entityName"),
        "entity_type": _text(issuer, "entityType"),
        "year_of_inc": _text(issuer, "yearOfInc/value"),
        "city": _text(issuer, "issuerAddress/city"),
        "state": _text(issuer, "issuerAddress/stateOrCountry"),
        "industry": _text(offering, "industryGroup/industryGroupType"),
        "fund_type": _text(offering, "industryGroup/investmentFundInfo/investmentFundType"),
        "first_sale": _text(offering, "typeOfFiling/dateOfFirstSale/value"),
        "total_offering": _text(offering, "offeringSalesAmounts/totalOfferingAmount"),
        "amount_sold": _text(offering, "offeringSalesAmounts/totalAmountSold"),
        "min_investment": _text(offering, "minimumInvestmentAccepted"),
        "investors_so_far": _text(offering, "investors/totalNumberAlreadyInvested"),
        "related_persons": "; ".join(people),
    }


def is_fund(row: dict) -> bool:
    return row.get("industry") == "Pooled Investment Fund" or bool(row.get("fund_type"))


COLUMNS = ["name", "industry", "fund_type", "file_date", "form", "first_sale", "total_offering", "amount_sold",
           "min_investment", "investors_so_far", "city", "state", "related_persons", "filing_url", "fetched"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    kind = ap.add_mutually_exclusive_group(required=True)
    kind.add_argument("--funds", action="store_true", help="keep pooled investment funds only")
    kind.add_argument("--companies", action="store_true", help="keep operating companies only")
    ap.add_argument("--query", default="", help='words in filing text, e.g. "venture fund" or "analytics" (default: all Form D filings in the window)')
    ap.add_argument("--since", default=(dt.date.today() - dt.timedelta(days=180)).isoformat())
    ap.add_argument("--until", default=dt.date.today().isoformat())
    ap.add_argument("--industry", help='Form D industry group, e.g. "Other Technology", "Computers", "Biotechnology" '
                                       "(matches part of the name, any case)")
    ap.add_argument("--state", help="two-letter US state of the business, e.g. CA")
    ap.add_argument("--max", type=int, default=40, help="filings to read (each is one request)")
    ap.add_argument("--user-agent")
    ap.add_argument("--config", type=Path, default=Path("founder/config.json"))
    ap.add_argument("--out", type=Path, default=Path("founder/raise/form-d.csv"))
    a = ap.parse_args(argv)
    ua = user_agent(a.user_agent, a.config)

    rows, seen = [], set()
    for hit in search(a.query, a.since, a.until, a.state, ua, a.max):
        h = hit_summary(hit)
        if not h["filing_url"] or h["cik"] in seen:
            continue
        seen.add(h["cik"])
        try:
            detail = parse_form_d(get(h["filing_url"], ua))
        except (ET.ParseError, OSError) as e:
            print(f"skip {h['name']}: {e}", file=sys.stderr)
            continue
        row = {**h, **detail, "name": detail["entity"] or h["name"], "fetched": dt.date.today().isoformat()}
        if a.funds and not is_fund(row):
            continue
        if a.companies and is_fund(row):
            continue
        if a.industry and a.industry.lower() not in row.get("industry", "").lower():
            continue
        rows.append(row)

    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {a.out}. Evidence class: External source (SEC Form D), as of each file date.")
    if not rows and a.query:
        print("No matches. A Form D holds names, places and an industry group, not a product description, so a phrase "
              'like "analytics software" rarely appears. Try one word likely in company names (e.g. "analytics"), '
              'or drop --query and filter with --industry "Other Technology".', file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
