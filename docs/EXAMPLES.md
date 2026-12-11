# Example workflows

Plain-language requests and what to expect. The skill names are shown for clarity; you do not need to type them.

## 1. Should I build this? (founders-strategy → product-discovery, market-intelligence)

> "I want to build a scheduling tool for physiotherapy clinics. Is it worth it, and what should I check before writing code?"

Expect: a stage call (probably Idea), the riskiest assumptions ranked, a discovery plan with interview targets, a quick competitor and sizing pass with every number labelled as sourced, estimated or assumed, and a decision memo with a go / no-go test and date. No invented market figures.

## 2. Ship a feature with a coding agent (ai-native-engineering)

> "Add CSV export to our invoices page. CI is green, but I'm not sure the admin routes are safe."

Expect: the agent inspects git status and the repository before changing anything, writes a short spec and test plan, implements test-first, and flags security issues it finds (for example unauthenticated routes or default secrets) separately from the feature. It asks before anything that touches production.

## 3. Three products, one founder (founders-strategy → founder-operations)

> "I run three products and can't keep up. Which should I accelerate, pause or retire?"

Expect: a portfolio table using your evidence, a recommendation per product with what would change it, and a weekly cadence to hold the decision. If evidence is missing, it says which, rather than guessing.

## 4. Getting ready to raise (venture-fundraising)

> "Am I ready to apply to an accelerator next month?"

Expect: a readiness assessment against what accelerators commonly look for, gaps ranked, and a draft plan. It will not submit an application or contact anyone without your approval, and it will not inflate traction.

Then build the raise with the tools: "Build my 36-month model", "Find seed funds that filed Form D in Texas this year", "Pick today's investors to email and draft the emails", "Review this term sheet". The model, investor list and drafts land in `founder/`; nothing is sent without you.

## 4b. What do users hate about the competition? (market-intelligence)

> "What do people on Hacker News, Stack Overflow and GitHub complain about in Jira and Linear?"

Expect: a summary with pain signals (switching, price, missing features, workarounds), recurring phrases and the strongest posts with links, saved in `founder/research/community/`. Treat it as leads for interviews, not proof.

## 5. First customers on a small budget (go-to-market)

> "B2B tool, $500 a month for marketing. How do I get the first 20 paying customers?"

Expect: positioning for one segment, two or three channels with cheap tests, a sales process, and experiment cards with success thresholds.

## 6. Give the skills your company context

Copy `shared/company-context-template.md` into your own project (for example `context-packs/private/company.md`, git-ignored here), fill it in, then say: "Use the company context in context-packs/private/company.md." Facts from that file are treated as claims until backed by evidence.
