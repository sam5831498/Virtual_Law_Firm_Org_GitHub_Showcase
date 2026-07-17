# Operating Model

## Mission

Build a local AI-native finance and accounting operating-system prototype using a synthetic law firm as the test environment.

## Principles

- canonical first
- append-oriented history
- policy-controlled accounting
- reports are derived views
- locked years are protected
- advisory AI cannot own accounting truth
- every number should be drillable
- each statement line should trace to GL and source records
- cross-layer reconciliations matter as much as internal validations

## Operating flow

```text
business event
-> source document
-> journal group
-> GL account drawer
-> financial-statement line
-> FP&A view
-> daily control panel
-> transaction drilldown
```

## Human review flow

A reviewer should be able to start from a management number and move backward:

```text
reported number
-> statement line
-> GL account
-> debit / credit activity
-> full journal group
-> source document
-> business event
```

## AI boundary

Optional LLM providers may:

- summarize
- identify risks
- propose operating questions
- draft advisory memos

They may not:

- create canonical history
- post journal entries
- rewrite locked years
- silently change accounting policy
