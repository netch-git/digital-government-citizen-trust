#!/usr/bin/env python3
"""Audit manuscript for placeholders, AI clichés, exaggeration, copula bias, abstract length, PII, and output links."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _yaml_lite import load_yaml_file  # noqa: E402

COPULA_PATTERNS = re.compile(
    r"\b(is a|is an|is the|are a|are the|was a|was the|were the|serves as|stands as|represents a|is characterized by)\b",
    re.IGNORECASE,
)
AUDITED_REF_RE = re.compile(r"audited_outputs/[A-Za-z0-9_./-]+")


def split_frontmatter(text: str) -> tuple[str, str]:
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            return text[4:end], text[end + 4 :]
    return "", text


def extract_abstract(frontmatter: str) -> str:
    m = re.search(r"^abstract:\s*\|?\s*\n((?:[ \t]+.*\n?)*)", frontmatter, re.MULTILINE)
    if m:
        lines = [ln.strip() for ln in m.group(1).splitlines() if ln.strip()]
        return " ".join(lines)
    m2 = re.search(r"^abstract:\s*[\"']?(.+?)[\"']?\s*$", frontmatter, re.MULTILINE)
    return m2.group(1).strip() if m2 else ""


def strip_comments_and_code(body: str) -> str:
    body = re.sub(r"<!--.*?-->", " ", body, flags=re.DOTALL)
    body = re.sub(r"```.*?```", " ", body, flags=re.DOTALL)
    return body


def audit_manuscript(
    manuscript_path: Path,
    rules_path: Path,
    metadata_path: Path,
    mode: str = "blind",
    journal: str = "giq",
    check_outputs: bool = False,
) -> list[str]:
    issues: list[str] = []
    raw_text = manuscript_path.read_text(encoding="utf-8")
    rules = load_yaml_file(rules_path)
    meta = load_yaml_file(metadata_path)

    frontmatter, body_raw = split_frontmatter(raw_text)
    body = strip_comments_and_code(body_raw)
    full_visible = frontmatter + "\n" + body
    full_lower = full_visible.lower()

    # 1. Forbidden placeholders
    for ph in rules.get("forbidden_placeholders", []):
        if ph.lower() in full_lower:
            issues.append(f"[PLACEHOLDER] Found forbidden placeholder: {ph!r}")

    # 2. AI cliché phrases
    for phrase in rules.get("ai_cliche_phrases", []):
        if re.search(r"\b" + re.escape(phrase) + r"\b", full_lower):
            issues.append(f"[AI_CLICHE] Found discouraged phrase: {phrase!r}")

    # 3. Exaggeration words
    for word in rules.get("exaggeration_words", []):
        if re.search(r"\b" + re.escape(word) + r"\b", full_lower):
            issues.append(f"[EXAGGERATION] Found exaggerated term: {word!r}")

    # 4. Copula sentence ratio
    sentences = [s.strip() for s in re.split(r"[.!?]+", body) if len(s.strip().split()) >= 4]
    max_ratio = float(rules.get("max_copula_sentence_ratio", 0.45))
    if sentences:
        copula_hits = sum(1 for s in sentences if COPULA_PATTERNS.search(s))
        ratio = copula_hits / len(sentences)
        if ratio > max_ratio:
            issues.append(f"[COPULA_RATIO] {copula_hits}/{len(sentences)} ({ratio:.2f}) exceeds max {max_ratio:.2f}")

    # 5. Abstract word count
    abstract_text = extract_abstract(frontmatter)
    limits = rules.get("abstract_word_limits", {})
    word_limit = int(limits.get(journal.lower(), limits.get("default", 250)))
    abs_words = len(abstract_text.split())
    if abs_words > word_limit:
        issues.append(f"[ABSTRACT_LENGTH] Abstract has {abs_words} words (limit for {journal.upper()}: {word_limit})")

    # 6. Double-blind PII check
    if mode == "blind":
        for pat in meta.get("pii_patterns", []):
            if pat.lower() in full_lower:
                issues.append(f"[BLIND_PII] Identifying pattern leaked in blind mode: {pat!r}")

    # 7. Referenced audited_outputs/ file existence
    if check_outputs:
        repo_root = manuscript_path.resolve().parent.parent
        refs = sorted(set(AUDITED_REF_RE.findall(body)))
        # Ignore bare directory references ending in '/'
        for ref in refs:
            if ref.endswith("/"):
                continue
            target = repo_root / ref
            if not target.is_file():
                issues.append(f"[MISSING_OUTPUT] Referenced output file not found: {ref}")

    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit manuscript style, placeholders, blind PII, and output links.")
    parser.add_argument("--manuscript", default="manuscript/manuscript.qmd")
    parser.add_argument("--rules", default="config/style_audit_rules.yaml")
    parser.add_argument("--metadata", default="config/manuscript_metadata.yaml")
    parser.add_argument("--mode", choices=["blind", "camera-ready"], default="blind")
    parser.add_argument("--journal", choices=["giq", "pmr", "itp"], default="giq")
    parser.add_argument("--check-outputs", action="store_true")
    args = parser.parse_args()

    issues = audit_manuscript(
        manuscript_path=Path(args.manuscript),
        rules_path=Path(args.rules),
        metadata_path=Path(args.metadata),
        mode=args.mode,
        journal=args.journal,
        check_outputs=args.check_outputs,
    )
    if issues:
        print(f"[FAIL] {len(issues)} audit issue(s) found:")
        for item in issues:
            print("  -", item)
        return 1
    print(f"[PASS] Manuscript passed audit (mode={args.mode}, journal={args.journal.upper()}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
