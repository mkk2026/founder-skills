# Source framework: The Founder's Playbook — Building an AI-Native Startup

## Source identity and scope
Full source card, licence status and limitations: `sources/founders-playbook/source-card.md` in the pack's repository.

Summarises, in original words, the 36-page PDF *The Founder's Playbook: Building an AI-Native Startup*. The source organizes the startup lifecycle into Idea, MVP, Launch, and Scale. The notes below preserve the source's principal concepts and exit criteria. The broader operating procedures in `SKILL.md` are strategic operationalizations and additions; they should not be represented as verbatim claims from the PDF.

## Cross-stage thesis
The founder's underlying work is unchanged: identify a problem worth solving, solve it, and turn the solution into a durable company. What AI changes is speed: research, code and routine operations get cheaper, so the founder spends more time directing tools and people and less time producing everything personally. Judgment about direction becomes the scarce input.

The playbook distinguishes three kinds of AI tool (it names one vendor's products; the split applies to any):
- A chat assistant: quick questions, rewrites, brainstorming, and short exchanges.
- A connected workspace: multi-source knowledge work, finished documents, connected systems, and recurring workflows.
- A coding agent: codebase-aware software development, planning, testing, debugging, refactoring, and shipping.

## Idea stage (PDF pages 8–14)
Goal: research-oriented validation and problem-solution fit before committing to a production build.

Core activities:
- Specify the problem and customer.
- Research market, alternatives, competitors, and trends.
- Seek disconfirming evidence and guard against confirmation bias.
- Design customer discovery: who to interview, what to ask, and how to analyze notes.
- Use historical behavior questions rather than hypothetical "would you use it?" questions.
- Synthesize evidence that supports and challenges the hypothesis.
- Design a solution concept, identify critical assumptions, and prototype only the core interaction after validation.

Exit criteria:
1. The problem is real and specific.
2. The solution addresses the actual problem revealed by validation.
3. There is enough qualitative signal to justify an MVP.

Key failure modes: mistaking building for validating, premature scaling, and loss of objectivity.

## MVP stage (PDF pages 15–20)
Goal: build the smallest focused product that puts a real solution in front of real users and generates evidence of product-market fit, without accumulating unmanageable technical debt.

Core activities:
- Document architecture and trade-offs before production code.
- Keep persistent project context in the agent instructions file (for example `AGENTS.md`).
- Define product scope and explicit non-goals.
- Build and iterate with a coding agent.
- Review security before real users touch the product.
- Establish measurement before launch, including activation and Day 7 / Day 30 targets.
- Maintain user feedback and diagnose weak results.

Exit criteria: evidence that a specific, identifiable group finds enough value to return (retention), pay (revenue), and/or refer (referral). The source cites the Sean Ellis test and notes 40% "very disappointed" as a meaningful indicator, while emphasizing that PMF is a pattern across multiple cycles.

Key failure modes: agentic technical debt, false PMF signals, zero-friction scope creep, and insecurity through inexperience.

## Launch stage (PDF pages 21–24)
Goal: turn early traction into a repeatable, sustainable growth engine while hardening the product and building a company around it.

Exit criteria:
1. Growth is repeatable and channel-driven, with understood CAC, LTV, and payback period.
2. Product handles production workloads with appropriate infrastructure, security, compliance, and reliability.
3. Operations run without founder bottlenecks.

Core activities:
- Audit and remediate technical debt; improve tests.
- Make security and compliance continuous workstreams.
- Audit founder workload and systematize recurring operations.
- Define workflows, triggers, decision rules, outputs, and escalation paths.
- Establish product management processes, sprint cadence, bug triage, and metrics reporting.

Key failure modes: technical debt coming due, founder bottlenecks, deferrable security/compliance becoming liabilities, and expanding before ready.

## Scale stage (PDF pages 25–30)
Goal: build systematic growth, mature organizational operations, and a defensible moat while the founder shifts toward executive responsibilities.

Exit threshold:
- The company can sustain itself with less founder involvement in daily operations.
- Growth is systematic and auditable.
- Governance and compliance can withstand external scrutiny.
- Product moat withstands the question: if a well-funded incumbent copied the product, would users stay?
- Possible threshold outcomes include sustainable profitability, IPO-readiness, or acquisition.

Core activities:
- Mature and trust operational systems; codify founder knowledge.
- Scale technical operations, support, documentation, reliability, and enterprise readiness.
- Build a real GTM function and audience-specific narratives.
- Convert domain expertise into product context and reusable skills.
- Compound product specificity through real edge cases and domain workflows.
- Use responsible user interaction data to improve the product.
- Deepen valuable integrations and workflow embedding.

Key failure modes: weak delegation, technical operations that do not meet institutional expectations, missing organizational functions, and GTM that relies solely on founder hustle.

## Closing chapter (PDF pages 31–32)
Restates the thesis: the stages stay the same, the time each takes shrinks, and the constraint moves from the ability to build to the choice of what to build.

## Interpretation rules
- The playbook is a strategic framework, not a substitute for customer evidence, security assurance, legal advice, or financial diligence.
- Its market statistics and product availability statements may be time-sensitive; verify before repeating.
- Do not treat the source's stage criteria as automatic numerical certification. Stage decisions require judgment and venture-specific evidence.
