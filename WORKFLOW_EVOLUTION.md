# Workflow Evolution

The project was built through repeated observation of where a technically “working” system was still misleading, brittle, or difficult for a human to operate.

| Stage | What existed | What failed or felt wrong | Change made | Control added |
|---|---|---|---|---|
| 1. Daily simulation | Intake, matters, time, invoices, receipts, expenses | Outputs existed, but history and truth were not clearly separated | Added persistent world state and canonical records | Canonical validation |
| 2. Accounting policy | Balanced journal output | Synthetic accounting risked becoming arbitrary | Added explicit US GAAP accrual, revenue, retainer, AR, depreciation, and inventory policies | Policy validation and subledger tie-outs |
| 3. Annual reporting | 365-day run | Day 366 activity could contaminate Year 1 | Added fiscal-year assignment, annual packs, and locks | Period validation and overwrite protection |
| 4. Balance rollforward | Annual activity reports | Year 2 reports compared ending balances with current-year activity only | Added beginning + activity = ending rollforwards | Balance-rollforward validation |
| 5. FP&A planning | Budget and forecast summaries | 30-day periods produced a human-facing Month 13 | Separated internal accounting periods from the 12-month FP&A calendar | Fiscal-calendar validation |
| 6. FP&A detail | Summary payroll/capex/headcount forecasts | Empty or one-line schedules were not useful to operators | Added employee-month, role-month, asset-month, practice-line-month, cash, and AR detail | Monthly FP&A validation |
| 7. Explicit organization | Revenue and matters | Labor capacity was implicit; only three expansion hires were visible | Added baseline workforce, recurring payroll actuals, and capacity bridge | Workforce and payroll-engine validation |
| 8. Human observability | CSV ledgers and reports | A human could not pleasantly see what changed today | Added daily control panel and GL “drawer” metaphor | Dashboard and statement mapping validation |
| 9. Explainability | Account-level activity | Debit/credit effects were unclear and drilldowns showed one side | Added account-specific meaning, clickable drilldowns, counterpart lines, and full journal groups | Drilldown total and journal-balance checks |
| 10. Recovery | Checkpoint orchestration | Ctrl+C left derived layers out of sync | Added recovery status, backups, rebuild, resume, and rollback controls | Recovery mismatch checks |
| 11. Public-release integrity | All listed validations passed | World state and canonical balances still differed by a fixed amount | Traced divergence to missing Day 687 canonicalization and append-backfilled existing artifacts | Permanent state-to-canonical reconciliation |
| 12. Full statement presentation | “Full Balance Sheet” rows | Equity bridge was blank, so the displayed statement did not visibly balance | Added derived retained earnings, current-period earnings, contra-asset sign, totals, and balance check | Statement-sync balance validation |

## What the evolution demonstrates

The project did not follow a fixed specification. The workflow was:

```text
build a bounded version
-> inspect what a human actually sees
-> locate the structural mismatch
-> preserve the canonical boundary
-> add a targeted repair
-> add a validation that detects the defect class
-> document the remaining limitation
```

That pattern is more important than any individual feature.
