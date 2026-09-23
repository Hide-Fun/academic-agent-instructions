# CSV value verification

Paths to scripts below are relative to the skill directory.


Compare original rows against the consolidated output after removing only the newly added metadata columns. Validate column meanings and order, total row counts, duplicate multiplicities, and each source-to-metadata assignment. Every consolidated row must belong to a declared source or condition.

Use `scripts/compare_csv_consolidation.py` for exact CSV-string comparison when helpful. The aggregate comparison verifies the complete row multiset:

```bash
python /path/to/consolidate-csv-outputs/scripts/compare_csv_consolidation.py \
  --combined results/all_thresholds.csv \
  --inputs saved-results/threshold_0.01.csv saved-results/threshold_0.05.csv \
  --ignore-columns threshold
```

When metadata identifies each input, also use a manifest to verify its assignment:

```json
{
  "comparisons": [
    {
      "combined": "results/all_thresholds.csv",
      "ignore_columns": ["threshold"],
      "inputs": [
        {"path": "saved-results/threshold_0.01.csv", "filters": {"threshold": "0.01"}},
        {"path": "saved-results/threshold_0.05.csv", "filters": {"threshold": "0.05"}}
      ]
    }
  ]
}
```

```bash
python /path/to/consolidate-csv-outputs/scripts/compare_csv_consolidation.py \
  --manifest consolidation-check.json
```

Aggregate equality alone cannot prove metadata assignment, and filtered comparisons alone do not rule out rows outside all declared filters. Check both coverage and assignment before reporting that values are preserved. The helper compares exact cell strings and does not decide whether units, grain, or denominators are compatible.
