#!/usr/bin/env python3
"""Verify exact numerical consistency between manuscript tables/highlights and audited_outputs CSVs."""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _yaml_lite import load_yaml_file  # noqa: E402
from audit_manuscript import (  # noqa: E402
    CLICHE_IMPLICATION_REGEXES,
    FOCAL_STEM_PATTERNS,
    FIRST_PERSON_PLURAL_RE,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _parse_num(cell: str) -> float | None:
    s = cell.strip()
    if not s or s.upper() in ("NA", "—", "-", "–"):
        return None
    s = s.replace(",", "").replace("−", "-").replace("*", "").replace("†", "").replace("%", "")
    # Strip surrounding brackets/parens if any
    m = re.search(r"[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?", s, flags=re.IGNORECASE)
    if not m:
        return None
    try:
        return float(m.group(0))
    except ValueError:
        return None


def _parse_p_val(cell: str) -> tuple[str, float | None]:
    s = cell.strip().replace("−", "-").replace("*", "").strip()
    if not s or s.upper() in ("NA", "—", "-"):
        return ("na", None)
    if s.startswith("<"):
        v = _parse_num(s[1:])
        return ("lt", v)
    return ("eq", _parse_num(s))


def _extract_markdown_tables(text: str) -> dict[str, list[list[str]]]:
    """Extract markdown tables keyed by nearest preceding Table caption or anchor marker."""
    lines = text.splitlines()
    tables: dict[str, list[list[str]]] = {}
    i = 0
    last_label = ""
    while i < len(lines):
        ln = lines[i].strip()
        m_cap = re.match(r"^(?:<!--\s*table:\s*([A-Za-z0-9_.-]+)\s*-->|\*\*Table\s+([0-9S]+))", ln)
        if m_cap:
            last_label = m_cap.group(1) or f"Table_{m_cap.group(2)}"
        if ln.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            rows: list[list[str]] = []
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                if j != i + 1:
                    raw_cells = lines[j].strip().strip("|").split("|")
                    rows.append([c.strip() for c in raw_cells])
                j += 1
            if last_label:
                tables[last_label] = rows
            i = j
            continue
        i += 1
    return tables


def _verify_reg_table(
    label: str,
    md_rows: list[list[str]] | None,
    csv_path: Path,
    issues: list[str],
    est_tol: float = 0.015,
    se_tol: float = 0.015,
) -> int:
    if md_rows is None:
        issues.append(f"[MISSING_TABLE] Markdown table marker '{label}' not found in manuscript.")
        return 0
    csv_rows = _load_csv_rows(csv_path)
    lookup: dict[tuple[str, str], dict[str, str]] = {}
    for r in csv_rows:
        lookup[(r["model"].strip(), r["term"].strip())] = r

    checked = 0
    # Expect columns: Model | Term | Estimate | SE | p | 95% CI | n | R2
    # Header is md_rows[0]; data rows start at md_rows[1]
    for row in md_rows[1:]:
        if len(row) < 7:
            issues.append(f"[TABLE_FORMAT] {label}: expected >= 7 columns, got {len(row)}: {row}")
            continue
        model = row[0].strip("` ")
        term = row[1].strip("` ")
        key = (model, term)
        if key not in lookup:
            issues.append(f"[UNKNOWN_ROW] {label}: ({model}, {term}) not found in {csv_path.name}")
            continue
        ref = lookup[key]
        # Estimate
        md_est = _parse_num(row[2])
        ref_est = _parse_num(ref["estimate"])
        if md_est is not None and ref_est is not None and abs(md_est - ref_est) > est_tol:
            issues.append(f"[NUM_MISMATCH] {label} ({model}, {term}) estimate: manuscript={md_est} vs csv={ref_est:.4f}")
        # SE
        md_se = _parse_num(row[3])
        ref_se = _parse_num(ref["std_error"])
        if md_se is not None and ref_se is not None and abs(md_se - ref_se) > se_tol:
            issues.append(f"[NUM_MISMATCH] {label} ({model}, {term}) std_error: manuscript={md_se} vs csv={ref_se:.4f}")
        # p-value
        p_kind, md_p = _parse_p_val(row[4])
        ref_p = _parse_num(ref["p_value"])
        if p_kind == "lt" and md_p is not None and ref_p is not None:
            if not (ref_p < md_p):
                issues.append(f"[NUM_MISMATCH] {label} ({model}, {term}) p_value: manuscript=<{md_p} vs csv={ref_p:.6g}")
        elif p_kind == "eq" and md_p is not None and ref_p is not None:
            if abs(md_p - ref_p) > 0.0015:
                issues.append(f"[NUM_MISMATCH] {label} ({model}, {term}) p_value: manuscript={md_p} vs csv={ref_p:.6g}")
        # 95% CI
        ci_nums = re.findall(r"[-+]?\d+(?:\.\d+)?", row[5].replace(",", "").replace("−", "-"))
        ref_lb = _parse_num(ref["ci_lb"])
        ref_ub = _parse_num(ref["ci_ub"])
        if len(ci_nums) >= 2 and ref_lb is not None and ref_ub is not None:
            md_lb, md_ub = float(ci_nums[0]), float(ci_nums[1])
            if abs(md_lb - ref_lb) > est_tol or abs(md_ub - ref_ub) > est_tol:
                issues.append(
                    f"[NUM_MISMATCH] {label} ({model}, {term}) 95% CI: "
                    f"manuscript=[{md_lb}, {md_ub}] vs csv=[{ref_lb:.3f}, {ref_ub:.3f}]"
                )
        # n_obs (exact int)
        md_n = _parse_num(row[6])
        ref_n = _parse_num(ref["n_obs"])
        if md_n is not None and ref_n is not None and int(round(md_n)) != int(round(ref_n)):
            issues.append(f"[NUM_MISMATCH] {label} ({model}, {term}) n_obs: manuscript={int(md_n)} vs csv={int(ref_n)}")
        # Optional R2 (column 7)
        if len(row) >= 8:
            md_r2 = _parse_num(row[7])
            ref_r2 = _parse_num(ref["r2_within"])
            if md_r2 is not None and ref_r2 is not None and abs(md_r2 - ref_r2) > 0.0015:
                issues.append(f"[NUM_MISMATCH] {label} ({model}, {term}) r2: manuscript={md_r2} vs csv={ref_r2:.4f}")
        checked += 1
    return checked


def _verify_coverage_table(
    md_rows: list[list[str]] | None,
    csv_path: Path,
    issues: list[str],
) -> int:
    if md_rows is None:
        issues.append("[MISSING_TABLE] Markdown table marker 'coverage' not found in manuscript.")
        return 0
    csv_rows = _load_csv_rows(csv_path)
    lookup = {(r["dataset"].strip(), r["variable"].strip()): r for r in csv_rows}
    checked = 0
    # Expect: Dataset | Variable | n_obs | n_countries | Years | Source
    for row in md_rows[1:]:
        if len(row) < 5:
            issues.append(f"[TABLE_FORMAT] coverage: expected >= 5 columns, got {len(row)}: {row}")
            continue
        ds = row[0].strip("` ")
        var = row[1].strip("` ")
        key = (ds, var)
        if key not in lookup:
            issues.append(f"[UNKNOWN_ROW] coverage: ({ds}, {var}) not found in {csv_path.name}")
            continue
        ref = lookup[key]
        md_n = _parse_num(row[2])
        md_c = _parse_num(row[3])
        ref_n = int(float(ref["n_obs"]))
        ref_c = int(float(ref["n_countries"]))
        if md_n is None or int(round(md_n)) != ref_n:
            issues.append(f"[NUM_MISMATCH] coverage ({ds}, {var}) n_obs: manuscript={row[2]} vs csv={ref_n}")
        if md_c is None or int(round(md_c)) != ref_c:
            issues.append(f"[NUM_MISMATCH] coverage ({ds}, {var}) n_countries: manuscript={row[3]} vs csv={ref_c}")
        checked += 1
    return checked


def _verify_highlights(highlights_path: Path, rules_path: Path, metadata_path: Path, issues: list[str]) -> int:
    if not highlights_path.is_file():
        issues.append(f"[MISSING_HIGHLIGHTS] File not found: {highlights_path}")
        return 0
    rules = load_yaml_file(rules_path)
    meta = load_yaml_file(metadata_path)
    max_chars = int(rules.get("highlights_max_chars", {}).get("giq", 85))
    text = highlights_path.read_text(encoding="utf-8")
    bullets = [ln[2:].strip() for ln in text.splitlines() if ln.strip().startswith("- ")]
    if not (3 <= len(bullets) <= 5):
        issues.append(f"[HIGHLIGHTS_COUNT] Found {len(bullets)} bullets in {highlights_path.name} (GIQ requires 3-5)")
    for idx, b in enumerate(bullets, 1):
        if len(b) > max_chars:
            issues.append(f"[HIGHLIGHTS_LENGTH] Bullet {idx} has {len(b)} chars (max {max_chars}): {b!r}")
        if FIRST_PERSON_PLURAL_RE.search(b):
            issues.append(f"[HIGHLIGHTS_STYLE] Bullet {idx} contains we/our/ours: {b!r}")
        for stem, pat in FOCAL_STEM_PATTERNS.items():
            if re.search(pat, b, flags=re.IGNORECASE):
                issues.append(f"[HIGHLIGHTS_AI_MARKER] Bullet {idx} contains {stem!r}: {b!r}")
        for name, pat in CLICHE_IMPLICATION_REGEXES.items():
            if re.search(pat, b, flags=re.IGNORECASE):
                issues.append(f"[HIGHLIGHTS_CLICHE] Bullet {idx} contains {name!r}: {b!r}")
    low = text.lower()
    for pat in meta.get("pii_patterns", []):
        if pat.lower() in low:
            issues.append(f"[HIGHLIGHTS_PII] Blind PII leaked in {highlights_path.name}: {pat!r}")
    return len(bullets)


def verify_all(
    manuscript_path: Path = REPO_ROOT / "manuscript/manuscript.qmd",
    tables_dir: Path = REPO_ROOT / "audited_outputs/tables",
    highlights_path: Path = REPO_ROOT / "manuscript/highlights_giq.md",
    rules_path: Path = REPO_ROOT / "config/style_audit_rules.yaml",
    metadata_path: Path = REPO_ROOT / "config/manuscript_metadata.yaml",
) -> tuple[list[str], dict[str, int]]:
    issues: list[str] = []
    md_text = manuscript_path.read_text(encoding="utf-8")
    md_tables = _extract_markdown_tables(md_text)

    stats: dict[str, int] = {}
    stats["coverage_rows"] = _verify_coverage_table(
        md_tables.get("coverage"), tables_dir / "table_s1_open_panel_coverage.csv", issues
    )
    reg_specs = [
        ("table1", "table1_track1_twfe_main.csv"),
        ("table2", "table2_track1_robustness.csv"),
        ("table3", "table3_track2a_oecd_levels.csv"),
        ("table4", "table4_track2b_eurostat_channels.csv"),
        ("table5", "table5_track3_global_107.csv"),
    ]
    for label, fname in reg_specs:
        stats[label] = _verify_reg_table(label, md_tables.get(label), tables_dir / fname, issues)

    stats["highlights_bullets"] = _verify_highlights(highlights_path, rules_path, metadata_path, issues)
    return issues, stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify manuscript numerical consistency against audited CSVs.")
    parser.add_argument("--manuscript", default=str(REPO_ROOT / "manuscript/manuscript.qmd"))
    parser.add_argument("--tables-dir", default=str(REPO_ROOT / "audited_outputs/tables"))
    parser.add_argument("--highlights", default=str(REPO_ROOT / "manuscript/highlights_giq.md"))
    parser.add_argument("--rules", default=str(REPO_ROOT / "config/style_audit_rules.yaml"))
    parser.add_argument("--metadata", default=str(REPO_ROOT / "config/manuscript_metadata.yaml"))
    args = parser.parse_args()

    issues, stats = verify_all(
        Path(args.manuscript),
        Path(args.tables_dir),
        Path(args.highlights),
        Path(args.rules),
        Path(args.metadata),
    )
    if issues:
        print(f"[FAIL] {len(issues)} numeric/highlights consistency issue(s) found:")
        for it in issues:
            print("  -", it)
        return 1
    total_rows = sum(v for k, v in stats.items() if k != "highlights_bullets")
    print(f"[PASS] Numeric consistency verified: {total_rows} table rows matched CSV ground truth | {stats}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
