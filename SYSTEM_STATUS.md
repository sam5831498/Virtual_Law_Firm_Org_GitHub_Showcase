# System Status

## Current checkpoint

- current day: 1125
- fiscal year: year_004
- fiscal month: 1
- completed and locked years: year_001, year_002, year_003
- active headcount: 9
- billable headcount: 7
- latest payroll: year_004 month_001
- latest dashboard: `outputs/daily_dashboard/day_1125/accounting_control_panel.html`
- latest exception count: 0
- long-run warnings: none
- policy warnings: two non-blocking historical WIP reconciliation warnings

## Record counts

- business events: 45,843
- source documents: 44,851
- canonical journal lines: 28,422
- audit events: 18,645
- canonicalization actions: 1,125
- mapped GL accounts: 27
- payroll runs: 1
- payroll details: 9

## Validation status

- canonical: passed
- policy: passed
- periods: passed
- fiscal calendar: passed
- FP&A Year 4: passed
- monthly FP&A Year 4: passed
- workforce: passed
- payroll engine: passed
- statement mapping: passed
- daily dashboard Day 1125: passed
- statement sync Day 1125: passed
- state-to-canonical reconciliation: passed

## Snapshot boundary

The public repository is a curated review snapshot. It does not contain all 1,125 daily folders and should not be used to continue the long-running simulation.

## Disclosed non-blocking policy warnings

- WIP billed value differs from invoice source-document totals because invoice files include components not represented as billed-time WIP.
- Recognized revenue exceeds billed WIP by $1,687.50 due to historical retainer treatment before the stricter policy layer.
