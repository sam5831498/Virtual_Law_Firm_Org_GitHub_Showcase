# Evaluation and Controls

## Control model

The system uses deterministic validations rather than trusting generated prose or the existence of output files.

### Canonical integrity

Checks include:

- unique canonical identifiers
- balanced journal groups
- source-document links
- business-event links
- append-oriented correction structure

Command:

```bash
python run_org.py --validate-canonical
```

### Policy schedules

Checks include:

- AR aging to canonical AR
- retainer subledger to retainer liability
- expense events to expense accounts
- depreciation schedule to depreciation journals
- payroll events to payroll expense records
- WIP billed value not exceeding recognized revenue

Command:

```bash
python run_org.py --validate-policy
```

### Fiscal periods and calendar

Checks include:

- fiscal-year and period fields match inferred record days
- human-facing month numbers remain 1–12
- monthly budget and forecast totals tie to annual planning views

Commands:

```bash
python run_org.py --validate-periods
python run_org.py --validate-fiscal-calendar
```

### FP&A

Checks include:

- required planning/output files
- monthly actuals to canonical records
- payroll/headcount/capex/depreciation detail to summaries
- monthly rollforwards
- completed-year month counts

Commands:

```bash
python run_org.py --validate-fpna --year 4
python run_org.py --validate-monthly-fpna --year 4
```

### Workforce and payroll

Checks include:

- valid employee dimensions
- no duplicate employee IDs
- payroll headers to employee details
- payroll details to expense events and journals
- balanced payroll journal group
- payroll actuals to monthly FP&A
- no payroll posting into locked years

Commands:

```bash
python run_org.py --validate-workforce
python run_org.py --validate-payroll-engine
```

### Statement mapping and synchronization

Checks include:

- every journal account has a mapping
- debit/credit effects are defined by account type
- daily journal debits equal credits
- GL drawers roll forward
- net income impact equals revenue minus expense impact
- cash flow change ties to Cash GL movement
- revenue impact ties to revenue account movement
- full Balance Sheet opening, daily activity, and ending balances each balance
- current-period earnings tie to fiscal-year-to-date net income

Commands:

```bash
python run_org.py --validate-statement-mapping
python run_org.py --validate-statement-sync --day 1125
```

### Dashboard

Checks include:

- all required files and sections exist
- every mapped account appears
- nonzero debit/credit cells have drilldowns
- drilldown totals tie to account activity
- counterpart journal groups balance
- full statement files are populated
- exception queue exists

Command:

```bash
python run_org.py --validate-daily-dashboard --day 1125
```

### World-state reconciliation

The public-release audit added a direct comparison between world-state financial fields and canonical journals:

- cash
- accounts receivable
- retainer liability
- revenue
- expenses
- net income

`--long-run-status` now reports:

```text
state_reconciliation_validation_status: passed
```

This was added after the Day 687 interruption defect proved that individually passing layers were not enough.

## Latest validation snapshot

See [docs/validation_snapshot.txt](docs/validation_snapshot.txt).


## Disclosed non-blocking WIP warnings

The current policy validation passes while reporting two warnings:

- billed WIP does not equal total invoice source-document value because invoice totals include components outside time-based WIP
- recognized revenue exceeds billed WIP by $1,687.50 due to historical retainer treatment before the stricter policy layer

These warnings are intentionally disclosed rather than hidden. They do not break the current revenue-floor control, but a future WIP-to-invoice bridge should classify the remaining invoice components explicitly.

## What these validations do not prove

They do not prove:

- production GAAP compliance
- legal-practice compliance
- tax correctness
- real payroll correctness
- security, authorization, or multi-user safety
- correctness of the synthetic demand model
- suitability for real client data

The controls prove consistency within the selected prototype rules and dataset.
