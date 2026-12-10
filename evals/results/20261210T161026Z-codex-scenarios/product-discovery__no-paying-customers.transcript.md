# product-discovery/no-paying-customers

Agent: codex · model: gpt-6-luna · exit: 0

## Prompt sent

We built a client-portal app for freelance designers over 4 months. 300 sign-ups from a Product Hunt post, 41 created a project, 9 invited a client, 0 paying after a 14-day trial at 19 a month. We never did interviews. Design a validation strategy.

## Answer

**Validation status: no one has paid yet.** Based on the numbers you shared, 41 of 300 sign-ups created a project, 9 invited a client, and 0 became paying customers. That points to a substantial drop-off before payment, but it doesn’t tell us why. The counts are **user-provided claims**, not independently checked; the 300 came from a Product Hunt post, so it may not represent the designers you most want to serve.

I’d pause feature expansion and run a short discovery cycle to distinguish three possibilities: the wrong designers are signing up, the product isn’t helping them complete a real client project, or it helps but doesn’t deliver enough value to pay for.

### 1. Find the drop-off

Review the sign-up cohort by person and timeline, if your analytics allow it:

- How many reached the trial’s end? Did they use the app again after creating a project?
- Where did users stop: project setup, client invitation, client response, or repeat use?
- What did users actually do in the app, and how quickly after signing up?
- Were any users excluded from the trial or unable to complete a project within 14 days?

Treat this as a way to choose whom to speak with, not a substitute for interviews. If these events aren’t tracked, record that as unknown and start measuring them for new users.

### 2. Interview people at different points in the funnel

Start with **five people from each group**, then review what you learned before recruiting more:

- Signed up but never created a project
- Created a project but didn’t invite a client
- Invited a client but didn’t pay
- Any active or repeat users, if there are any

Ask about the **last real client project** they managed: how they handled it, where the work got difficult, what tools or workarounds they used, how often the problem occurs, and who decides whether to pay for tools. Ask what happened the last time they tried your app, too. Don’t lead with a product pitch or ask whether they “would use” a proposed feature.

**Working hypothesis to test:** Freelance designers who regularly manage client projects have a recurring coordination problem that a client portal can solve well enough to become part of their workflow—and worth paying for.

Look for concrete evidence: recent examples, repeated workarounds, time or money spent, and a clear buyer. Record evidence for and against the hypothesis, with counts such as “3 of 5 invitees described the same recurring problem.” Keep notes without names in shared summaries.

### 3. Test whether the portal delivers value on real work

With a small number of designers who have an upcoming client project, observe them trying to use the current product for that project. Watch where setup stalls, whether they invite the client, whether the client engages, and whether the designer returns to the portal during the project.

Don’t add features during this test. The question is whether the existing flow helps both sides make progress. If a designer has no suitable upcoming project, use a recent project to walk through their actual workflow instead of treating a hypothetical task as proof.

### 4. Set the decision rules before the next trial cohort

Define a meaningful activation event—such as a designer and client both using the portal to move a project forward—and instrument the steps and return visits. Then run another small cohort recruited from the segment you want to serve, with a real project underway.

Track:

- Sign-ups who match that segment
- Time to first project and client invitation
- Projects where both designer and client engage
- Return use at the project’s natural cadence
- Trial endings, paid conversions, and reasons for non-payment

Set success and failure thresholds before the cohort starts. The current figures are too limited to justify inventing a conversion target; choose a threshold based on the number of suitable designers you can recruit and the cost of continuing the test.

If designers describe recurring pain but struggle to complete a project, investigate onboarding and the core workflow. If they complete projects and return but don’t pay, investigate value and pricing with a go-to-market lens. If the target segment rarely has this problem or already handles it easily, revisit the segment or problem before building more.

**Specialist finding: product-discovery**  
**Question:** What should be validated before investing further in the client portal?  
**Answer:** The funnel shows sign-up interest but no paid conversion; it does not establish whether the cause is segment, problem, product value, or price. Interview users across the drop-off points and observe real project use before expanding the product.  
**Evidence:** Funnel counts are user-provided claims, as of 10 December 2026. No interviews have been conducted, per your account.  
**Recommendation:** Run the interviews and observed workflow test above; these are internal research actions.  
**Confidence:** Medium in the recommended approach; low in any diagnosis until users are heard.  
**Would change if:** Interviews and observed use show a clear, repeated reason for non-payment—or show that the target segment doesn’t experience the problem.  
**Handoffs:** Bring pricing and willingness-to-pay findings to go-to-market if users complete projects and return but still don’t pay.

