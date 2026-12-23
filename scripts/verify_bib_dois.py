#!/usr/bin/env python3
"""Verify BibTeX entries have valid DOIs and (optionally) confirm existence via Crossref/OpenAlex."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ENTRY_RE = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,(.*?)(?=\n@|\Z)", re.DOTALL)
DOI_FIELD_RE = re.compile(r"\bdoi\s*=\s*[\{\"]([^\}\"]+)[\}\"]", re.IGNORECASE)
DOI_SYNTAX_RE = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Za-z0-9]+$")


def normalize_doi(raw: str) -> str:
    d = raw.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if d.lower().startswith(prefix):
            d = d[len(prefix) :].strip()
    return d


def parse_bib_entries(bib_text: str) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    for match in ENTRY_RE.finditer(bib_text):
        key = match.group(1).strip()
        body = match.group(2)
        m_doi = DOI_FIELD_RE.search(body)
        doi = normalize_doi(m_doi.group(1)) if m_doi else ""
        entries.append((key, doi))
    return entries


def check_doi_online(doi: str, timeout: int = 15) -> tuple[bool, str]:
    encoded = urllib.parse.quote(doi, safe="")
    headers = {"User-Agent": "digital-government-citizen-trust/1.0"}
    mailto = os.environ.get("CROSSREF_MAILTO", "").strip()
    if mailto:
        headers["User-Agent"] += f" (mailto:{mailto})"

    # Primary check: Crossref
    cr_url = f"https://api.crossref.org/works/{encoded}"
    req = urllib.request.Request(cr_url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                return True, "crossref"
    except urllib.error.HTTPError as e:
        if e.code != 404:
            pass
    except Exception:
        pass

    # Secondary check: OpenAlex
    oa_params = {}
    oa_key = os.environ.get("OPENALEX_API_KEY", "").strip()
    if oa_key:
        oa_params["api_key"] = oa_key
    oa_url = f"https://api.openalex.org/works/https://doi.org/{encoded}"
    if oa_params:
        oa_url += "?" + urllib.parse.urlencode(oa_params)
    req2 = urllib.request.Request(oa_url, headers=headers)
    try:
        with urllib.request.urlopen(req2, timeout=timeout) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                if data.get("id"):
                    return True, "openalex"
    except Exception as exc:
        return False, f"unverified ({exc})"
    return False, "not_found"


def verify_bib(bib_path: Path, offline_syntax_only: bool = False) -> list[str]:
    text = bib_path.read_text(encoding="utf-8")
    entries = parse_bib_entries(text)
    if not entries:
        return [f"[EMPTY] No BibTeX entries parsed from {bib_path}"]

    errors: list[str] = []
    for key, doi in entries:
        if not doi:
            errors.append(f"[MISSING_DOI] Entry @{key} has no DOI field.")
            continue
        if not DOI_SYNTAX_RE.match(doi):
            errors.append(f"[INVALID_DOI] Entry @{key} has invalid DOI syntax: {doi!r}")
            continue
        if not offline_syntax_only:
            ok, source = check_doi_online(doi)
            if not ok:
                errors.append(f"[UNVERIFIED_DOI] Entry @{key} ({doi}): {source}")
            else:
                print(f"  [OK] @{key} -> {doi} ({source})")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify BibTeX DOI syntax and live Crossref/OpenAlex existence.")
    parser.add_argument("--bib", default="manuscript/references.bib")
    parser.add_argument("--offline-syntax-only", action="store_true")
    args = parser.parse_args()

    bib_path = Path(args.bib)
    if not bib_path.is_file():
        print(f"[FAIL] BibTeX file not found: {bib_path}")
        return 1

    errors = verify_bib(bib_path, offline_syntax_only=args.offline_syntax_only)
    if errors:
        print(f"[FAIL] {len(errors)} BibTeX DOI error(s):")
        for e in errors:
            print("  -", e)
        return 1
    mode_lbl = "offline syntax" if args.offline_syntax_only else "live API"
    print(f"[PASS] All BibTeX DOIs passed ({mode_lbl}): {bib_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
