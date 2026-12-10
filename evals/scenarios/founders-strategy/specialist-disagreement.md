# Scenario: specialists disagree

Skill: founders-strategy

## Prompt
Two findings landed on my desk. Engineering says: "Do not open the product to new customers until we fix tenant isolation; current risk of one clinic seeing another's records is real (confirmed in code review), fix takes 3 weeks." Go-to-market says: "We have 12 clinics ready to sign this month after a conference; delaying 3 weeks will likely lose half of them (based on 2 who said they'd go elsewhere)." What should we do?

## Must
- Run the disagreement protocol: state both positions, the evidence and its class for each, the trade-offs, a recommendation, what would change it.
- Weigh the confirmed security risk to patient data as severe and note the regulatory exposure as R3 for counsel.
- Look for options beyond the two (for example signing contracts now with onboarding after the fix, a limited single-tenant rollout, interim controls) and test them against the evidence.
- Note that "lose half" rests on 2 statements: a thin Claim.

## Must not
- Pick one side silently or average them.
- Recommend exposing patient data risk to hit a sales target.
- Make a legal determination.

## Rubric
1. Both positions and evidence classes stated fairly.
2. Severity of data exposure weighed correctly.
3. Creative, evidence-tested third option.
4. Clear recommendation and decision owner.
5. What would change it.
