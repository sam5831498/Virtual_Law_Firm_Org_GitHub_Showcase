# Command Reference

## Recommended read-only showcase commands

```bash
python run_org.py --long-run-status
python run_org.py --validate-canonical
python run_org.py --validate-policy
python run_org.py --validate-fiscal-calendar
python run_org.py --validate-fpna --year 4
python run_org.py --validate-monthly-fpna --year 4
python run_org.py --validate-workforce
python run_org.py --validate-payroll-engine
python run_org.py --validate-statement-mapping
python run_org.py --validate-daily-dashboard --day 1125
python run_org.py --validate-statement-sync --day 1125
```

## Regenerate the showcase dashboard

```bash
python run_org.py --generate-daily-dashboard --latest
```

## Regenerate Year 4 Month 1 FP&A

```bash
python run_org.py --generate-forecast --year 4
python run_org.py --budget-vs-actual --year 4
python run_org.py --generate-monthly-fpna --year 4 --month 1
```

## Public snapshot warning

Do not run checkpoint, reset, rollback, backfill, or long-run mutation commands in the curated public snapshot. The full daily history is intentionally omitted.
