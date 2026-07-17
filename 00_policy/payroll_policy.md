# Payroll Policy

- payroll cadence: monthly regular payroll
- accounting basis: accrual-basis expense recognition with simplified same-period cash payment
- benefits assumption: default 18% of salary unless employee-level rate overrides it
- employer payroll tax assumption: default 7.65% of salary unless employee-level rate overrides it
- payment timing: paid on the final day of the simulated FP&A month
- default accounting treatment: Dr Salary Expense, Dr Benefits Expense, Dr Employer Payroll Tax Expense, Cr Cash
- optional future mode: payroll_payable_mode can accrue to Payroll Payable and clear with cash payment
- department and cost center mapping: employee-level department_id and cost_center_id drive expense coding
- partner treatment: partners use an owner-draw proxy salary in this synthetic model so capacity and margin are visible

Payroll source documents, expense events, journal entries, and FP&A schedules
must link by payroll_run_id, employee_id, source_document_id, and
journal_group_id.
