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

- **Government Information Quarterly** (Elsevier, SSCI Q1) — Hybrid (Subscription APC free / Gold OA est. USD 4,360–5,770)
- **Public Management Review** (Taylor & Francis, SSCI Q1) — Hybrid (Subscription APC free / Gold OA est. USD 2,950)
- **Information Technology & People** (Emerald, SSCI Q1) — Hybrid (Subscription & Green OA free / Gold OA est. GBP 2,510)

## Folder Layout

- Root files hold `GEMINI.md`, `.gitignore`, `CITATION.cff`, `LICENSE`, and `requirements.txt`.
- `config/` keeps YAML search rules, date bounds, pilot flags, and PICOS screening criteria outside code (`config/search_config.yaml`).
- `protocol/` stores the spun-out handoff specification (`protocol/handoff.md`) and future OSF/PRISMA-P preregistration drafts.
- `literature/` stores screening records and extracted effect sizes while excluding copyrighted PDFs from Git.
- `data/` separates raw downloads (`data/raw/`) from processed analytic tables (`data/processed/`), ignored in Git and shared as frozen release snapshots.
- `src/`, `scripts/`, and `tests/` house numbered Python/R steps, metadata toggles, AI-style checks, and unit tests.
- `audited_outputs/` stores final 300 DPI figures and summary CSV tables read by `manuscript/` Quarto builds.

## Public Open Data Sources

- **UN E-Government Survey / EKAP** (2003–2026, 193 UN Member States): `https://ekap.desa.un.org/` (`EGDI`, `OSI`, `TII`, `HCI`, `EPI`, `LOSI`)
- **World Bank Worldwide Governance Indicators (WGI)** (1996–2025, 200+ economies): `https://www.worldbank.org/en/publication/worldwide-governance-indicators` / `https://data360.worldbank.org/en/dataset/WB_WGI`
- **OECD Survey on Drivers of Trust in Public Institutions** (2021, 2023, 2025 waves): `https://www.oecd.org/en/data/datasets/oecd-trust-survey-data.html`

## Setup and Run Steps

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENALEX_API_KEY="your_token"
python3 -m unittest discover -s tests -v
```
