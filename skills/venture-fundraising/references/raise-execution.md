# Running a raise, end to end

How this skill turns "should we raise?" into the documents, list and outreach of a real round. Each step writes into the shared workspace (`founder/`, operating contract §8) so the next step builds on it. Scripts are in `scripts/` and need only Python 3.9+; run them from the project root. If no shell is available, follow the same steps by hand.

## 0. Decide and audit first

Run "Should we raise at all?" and the claim audit before anything below. If the verdict is "not yet", stop here and say what evidence would change it. Everything later uses only claims that passed the audit.

## 1. Plan and model

- One-page plan: `founders-strategy` owns it (`founder/plan/one-page.md`). Use it; do not rewrite strategy here.
- Financial model: copy `templates/model-assumptions.example.json` to `founder/model/assumptions.json`, replace every input you can with the founder's own data and fill `sources` for each, then run `python3 scripts/financial_model.py founder/model/assumptions.json --out founder/model`. It writes one CSV per scenario (opens in any spreadsheet) and `summary.md` with ARR, lowest cash, runway, break-even, unit economics and cross-checks. A failed cross-check stops the work until fixed.
- The raise amount = cash needed to reach the next milestone in the downside case, plus a buffer of about six months. Say the milestone in words and numbers.

## 2. Deck

Draft `founder/raise/deck.md` from `templates/pitch-deck.md`: ten slides, one message each, every number traced to the audit or the model. Then review it with `templates/deck-review.md` as if you were an investor. The founder builds the final slides in their own tool; offer to turn the draft into slides if the agent has a presentation tool.

## 3. Investor list

1. Define fit: stage, cheque size, sector thesis, geography, lead or follow.
2. Find candidates from public sources only: fund websites and portfolio pages, published theses, press releases about rounds in the founder's space, accelerator and angel-network directories, and SEC Form D filings (`python3 scripts/sec_form_d.py --funds --query "seed fund" --since <date>`; `--companies` finds recent raises in the space, whose investors are then looked up in press releases). Never log in to a site to collect data, never scrape professional networks, never buy contact lists.
3. Record each in `founder/raise/investors.csv` (columns in `templates/investor-list.csv`) with a `source_url` for why they fit and the date checked. An email address comes from the investor's own public page or an introduction; if none, mark the row for a warm introduction.
4. Rank: warm introductions first, then best thesis fit. Run `python3 scripts/pipeline.py check` to catch missing sources and duplicates.

## 4. Outreach (R2: the founder sends)

- `python3 scripts/pipeline.py next` gives today's first-contact batch within the daily limit (default 20).
- Draft each email from `templates/outreach-emails.md` into `founder/raise/outreach/<id>.md`. Show the batch to the founder. Nothing is sent until they approve that batch; approval covers that batch only.
- If the agent has an email tool, prefer saving drafts in the founder's mailbox over sending, and set the tool to ask before every send.
- After the founder sends: `python3 scripts/pipeline.py mark <id> sent`. Replies, passes, opt-outs and bounces are marked the same way; a pass, opt-out or bounce ends contact.
- `python3 scripts/pipeline.py followups` lists follow-ups due: at most two, six or more days apart, only without a reply.
- Booking calls: propose times in the reply draft; creating calendar events is R1 and needs the founder to say which times work.

## 5. Meetings

Before each call: a one-page brief on the investor (thesis, relevant portfolio, partner's public statements, all sourced). Drill with `templates/pitch-qa.md`, weakest areas first. After: notes, the questions asked, follow-up promised, pipeline status.

## 6. Term sheet

Read it with `templates/term-sheet-review.md`: plain-language meaning, how common it is for the round, flags, an ownership and exit illustration, and questions for the lawyer. Never advise signing; legal and investment determinations are R3.

## 7. Data room

Build `founder/raise/dataroom/` from `templates/data-room-index.md`. Check that every number in the deck traces to a file. Share access only with the founder's approval and only as much as the stage needs.

## 8. After the round: monthly updates

Draft `founder/raise/updates/YYYY-MM.md` from `templates/investor-update.md` on the same day each month, using the same metrics with unchanged definitions. Bad months are reported in the same format as good ones. The founder sends.
