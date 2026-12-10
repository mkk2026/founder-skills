# Licence choice

Decision (owner, 2026-12-10): **Apache-2.0 for the whole repository**: scripts, skill files, templates and docs.

## Options compared

| | MIT | Apache-2.0 | CC BY 4.0 (text) + a code licence |
|---|---|---|---|
| Fits code | Yes | Yes | Needs a second licence for scripts |
| Fits prose and instructions | Yes | Yes | Yes, designed for it |
| Patent grant | No | Yes, explicit | No (CC licences exclude patents) |
| Must keep notices / mark changes | Keep copyright notice | Keep LICENSE and NOTICE, state changes | Attribution |
| Corporate acceptance | Very high | Very high | High for docs, unusual for code |
| Number of licences to explain | 1 | 1 | 2 |

## Why Apache-2.0

- Skill files are both instructions an agent executes and prose a person reads. One licence for both avoids arguing which part of a `SKILL.md` is "code".
- The explicit patent grant and patent-retaliation clause protect users and contributors at no cost.
- `NOTICE` gives a natural place to say that third-party works summarised in `sources/` are not included and not covered.

## What it does not cover

Books, reports and PDFs that skills draw on are not in this repository and are not relicensed. Source cards hold original summaries and page references only. Contributions are accepted under Apache-2.0 (section 5 of the licence); no separate CLA is required.

This comparison is not legal advice.
