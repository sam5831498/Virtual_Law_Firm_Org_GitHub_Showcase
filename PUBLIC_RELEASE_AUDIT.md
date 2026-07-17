# Public Release Audit

## Audit target

Uploaded workspace snapshot:

- current day: 1125
- current fiscal period: Year 4, Month 1
- Years 1–3 locked
- daily dashboard present
- workforce and payroll present

The original archive contained approximately 15,420 entries, including more than 14,000 generated output files. It was functional but not suitable for direct GitHub publication.

## Initial public-release findings

### Passed

- no real API keys detected
- no hard-coded personal Windows user paths detected in reviewed text files
- generated email addresses use synthetic `.test` domains
- canonical validation passed
- policy, workforce, payroll, mapping, dashboard, and statement-sync commands executed
- the Day 1125 HTML dashboard and drilldown structure were present
- all individual files were below GitHub’s 100 MB file limit

### Release blockers found

#### 1. Repository volume and navigation

The raw project contained 1,125 daily output folders and thousands of repeated generated files. A reviewer would struggle to locate the code, decisions, and representative outputs.

**Resolution:** created a curated showcase snapshot containing canonical records, policy/planning layers, selected annual/monthly outputs, the Day 1125 source folder, the complete Day 1125 dashboard, and public-facing documentation.

#### 2. Outdated root README

The README still described an early v0.1 state before later payroll, FP&A, recovery, and dashboard work.

**Resolution:** replaced it with a current public-facing README and linked case-study documentation.

#### 3. Missing packaging files

The archive had no `.gitignore` or dependency file.

**Resolution:** added `.gitignore` and `requirements.txt`.

#### 4. Day 687 canonicalization gap

World state and cumulative outputs included Day 687, but canonical records did not. The difference remained constant from Day 687 through Day 1125:

| Field | Pre-repair difference |
|---|---:|
| Cash | $2,270.30 |
| Accounts Receivable | $1,261.50 |
| Retainer Liability | $403.00 |
| Revenue | $3,971.00 |
| Expenses | $842.20 |
| Net income | $3,128.80 |

The `outputs/mock_run/day_687/` folder existed. Its exact activity matched the difference.

**Resolution:** append-backfilled the existing Day 687 artifacts:

- 41 business events
- 40 source documents
- 26 journal lines
- 4 expense events
- 17 audit events
- 1 agent action

No transaction values were invented. Derived schedules, annual packs, FP&A, and the dashboard were regenerated. A new state-to-canonical reconciliation is now reported by `--long-run-status`.

#### 5. Full Balance Sheet did not visibly balance

The dashboard’s “full” Balance Sheet displayed zero equity lines because the prototype does not post formal closing entries. The existing statement-sync validation did not test presentation-level balance.

**Resolution:** added a derived presentation bridge for retained earnings and current-period earnings, presented accumulated depreciation as a deduction, added totals and a zero balance check, and extended statement-sync validation.

## Final public-snapshot status

- canonical integrity: passed
- policy schedules: passed
- period assignment: passed
- FP&A: passed
- workforce: passed
- payroll engine: passed
- statement mapping: passed
- statement sync: passed
- state reconciliation: passed
- daily dashboard: passed
- dashboard exceptions: 0
- long-run warnings: none
- policy validation: passed with two disclosed non-blocking historical WIP warnings

## Remaining disclosure items

- no open-source license has been selected
- the implementation is monolithic
- the public snapshot is not intended for continued simulation
- synthetic accounting logic is not production assurance
- historical workforce is implicit before Year 4
