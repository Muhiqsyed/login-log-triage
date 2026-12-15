# Login Log Triage

A small, AI-assisted Python portfolio demo for reviewing saved authentication outcomes. It runs offline on synthetic data, uses only the standard library, and never connects to a service. Don't put real account names, passwords, or production logs in a public repository.

## Run on Windows (PowerShell)

Open this project folder in VS Code and use its terminal. With Python 3.10 or newer:

```powershell
py triage.py sample_log.csv
py triage.py sample_log.csv --threshold 4 --json
py -m unittest -v
```

Use `python` instead of `py` if that's the command on your computer. The default run counts six valid rows: two successes and four failures. It skips record 8 because its timestamp is invalid and flags `demo-ami` for review at the default threshold of three. The higher threshold suppresses this flag.

## How it works

1. Read CSV columns `timestamp,account,outcome`. Timestamps require a timezone; outcomes are `success` or `failure`.
2. Keep totals and count failed records per account. Bad records are reported separately.
3. Review accounts that meet the chosen threshold, highest count first. JSON output can be used in another report.

This is a per-file rule, not a time-window detector, trained model, or proof of compromise. Normal mistakes can cause alerts, and repeated records count more than once.

## Explain it in an interview

“I can show how the tool validates and counts the records, then flags accounts for manual review. Changing the threshold trades off fewer alerts against potentially missing patterns. I'd add time windows and deduplication next.” Use that description after running the demo and tracing one row yourself; credit AI assistance and cite only your own changes as your work.
