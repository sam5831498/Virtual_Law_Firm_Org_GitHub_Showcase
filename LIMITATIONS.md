# Limitations

## Prototype, not production software

This project is a research and portfolio prototype. It is not an ERP, general-ledger product, payroll provider, legal practice-management platform, or production accounting system.

## Synthetic operating model

All business activity is deterministic synthetic data. The model does not claim to reproduce real client behavior, matter complexity, realization, staffing economics, collection timing, or legal risk.

## Accounting scope

The selected rules are intentionally simplified.

Current limitations include:

- no tax accounting
- no real trust-account compliance
- simplified cash-flow classification
- limited AP and accrual functionality
- same-period cash-paid payroll by default
- no formal bank reconciliation
- no allowance for doubtful accounts
- no real payroll withholding or employee tax
- no formal year-end closing journals posted to equity

For statement presentation, retained earnings and current-period earnings are derived from income-statement balances and clearly labeled as a bridge.

## Historical workforce

Years 1–3 generated activity before the explicit baseline workforce was seeded. Those years contain implicit labor capacity. Explicit workforce and recurring payroll begin in Year 4.

## Monolithic implementation

`run_org.py` is intentionally self-contained but is large. The current public snapshot contains roughly 13,000 lines in one module. A production-oriented next step would separate:

- simulation
- canonical records
- accounting policy
- FP&A
- payroll/workforce
- recovery
- dashboard generation
- CLI

The monolith makes the full workflow easy to inspect in one place, but it is not the desired long-term code organization.

## Storage and interface

- CSV/JSON/Markdown are used instead of a database.
- The dashboard is static local HTML.
- There is no authentication, authorization, concurrent editing, or multi-user workflow.
- There is no API or external-system integration in the showcase path.
- Optional LLM calls are advisory-only and depend on user-provided configuration.

## Public snapshot boundary

The public repository omits the full set of 1,125 daily output folders. It is intended for review, validation, and dashboard regeneration, not for safely continuing the long-run simulation.

## Validation boundary

Passing validations demonstrates internal consistency under the prototype’s rules. It does not establish external accounting, legal, tax, security, or operational assurance.
