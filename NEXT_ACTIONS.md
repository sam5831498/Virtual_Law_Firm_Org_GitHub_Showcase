# Next Actions

## Immediate public-release priorities

1. Upload this curated snapshot rather than the raw 15,000-file workspace.
2. Open the repository in an incognito window and verify the README path.
3. Replace or add one corrected full-dashboard screenshot from the local Day 1125 HTML if time permits.
4. Add the GitHub URL to the fellowship application.
5. Do not continue the simulation before submission.

## Highest-value future engineering work

### 1. WIP-to-invoice reconciliation bridge

Explicitly classify the difference between:

- billed time from WIP
- retainers applied
- fixed-fee components
- reimbursable expenses
- write-ups / write-downs
- total invoice value

This would remove the two current non-blocking policy warnings.

### 2. Monthly close cockpit

Add:

- close checklist
- account reconciliations
- reviewer sign-off
- AR/retainer/payroll tie-outs
- blocking versus non-blocking exceptions
- retained-earnings bridge review

### 3. Modularize the monolith

Split `run_org.py` into bounded modules with tests.

### 4. Interactive local application

Move the static HTML experience into a local web app while preserving canonical read-only boundaries.

### 5. Database migration

Move canonical storage to SQLite or another transactional store without losing append-oriented history and traceability.
