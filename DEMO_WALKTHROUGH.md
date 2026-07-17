# Demo Walkthrough

This path is designed for a reviewer with five to ten minutes.

## 1. Confirm the checkpoint

Run:

```bash
python run_org.py --long-run-status
```

Look for:

```text
current_day: 1125
current_fiscal_year: year_004
canonical_validation_status: passed
state_reconciliation_validation_status: passed
daily_dashboard_validation_status: passed
statement_sync_validation_status: passed
warnings: []
```

## 2. Open the daily control panel

Open:

```text
outputs/daily_dashboard/day_1125/accounting_control_panel.html
```

Start with:

- daily journal-group count
- total debits and credits
- cash change
- net-income impact
- exception count

## 3. Inspect GL Account Drawers

The drawer cards identify the largest daily account movements.

The full account table includes all mapped GL accounts, even when activity is zero.

For each account, review:

- account type
- beginning balance
- debit activity and its account-specific meaning
- credit activity and its account-specific meaning
- net change
- ending balance
- transaction count
- financial-statement line

## 4. Drill into Accounts Receivable

Click the Accounts Receivable debit activity amount.

The selected total remains the AR debit total. Each transaction card separately shows:

- selected drawer movement
- counterpart / other side
- full double-entry journal
- statement impact

Example:

```text
Dr Accounts Receivable        $656.00
Cr Legal Service Revenue      $656.00
```

The page explains that the invoice increases AR, revenue, and net income without increasing cash.

## 5. Review the full statements

Return to the control panel and inspect:

- Income Statement
- Balance Sheet
- Cash Flow

The full Balance Sheet includes:

- accumulated depreciation as a contra-asset deduction
- retained earnings bridge
- current-period earnings
- section totals
- zero balance check

## 6. Review monthly FP&A

Open:

```text
outputs/monthly/year_004/month_001/monthly_fpna_report.md
```

Key items:

- revenue, expenses, and net income
- headcount split
- payroll actual versus forecast
- capacity utilization
- revenue per billable FTE
- payroll as a percentage of revenue
- cash and AR outlook
- management action

## 7. Review controls

Open:

- `EVALUATION_AND_CONTROLS.md`
- `docs/INTEGRITY_REPAIR_DAY687.md`
- `PUBLIC_RELEASE_AUDIT.md`

These explain not only what worked, but what failed and how the system was changed so that the defect class becomes detectable.
