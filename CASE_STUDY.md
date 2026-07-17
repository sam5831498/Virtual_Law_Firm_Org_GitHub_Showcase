# Case Study: From Synthetic Transactions to an Observable Finance Organization

## Problem

Most automation prototypes demonstrate a task: produce a report, answer a question, or move data between systems. They rarely demonstrate what happens after the first successful run:

- Where does accounting truth live?
- How are historical records protected?
- What happens when a run is interrupted?
- Can a non-technical operator understand why a number changed?
- Can the system distinguish an advisory recommendation from an authorized posting?
- Can someone else operate the system after the builder leaves?

Virtual Law Firm Org uses a synthetic boutique law firm to explore those questions.

## Initial approach

The project began as a deterministic daily simulation. Each virtual day generated intake, matters, time entries, invoices, cash receipts, retainers, expenses, a trial balance, and simple management summaries.

That was enough to prove activity flow, but not enough to represent an organization. The first version had several structural weaknesses:

- reports and records were not clearly separated
- year boundaries and accounting periods were simplistic
- FP&A existed mostly as summary totals
- workforce capacity was implicit
- dashboards exposed numbers without sufficient explanation
- interrupted execution could leave derived layers out of sync

## Architecture that emerged

The system evolved into six distinct layers:

1. **Policy** — accounting, revenue, retainer, AR, depreciation, inventory, and payroll rules.
2. **World state** — the current simulated operating state.
3. **Canonical records** — business events, source documents, journal entries, audit events, workforce, payroll, WIP, retainers, assets, and expenses.
4. **Planning** — budgets, forecasts, assumptions, owners, and variance thresholds.
5. **Derived reporting** — annual packs, monthly FP&A, cash/AR schedules, and management views.
6. **Observability** — a daily HTML control panel that maps transactions to GL accounts and financial statements.

## Selected design decisions

### Canonical records before presentation

The dashboard is not the ledger. Monthly reports are not the ledger. Optional LLM advisory output is not the ledger.

Canonical CSV records remain the source of truth, while every dashboard and report is regenerated from those records.

### Advisory AI cannot post

The project supports provider-neutral advisory modes, but those modes are read-only. Journal generation and canonical writes remain deterministic and policy-controlled.

### A GL account is a “drawer”

The human interface treats each GL account as a drawer with:

- beginning balance
- debit activity
- credit activity
- account-specific increase/decrease meaning
- ending balance
- transaction count
- links to the underlying entries

This metaphor made accounting movement easier to inspect without hiding debit and credit.

### Drilldowns show both sides without double-counting

When a reviewer clicks Accounts Receivable debit activity, the selected total remains the AR debit total. The page separately shows the counterpart credit line and the complete journal group.

This preserves accounting accuracy while making double entry legible.

### Locked years and recovery controls

Fiscal years can be locked. Long-running simulations execute through checkpoints. Recovery tooling backs up derived layers, rebuilds them from canonical records, and requires validation before continuing.

## A real integrity failure found during public-release review

A prior Ctrl+C interruption occurred around Day 687. Recovery restored the run sufficiently to continue, but the public-release audit later found a fixed difference between world state and canonical balances from Day 687 onward.

The cause was precise: the `day_687` generated folder existed and world state included it, but canonicalization for that day had never completed.

The repair did not invent or recalculate transactions. It append-backfilled the already-existing Day 687 artifacts:

- 41 business events
- 40 source documents
- 26 journal lines
- 4 expense events
- 17 audit events
- 1 canonicalization action

Afterward, world state, canonical journals, AR aging, retainer subledger, expenses, and the dashboard reconciled. A new state-to-canonical validation was added to long-run status so the same class of defect cannot remain invisible.

See [docs/INTEGRITY_REPAIR_DAY687.md](docs/INTEGRITY_REPAIR_DAY687.md).

## Outcome

At the Day 1125 showcase checkpoint, the system can:

- simulate operational activity
- preserve canonical source records
- generate balanced double-entry journals
- maintain policy-controlled subledgers
- produce monthly and annual planning/reporting views
- post employee-level payroll actuals
- connect workforce capacity to revenue support
- show all mapped GL accounts
- synchronize three financial-statement views
- trace an account total to journal lines and source records
- flag exceptions and validate recovery state

## Why this matters

The project is not primarily about a virtual law firm. It is a prototype for deploying AI-enabled systems into organizations where reliability, explanation, and handoff matter as much as task completion.

The central lesson was that automation becomes organizational only when it has:

- explicit truth
- boundaries
- controls
- failure recovery
- human-readable observability
- documentation for the next operator
