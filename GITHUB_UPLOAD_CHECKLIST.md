# GitHub Upload Checklist

- [ ] Create a new empty GitHub repository.
- [ ] Copy the contents of this showcase folder into the repository.
- [ ] Confirm `.env`, API keys, local virtual environments, archives, and recovery backups are absent.
- [ ] Run `python run_org.py --long-run-status`.
- [ ] Confirm `state_reconciliation_validation_status: passed`.
- [ ] Run `python run_org.py --validate-statement-sync --day 1125`.
- [ ] Open `outputs/daily_dashboard/day_1125/accounting_control_panel.html`.
- [ ] Click Accounts Receivable debit activity and confirm the counterpart journal is visible.
- [ ] Confirm README image renders.
- [ ] Choose whether to add an open-source license. No license is included by default.
- [ ] Suggested first commit: `Publish curated Virtual Law Firm Org case study`
- [ ] Add the repository URL to the fellowship application only after opening it in a logged-out/incognito window.
