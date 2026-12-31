"""Summarize actual audit CSVs without assuming a skipped/failed check means zero."""
import argparse
import collections
import csv
from pathlib import Path


def counts(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        read = csv.DictReader(stream, delimiter=";")
        required = {"square", "x", "y", "z", "kind", "object", "detail", "weight"}
        if not read.fieldnames or not required.issubset(read.fieldnames):
            raise ValueError(f"{path}: invalid audit header")
        rows = list(read)
        for row in rows:
            if not row["kind"] or any(row[k] is None for k in required):
                raise ValueError(f"{path}: invalid audit row")
            for key in ("x", "y", "z"):
                float(row[key])
            int(row["weight"])
        return collections.Counter(r["kind"] for r in rows)


def compare(before_path, after_path):
    before, after = counts(before_path), counts(after_path)
    kinds = sorted(before.keys() | after.keys())
    lines = ["# BASDORF Technical 2.0.2 — audit comparison", "",
             "Generated from the archived 2.0.1 audit and current CI audit; does not certify Unity runtime or graphics.", "",
             "| Category | 2.0.1 | Current | Change |", "|---|---:|---:|---:|"]
    for k in kinds:
        lines.append(f"| {k} | {before[k]} | {after[k]} | {after[k]-before[k]:+d} |")
    b, a = sum(before.values()), sum(after.values())
    lines += [f"| **Total** | **{b}** | **{a}** | **{a-b:+d}** |", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    report = compare(args.before, args.after)
    if args.out:
        args.out.write_text(report, encoding="utf-8")
    print(report)
