#!/usr/bin/env python3
"""Audit manuscript for style, AI rhetoric tells, placeholders, abstract length, PII, citations, and output links."""

from __future__ import annotations

import argparse
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _yaml_lite import load_yaml_file  # noqa: E402

COPULA_PATTERNS = re.compile(
    r"\b(is a|is an|is the|are a|are the|was a|was the|were the|serves as|stands as|represents a|is characterized by)\b",
    re.IGNORECASE,
)
AUDITED_REF_RE = re.compile(r"(?:\.\./)?audited_outputs/[A-Za-z0-9_./-]+")
TWO_PART_TITLE_RE = re.compile(r"[:\u2014\u2013]|\s-\s")
FIRST_PERSON_PLURAL_RE = re.compile(r"\b(?:we|our|ours)\b", re.IGNORECASE)
CITATION_KEY_RE = re.compile(r"(?<![A-Za-z0-9._-])@([A-Za-z][A-Za-z0-9_:-]*)")
QUARTO_XREF_PREFIXES = ("fig-", "tbl-", "sec-", "eq-", "lst-", "thm-", "lem-", "cor-", "prp-", "cnj-", "def-", "exm-", "exr-")

# Exact inflection regexes aligned with ai-rhetoric-vs-substance/config/lexicons.yaml
FOCAL_STEM_PATTERNS: dict[str, str] = {
    "delve": r"\bdelv(?:e|es|ed|ing)\b",
    "underscore": r"\bunderscor(?:e|es|ed|ing)\b",
    "meticulous": r"\bmeticulous(?:ly)?\b",
    "intricate": r"\bintricat(?:e|ely)\b|\bintricac(?:y|ies)\b",
    "pivotal": r"\bpivotal(?:ly)?\b",
    "tapestry": r"\btapestr(?:y|ies)\b",
    "realm": r"\brealms?\b",
    "testament": r"\btestaments?\b",
    "showcase": r"\bshowcas(?:e|es|ed|ing)\b",
    "commendable": r"\bcommendabl(?:e|y)\b",
    "crucial": r"\bcrucial(?:ly)?\b",
    "boast": r"\bboast(?:s|ed|ing)?\b",
}

CLICHE_IMPLICATION_REGEXES: dict[str, str] = {
    "theoretical_and_practical_implications": r"\btheoretical\s+and\s+practical\s+implications?\b",
    "managerial_implications": r"\bmanagerial\s+implications?\b",
    "practical_implications": r"\bpractical\s+implications?\b",
    "bridges_the_gap": r"\bbridg(?:e|es|ed|ing)\s+(?:the|this)\s+(?:research\s+|literature\s+|knowledge\s+)?gap\b",
    "sheds_new_light_on": r"\bshed(?:s|ding)?\s+(?:new\s+|fresh\s+)?light\s+on\b",
    "valuable_insights": r"\bvaluable\s+insights?\b",
    "actionable_insights": r"\bactionable\s+insights?\b",
    "pave_the_way": r"\bpav(?:e|es|ed|ing)\s+the\s+way\b",
}


def split_frontmatter(text: str) -> tuple[str, str]:
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            return text[4:end], text[end + 4 :]
    return "", text


def extract_title(frontmatter: str) -> str:
    m = re.search(r'^title:\s*["\']?(.+?)["\']?\s*$', frontmatter, re.MULTILINE)
    if not m:
        return ""
    val = m.group(1).strip()
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        val = val[1:-1]
    return val.strip()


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


def strip_markdown_noise_for_prose(text: str) -> str:
    """Remove image embeds, markdown links URLs, Pandoc cite keys, and table separator rows."""
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[[^\]]*\]\((?:https?://|\.\./)[^)]*\)", " ", text)
    text = re.sub(r"\[@[^\]]*\]", " ", text)
    text = re.sub(r":::[^\n]*", " ", text)
    text = re.sub(r"^\s*\|[\s:\-|]+\|\s*$", " ", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\|.*\|\s*$", " ", text, flags=re.MULTILINE)
    return text


def parse_bib_dois(bib_path: Path) -> dict[str, str]:
    """Return mapping of BibTeX key -> DOI string (empty string if missing)."""
    raw = bib_path.read_text(encoding="utf-8")
    out: dict[str, str] = {}
    for m in re.finditer(r"@\w+\{([^,\s]+)\s*,(.*?)(?=\n@\w+\{|\Z)", raw, flags=re.DOTALL):
        key = m.group(1).strip()
        body = m.group(2)
        doi_m = re.search(r"\bdoi\s*=\s*[\{\"]([^}\"]+)[\}\"]", body, flags=re.IGNORECASE)
        out[key] = doi_m.group(1).strip() if doi_m else ""
    return out


def extract_citations(text: str) -> list[str]:
    keys: set[str] = set()
    for m in CITATION_KEY_RE.finditer(text):
        key = m.group(1)
        if key.lower().startswith(QUARTO_XREF_PREFIXES):
            continue
        keys.add(key)
    return sorted(keys)


def compute_metrics(
    manuscript_path: Path,
    bib_path: Path | None = None,
) -> dict[str, object]:
    raw_text = manuscript_path.read_text(encoding="utf-8")
    frontmatter, body_raw = split_frontmatter(raw_text)
    body = strip_comments_and_code(body_raw)
    abstract_text = extract_abstract(frontmatter)
    prose_body = strip_markdown_noise_for_prose(body)
    full_prose = (abstract_text + " " + prose_body).strip()
    words = re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", full_prose)
    sents = [s.strip() for s in re.split(r"[.!?]+", prose_body) if len(s.strip().split()) >= 4]
    copula_hits = sum(1 for s in sents if COPULA_PATTERNS.search(s))
    copula_ratio = (copula_hits / len(sents)) if sents else 0.0
    sent_lens = [len(s.split()) for s in sents]
    mean_len = statistics.mean(sent_lens) if sent_lens else 0.0
    sd_len = statistics.stdev(sent_lens) if len(sent_lens) > 1 else 0.0
    cites = extract_citations(abstract_text + "\n" + body)
    return {
        "abstract_words": len(abstract_text.split()),
        "prose_words": len(words),
        "copula_hits": copula_hits,
        "sentence_count": len(sents),
        "copula_ratio": copula_ratio,
        "sent_len_mean": mean_len,
        "sent_len_sd": sd_len,
        "unique_citations": len(cites),
        "has_bib": bib_path is not None and bib_path.is_file(),
    }


def audit_manuscript(
    manuscript_path: Path,
    rules_path: Path,
    metadata_path: Path,
    mode: str = "blind",
    journal: str = "giq",
    check_outputs: bool = False,
    bib_path: Path | None = None,
) -> list[str]:
    issues: list[str] = []
    raw_text = manuscript_path.read_text(encoding="utf-8")
    rules = load_yaml_file(rules_path)
    meta = load_yaml_file(metadata_path)

    frontmatter, body_raw = split_frontmatter(raw_text)
    body = strip_comments_and_code(body_raw)
    abstract_text = extract_abstract(frontmatter)
    title_text = extract_title(frontmatter)
    full_visible = frontmatter + "\n" + body
    full_lower = full_visible.lower()
    prose_body = strip_markdown_noise_for_prose(body)
    prose_with_abstract = (abstract_text + "\n" + prose_body).strip()
    prose_lower = prose_with_abstract.lower()

    # 1. Forbidden placeholders
    for ph in rules.get("forbidden_placeholders", []):
        if ph.lower() in full_lower:
            issues.append(f"[PLACEHOLDER] Found forbidden placeholder: {ph!r}")

    # 2. Title structure check (no two-part colon/dash titles)
    if rules.get("forbid_two_part_title", False) and title_text:
        if TWO_PART_TITLE_RE.search(title_text):
            issues.append(f"[TITLE_STRUCTURE] Two-part colon/dash title discouraged: {title_text!r}")

    # 3. AI cliché phrases (legacy rule set)
    for phrase in rules.get("ai_cliche_phrases", []):
        if re.search(r"\b" + re.escape(phrase) + r"\b", full_lower):
            issues.append(f"[AI_CLICHE] Found discouraged phrase: {phrase!r}")

    # 4. Exaggeration words
    for word in rules.get("exaggeration_words", []):
        if re.search(r"\b" + re.escape(word) + r"\b", full_lower):
            issues.append(f"[EXAGGERATION] Found exaggerated term: {word!r}")

    # 5. Gen-1 focal AI markers (ai-rhetoric-vs-substance)
    for stem in rules.get("focal_ai_markers", []):
        pat = FOCAL_STEM_PATTERNS.get(str(stem).lower(), r"\b" + re.escape(str(stem)) + r"\b")
        hits = re.findall(pat, prose_with_abstract, flags=re.IGNORECASE)
        if hits:
            issues.append(f"[FOCAL_AI_MARKER] Found {len(hits)} hit(s) for {stem!r}: {sorted(set(h.lower() for h in hits))}")

    # 6. Cliché implication markers (ai-rhetoric-vs-substance)
    matched_implications: set[str] = set()
    for name, pat in CLICHE_IMPLICATION_REGEXES.items():
        hits = re.findall(pat, prose_with_abstract, flags=re.IGNORECASE)
        if hits:
            matched_implications.add(name)
            issues.append(f"[CLICHE_IMPLICATION] Found {len(hits)} hit(s) for {name!r}")
    for phrase in rules.get("cliche_implication_markers", []):
        if re.search(r"\b" + re.escape(phrase) + r"\b", prose_lower):
            norm = phrase.lower().replace(" ", "_")
            if not any(norm in m or m in norm for m in matched_implications):
                issues.append(f"[CLICHE_IMPLICATION] Found phrase: {phrase!r}")

    # 7. Hidden AI syntactic/lexical tells (ai-rhetoric-vs-substance)
    for tell in rules.get("banned_ai_tells", []):
        hits = re.findall(r"\b" + re.escape(tell) + r"\b", prose_lower)
        if hits:
            issues.append(f"[AI_TELL] Found {len(hits)} hit(s) for {tell!r}")

    # 8. First-person plural prohibition (single-author impersonal voice)
    if rules.get("forbid_first_person_plural", False):
        fpp_text = prose_with_abstract.replace("Our World in Data", "OWID")
        fpp_hits = FIRST_PERSON_PLURAL_RE.findall(fpp_text)
        if fpp_hits:
            issues.append(f"[FIRST_PERSON_PLURAL] Found {len(fpp_hits)} hit(s) of we/our/ours in single-author prose")

    # 9. Copula sentence ratio
    sentences = [s.strip() for s in re.split(r"[.!?]+", prose_body) if len(s.strip().split()) >= 4]
    max_ratio = float(rules.get("max_copula_sentence_ratio", 0.45))
    if sentences:
        copula_hits = sum(1 for s in sentences if COPULA_PATTERNS.search(s))
        ratio = copula_hits / len(sentences)
        if ratio > max_ratio:
            issues.append(f"[COPULA_RATIO] {copula_hits}/{len(sentences)} ({ratio:.2f}) exceeds max {max_ratio:.2f}")

    # 10. Abstract word count
    abstract_words = len(abstract_text.split())
    limits = rules.get("abstract_word_limits", {})
    word_limit = int(limits.get(journal.lower(), limits.get("default", 250)))
    if abstract_words > word_limit:
        issues.append(f"[ABSTRACT_LENGTH] Abstract has {abstract_words} words (limit for {journal.upper()}: {word_limit})")
    body_word_count = len(re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", prose_body))
    min_abs = int(rules.get("abstract_word_min_full_manuscript", 150))
    if journal.lower() == "giq" and body_word_count >= 1000 and abstract_words < min_abs:
        issues.append(f"[ABSTRACT_LENGTH] Full GIQ manuscript abstract has {abstract_words} words (minimum: {min_abs})")

    # 11. Double-blind PII check
    if mode == "blind":
        for pat in meta.get("pii_patterns", []):
            if pat.lower() in full_lower:
                issues.append(f"[BLIND_PII] Identifying pattern leaked in blind mode: {pat!r}")

    # 12. Referenced audited_outputs/ file existence
    if check_outputs:
        repo_root = manuscript_path.resolve().parent.parent
        refs = sorted(set(AUDITED_REF_RE.findall(body)))
        for ref in refs:
            clean_ref = ref[3:] if ref.startswith("../") else ref
            if clean_ref.endswith("/"):
                continue
            target = repo_root / clean_ref
            if not target.is_file():
                issues.append(f"[MISSING_OUTPUT] Referenced output file not found: {ref}")

    # 13. Citation verification against references.bib (key existence + non-empty DOI)
    if bib_path is None:
        candidate = manuscript_path.resolve().parent / "references.bib"
        bib_path = candidate if candidate.is_file() else None
    if bib_path is not None and bib_path.is_file():
        bib_dois = parse_bib_dois(bib_path)
        cited_keys = extract_citations(abstract_text + "\n" + body)
        for key in cited_keys:
            if key not in bib_dois:
                issues.append(f"[UNVERIFIED_CITATION] Key @{key} not found in {bib_path.name}")
            elif not bib_dois[key]:
                issues.append(f"[UNVERIFIED_CITATION] Key @{key} in {bib_path.name} is missing a DOI")

    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit manuscript style, AI tells, citations, blind PII, and output links.")
    parser.add_argument("--manuscript", default="manuscript/manuscript.qmd")
    parser.add_argument("--rules", default="config/style_audit_rules.yaml")
    parser.add_argument("--metadata", default="config/manuscript_metadata.yaml")
    parser.add_argument("--bib", default=None)
    parser.add_argument("--mode", choices=["blind", "camera-ready"], default="blind")
    parser.add_argument("--journal", choices=["giq", "pmr", "itp"], default="giq")
    parser.add_argument("--check-outputs", action="store_true")
    args = parser.parse_args()

    ms_path = Path(args.manuscript)
    bib_path = Path(args.bib) if args.bib else None
    issues = audit_manuscript(
        manuscript_path=ms_path,
        rules_path=Path(args.rules),
        metadata_path=Path(args.metadata),
        mode=args.mode,
        journal=args.journal,
        check_outputs=args.check_outputs,
        bib_path=bib_path,
    )
    if issues:
        print(f"[FAIL] {len(issues)} audit issue(s) found:")
        for item in issues:
            print("  -", item)
        return 1
    m = compute_metrics(ms_path, bib_path or (ms_path.resolve().parent / "references.bib"))
    print(
        f"[PASS] Manuscript passed audit (mode={args.mode}, journal={args.journal.upper()}). "
        f"Abstract={m['abstract_words']} words | Prose={m['prose_words']} words | "
        f"Copula={m['copula_hits']}/{m['sentence_count']} ({m['copula_ratio']:.2f}) | "
        f"Citations={m['unique_citations']} verified | "
        f"SentLen mean={m['sent_len_mean']:.1f}, SD={m['sent_len_sd']:.1f}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
