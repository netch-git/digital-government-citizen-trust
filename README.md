# When Does Digital Government Build Citizen Trust? A Cross-Level Meta-Regression and Panel Analysis of Institutional Governance and Digital Maturity

Replication package and submission archive for: **Koichi Yamane** (Independent Researcher, Japan; ORCID: 0009-0007-8227-5727). *When Does Digital Government Build Citizen Trust? A Cross-Level Meta-Regression and Panel Analysis of Institutional Governance and Digital Maturity* (2026).

> **日本語仮タイトル**：デジタル行政サービスは市民の政府信頼を高めるのか？――制度的ガバナンスとデジタル成熟度の調整効果に関するクロスレベル・メタ回帰分析および国際パネル検証  
> **基本テンプレート**：[`netch-git/paper-template`](https://github.com/netch-git/paper-template)  
> **企画アーカイブ**：[`netch-git/paper-idea-archive`](https://github.com/netch-git/paper-idea-archive) (`ideas/001_digital-government-citizen-trust/`)

## Overview

This repository provides a reproducible research pipeline investigating the **e-government paradox** without additional surveys or proprietary experiments, combining:

1. **PRISMA 2020 Systematic Review & Three-Level Meta-Analysis**: Structured literature retrieval (2003–2026), screening logs, zero-order correlation extraction (`r` → Fisher's `z`), cluster-robust variance estimation (CR2), heterogeneity diagnostics (`Q`, level-specific `I²`, 95% PI), publication-bias tests (Egger/PET-PEESE/3PSM), and leave-one-out sensitivity checks.
2. **Public Macro Open-Data Integration & Panel Validation**: Cross-level merging of study-level estimates (`ISO 3166-1 alpha-3 × data_year`) with UN E-Government Knowledgebase (EKAP) indicators (2003–2026) and World Bank Worldwide Governance Indicators (WGI, 1996–2025), alongside two-way fixed-effects panel checks using OECD Trust Survey (2021, 2023, 2025).
3. **Single-Source Multi-Format Manuscript Build**: Quarto (`manuscript/manuscript.qmd`) dynamically reads audited tables and figures from `audited_outputs/` to generate journal-specific LaTeX (`.tex`), Word (`.docx`), and preprint PDF outputs.

## Target Journals

- **Government Information Quarterly** (Elsevier, SSCI Q1) — Hybrid (Subscription APC free / Gold OA USD 5,770 per 2026 Elsevier list)
- **Public Management Review** (Taylor & Francis, SSCI Q1) — Hybrid (Subscription APC free / Open Select Gold OA per APC Finder)
- **Information Technology & People** (Emerald, SSCI Q1) — Hybrid (Subscription & Green OA free / Gold OA per Emerald APC list)

## Open in Google Colab (Hands-On Hybrid Execution)

**Recommended (Single-Run All-in-One)**: Run the entire pipeline (macro data + OpenAlex + R meta/panel + Quarto build) in a **single Python 3 runtime** without switching runtimes:

| Notebook | Runtime | Purpose | Launch |
| :--- | :--- | :--- | :--- |
| **`00_all_in_one_pipeline.ipynb`** *(Recommended)* | Python 3 (runs `Rscript` internally) | **Run All** once for Macro Data, OpenAlex/PRISMA, R Meta-Analysis & OECD Panel, Audit Gates & Submission ZIP | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/netch-git/digital-government-citizen-trust/blob/main/notebooks/00_all_in_one_pipeline.ipynb) |
| `01_macro_open_data_pipeline.ipynb` | Python 3 | *(Modular)* Fetch & merge UN EKAP, World Bank WGI/WDI, OECD Trust Survey (`ISO3 × year`) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/netch-git/digital-government-citizen-trust/blob/main/notebooks/01_macro_open_data_pipeline.ipynb) |
| `02_literature_search_and_screening.ipynb` | Python 3 (opt. T4 GPU) | *(Modular)* OpenAlex structured `filter=`/`select=` retrieval, PRISMA deduplication, GPU PICOS pre-screening, verified BibTeX fetch | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/netch-git/digital-government-citizen-trust/blob/main/notebooks/02_literature_search_and_screening.ipynb) |
| `03_meta_analysis_3level_r.ipynb` | **R (`ir`)** | *(Modular)* 3-level REML + CR2 RVE meta-regression, heterogeneity, Egger/PET-PEESE/3PSM, LOO, 300 DPI plots | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/netch-git/digital-government-citizen-trust/blob/main/notebooks/03_meta_analysis_3level_r.ipynb) |
| `04_oecd_panel_validation_r.ipynb` | **R (`ir`)** | *(Modular)* OECD Trust Survey (2021/2023/2025) TWFE panel triangulation with country-clustered SE | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/netch-git/digital-government-citizen-trust/blob/main/notebooks/04_oecd_panel_validation_r.ipynb) |
| `05_manuscript_audit_and_build.ipynb` | Python 3 | *(Modular)* Run all submission gates, blind/camera-ready metadata toggle, Quarto render, submission ZIP | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/netch-git/digital-government-citizen-trust/blob/main/notebooks/05_manuscript_audit_and_build.ipynb) |

See [`prompts/00_hybrid_workflow_guide.md`](prompts/00_hybrid_workflow_guide.md) for the complete pre-submission checklist and copy-paste prompts for Deep Research, database search strings, PDF coding, Reviewer-2 stress testing, and submission accessories.

## Folder Layout

- Root files hold `GEMINI.md`, `.gitignore`, `.env.example`, `CITATION.cff`, `LICENSE`, and `requirements.txt`.
- `config/` keeps YAML search rules, coding schema (`coding_schema.yaml`), blind/camera-ready metadata (`manuscript_metadata.yaml`), and style-audit rules (`style_audit_rules.yaml`).
- `protocol/` stores the spun-out handoff specification (`handoff.md`) and PRISMA-P OSF preregistration draft (`osf_preregistration_prisma_p.md`).
- `docs/` stores `data_provenance_log.md` (retrieval dates, versions, ISO3 harmonization, and lag rules).
- `prompts/` stores ready-to-use Deep Research, DB search, screening/coding, drafting, Reviewer-2, and submission prompts.
- `notebooks/` holds the 5 Google Colab notebooks listed above.
- `literature/` stores `coding_sheet_template.csv`, screening records, and extracted effect sizes while excluding copyrighted PDFs from Git.
- `data/` separates raw downloads (`data/raw/`) from processed analytic tables (`data/processed/`), ignored in Git and shared via Google Drive / release snapshots.
- `src/` contains numbered reproducible pipeline scripts (`01_build_macro_master.py`, `02_meta_analysis.R`, `03_oecd_panel.R`).
- `scripts/` contains stdlib-only governance gates (`audit_manuscript.py`, `apply_metadata.py`, `validate_coding_sheet.py`, `verify_bib_dois.py`).
- `tests/` holds unit and integrity tests covering repository layout, notebooks, schemas, and audit gates.
- `audited_outputs/` stores final 300 DPI figures and summary CSV tables read by `manuscript/` Quarto builds.

## Public Open Data Sources

- **UN E-Government Survey / EKAP** (2003–2026, 193 UN Member States): `https://ekap.desa.un.org/` (`EGDI`, `OSI`, `TII`, `HCI`, `EPI`, `LOSI`)
- **World Bank Worldwide Governance Indicators (WGI)** (1996–2025, 200+ economies): `https://www.worldbank.org/en/publication/worldwide-governance-indicators` / `https://data360.worldbank.org/en/dataset/WB_WGI`
- **OECD Survey on Drivers of Trust in Public Institutions** (2021, 2023, 2025 waves): `https://www.oecd.org/en/data/datasets/oecd-trust-survey-data.html`

## Setup and Verification Gates

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENALEX_API_KEY="your_token"  # Or set in Colab Secrets
python3 -m unittest discover -s tests -v
python3 scripts/validate_coding_sheet.py --input literature/coding_sheet_template.csv
python3 scripts/audit_manuscript.py --manuscript manuscript/manuscript.qmd --mode blind --journal giq
```
