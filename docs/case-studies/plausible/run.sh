#!/bin/sh
# Re-run the Plausible Analytics case study from the repo root:
#   sh docs/case-studies/plausible/run.sh
# Needs python3 and internet (the weakness map fetches public posts).
# No AI model is called. Results go to /tmp/plausible-case/founder/.
set -e
CS=docs/case-studies/plausible
WS=${WS:-/tmp/plausible-case/founder}
mkdir -p "$WS/model" "$WS/research" "$WS/raise"
cp "$CS/inputs/assumptions.json" "$WS/model/assumptions.json"
cp "$CS/inputs/market-size.json" "$WS/research/market-size.json"

python3 skills/venture-fundraising/scripts/financial_model.py "$WS/model/assumptions.json" --out "$WS/model"
python3 skills/market-intelligence/scripts/market_size.py "$WS/research/market-size.json" --out "$WS/research/market-size.md"
python3 skills/venture-fundraising/scripts/raise_plan.py "$WS/model/assumptions.json" --valuation 20000000 --out "$WS/raise/raise-plan"
python3 skills/market-intelligence/scripts/weakness_map.py \
  --competitor "Plausible=plausible analytics" \
  --competitor "Google Analytics=google analytics" \
  --competitor "Matomo=matomo" \
  --competitor "Fathom=fathom analytics" \
  --competitor "Umami=umami analytics" \
  --out "$WS/research/weakness-map"
python3 skills/founders-strategy/scripts/founder_report.py --workspace "$WS" --title "Plausible Analytics"
echo "Done: open $WS/dashboard.html"
