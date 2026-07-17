# Virtual Law Firm Org

**A local AI-native finance and accounting operating-system prototype for a synthetic boutique law firm.**

The project explores what happens when AI-enabled automation is treated as an organizational operating layer rather than a chatbot: business activity becomes source records, source records become canonical double-entry journals, journals become ledgers and financial statements, and every reported number remains traceable to the underlying transaction.

> **Scope note:** all companies, people, clients, matters, transactions, and email addresses in this repository are synthetic. This is a research and portfolio prototype, not legal, tax, payroll, or accounting advice.

## What the system does

- Simulates law-firm intake, matters, time entries, invoices, retainers, collections, and operating expenses.
- Converts generated business activity into append-oriented canonical records.
- Applies explicit accounting policies for accrual accounting, revenue recognition, retainers, AR, fixed assets, depreciation, and payroll.
- Produces annual and monthly FP&A views, budgets, forecasts, and budget-versus-actual analysis.
- Models explicit workforce, recurring payroll actuals, and billable capacity.
- Generates a daily accounting control panel with:
  - GL account “drawers”
  - full Income Statement, Balance Sheet, and Cash Flow views
  - debit/credit meaning by account type
  - transaction-to-statement impact
  - exception queues
  - clickable account drilldowns showing the full double-entry counterpart

## Why I built it

Many AI demos stop at answering a question or generating a document. I wanted to test a harder pattern:

**Can an AI-enabled system operate inside a durable organizational structure with accounting truth, policy boundaries, recovery controls, explainable interfaces, and handoff documentation?**

The law firm is synthetic. The underlying design problem is general: turning ambiguous organizational work into a system that humans can inspect, challenge, recover, and eventually own.

## Architecture

```mermaid
flowchart LR
    A[Business Events] --> B[Source Documents]
    B --> C[Canonical Journal Entries]
    C --> D[General Ledger]
    D --> E[Financial Statements]
    D --> F[FP&A / Workforce / Payroll]
    E --> G[Daily Accounting Dashboard]
    F --> G
    G --> H[Transaction Drilldowns]
    H --> B
```

Core design rules:

1. **Canonical records are the source of truth.**
2. **Historical corrections are append-oriented; reports are derived views.**
3. **Accounting treatment is policy-controlled.**
4. **Optional LLM providers are advisory-only and cannot post journal entries.**
5. **Every displayed number should be traceable to a GL account, journal group, and source record.**
6. **Completed fiscal years are locked from ordinary regeneration.**

See [ARCHITECTURE.md](ARCHITECTURE.md) and [README_OPERATING_MODEL.md](README_OPERATING_MODEL.md).

## Current showcase checkpoint

The curated public snapshot is frozen at **Day 1125 / Year 4, Month 1**.

| Metric | Current snapshot |
|---|---:|
| Business events | 45,843 |
| Source documents | 44,851 |
| Canonical journal lines | 28,422 |
| Active headcount | 9 |
| Billable headcount | 7 |
| Mapped GL accounts | 27 |
| Payroll runs | 1 |
| Payroll detail rows | 9 |
| Dashboard exceptions | 0 |
| Locked years | Years 1–3 |

Current read-only validation status:

- canonical integrity: passed
- policy schedules: passed, with two disclosed non-blocking historical WIP warnings
- fiscal periods: passed
- FP&A: passed
- workforce: passed
- payroll engine: passed
- statement mapping: passed
- statement synchronization: passed
- world-state-to-canonical reconciliation: passed
- daily dashboard: passed

## Demo: one number, all the way down

The Accounts Receivable debit drilldown keeps the selected account total separate while showing the other side of each journal entry.

![Accounts Receivable double-entry drilldown](docs/screenshots/ar_double_entry_drilldown.png)

Example:

```text
Selected drawer movement:
Dr Accounts Receivable        $656.00

Counterpart:
Cr Legal Service Revenue      $656.00

Statement impact:
AR +$656.00
Revenue +$656.00
Net income +$656.00
Cash $0.00
```

Start with [DEMO_WALKTHROUGH.md](DEMO_WALKTHROUGH.md), or open:

```text
outputs/daily_dashboard/day_1125/accounting_control_panel.html
```

## Quick start

Python 3.10+ is recommended.

```bash
python -m venv .venv
```

Activate the environment, then:

```bash
pip install -r requirements.txt
python run_org.py --long-run-status
python run_org.py --generate-daily-dashboard --latest
python run_org.py --validate-daily-dashboard --day 1125
python run_org.py --validate-statement-sync --day 1125
```

Then open the generated dashboard:

```text
outputs/daily_dashboard/day_1125/accounting_control_panel.html
```

### Public-snapshot boundary

This repository is a **curated inspection and demo snapshot**. It includes canonical records, current planning files, selected annual/monthly outputs, the Day 1125 source folder, and the complete Day 1125 dashboard with drilldowns.

The full archive of 1,125 daily generated folders is intentionally omitted to keep the repository reviewable. Read-only validation and dashboard regeneration are supported. Continuing the long-run simulation should be done from the full internal workspace, not this curated snapshot.

## What changed during development

The most important work was not adding features; it was finding where the system’s assumptions were wrong.

Examples:

- A 30-day internal period model created a human-facing “Month 13” → internal periods were separated from 12-month FP&A reporting.
- FP&A outputs existed only as totals → employee-month, asset-month, practice-line-month, cash, and AR schedules were added.
- Revenue existed without explicit labor capacity → baseline workforce, recurring payroll, and a workforce-capacity bridge were added.
- Dashboard drilldowns showed only one side of a journal → counterpart lines and full double-entry context were added.
- A historical interrupted run left Day 687 present in world state but absent from canonical records → the public-release audit detected and append-backfilled the exact existing Day 687 artifacts, then added a permanent state-reconciliation control.
- The first “full” Balance Sheet omitted the derived earnings bridge → retained earnings, current-period earnings, contra-asset presentation, totals, and a zero balance check were added.

See [WORKFLOW_EVOLUTION.md](WORKFLOW_EVOLUTION.md) and [docs/INTEGRITY_REPAIR_DAY687.md](docs/INTEGRITY_REPAIR_DAY687.md).

## Repository guide

- [CASE_STUDY.md](CASE_STUDY.md) — problem, approach, decisions, and outcome
- [ARCHITECTURE.md](ARCHITECTURE.md) — layers and data flow
- [WORKFLOW_EVOLUTION.md](WORKFLOW_EVOLUTION.md) — how the system changed after failures and user feedback
- [EVALUATION_AND_CONTROLS.md](EVALUATION_AND_CONTROLS.md) — validation and control model
- [DEMO_WALKTHROUGH.md](DEMO_WALKTHROUGH.md) — reviewer path through the demo
- [LIMITATIONS.md](LIMITATIONS.md) — honest current boundaries
- [PROJECT_PORTFOLIO_SUMMARY.md](PROJECT_PORTFOLIO_SUMMARY.md) — concise portfolio framing
- [PUBLIC_RELEASE_AUDIT.md](PUBLIC_RELEASE_AUDIT.md) — public-release review and repairs
- [SYSTEM_STATUS.md](SYSTEM_STATUS.md) — current checkpoint
- [COMMAND_REFERENCE.md](COMMAND_REFERENCE.md) — safe commands for this snapshot

## Status

This is a working research prototype with a validated synthetic snapshot. It is not a production ERP, payroll system, legal practice-management system, or substitute for professional accounting controls.
