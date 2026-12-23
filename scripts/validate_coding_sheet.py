#!/usr/bin/env python3
"""Validate coded primary-study CSV against config/coding_schema.yaml (stdlib-only)."""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _yaml_lite import load_yaml_file  # noqa: E402


def validate_coding_csv(csv_path: Path, schema_path: Path) -> tuple[list[str], int]:
    schema = load_yaml_file(schema_path)
    required_cols = schema["required_columns"]
    col_rules = schema["columns"]
    unique_key = schema.get("unique_key", "effect_id")

    errors: list[str] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            return ["[HEADER] CSV file has no header row."], 0
        missing = [c for c in required_cols if c not in reader.fieldnames]
        if missing:
            errors.append(f"[HEADER] Missing required column(s): {missing}")
            return errors, 0

        seen_keys: set[str] = set()
        row_count = 0
        for line_num, row in enumerate(reader, start=2):
            row_count += 1
            uk = (row.get(unique_key) or "").strip()
            if uk:
                if uk in seen_keys:
                    errors.append(f"[DUPLICATE] Line {line_num}: duplicate {unique_key}={uk!r}")
                seen_keys.add(uk)

            for col_name, rule in col_rules.items():
                val = (row.get(col_name) or "").strip()
                if rule.get("required") and val == "":
                    errors.append(f"[REQUIRED] Line {line_num}: {col_name} is empty")
                    continue
                if val == "":
                    continue

                ctype = rule.get("type", "string")
                if ctype == "string":
                    pat = rule.get("pattern")
                    if pat and not re.match(pat, val):
                        errors.append(f"[PATTERN] Line {line_num}: {col_name}={val!r} does not match {pat}")
                elif ctype == "enum":
                    allowed = rule.get("allowed", [])
                    if val not in allowed:
                        errors.append(f"[ENUM] Line {line_num}: {col_name}={val!r} not in {allowed}")
                elif ctype == "integer":
                    try:
                        iv = int(val)
                    except ValueError:
                        errors.append(f"[TYPE] Line {line_num}: {col_name}={val!r} is not an integer")
                        continue
                    if "min" in rule and iv < int(rule["min"]):
                        errors.append(f"[RANGE] Line {line_num}: {col_name}={iv} < min {rule['min']}")
                    if "max" in rule and iv > int(rule["max"]):
                        errors.append(f"[RANGE] Line {line_num}: {col_name}={iv} > max {rule['max']}")
                elif ctype == "float":
                    try:
                        fv = float(val)
                    except ValueError:
                        errors.append(f"[TYPE] Line {line_num}: {col_name}={val!r} is not a float")
                        continue
                    if "min_exclusive" in rule and fv <= float(rule["min_exclusive"]):
                        errors.append(f"[RANGE] Line {line_num}: {col_name}={fv} <= {rule['min_exclusive']}")
                    if "max_exclusive" in rule and fv >= float(rule["max_exclusive"]):
                        errors.append(f"[RANGE] Line {line_num}: {col_name}={fv} >= {rule['max_exclusive']}")

    return errors, row_count


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate primary study coding CSV against YAML schema.")
    parser.add_argument("--input", required=True, help="Path to coded studies CSV.")
    parser.add_argument("--schema", default="config/coding_schema.yaml")
    args = parser.parse_args()

    errors, row_count = validate_coding_csv(Path(args.input), Path(args.schema))
    if errors:
        print(f"[FAIL] {len(errors)} validation error(s) in {args.input}:")
        for e in errors[:50]:
            print("  -", e)
        return 1
    if row_count == 0:
        print(f"[PASS] Header valid (0 data rows — template ready): {args.input}")
    else:
        print(f"[PASS] Validated {row_count} coded row(s) with 0 errors: {args.input}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
