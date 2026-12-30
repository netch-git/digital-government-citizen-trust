"""Unit tests for notebooks, prompts, schemas, metadata toggles, audit gates, and DOI verifier."""

from __future__ import annotations

import ast
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import apply_metadata  # noqa: E402
import audit_manuscript  # noqa: E402
import validate_coding_sheet  # noqa: E402
import verify_bib_dois  # noqa: E402
import verify_manuscript_numbers  # noqa: E402


EXPECTED_NOTEBOOKS = [
    "00_all_in_one_pipeline.ipynb",
    "01_macro_open_data_pipeline.ipynb",
    "02_literature_search_and_screening.ipynb",
    "03_meta_analysis_3level_r.ipynb",
    "04_oecd_panel_validation_r.ipynb",
    "05_manuscript_audit_and_build.ipynb",
]


def _strip_colab_magics(src: str) -> str:
    lines = []
    for line in src.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("!", "%")):
            indent = line[: len(line) - len(stripped)]
            lines.append(f"{indent}pass  # magic")
        else:
            lines.append(line)
    return "\n".join(lines)


class TestPipelineAndAuditGates(unittest.TestCase):
    def test_required_deliverables_exist_and_nonempty(self) -> None:
        files = [
            ".env.example",
            "config/coding_schema.yaml",
            "config/manuscript_metadata.yaml",
            "config/style_audit_rules.yaml",
            "docs/data_provenance_log.md",
            "protocol/osf_preregistration_prisma_p.md",
            "literature/coding_sheet_template.csv",
            "prompts/00_hybrid_workflow_guide.md",
            "prompts/01_deep_research_literature_and_theory.md",
            "prompts/02_database_search_strings.md",
            "prompts/03_screening_and_coding_prompts.md",
            "prompts/04_manuscript_and_submission_prompts.md",
            "src/01_build_macro_master.py",
            "src/01_build_open_panel_master.py",
            "src/02_meta_analysis.R",
            "src/03_oecd_panel.R",
            "src/04_global_open_panel.R",
            "scripts/verify_manuscript_numbers.py",
            "manuscript/highlights_giq.md",
            "manuscript/cover_letter_giq.md",
            "docs/osf_registration_guide.md",
        ]
        for rel in files:
            p = REPO_ROOT / rel
            with self.subTest(file=rel):
                self.assertTrue(p.is_file(), f"Missing: {rel}")
                self.assertGreater(p.stat().st_size, 100, f"Too small: {rel}")

    def test_src_python_syntax_valid(self) -> None:
        for rel in ("src/01_build_macro_master.py", "src/01_build_open_panel_master.py"):
            with self.subTest(script=rel):
                py_src = (REPO_ROOT / rel).read_text(encoding="utf-8")
                ast.parse(py_src, filename=rel)

    def test_notebooks_valid_nbformat4_badges_and_rules(self) -> None:
        for name in EXPECTED_NOTEBOOKS:
            path = REPO_ROOT / "notebooks" / name
            with self.subTest(notebook=name):
                self.assertTrue(path.is_file(), f"Missing notebook: {name}")
                raw = path.read_text(encoding="utf-8")
                nb = json.loads(raw)
                self.assertEqual(nb.get("nbformat"), 4)
                self.assertIsInstance(nb.get("cells"), list)
                self.assertGreater(len(nb["cells"]), 0)

                # Must include Open in Colab badge pointing to this repo
                self.assertIn(
                    f"https://colab.research.google.com/github/netch-git/digital-government-citizen-trust/blob/main/notebooks/{name}",
                    raw,
                )
                # No hardcoded OpenAlex key literal
                self.assertIsNone(re.search(r"OPENALEX_API_KEY\s*=\s*['\"][A-Za-z0-9]{10,}['\"]", raw))

                # Python code cells must parse cleanly after stripping !/% magics
                if nb["metadata"]["kernelspec"]["name"] == "python3":
                    for idx, cell in enumerate(nb["cells"]):
                        if cell["cell_type"] == "code":
                            src = "".join(cell["source"])
                            ast.parse(_strip_colab_magics(src), filename=f"{name}#cell{idx}")

        # OpenAlex notebooks must use filter=/select= and NOT top-level search=
        for oa_nb in ("00_all_in_one_pipeline.ipynb", "02_literature_search_and_screening.ipynb"):
            nb_text = (REPO_ROOT / "notebooks" / oa_nb).read_text(encoding="utf-8")
            self.assertIn("FILTER_STR", nb_text)
            self.assertIn("SELECT_FIELDS", nb_text)
            self.assertNotIn("'search':", nb_text)
            self.assertNotIn('"search":', nb_text)
            self.assertNotIn("?search=", nb_text)

    def test_audit_manuscript_passes_template_and_flags_violations(self) -> None:
        rules = REPO_ROOT / "config/style_audit_rules.yaml"
        meta = REPO_ROOT / "config/manuscript_metadata.yaml"
        issues = audit_manuscript.audit_manuscript(
            REPO_ROOT / "manuscript/manuscript.qmd",
            rules,
            meta,
            mode="blind",
            journal="giq",
            check_outputs=True,
            bib_path=REPO_ROOT / "manuscript/references.bib",
        )
        self.assertEqual(issues, [], f"Unexpected issues on manuscript: {issues}")

        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.qmd"
            long_abs = " ".join(["trust"] * 220)
            bad.write_text(
                f"""---
title: "Digital Trust: A Two-Part Title"
author:
  - name: "Koichi Yamane"
abstract: |
  {long_abs}
---

# Intro

Moreover, we argue this groundbreaking paper will delve into the nuanced landscape [@Nonexistent_2099]. It offers valuable insights and practical implications. TBD.
""",
                encoding="utf-8",
            )
            bad_issues = audit_manuscript.audit_manuscript(
                bad,
                rules,
                meta,
                mode="blind",
                journal="pmr",
                bib_path=REPO_ROOT / "manuscript/references.bib",
            )
            tags = {i.split("]", 1)[0] for i in bad_issues}
            self.assertIn("[PLACEHOLDER", tags)
            self.assertIn("[TITLE_STRUCTURE", tags)
            self.assertIn("[AI_CLICHE", tags)
            self.assertIn("[FOCAL_AI_MARKER", tags)
            self.assertIn("[CLICHE_IMPLICATION", tags)
            self.assertIn("[AI_TELL", tags)
            self.assertIn("[FIRST_PERSON_PLURAL", tags)
            self.assertIn("[EXAGGERATION", tags)
            self.assertIn("[ABSTRACT_LENGTH", tags)
            self.assertIn("[BLIND_PII", tags)
            self.assertIn("[UNVERIFIED_CITATION", tags)

    def test_verify_manuscript_numbers_and_highlights(self) -> None:
        issues, stats = verify_manuscript_numbers.verify_all()
        self.assertEqual(issues, [], f"Numeric/highlights mismatch: {issues}")
        self.assertGreaterEqual(stats.get("table1", 0), 25)
        self.assertEqual(stats.get("highlights_bullets", 0), 5)

    def test_apply_metadata_toggles_blind_and_camera_ready(self) -> None:
        meta = REPO_ROOT / "config/manuscript_metadata.yaml"
        with tempfile.TemporaryDirectory() as td:
            doc = Path(td) / "ms.qmd"
            doc.write_text((REPO_ROOT / "manuscript/manuscript.qmd").read_text(encoding="utf-8"), encoding="utf-8")

            apply_metadata.apply_metadata(doc, meta, "camera-ready")
            txt_cr = doc.read_text(encoding="utf-8")
            self.assertIn("Koichi Yamane", txt_cr)
            self.assertIn("0009-0007-8227-5727", txt_cr)

            apply_metadata.apply_metadata(doc, meta, "blind")
            txt_bl = doc.read_text(encoding="utf-8")
            self.assertNotIn("Koichi", txt_bl)
            self.assertNotIn("Yamane", txt_bl)
            self.assertNotIn("0009-0007-8227-5727", txt_bl)

    def test_validate_coding_sheet_template_and_rows(self) -> None:
        schema = REPO_ROOT / "config/coding_schema.yaml"
        errs, count = validate_coding_sheet.validate_coding_csv(
            REPO_ROOT / "literature/coding_sheet_template.csv", schema
        )
        self.assertEqual(errs, [])
        self.assertEqual(count, 0)

        header = (REPO_ROOT / "literature/coding_sheet_template.csv").read_text(encoding="utf-8").strip()
        with tempfile.TemporaryDirectory() as td:
            good_csv = Path(td) / "good.csv"
            good_csv.write_text(
                header
                + "\n"
                + "S001,S001_E01,Welch et al. (2005),10.1093/jopart/mui021,2005,peer_reviewed,"
                "United States,USA,2001,reported,806,r,0.29,,,service_quality,web_portal,"
                "central,institutional_trust,cross_sectional,A,ok\n",
                encoding="utf-8",
            )
            g_errs, g_cnt = validate_coding_sheet.validate_coding_csv(good_csv, schema)
            self.assertEqual(g_errs, [])
            self.assertEqual(g_cnt, 1)

            bad_csv = Path(td) / "bad.csv"
            bad_csv.write_text(
                header
                + "\n"
                + "S001,S001_E01,Bad (2020),bad_doi,2020,invalid_pub,"
                "Japan,jp,2018,reported,2,r,1.2,,,service_quality,web_portal,"
                "central,institutional_trust,cross_sectional,A,bad\n",
                encoding="utf-8",
            )
            b_errs, _ = validate_coding_sheet.validate_coding_csv(bad_csv, schema)
            self.assertGreaterEqual(len(b_errs), 4)

    def test_verify_bib_dois_offline_syntax(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            good_bib = Path(td) / "good.bib"
            good_bib.write_text(
                """@article{welch2005linking,
  author = {Welch, Eric W. and Hinnant, Charles C. and Moon, M. Jae},
  year = {2005},
  doi = {10.1093/jopart/mui021}
}
""",
                encoding="utf-8",
            )
            self.assertEqual(verify_bib_dois.verify_bib(good_bib, offline_syntax_only=True), [])

            bad_bib = Path(td) / "bad.bib"
            bad_bib.write_text(
                """@article{missingdoi2020,
  author = {Doe, Jane},
  year = {2020}
}
""",
                encoding="utf-8",
            )
            errs = verify_bib_dois.verify_bib(bad_bib, offline_syntax_only=True)
            self.assertEqual(len(errs), 1)
            self.assertIn("[MISSING_DOI]", errs[0])


if __name__ == "__main__":
    unittest.main()
