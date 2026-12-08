"""Summarize predictions and employment proxy labels by demographic group."""

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def summarize(rows):
    counts = {}
    for line, row in enumerate(rows, 2):
        group = row["Gender"]
        decision = row["Decision"]
        label = row["Employed"]
        if not group or decision not in ("0", "1") or label not in ("0", "1"):
            raise ValueError(f"row {line}: expected a group and binary Decision and Employed values")
        counts.setdefault(group, Counter())[decision, label] += 1

    result = []
    for group, count in sorted(counts.items()):
        tn, fp, fn, tp = (count[key] for key in (("0", "0"), ("1", "0"), ("0", "1"), ("1", "1")))
        sample_count = tn + fp + fn + tp
        result.append({
            "gender": group,
            "samples": sample_count,
            "predicted_positive": tp + fp,
            "employment_positive": tp + fn,
            "selection_rate": ratio(tp + fp, sample_count),
            "false_positive_rate": ratio(fp, fp + tn),
            "false_negative_rate": ratio(fn, fn + tp),
            "positive_predictive_value": ratio(tp, tp + fp),
        })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path)
    args = parser.parse_args()
    with args.predictions.open(encoding="utf-8", newline="") as handle:
        rows = csv.DictReader(handle)
        if not {"Gender", "Decision", "Employed"}.issubset(rows.fieldnames or ()):
            parser.error("CSV must carry Gender, Decision and Employed on each row")
        try:
            summary = summarize(rows)
        except ValueError as error:
            parser.error(str(error))
    if not summary:
        parser.error("CSV has no data rows")
    writer = csv.DictWriter(sys.stdout, fieldnames=summary[0].keys())
    writer.writeheader()
    writer.writerows(summary)


if __name__ == "__main__":
    main()
