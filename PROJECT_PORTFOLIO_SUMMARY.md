# Project Portfolio Summary

## One-line version

Built a local AI-native finance operating-system prototype that turns synthetic business events into canonical double-entry records, FP&A, payroll actuals, synchronized financial statements, and human-readable transaction drilldowns.

## Short version

Virtual Law Firm Org explores how AI-enabled automation can become a durable organizational operating layer rather than a one-off assistant. The system simulates a boutique law firm, creates append-oriented canonical records, applies explicit accounting policies, generates monthly and annual FP&A views, models workforce and recurring payroll, and provides a daily accounting dashboard where every GL movement can be traced to the full double-entry journal and source record.

The most important work was building controls around the automation: locked fiscal years, recovery after interrupted execution, policy tie-outs, account-to-statement mapping, exception queues, and state-to-canonical reconciliation.

## Why it matters

The project demonstrates a deployment pattern for complex organizations:

1. understand the workflow
2. define the source of truth
3. separate rules from advisory judgment
4. make outputs explainable to non-technical operators
5. detect and recover from failure
6. document the system so another person can take ownership

## Technical components

- Python CLI
- deterministic simulation
- CSV/JSON canonical records
- double-entry journal engine
- policy and validation layer
- long-run checkpoint/recovery orchestration
- FP&A planning and variance reporting
- workforce and payroll engine
- static HTML dashboard
- transaction-level drilldowns
- optional provider-neutral LLM advisory layer

## Finance and accounting components

- accrual accounting
- revenue recognition
- retainer liability
- AR aging and collection queue
- WIP
- fixed assets and straight-line depreciation
- department/cost-center/practice-line dimensions
- payroll actuals and benefits/tax burden
- budget, forecast, and budget versus actual
- Income Statement, Balance Sheet, and Cash Flow presentation

## Evidence of judgment

During public-release review, I found that all existing validations could pass while world state and canonical records differed by a fixed amount. I traced the issue to an interrupted Day 687 canonicalization, append-backfilled only the already-existing records, regenerated derived views, and added a permanent reconciliation check. I also corrected a “full” Balance Sheet that did not visibly include the earnings bridge.

That experience reinforced the project’s central lesson: a system is not reliable because it produced an output; it is reliable only when independent layers reconcile and failures become observable.
