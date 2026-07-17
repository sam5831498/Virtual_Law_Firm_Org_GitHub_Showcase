# Daily Accounting Control Panel

- day: 1125
- fiscal_year: year_004
- month_number: 1
- generated_at: 2026-07-17T16:43:30Z
- validation_status: passed

## Today Summary

- business events count: 14
- source documents count: 14
- journal groups posted: 14
- journal lines posted: 54
- total debits: $129,973.09
- total credits: $129,973.09
- balanced status: True
- exception count: 0

## GL Drawers Changed Today

| Account | Beginning | Debit | Credit | Net Change | Ending | Statement Line | Transactions |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| Accounts Receivable | $1,283,739.00 | $3,128.50 | $1,867.25 | $1,261.25 | $1,285,000.25 | Accounts Receivable | 7 |
| Benefits Expense | $0.00 | $17,505.00 | $0.00 | $17,505.00 | $17,505.00 | Benefits Expense | 9 |
| Cash | $2,068,425.92 | $2,867.25 | $123,067.34 | $-120,200.09 | $1,948,225.83 | Cash | 9 |
| Employer Payroll Tax Expense | $0.00 | $7,439.63 | $0.00 | $7,439.63 | $7,439.63 | Employer Payroll Tax Expense | 9 |
| Legal Service Revenue | $4,122,048.50 | $0.00 | $4,038.50 | $4,038.50 | $4,126,087.00 | Legal Service Revenue | 5 |
| Operating Expense | $1,043,224.58 | $872.71 | $0.00 | $872.71 | $1,044,097.29 | Operating Expense | 4 |
| Retainer Liability | $290,141.00 | $910.00 | $1,000.00 | $90.00 | $290,231.00 | Retainer Liability | 2 |
| Salary Expense | $0.00 | $97,250.00 | $0.00 | $97,250.00 | $97,250.00 | Salary Expense | 9 |

## Financial Statement Impact

### Income Statement

- revenue movement: $4,038.50
- expense movement: $123,067.34
- net income movement: $-119,028.84

### Balance Sheet

- cash movement: $-120,200.09
- AR movement: $1,261.25
- fixed asset movement: see gl_drawer_summary.csv.
- liability movement: see statement_impact_by_journal_group.csv.
- equity/current earnings movement: see financial_statement_snapshot.csv.

### Cash Flow

- operating cash flow: $-120,200.09
- investing cash flow: $0.00
- financing cash flow: $0.00

## Top Transactions

| Journal Group | Description | Debits | Credits | Lines |
| --- | --- | ---: | ---: | --- |
| JG-PAYROLL-Y004-M001 | Monthly salary for Synthetic Senior Associate (PAYRUN-Y004-M001) | $122,194.63 | $122,194.63 | Benefits Expense|Cash|Employer Payroll Tax Expense|Salary Expense |
| JG-1125-001 | Retainer received from CL-1125-005 | $1,000.00 | $1,000.00 | Cash|Retainer Liability |
| JG-1125-004 | Draft invoice INV-1125-003 | $945.00 | $945.00 | Accounts Receivable|Legal Service Revenue |
| JG-1125-006 | Retainer applied to INV-1125-005 | $910.00 | $910.00 | Legal Service Revenue|Retainer Liability |
| JG-1125-005 | Draft invoice INV-1125-004 | $895.00 | $895.00 | Accounts Receivable|Legal Service Revenue |
| JG-1125-009 | Cash received for INV-1125-004 | $895.00 | $895.00 | Accounts Receivable|Cash |
| JG-1125-002 | Draft invoice INV-1125-001 | $656.00 | $656.00 | Accounts Receivable|Legal Service Revenue |
| JG-1125-007 | Cash received for INV-1125-001 | $656.00 | $656.00 | Accounts Receivable|Cash |
| JG-1125-003 | Draft invoice INV-1125-002 | $632.50 | $632.50 | Accounts Receivable|Legal Service Revenue |
| JG-1125-012 | Professional insurance accrual | $328.19 | $328.19 | Cash|Operating Expense |

## Exceptions / Warnings

- info: no_exceptions - No blocking accounting dashboard exceptions detected.

## Drilldown Files

- gl_drawer_summary.csv
- journal_group_summary.csv
- transaction_drilldown.csv
- statement_impact_by_journal_group.csv
- income_statement_snapshot.csv
- balance_sheet_snapshot.csv
- cash_flow_snapshot.csv
- journal_account_explorer.csv
- full_income_statement.csv
- full_balance_sheet.csv
- full_cash_flow.csv
