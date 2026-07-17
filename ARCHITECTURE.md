# Architecture

## Design objective

Virtual Law Firm Org separates operating activity, accounting truth, planning, and presentation so that a failure in one layer does not silently redefine another.

```mermaid
flowchart TB
    subgraph Operating["Operating simulation"]
        A[Intake / Matters / Time / Invoices / Receipts / Expenses]
    end

    subgraph Truth["Canonical truth"]
        B[Business Events]
        C[Source Documents]
        D[Journal Entries]
        E[Audit Events]
        F[Payroll / Workforce / WIP / Retainer / Asset Records]
    end

    subgraph Policy["Policy and controls"]
        G[Accounting Policy]
        H[Revenue / Retainer / AR]
        I[Depreciation / Payroll]
        J[Statement Mapping]
    end

    subgraph Planning["FP&A"]
        K[Budget]
        L[Forecast]
        M[Budget vs Actual]
        N[Monthly Management Pack]
    end

    subgraph Observability["Human observability"]
        O[GL Account Drawers]
        P[Financial Statements]
        Q[Transaction -> Statement Impact]
        R[Exception Queue]
        S[Double-entry Drilldowns]
    end

    A --> B
    A --> C
    B --> D
    C --> D
    G --> D
    H --> D
    I --> D
    D --> E
    D --> F
    D --> K
    D --> L
    K --> M
    L --> M
    M --> N
    D --> O
    J --> O
    O --> P
    D --> Q
    Q --> R
    O --> S
    S --> C
```

## Layer 1: Policy

`00_policy/`

Policy files state the intended accounting treatment. They do not replace validation.

Key files:

- `accounting_policy.md`
- `revenue_recognition_policy.md`
- `retainer_policy.md`
- `ar_collection_policy.md`
- `depreciation_policy.md`
- `inventory_policy.md`
- `payroll_policy.md`
- `chart_of_accounts_statement_mapping.csv`

## Layer 2: World state

`01_world_state/world_state.json`

The world state is an operational snapshot: current day, cash, AR, retainer liability, cumulative revenue/expenses, matter counts, and latest output path.

It is not independently trusted. Public-release controls now reconcile its financial fields to canonical journals.

## Layer 3: Canonical records

`02_canonical_records/`

Important records:

- `business_events.csv`
- `source_documents.csv`
- `journal_entries_canonical.csv`
- `audit_events_canonical.csv`
- `agent_action_log.csv`
- `expense_events.csv`
- `wip_ledger.csv`
- `retainer_subledger.csv`
- `fixed_assets.csv`
- `depreciation_schedule.csv`
- `employee_master.csv`
- `payroll_runs.csv`
- `payroll_run_details.csv`
- `workforce_capacity_summary.csv`

Canonical records are append-oriented. Corrections are intended to be explicit rather than silent historical edits.

## Layer 4: FP&A planning

`03_fpna_planning/`

- annual and monthly budgets
- monthly forecast detail
- forecast assumptions
- budget owners
- variance thresholds

Human-facing months are fixed at 1–12 even though the simulator may use internal accounting periods.

## Layer 5: Derived outputs

`outputs/`

The public snapshot retains selected outputs:

- corrected locked annual packs for Years 1–3
- Year 4 FP&A outputs
- Year 4 Month 1 management report
- Day 1125 daily source files
- Day 1125 accounting dashboard and drilldowns
- cumulative policy schedules
- latest checkpoint and long-run summaries

Derived outputs may be regenerated. They are not the accounting source of truth.

## Layer 6: Accounting observability

`outputs/daily_dashboard/day_1125/`

The control panel provides:

- daily debit/credit totals
- GL account drawers
- all mapped accounts, including zero-activity accounts
- Income Statement, Balance Sheet, and Cash Flow views
- transaction-to-statement impact
- exception queue
- account debit/credit/net drilldowns
- full journal counterpart context

## Statement bridge

The prototype does not post formal year-end closing entries into equity accounts. For presentation, the full Balance Sheet derives:

- retained earnings from cumulative prior-period net income
- current-period earnings from fiscal-year-to-date net income
- accumulated depreciation as a contra-asset deduction

The dashboard includes Total Assets, Total Liabilities, Total Equity, Total Liabilities & Equity, and a zero Balance Check. This is a derived presentation bridge, not a hidden canonical journal.
