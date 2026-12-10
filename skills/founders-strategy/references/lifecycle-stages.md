# Lifecycle stages and exit gates

Detail for `SKILL.md` step 3. Stage names follow `glossary.md`. Stage-specific execution belongs to the specialist that owns it (`skill-map.md`); this file is for judging which stage a venture is in and whether it may move on.

## 1. IDEA — prove the problem is real before building

**Strategic question:** Is this worth building, for whom, and why now?

Required work:
- Convert the idea into a testable problem hypothesis: named persona, context, frequency, severity, existing workaround, and cost of the problem.
- Define the buyer, user, budget holder, influencer, and procurement path. They may be different people.
- Map direct competitors, indirect substitutes, internal workarounds, adjacent players, and plausible entrants.
- Analyze competitor reviews and user complaints to identify unmet needs; do not assume competitor weakness.
- Estimate TAM/SAM/SOM from transparent, bottom-up assumptions. Separate reachable market from theoretical market.
- Identify market timing factors: regulatory, technological, demographic, economic, and behavioral.
- Design customer discovery around past behavior, not hypothetical enthusiasm. Avoid leading questions such as "Would you use this?"
- Synthesize interviews into evidence supporting and challenging the hypothesis. Preserve contradictions and minority signals.
- Identify the three riskiest assumptions and the cheapest tests for each.
- Only then create a lightweight prototype of the single core interaction, if it helps users react to a tangible solution.

**Evidence standard:** Real conversations with people who experience the problem. A prototype, waitlist, compliments, founder intuition, or AI-generated market report is not proof of demand.

**Idea-stage exit gate:** All three are true:
1. The problem is real and specific: who has it, how often, how severely, and what they do today are understood.
2. The proposed solution addresses the problem revealed by discovery, not merely the founder's original assumption.
3. Qualitative evidence is strong enough to justify an MVP as a reasoned decision rather than an act of faith.

If not met, continue discovery, revise the hypothesis, change segment, or stop. Do not start a production build to manufacture a sense of progress.

## 2. MVP — prove a specific group gets repeatable value

**Strategic question:** What is the smallest reliable product that can test whether users receive enough value to return, pay, or refer?

Required work:
- Translate validated learning into a narrow product scope: must-have, explicitly excluded, and evidence required to expand scope.
- Define the one core user journey and activation event.
- Write architecture decisions and constraints before implementation. Explain trade-offs and acceptable temporary debt.
- Create persistent project context (the project's agent instructions file, such as `AGENTS.md`) with product intent, architecture, conventions, security constraints, test commands, and decision log.
- Build only what is needed to test the value proposition. Resist feature creep.
- Establish measurement before launch: activation, retention, repeat usage, conversion, revenue, referral, and product-specific leading indicators.
- Define false positives: unactivated signups, one-off traffic spikes, revenue without retention, friends' usage, vanity metrics, and paid incentives masking weak value.
- Collect structured feedback and combine behavioral data with human conversations.
- Run a security review before real users or real data are exposed. Check authentication, authorization, session management, secrets, data exposure, input validation, injection, dependencies, backups, logging, and privacy.
- Treat AI-generated code as untrusted until inspected and tested. A passing happy path is not a security assessment.

**Evidence standard:** A specific, identifiable user segment finds the product valuable enough to return (retention), pay (revenue), and/or recommend (referral). Use the Sean Ellis "very disappointed" question as one signal, not a universal verdict; the playbook cites 40% as a meaningful indicator. Look for sustained patterns across multiple cycles, not one metric.

**MVP-stage exit gate:** There is credible evidence of repeatable user value and a clear understanding of the segment and use case. The product is sufficiently reliable and safe for the next level of exposure.

If three or more iteration cycles produce no meaningful movement toward the defined benchmarks, run a structured diagnosis: segment mismatch, positioning problem, onboarding/value-delivery gap, product problem, or invalid underlying hypothesis. Adjust, pivot, or return to Idea.

## 3. LAUNCH — prove the business can grow repeatedly

**Strategic question:** Can the company acquire, serve, retain, and support customers predictably without the founder personally holding every thread?

Required work:
- Convert early traction into repeatable acquisition channels.
- Know and defend CAC, LTV, payback period, conversion, retention, gross margin, and channel-level performance where relevant. Do not invent benchmarks.
- Audit technical debt and architecture; prioritize structural weaknesses, test gaps, reliability, and performance before they become expensive.
- Harden security, privacy, compliance, incident response, access management, backups, monitoring, and auditability for the actual customer and market requirements.
- Turn security and compliance into continuous product and operating workstreams, not one-off checklists. AI review is assistance, not independent assurance or legal advice.
- Audit founder workload. Classify each recurring task as automate, delegate, or founder-only judgment.
- Create lightweight product operating processes: intake, prioritization, specs, sprint cadence, bug triage, release checks, metrics review, and customer feedback loops.
- Build operational workflows with explicit triggers, decision rules, exceptions, escalation paths, owners, and outputs.
- Avoid expansion into materially different markets until the original motion is understood and repeatable.

**Evidence standard:** Repeatable channel-driven growth with understood unit economics; production-grade reliability and security appropriate to the business; and operations that do not depend on the founder remembering every task.

**Launch-stage exit gate:** Growth is repeatable and economically understood; the product handles real production workloads; and core operations run through documented, measured systems rather than founder heroics.

## 4. SCALE — build a durable institution and defensible moat

**Strategic question:** Can the company grow sustainably, withstand scrutiny, and remain valuable if competitors copy visible features?

Required work:
- Move the founder's time toward strategy, capital allocation, key relationships, narrative, governance, and high-stakes decisions.
- Codify founder knowledge and institutional memory into documented, auditable, transferable systems.
- Mature workflows so they operate reliably without babysitting; test failure handling and founder absence.
- Build enterprise-grade reliability, support, SLAs, observability, incident management, technical documentation, security, compliance, financial controls, and governance as required by the market.
- Build a real GTM function: segmentation, positioning, messaging, sales playbooks, content, outbound, pipeline management, partner/analyst relations, and audience-specific narratives.
- Develop a defensible moat through accumulated domain expertise, integrations, proprietary workflows, contextual data, product depth, and customer trust.
- Treat user data responsibly: lawful collection, consent, privacy, retention limits, security, and meaningful product improvement. Never frame sensitive or improperly obtained data as a moat.
- Map workflow integration depth and switching costs. Build integrations because they create customer value, not artificial lock-in.
- Test the company against the incumbent-copy question: if a well-funded competitor replicated the visible product, why would customers stay?

**Evidence standard:** Systematic and auditable growth, mature governance and compliance, a defensible product moat, and an organization that can function without the founder operating every process.

**Scale threshold:** Sustainable profitability, IPO-readiness, or acquisition readiness may represent outcomes, but none should be assumed or pursued as vanity milestones.
