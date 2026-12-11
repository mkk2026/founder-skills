#!/usr/bin/env python3
"""Find what people complain about in software and SaaS communities.

Standard library only. Searches public, documented APIs for posts about a
product, a competitor or a problem, flags the ones that read like pain
(frustration, workarounds, price complaints, switching, missing features),
and writes a CSV of posts plus a Markdown summary with links.

Sources (choose with --sources, comma separated):
  hn             Hacker News stories and comments (Algolia API, no key)
  stackoverflow  Stack Exchange API; --site picks the site (default
                 stackoverflow; also superuser, webapps, softwarerecs...).
                 Optional STACKEXCHANGE_KEY raises the daily quota.
  github         GitHub issues (search API). Narrow with --github-repo.
                 Optional GITHUB_TOKEN raises the rate limit (10/min without).
  reddit         Reddit's official API. Reddit blocks logged-out access, so
                 this needs a free "script" app: set REDDIT_CLIENT_ID and
                 REDDIT_CLIENT_SECRET. Narrow with --subreddit.
  devto          dev.to articles for --devto-tag, filtered by the query.
Or analyse posts you collected yourself with --from-csv (columns: source,
date, title, text, url). Use that for review sites such as G2, Capterra or
TrustRadius, whose terms do not allow automated collection.

Everything found is a Claim from self-selected people in public, not customer
evidence. Usernames are not stored. Requests are slow (about one a second)
and never log in to anyone's account.

Examples:
  python3 community_pain.py --query "jira" --query "jira alternative" --out founder/research/community/jira
  python3 community_pain.py --query "invoice reminders" --sources hn,stackoverflow --site webapps
  python3 community_pain.py --query "slow" --sources github --github-repo makeplane/plane
  python3 community_pain.py --from-csv g2-notes.csv --out founder/research/community/g2
"""
from __future__ import annotations

import argparse
import base64
import csv
import datetime as dt
import gzip
import html
import json
import math
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

UA = "founder-skills-community-pain/0.1"
DEFAULT_SOURCES = "hn,stackoverflow,github"

# Pain signals: (label, regex). Matched case-insensitively on title + text.
SIGNALS = [
    ("frustration", r"\b(frustrat\w*|annoy\w*|hate|terrible|awful|nightmare|painful|pain in the|fed up|drives me crazy)\b"),
    ("switching", r"\b(alternative to|alternatives? for|switch(ed|ing)? (away )?from|moved away from|migrat\w+ (away )?from|replac\w+ \w+ with|looking for (an? )?(replacement|alternative))\b"),
    ("price", r"\b(too expensive|overpriced|price (hike|increase)|pricing (change|is)|per seat|pay(ing)? for|cost(s|ly)? too|cheaper)\b"),
    ("missing feature", r"\b(doesn'?t support|does not support|no way to|can'?t (even )?|cannot|missing|lack(s|ing)?|wish (it|there|they)|feature request)\b"),
    ("workaround", r"\b(workaround|hack(ed|y)?|manually|by hand|spreadsheet|excel|copy[- ]?past\w*|duct tape)\b"),
    ("reliability", r"\b(slow|sluggish|laggy|crash\w*|broken|buggy|bug|outage|down again|keeps failing|unreliable)\b"),
    ("complexity", r"\b(confusing|complicated|bloated|overkill|steep learning|too many (clicks|steps|options)|clunky)\b"),
    ("support", r"\b(support (is|was|never)|no response|ignored|ticket (open|closed)|customer service)\b"),
    ("leaving", r"\b(cancel(l?ed|ling)?|churn(ed)?|stopped using|gave up on|left (for|them))\b"),
]
SIGNAL_RE = [(label, re.compile(rx, re.I)) for label, rx in SIGNALS]

STOP = set("""a about above after again against all am an and any are as at be because been before being below between both
but by can could did do does doing down during each few for from further had has have having he her here hers him his how i
if in into is it its itself just me more most my no nor not now of off on once only or other our out over own same she should
so some such than that the their them then there these they this those through to too under until up very was we were what
when where which while who whom why will with would you your get got also even really one use using used still like make made
every time back go going see way much many need thing http https www com org html quot amp gt lt
preflight checklist searched existing proposed solution feature request requests issue issues bug yet single label
enhancement aissue state open closed version expected actual behavior steps reproduce description summary""".split())

COLUMNS = ["source", "date", "title", "text", "url", "engagement", "signals"]


def ssl_context() -> ssl.SSLContext:
    """Default certificates, or the system bundle when this Python ships none (python.org builds on macOS)."""
    ctx = ssl.create_default_context()
    if not ctx.get_ca_certs():
        for bundle in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt"):
            if Path(bundle).exists():
                ctx.load_verify_locations(bundle)
                break
    return ctx


_last = [0.0]


def fetch(url: str, headers: dict | None = None, data: bytes | None = None, pause: float = 1.0) -> bytes:
    wait = pause - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, "Accept-Encoding": "gzip", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30, context=ssl_context()) as r:  # noqa: S310 (fixed API hosts)
        body = r.read()
        if r.headers.get("Content-Encoding") == "gzip" or body[:2] == b"\x1f\x8b":
            body = gzip.decompress(body)
    _last[0] = time.time()
    return body


def get_json(url: str, headers: dict | None = None):
    return json.loads(fetch(url, headers))


def clean(text: str | None) -> str:
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    text = re.sub(r"https?://\S+", " ", text)                      # links (the post's own URL is kept separately)
    text = re.sub(r"^\s*[-*]\s*\[[ xX]\].*$", " ", text, flags=re.M)  # issue-template checkboxes
    text = re.sub(r"[#*`>|]+", " ", text)                          # markdown marks
    return re.sub(r"\s+", " ", text).strip()


def post(source, date, title, text, url, engagement) -> dict:
    return {"source": source, "date": str(date)[:10], "title": clean(title), "text": clean(text)[:1500],
            "url": url, "engagement": int(engagement or 0)}


# --- sources ---------------------------------------------------------------

def from_hn(query: str, since: dt.date, limit: int) -> list[dict]:
    out, page = [], 0
    ts = int(dt.datetime.combine(since, dt.time()).timestamp())
    while len(out) < limit:
        params = {"query": query, "tags": "(story,comment)", "hitsPerPage": min(100, limit),
                  "numericFilters": f"created_at_i>{ts}", "page": page}
        data = get_json("https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode(params))
        for h in data.get("hits", []):
            is_comment = h.get("comment_text") is not None
            title = h.get("story_title") if is_comment else h.get("title")
            text = h.get("comment_text") if is_comment else (h.get("story_text") or "")
            out.append(post("hn", h.get("created_at", ""), title or "", text,
                            f"https://news.ycombinator.com/item?id={h.get('objectID')}",
                            h.get("points") or h.get("num_comments") or 0))
        page += 1
        if page >= data.get("nbPages", 0):
            break
    return out[:limit]


def from_stackexchange(query: str, since: dt.date, limit: int, site: str) -> list[dict]:
    out, page = [], 1
    key = os.environ.get("STACKEXCHANGE_KEY")
    while len(out) < limit:
        params = {"q": query, "site": site, "pagesize": min(100, limit), "page": page, "sort": "relevance",
                  "order": "desc", "filter": "withbody",
                  "fromdate": int(dt.datetime.combine(since, dt.time()).timestamp())}
        if key:
            params["key"] = key
        data = get_json("https://api.stackexchange.com/2.3/search/advanced?" + urllib.parse.urlencode(params))
        for q in data.get("items", []):
            out.append(post(site, dt.date.fromtimestamp(q.get("creation_date", 0)).isoformat(), q.get("title"),
                            q.get("body"), q.get("link", ""), q.get("score", 0) + q.get("answer_count", 0)))
        if data.get("backoff"):
            time.sleep(int(data["backoff"]))
        if not data.get("has_more"):
            break
        page += 1
    return out[:limit]


def from_github(query: str, since: dt.date, limit: int, repos: list[str]) -> list[dict]:
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    # Across all of GitHub the query must be in the title, or unrelated issues that merely mention it flood in.
    scope = " ".join(f"repo:{r}" for r in repos) if repos else "in:title"
    q = f"{query} is:issue created:>={since.isoformat()} {scope}".strip()
    out, page = [], 1
    while len(out) < limit:
        params = {"q": q, "per_page": min(100, limit), "page": page, "sort": "reactions", "order": "desc"}
        data = get_json("https://api.github.com/search/issues?" + urllib.parse.urlencode(params), headers)
        items = data.get("items", [])
        for i in items:
            reactions = (i.get("reactions") or {}).get("total_count", 0)
            out.append(post("github", i.get("created_at", ""), i.get("title"), i.get("body"), i.get("html_url", ""),
                            reactions + i.get("comments", 0)))
        if len(items) < params["per_page"] or page >= 10:
            break
        page += 1
    return out[:limit]


def reddit_token() -> str | None:
    cid, secret = os.environ.get("REDDIT_CLIENT_ID"), os.environ.get("REDDIT_CLIENT_SECRET")
    if not (cid and secret):
        return None
    auth = base64.b64encode(f"{cid}:{secret}".encode()).decode()
    body = fetch("https://www.reddit.com/api/v1/access_token", {"Authorization": f"Basic {auth}"},
                 data=b"grant_type=client_credentials")
    return json.loads(body).get("access_token")


def from_reddit(query: str, since: dt.date, limit: int, subs: list[str]) -> list[dict]:
    token = reddit_token()
    if not token:
        print("reddit: skipped. Reddit blocks logged-out access; create a free 'script' app at "
              "https://www.reddit.com/prefs/apps and set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET.", file=sys.stderr)
        return []
    headers = {"Authorization": f"Bearer {token}"}
    out = []
    for sub in subs or [None]:
        path = f"/r/{sub}/search" if sub else "/search"
        params = {"q": query, "limit": min(100, limit), "sort": "relevance", "t": "year", "raw_json": 1}
        if sub:
            params["restrict_sr"] = 1
        data = get_json(f"https://oauth.reddit.com{path}?" + urllib.parse.urlencode(params), headers)
        for c in (data.get("data") or {}).get("children", []):
            d = c.get("data", {})
            created = dt.date.fromtimestamp(d.get("created_utc", 0))
            if created < since:
                continue
            out.append(post("reddit" + (f"/r/{sub}" if sub else ""), created.isoformat(), d.get("title"),
                            d.get("selftext"), "https://www.reddit.com" + d.get("permalink", ""),
                            d.get("score", 0) + d.get("num_comments", 0)))
    return out[:limit]


def from_devto(query: str, since: dt.date, limit: int, tag: str | None) -> list[dict]:
    if not tag:
        print("devto: skipped. dev.to's public API lists by tag; pass --devto-tag.", file=sys.stderr)
        return []
    words = [w for w in re.findall(r"[a-z0-9]+", query.lower()) if w not in STOP]
    out = []
    for page in range(1, 4):
        items = get_json("https://dev.to/api/articles?" + urllib.parse.urlencode({"tag": tag, "per_page": 100, "page": page}))
        for a in items:
            blob = f"{a.get('title', '')} {a.get('description', '')}".lower()
            if a.get("published_at", "")[:10] < since.isoformat() or not all(w in blob for w in words):
                continue
            out.append(post("devto", a.get("published_at", ""), a.get("title"), a.get("description"), a.get("url", ""),
                            a.get("public_reactions_count", 0) + a.get("comments_count", 0)))
        if len(items) < 100:
            break
    return out[:limit]


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return [post(r.get("source") or "csv", r.get("date", ""), r.get("title", ""), r.get("text", ""),
                     r.get("url", ""), r.get("engagement") or 0) for r in csv.DictReader(f)]


# --- analysis --------------------------------------------------------------

def signals(p: dict) -> list[str]:
    blob = f"{p['title']} {p['text']}"
    return [label for label, rx in SIGNAL_RE if rx.search(blob)]


def dedupe(posts: list[dict]) -> list[dict]:
    seen, out = set(), []
    for p in posts:
        key = p["url"] or (p["title"], p["text"][:80])
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


def collapse_templates(posts: list[dict], min_copies: int = 3) -> tuple[list[dict], list[str]]:
    """Count a mass-filed notice once.

    Bots and maintainers sometimes open the same issue on dozens of repos (for example
    "please make your plugin compatible with version 6"). Left in, one notice looks
    like a crowd of unhappy users. Posts whose text starts with the same 20 words,
    seen min_copies times or more, are kept once and reported in the notes.
    """
    def key(p: dict) -> str:
        return " ".join(re.findall(r"[a-z]+", p["text"].lower())[:20])
    counts = Counter(key(p) for p in posts if len(key(p).split()) >= 12)
    repeated = {k for k, n in counts.items() if n >= min_copies}
    out, kept, notes = [], set(), []
    for p in posts:
        k = key(p)
        if k in repeated:
            if k in kept:
                continue
            kept.add(k)
            notes.append(f"Counted once: {counts[k]} copies of a templated post (\"{p['title'][:60]}\").")
        out.append(p)
    return out, notes


def phrases(texts: list[str], top: int = 15, exclude: set[str] | None = None) -> list[tuple[str, int]]:
    """Two-word phrases first, then single words; each counted once per post."""
    counter: Counter[str] = Counter()
    for t in texts:
        t = t.lower().replace("’", "'")
        words = [w.strip("'") for w in re.findall(r"[a-z']+", t)]
        words = [w for w in words if w not in STOP and w not in (exclude or set()) and len(w) > 2 and "'" not in w]
        counter.update({" ".join(g) for g in set(zip(words, words[1:]))})
        counter.update(set(words))
    items = sorted(((p, c) for p, c in counter.items() if c >= 2), key=lambda x: (len(x[0].split()) == 1, -x[1], x[0]))
    pairs = [i for i in items if " " in i[0]][:top]
    return pairs + [i for i in items if " " not in i[0]][:max(top - len(pairs), 5)]


def rank(p: dict) -> float:
    return len(p["signals"]) * (1 + math.log1p(max(p["engagement"], 0)))


def summarise(queries: list[str], posts: list[dict], fetched: str, notes: list[str]) -> str:
    pain = sorted((p for p in posts if p["signals"]), key=rank, reverse=True)
    lines = [f"# Community pain: {', '.join(queries) or 'imported posts'}", "",
             f"Fetched {fetched}. Evidence class: Claim (public posts by self-selected people), not Customer evidence. "
             "Counts show where to look, not how common a problem is.", ""]
    by_source = Counter(p["source"] for p in posts)
    lines.append("- Posts found: " + (", ".join(f"{s} {n}" for s, n in by_source.most_common()) or "none") + ".")
    lines.append(f"- Posts with a pain signal: {len(pain)} of {len(posts)}.")
    if 0 < len(pain) < 30:
        lines.append(f"- Small sample ({len(pain)} pain posts): treat themes as leads to test in interviews, not findings.")
    lines += [f"- {n}" for n in notes]
    lines += ["", "## Pain signals", "", "| Signal | Posts |", "|---|---|"]
    for label, n in Counter(s for p in pain for s in p["signals"]).most_common():
        lines.append(f"| {label} | {n} |")
    own = {w for q in queries for w in re.findall(r"[a-z]+", q.lower())}
    lines += ["", "## Recurring phrases in pain posts", "", "| Phrase | Posts |", "|---|---|"]
    for ph, n in phrases([f"{p['title']} {p['text']}" for p in pain], exclude=own):
        lines.append(f"| {ph} | {n} |")
    lines += ["", "## Strongest pain posts (read these first)", ""]
    for p in pain[:15]:
        excerpt = p["text"][:220] + ("…" if len(p["text"]) > 220 else "")
        lines.append(f"- [{p['title'] or '(comment)'}]({p['url']}) ({p['source']}, {p['date']}, "
                     f"{', '.join(p['signals'])}): {excerpt}")
    lines += ["", "## Next steps", "",
              "- Open the links and read the threads; a phrase count is not a finding.",
              "- Note who is complaining (role, company size) where the post says so; that is your segment hint.",
              "- Turn the top two or three pains into interview questions (product-discovery) before building on them.",
              "- Check dates: old complaints may already be fixed."]
    return "\n".join(lines) + "\n"


def write_outputs(out: Path, posts: list[dict], summary: str) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with (out / "posts.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        for p in posts:
            w.writerow(dict(p, signals="; ".join(p["signals"])))
    (out / "summary.md").write_text(summary, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--query", action="append", default=[], help="product, competitor or problem words (repeatable)")
    ap.add_argument("--sources", default=DEFAULT_SOURCES, help=f"comma list of hn, stackoverflow, github, reddit, devto (default {DEFAULT_SOURCES})")
    ap.add_argument("--since", help="YYYY-MM-DD (default: one year ago)")
    ap.add_argument("--max", type=int, default=100, help="most posts per source and query (default 100)")
    ap.add_argument("--site", default="stackoverflow", help="Stack Exchange site (default stackoverflow)")
    ap.add_argument("--github-repo", action="append", default=[], help="owner/name to search issues in (repeatable)")
    ap.add_argument("--subreddit", action="append", default=[], help="subreddit to search, without r/ (repeatable)")
    ap.add_argument("--devto-tag", help="dev.to tag to scan, e.g. saas or productivity")
    ap.add_argument("--from-csv", type=Path, help="analyse your own CSV (source,date,title,text,url) instead")
    ap.add_argument("--out", type=Path, default=Path("founder/research/community"))
    a = ap.parse_args(argv)

    since = dt.date.fromisoformat(a.since) if a.since else dt.date.today() - dt.timedelta(days=365)
    posts, notes = [], []
    if a.from_csv:
        posts = read_csv(a.from_csv)
    else:
        if not a.query:
            ap.error("give at least one --query, or --from-csv")
        sources = [s.strip() for s in a.sources.split(",") if s.strip()]
        unknown = set(sources) - {"hn", "stackoverflow", "github", "reddit", "devto"}
        if unknown:
            ap.error(f"unknown source(s): {', '.join(sorted(unknown))}")
        for q in a.query:
            for s in sources:
                try:
                    if s == "hn":
                        found = from_hn(q, since, a.max)
                    elif s == "stackoverflow":
                        found = from_stackexchange(q, since, a.max, a.site)
                    elif s == "github":
                        found = from_github(q, since, a.max, a.github_repo)
                    elif s == "reddit":
                        found = from_reddit(q, since, a.max, a.subreddit)
                    else:
                        found = from_devto(q, since, a.max, a.devto_tag)
                except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
                    notes.append(f"{s} failed for '{q}': {e}")
                    print(f"{s}: failed for '{q}': {e}", file=sys.stderr)
                    continue
                posts.extend(found)
    posts, collapsed = collapse_templates(dedupe(posts))
    notes += collapsed
    for p in posts:
        p["signals"] = signals(p)
    fetched = dt.date.today().isoformat()
    write_outputs(a.out, posts, summarise(a.query, posts, fetched, notes))
    print(f"Wrote {a.out}/posts.csv and summary.md ({len(posts)} posts, "
          f"{sum(1 for p in posts if p['signals'])} with a pain signal)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
