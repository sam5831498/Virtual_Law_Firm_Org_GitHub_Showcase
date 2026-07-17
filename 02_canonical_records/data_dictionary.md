# Canonical Records Data Dictionary

## Principle

Canonical records are the machine-first source of truth. Human-readable Markdown
reports, daily CSVs under `outputs/`, advisory memos, and board summaries are
derived views.

## Source Of Truth Files

- `business_events.csv`: raw business events before accounting interpretation.
- `source_documents.csv`: simulated source documents linked to business events.
- `journal_entries_canonical.csv`: double-entry accounting interpretation of business events.
- `correction_entries.csv`: append-only corrections, reversals, adjustments, or reclassifications.
- `audit_events_canonical.csv`: audit findings and validation events.
- `agent_action_log.csv`: actions taken by the simulated organization.
- `fixed_assets.csv`: book fixed asset master data.
- `depreciation_schedule.csv`: monthly book depreciation schedule.
- `retainer_subledger.csv`: retainer receipts, applications, and liability balance.
- `wip_ledger.csv`: time value, billing status, invoices, and write-downs.
- `department_master.csv`: FP&A department ownership dimension.
- `cost_center_master.csv`: budget owner and cost center dimension.
- `office_master.csv`: market and office dimension.
- `vendor_master.csv`: external counterparty and default coding dimension.
- `employee_master.csv`: employee assignment dimension.
- `practice_line_master.csv`: practice-line management reporting dimension.
- `expense_coding_policy.csv`: default natural-account and dimension coding rules.
- `expense_events.csv`: operating expenses before journal-entry interpretation.
- `personnel_master.csv`: Year 2 personnel and role assignments.
- `hiring_pipeline.csv`: hiring decisions and status.
- `headcount_plan.csv`: approved headcount capacity and budget plan.
- `payroll_expense_events.csv`: payroll expense detail linked to expense events.
- `office_expansion_plan.csv`: office, equipment, and facility expansion plan.

## FP&A Management Dimensions

Natural account explains what was spent.
Department / cost center explains who owns the spend.
Office explains where.
Practice line / matter explains why.
Vendor explains external counterparty.
Project / asset explains investment or initiative.

## Derived Views

- `outputs/mock_run/day_XXX/*`
- `outputs/mock_run/cumulative/*`
- `outputs/advisory/day_XXX/*`
- Markdown board, FP&A, and advisory reports

Derived views must never overwrite or replace canonical records.

## Append-Only Rule

Posted canonical records should not be edited in place. If a record is wrong,
append a correction or reversal and link it to the original journal group.

## Correction Entry Rule

Use `correction_entries.csv` to explain the correction type, reason, approval,
original journal group, and new journal group. The correcting journal entries
belong in `journal_entries_canonical.csv`.

## Business Event To Journal Entry Relationship

`business_events.csv` records what happened. `journal_entries_canonical.csv`
records how accounting interprets the event. Every journal entry should have a
valid `source_event_id`; source documents provide evidence for both.

## Human Reports

Human reports are generated views for review and decision-making. They can
summarize, question, or critique canonical records, but they must never mutate
canonical history.
