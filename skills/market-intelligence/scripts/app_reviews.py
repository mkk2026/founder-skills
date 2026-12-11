#!/usr/bin/env python3
"""Mine public App Store ratings and reviews for a competitor's app.

Standard library only. Writes a CSV of reviews and a Markdown summary with the
rating distribution and recurring complaint phrases from low-rated reviews.

Sources, in order:
  1. iTunes Search API (documented, public) for the app's name, rating and count.
  2. The public customer-reviews RSS feed (unofficial; often returns nothing).
  3. The app's public store page, which embeds its rating histogram and a
     handful of featured reviews (unofficial; the format can change).
Or analyse reviews you exported yourself with --from-csv (columns: date,
rating, title, text).

Everything here is a Claim from self-selected reviewers, not customer evidence
from your own users. Keep requests few and slow; this tool fetches one app at a
time and never logs in.

Examples:
  python3 app_reviews.py --search "dog walking" --limit 5
  python3 app_reviews.py --app-id 547320928 --out founder/research/reviews-rover
  python3 app_reviews.py --from-csv my-export.csv --out founder/research/reviews-x
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

UA = "founder-skills-app-reviews/0.2 (+https://github.com/mkk2026/founder-skills)"
STOP = set("""a about above after again against all am an and any are as at be because been before being below between both
but by can could did do does doing down during each few for from further had has have having he her here hers him his how i
if in into is it its itself just me more most my no nor not now of off on once only or other our out over own same she should
so some such than that the their them then there these they this those through to too under until up very was we were what
when where which while who whom why will with would you your app apps get got im ive dont cant its it's i'm i've don't can't
also even really one use using used still would like just make made every time back go going see way much many need thing""".split())



def ssl_context() -> ssl.SSLContext:
    """Default certificates, or the system bundle when this Python ships none (python.org builds on macOS)."""
    ctx = ssl.create_default_context()
    if not ctx.get_ca_certs():
        for bundle in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt"):
            if Path(bundle).exists():
                ctx.load_verify_locations(bundle)
                break
    return ctx


def fetch(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=timeout, context=ssl_context()) as r:  # noqa: S310 (fixed https hosts)
        return r.read()


def search(term: str, country: str, limit: int) -> list[dict]:
    q = urllib.parse.urlencode({"term": term, "entity": "software", "country": country, "limit": limit})
    data = json.loads(fetch(f"https://itunes.apple.com/search?{q}"))
    return [
        {"app_id": r.get("trackId"), "name": r.get("trackName"), "seller": r.get("sellerName"),
         "rating": r.get("averageUserRating"), "ratings": r.get("userRatingCount"), "price": r.get("formattedPrice")}
        for r in data.get("results", [])
    ]


def lookup(app_id: int, country: str) -> dict:
    data = json.loads(fetch(f"https://itunes.apple.com/lookup?id={app_id}&country={country}"))
    res = data.get("results") or [{}]
    r = res[0]
    return {"name": r.get("trackName"), "seller": r.get("sellerName"), "rating": r.get("averageUserRating"),
            "ratings": r.get("userRatingCount"), "version": r.get("version"), "url": r.get("trackViewUrl")}


def parse_rss(payload: dict) -> list[dict]:
    entries = (payload.get("feed") or {}).get("entry") or []
    if isinstance(entries, dict):
        entries = [entries]
    out = []
    for e in entries:
        if "im:rating" not in e:  # the first entry can be the app itself
            continue
        out.append({
            "date": (e.get("updated") or {}).get("label", "")[:10],
            "rating": int(e["im:rating"]["label"]),
            "title": (e.get("title") or {}).get("label", ""),
            "text": (e.get("content") or {}).get("label", ""),
            "version": (e.get("im:version") or {}).get("label", ""),
            "source": "rss",
        })
    return out


def rss_reviews(app_id: int, country: str, pages: int) -> list[dict]:
    out: list[dict] = []
    for page in range(1, pages + 1):
        url = f"https://itunes.apple.com/{country}/rss/customerreviews/page={page}/id={app_id}/sortby=mostrecent/json"
        try:
            batch = parse_rss(json.loads(fetch(url)))
        except Exception:  # noqa: BLE001 - unofficial feed; stop quietly
            break
        if not batch:
            break
        out.extend(batch)
        time.sleep(1.0)
    return out


def parse_store_page(html: str) -> tuple[list[int] | None, list[dict]]:
    """Return (rating counts 5..1, featured reviews) from a store page's embedded data."""
    m = re.search(r'<script type="application/json" id="serialized-server-data">(.*?)</script>', html, re.S)
    if not m:
        return None, []
    data = json.loads(m.group(1))
    counts: list[int] | None = None
    reviews: list[dict] = []

    def walk(o, depth=0):
        nonlocal counts
        if depth > 14:
            return
        if isinstance(o, dict):
            if o.get("$kind") == "Ratings" and isinstance(o.get("ratingCounts"), list) and counts is None:
                counts = [int(x) for x in o["ratingCounts"]]
            if o.get("$kind") == "Review" and "rating" in o and "contents" in o:
                reviews.append({"date": str(o.get("date", ""))[:10], "rating": int(o["rating"]),
                                "title": o.get("title", ""), "text": o.get("contents", ""), "version": "",
                                "source": "store-page"})
            for v in o.values():
                walk(v, depth + 1)
        elif isinstance(o, list):
            for v in o:
                walk(v, depth + 1)

    walk(data)
    seen, unique = set(), []
    for r in reviews:
        key = (r["title"], r["text"][:80])
        if key not in seen:
            seen.add(key)
            unique.append(r)
    return counts, unique


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        rows = []
        for r in csv.DictReader(f):
            try:
                rating = int(float(r.get("rating", "")))
            except ValueError:
                continue
            rows.append({"date": r.get("date", ""), "rating": rating, "title": r.get("title", ""),
                         "text": r.get("text", ""), "version": r.get("version", ""), "source": "csv"})
        return rows


def phrases(texts: list[str], top: int = 15, exclude: set[str] | None = None) -> list[tuple[str, int]]:
    """Most common two-word phrases (and single words) across texts, counted once per review."""
    counter: Counter[str] = Counter()
    for t in texts:
        t = t.lower().replace("\u2019", "'")
        words = [w.strip("'") for w in re.findall(r"[a-z']+", t)]
        words = [w for w in words if w not in STOP and w not in (exclude or set()) and len(w) > 2 and "'" not in w]
        grams = set(zip(words, words[1:]))
        counter.update({" ".join(g) for g in grams})
        counter.update(set(words))
    # prefer phrases: drop single words that mostly appear inside a counted phrase
    items = [(p, c) for p, c in counter.items() if c >= 2]
    # two-word phrases first (they say more), then single words, each by frequency
    items.sort(key=lambda x: (len(x[0].split()) == 1, -x[1], x[0]))
    pairs = [i for i in items if " " in i[0]][:top]
    singles = [i for i in items if " " not in i[0]][:max(top - len(pairs), 5)]
    return pairs + singles


def summarise(meta: dict, counts: list[int] | None, reviews: list[dict], fetched: str, sources: list[str]) -> str:
    lines = [f"# Review mining: {meta.get('name') or 'reviews'}", ""]
    lines.append(f"Fetched {fetched}. Sources: {', '.join(sources) or 'none'}. "
                 "Evidence class: Claim (self-selected public reviewers), not Customer evidence.")
    lines.append("")
    if meta.get("rating") is not None:
        lines.append(f"- Average rating: {meta['rating']:.2f} from {meta.get('ratings')} ratings (store figure).")
    if counts and sum(counts):
        total = sum(counts)
        dist = ", ".join(f"{5 - i}★ {c / total:.0%}" for i, c in enumerate(counts))
        low = (counts[3] + counts[4]) / total
        lines.append(f"- Rating distribution (all ratings): {dist}. 1–2★ share: {low:.1%}.")
    lines.append(f"- Reviews with text analysed: {len(reviews)}.")
    if reviews and len(reviews) < 30:
        lines.append(f"- Small sample ({len(reviews)} reviews): treat themes as leads to test in interviews, not findings.")
    lines.append("")
    low_reviews = [r for r in reviews if r["rating"] <= 2]
    lines.append(f"## Recurring phrases in 1–2★ reviews ({len(low_reviews)} reviews)")
    lines.append("")
    if low_reviews:
        lines.append("| Phrase | Reviews mentioning it |")
        lines.append("|---|---|")
        own = {w for w in re.findall(r"[a-z]+", (meta.get("name") or "").lower())}
        for p, c in phrases([r["title"] + " " + r["text"] for r in low_reviews], exclude=own):
            lines.append(f"| {p} | {c} |")
    else:
        lines.append("None in this sample.")
    lines.append("")
    lines.append("## Next steps")
    lines.append("")
    lines.append("- Read the low-rated reviews in the CSV yourself; counts only point to where to look.")
    lines.append("- Check dates: old complaints may already be fixed.")
    lines.append("- Turn the top two themes into interview questions (product-discovery) before building on them.")
    return "\n".join(lines) + "\n"


def write_outputs(out: Path, reviews: list[dict], summary: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with (out / "reviews.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["date", "rating", "title", "text", "version", "source"])
        w.writeheader()
        w.writerows(reviews)
    (out / "summary.md").write_text(summary, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--search", help="find apps by keyword and print their ids")
    g.add_argument("--app-id", type=int, help="App Store numeric id")
    g.add_argument("--from-csv", type=Path, help="analyse reviews you exported (date,rating,title,text)")
    ap.add_argument("--country", default="us")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--pages", type=int, default=10, help="RSS pages to try (max 10)")
    ap.add_argument("--out", type=Path, default=Path("founder/research/reviews"))
    a = ap.parse_args(argv)
    fetched = dt.date.today().isoformat()

    if a.search:
        for r in search(a.search, a.country, a.limit):
            print(f"{r['app_id']}\t{r['name']}\t{r['seller']}\trating {r['rating']}\t({r['ratings']} ratings)\t{r['price']}")
        return 0

    if a.from_csv:
        reviews = read_csv(a.from_csv)
        meta = {"name": a.from_csv.stem}
        summary = summarise(meta, None, reviews, fetched, [f"your file {a.from_csv.name}"])
        write_outputs(a.out, reviews, summary)
        print(f"Wrote {a.out}/reviews.csv and summary.md ({len(reviews)} reviews)")
        return 0

    meta = lookup(a.app_id, a.country)
    sources = ["iTunes Search API"]
    reviews = rss_reviews(a.app_id, a.country, min(a.pages, 10))
    if reviews:
        sources.append("customer-reviews RSS")
    counts = None
    if meta.get("url"):
        try:
            time.sleep(1.0)
            counts, page_reviews = parse_store_page(fetch(meta["url"]).decode("utf-8", "replace"))
            if page_reviews:
                sources.append("public store page")
            known = {(r["title"], r["text"][:80]) for r in reviews}
            reviews += [r for r in page_reviews if (r["title"], r["text"][:80]) not in known]
        except Exception as e:  # noqa: BLE001
            print(f"note: store page not read ({e})", file=sys.stderr)
    summary = summarise(meta, counts, reviews, fetched, sources)
    write_outputs(a.out, reviews, summary)
    print(f"Wrote {a.out}/reviews.csv and summary.md ({len(reviews)} reviews; sources: {', '.join(sources)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
