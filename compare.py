"""Reconstruct the report's seven-checkpoint vaccination score using local CSVs."""
import csv
from collections import defaultdict
import math
from pathlib import Path
import sys

DATES = ("2021-02-01", "2021-03-01", "2021-04-01", "2021-05-01", "2021-07-01", "2021-09-01", "2021-12-01")
WEIGHTS = (5, 4, 3, 2, 1, 1, 1)


def read_rows(path, required):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path}: missing columns {sorted(missing)}")
        yield from reader


def records(vaccine_rows, income_rows):
    income = {}
    for row in income_rows:
        if row["date"] != "2020" or not row["value"]:
            continue
        key = row["iso2c"]
        if key in income:
            raise ValueError(f"Duplicate 2020 GDP for {key}")
        income[key] = float(row["value"])

    covered = defaultdict(dict)
    for row in vaccine_rows:
        place = row["country_region"]
        if place != row["combined_key"] or place in {"World", "Burundi"}:
            continue
        key = row["iso2"]
        day = row["date"]
        if key not in income or day not in DATES:
            continue
        if not math.isfinite(income[key]) or income[key] <= 0:
            raise ValueError(f"{key}: GDP per capita must be positive")
        if day in covered[key]:
            raise ValueError(f"{key}: duplicate checkpoint {day}")
        ratio = float(row["people_fully_vaccinated"]) / float(row["population"])
        if not 0 <= ratio <= 1:
            raise ValueError(f"{key}: invalid fully vaccinated share")
        covered[key][day] = ratio

    scores = {}
    for key, observations in covered.items():
        days = sorted(observations)
        # The report left-pads short histories with zeros. Interior gaps
        # would shift weights, so surface those explicitly.
        if days != list(DATES[-len(days):]):
            raise ValueError(f"{key}: missing intermediate or final checkpoint")
        weighted = sum(observations.get(day, 0) * w for day, w in zip(DATES, WEIGHTS))
        if weighted <= 0:
            raise ValueError(f"{key}: log score requires a positive weighted sum")
        scores[key] = math.log(weighted)

    if len(set(scores.values())) < 2:
        raise ValueError("Need at least two distinct scores for min-max scaling")
    low, high = min(scores.values()), max(scores.values())
    return [(key, income[key], round((score - low) / (high - low), 6))
            for key, score in sorted(scores.items())]


def main(args):
    if len(args) != 2:
        raise SystemExit("Usage: python compare.py vaccines.csv gdp.csv")
    dates = read_rows(args[0], {"country_region", "combined_key", "iso2", "date",
                               "people_fully_vaccinated", "population"})
    income = read_rows(args[1], {"iso2c", "date", "value"})
    result = records(dates, income)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["iso2", "gdp_per_capita_2020", "normalized_score"])
    writer.writerows(result)


if __name__ == "__main__":
    main(sys.argv[1:])
