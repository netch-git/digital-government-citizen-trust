# Hybrid Pre-Submission Workflow Guide (Antigravity USAGE-Saving Mode)

This repository is structured so you can execute **all heavy literature investigation, screening, statistical estimation, and rendering** hands-on using **Deep Research** and **Google Colab** (Python/GPU + R), reserving Antigravity only for targeted final audits or structural edits.

> **Recommended (Single-Run All-in-One)**: To run Phases 2, 3, 5, 6, and 8 in a **single Python 3 Colab runtime** (`Runtime -> Run all`, no Python↔R runtime switching needed), open [`notebooks/00_all_in_one_pipeline.ipynb`](../notebooks/00_all_in_one_pipeline.ipynb):  
> [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/netch-git/digital-government-citizen-trust/blob/main/notebooks/00_all_in_one_pipeline.ipynb)

---

## 1. End-to-End Execution Order & Tool Allocation

| Phase | Deliverable | Where to Run (Zero Antigravity USAGE) | Output Stored In | Gate / Verification |
| :--- | :--- | :--- | :--- | :--- |
| **0. Preregistration** | Freeze PRISMA-P protocol | Review [osf_preregistration_prisma_p.md](../protocol/osf_preregistration_prisma_p.md) → upload to OSF | OSF DOI / View-only link | Freeze before full coding |
| **1. Theory & Prior Reviews** | Theoretical synthesis, prior meta-analyses gap table, 2026 journal rules | **Deep Research** using [01_deep_research_literature_and_theory.md](01_deep_research_literature_and_theory.md) | `notes/` or Google Docs | Every cited paper MUST have a real DOI |
| **2. Macro Open Data** | `macro_country_year_master.parquet/.csv`, `oecd_panel_master.parquet/.csv`, `table_s1` | **Colab (Python)** — [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/netch-git/digital-government-citizen-trust/blob/main/notebooks/01_macro_open_data_pipeline.ipynb) | `data/processed/` (gitignored / Drive), `audited_outputs/tables/` | Update `docs/data_provenance_log.md` |
| **3. Literature Retrieval & PRISMA** | OpenAlex + WoS/Scopus/ProQuest deduplication, PRISMA counts, `fig1_prisma_flow.png`, verified `references.bib` | Manual DB export ([02_database_search_strings.md](02_database_search_strings.md)) + **Colab (Python/GPU)** — [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/netch-git/digital-government-citizen-trust/blob/main/notebooks/02_literature_search_and_screening.ipynb) | `literature/prisma_flow_counts.csv`, `audited_outputs/figures/`, `manuscript/references.bib` | `verify_bib_dois.py` exits `0` |
| **4. Screening & Full-Text Coding** | Double-coded primary study effect sizes | **Deep Research / LLM / Local GPU** using [03_screening_and_coding_prompts.md](03_screening_and_coding_prompts.md) | `literature/coded_studies.csv` (copied from `coding_sheet_template.csv`) | `validate_coding_sheet.py` exits `0` & Cohen's κ ≥ 0.80 |
| **5. 3-Level Meta-Regression (R)** | `table1`–`table4`, `fig2`–`fig4` | **Colab (R kernel)** — [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/netch-git/digital-government-citizen-trust/blob/main/notebooks/03_meta_analysis_3level_r.ipynb) | `audited_outputs/tables/`, `audited_outputs/figures/` | Run `--dry-run-synthetic` first, then real data |
| **6. OECD Panel Triangulation (R)** | `table5`, `table_s2`, `fig5` | **Colab (R kernel)** — [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/netch-git/digital-government-citizen-trust/blob/main/notebooks/04_oecd_panel_validation_r.ipynb) | `audited_outputs/tables/`, `audited_outputs/figures/` | Country-clustered SE verified |
| **7. Drafting & Reviewer-2 Audit** | Draft `manuscript/manuscript.qmd`, Cover Letter, Highlights, CRediT | Copy-paste prompts in [04_manuscript_and_submission_prompts.md](04_manuscript_and_submission_prompts.md) | `manuscript/manuscript.qmd` | Never type numbers by hand; cite `audited_outputs/` |
| **8. Audit Gate & Multi-Format Build** | Blind `.docx`/`.tex`/`.pdf`, Camera-Ready bundle, Submission ZIP | **Colab (Python)** — [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/netch-git/digital-government-citizen-trust/blob/main/notebooks/05_manuscript_audit_and_build.ipynb) | `manuscript/_output/` | All gates green (`unittest`, `validate`, `verify_bib_dois`, `audit_manuscript`) |

---

## 2. Rules to Keep Antigravity USAGE Ultra-Low

1. **Do NOT upload raw PDFs or `data/raw/*` to Antigravity.** Extract candidate numbers locally or in Colab, then inspect only validated CSV summaries (`audited_outputs/tables/*.csv`).
2. **Use Colab Secrets** (key icon in Colab left sidebar) for `OPENALEX_API_KEY` and optional `CROSSREF_MAILTO`. Never paste secrets into notebooks or Git commits.
3. **Sync large/private folders via Google Drive**, not Git:
   - Keep `literature/pdfs/`, `data/raw/`, and `data/processed/` on Google Drive (e.g., `/content/drive/MyDrive/digital-government-citizen-trust/`).
   - Commit **only** lightweight reproducible outputs (`audited_outputs/`, `manuscript/`, `config/`, `scripts/`, `src/`, `notebooks/`, `tests/`).
4. **Call Antigravity only at checkpoints**:
   - After Colab finishes exporting `audited_outputs/`, ask Antigravity (using `Orchestrator` or `Gemini Helium`) only to review discrepancies or polish wording if a gate flags an error.

---

## 3. Pre-Submission Final Checklist

- [ ] OSF preregistration frozen and view-only link prepared for blind review.
- [ ] `docs/data_provenance_log.md` filled with actual retrieval dates and SHA-256 checksums.
- [ ] `python3 -m unittest discover -s tests -v` passes 100%.
- [ ] `python3 scripts/validate_coding_sheet.py --input literature/coded_studies.csv` passes with zero errors.
- [ ] `python3 scripts/verify_bib_dois.py --bib manuscript/references.bib` confirms 100% live DOIs.
- [ ] `python3 scripts/audit_manuscript.py --manuscript manuscript/manuscript.qmd --mode blind --journal giq --check-outputs` exits `0` (adjust `--journal pmr` or `--journal itp` if changing target).
- [ ] Double-blind `.docx` / `.pdf` manually checked for PDF metadata / author names / GitHub URL leakage.
- [ ] Submission ZIP assembled via Notebook 05 (manuscript, figures at 300 DPI, supplementary tables, Highlights, Cover Letter, CRediT, Data Availability Statement).
