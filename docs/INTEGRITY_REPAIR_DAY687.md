# Day 687 Integrity Repair

## What happened

A prior long-running simulation was interrupted with Ctrl+C near Day 687.

Recovery tooling was later used successfully, and the simulation continued to Day 1125. During public-release audit, however, a cross-layer comparison found that world state and canonical journals differed by a constant amount from Day 687 onward.

## How the defect was located

The audit compared each daily FP&A ending balance with canonical journal balances through the same day.

The first mismatch occurred at Day 687 and remained fixed afterward.

The difference matched the Day 687 trial balance exactly:

| Account | Day 687 activity |
|---|---:|
| Cash | +$2,270.30 |
| Accounts Receivable | +$1,261.50 |
| Retainer Liability | +$403.00 |
| Legal Service Revenue | +$3,971.00 |
| Operating Expense | +$842.20 |
| Net income | +$3,128.80 |

`outputs/mock_run/day_687/` existed, but `ACT-687-CANONICALIZE` and all Day 687 canonical journal lines were absent.

## Repair principle

The repair did not recalculate the day or introduce replacement estimates.

It used the existing Day 687 synthetic artifacts and the project’s canonicalization function to append missing records idempotently.

Appended:

- 41 business events
- 40 source documents
- 26 journal entries
- 4 expense events
- 17 audit events
- 1 agent action

## Post-repair checks

After rebuilding derived schedules and regenerating current views:

- world-state Cash ties to canonical Cash
- world-state AR ties to canonical AR
- world-state retainer liability ties to canonical liability
- world-state revenue ties to canonical revenue
- world-state expenses tie to canonical expenses
- world-state net income ties to canonical net income
- AR aging ties
- retainer subledger ties
- expense events tie
- payroll ties
- dashboard and statement sync pass

## Control added

`--long-run-status` now reports:

```text
state_reconciliation_validation_status: passed
```

It compares current world-state financial fields directly with canonical journals and adds a warning if any field differs.

## Lesson

A validation suite can still have blind spots when each layer is checked internally but the layers are not reconciled to one another.

The durable fix was not only backfilling Day 687. It was adding a cross-layer control that detects the defect class.
