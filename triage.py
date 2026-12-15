"""Summarize local authentication records without contacting any service."""
import argparse
from collections import Counter
import csv
from datetime import datetime
import json
from pathlib import Path

FIELDS = {"timestamp", "account", "outcome"}

def analyze(path, threshold=3):
    if threshold < 1:
        raise ValueError("Threshold must be at least 1.")
    counts = Counter()
    failures = Counter()
    rows = []
    with Path(path).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if set(reader.fieldnames or []) != FIELDS or len(reader.fieldnames) != 3:
            raise ValueError("Expected CSV headers: timestamp,account,outcome")
        for row in reader:
            try:
                if None in row or any(v is None for v in row.values()):
                    raise ValueError
                account = row["account"].strip()
                outcome = row["outcome"].strip().lower()
                stamp = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
                if not account or not account.isprintable() or outcome not in {"success", "failure"} or stamp.utcoffset() is None:
                    raise ValueError
            except ValueError:
                rows.append(reader.line_num)
                continue
            counts[outcome] += 1
            if outcome == "failure":
                failures[account] += 1
    ranked = sorted(failures.items(), key=lambda item: (-item[1], item[0]))
    return {
        "valid_rows": sum(counts.values()),
        "successes": counts["success"],
        "failures": counts["failure"],
        "invalid_rows": rows,
        "review_threshold": threshold,
        "review_flags": [{"account": account, "failures": n}
                         for account, n in ranked if n >= threshold],
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--threshold", type=int, default=3)
    parser.add_argument("--json", action="store_true", help="Print machine-readable results.")
    args = parser.parse_args()
    try:
        report = analyze(args.csv_file, args.threshold)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    if args.json:
        print(json.dumps(report, indent=2))
        return
    print(f"Reviewed {report['valid_rows']} valid rows: {report['successes']} successful, {report['failures']} failed.")
    if report["invalid_rows"]:
        print("Skipped invalid records ending on lines:", ", ".join(map(str, report["invalid_rows"])))
    print(f"Review flags (at least {args.threshold} failures in this file):")
    for flag in report["review_flags"]:
        print(f"  {flag['account']}: {flag['failures']} failures")
    if not report["review_flags"]:
        print("  None")
    print("A review flag is a prompt to investigate, not proof of compromise.")

if __name__ == "__main__":
    main()
