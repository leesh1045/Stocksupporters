"""Evaluate pre-registered directional forecasts with supplied observations."""
import argparse
import csv
import json
import math
from collections import defaultdict
from datetime import date
from pathlib import Path


def evaluate(rows, as_of):
    scores = defaultdict(lambda: {"evaluated": 0, "correct": 0, "pending": 0})
    seen = set()
    for row in rows:
        key = row["id"]
        if not key or key in seen:
            raise ValueError("Forecast id must be nonempty and unique")
        seen.add(key)
        issued, target = date.fromisoformat(row["issued_date"]), date.fromisoformat(row["target_date"])
        if target <= issued:
            raise ValueError(f"{key}: target must follow issued date")
        if row["direction"] not in {"up", "down", "flat"}:
            raise ValueError(f"{key}: invalid direction")
        threshold = float(row["flat_threshold_pct"])
        baseline = float(row["baseline"])
        if not math.isfinite(threshold) or threshold < 0 or not math.isfinite(baseline) or baseline <= 0:
            raise ValueError(f"{key}: invalid baseline or threshold")
        score = scores[row["agent"]]
        if target > as_of or not row["observed"] or row["observed_date"] != row["target_date"]:
            score["pending"] += 1
            continue
        observed = float(row["observed"])
        if not math.isfinite(observed) or observed <= 0 or not row["source_url"]:
            raise ValueError(f"{key}: invalid observation or missing source")
        change = (observed / baseline - 1) * 100
        actual = "flat" if abs(change) <= threshold + 1e-9 else ("up" if change > 0 else "down")
        score["evaluated"] += 1
        score["correct"] += actual == row["direction"]
    for score in scores.values():
        score["accuracy"] = score["correct"] / score["evaluated"] if score["evaluated"] else None
    return dict(scores)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--as-of", required=True, type=date.fromisoformat, help="KST evaluation date, YYYY-MM-DD")
    args = parser.parse_args()
    with args.csv_path.open(newline="", encoding="utf-8") as handle:
        print(json.dumps(evaluate(csv.DictReader(handle), args.as_of), ensure_ascii=False, indent=2))
