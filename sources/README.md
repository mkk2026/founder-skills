# Sources

How outside knowledge (books, papers, documentation, original frameworks) gets into the skills without copying it.

## Rules

- The repository never contains a source's full text, substantial excerpts, figures or tables. PDFs and other source files stay outside the repository.
- Summaries are written in our own words. Short quotations only where the exact wording matters, attributed, and never more than a sentence or two per source.
- No invented quotations, page numbers or citations. A page reference is given only if someone checked it against the source; otherwise omit it.
- A source informs a skill; it does not override the operating contract or evidence from the user's own company.

## Adding a source

1. Copy `SOURCE-CARD-TEMPLATE.md` to `sources/<slug>/source-card.md` and fill it in: identity, licence status, key concepts in original summaries, practical applications, which skills use it, limitations, attribution.
2. Decide which skill owns each idea (`shared/skill-map.md`). Write or update the relevant `skills/<skill>/references/<topic>.md` as an operational method, not a book summary. Mark ideas that come from the source and ideas we added.
3. If a skill should use the new reference, add one line pointing to it from that skill's `SKILL.md`.
4. Run `python3 scripts/validate.py` and the tests.
5. In the commit message, name the source card.

For a PDF the owner supplies: read it locally, write the card and references, and keep the PDF itself out of the repository.
