# Data Provenance & Linkage Log

This document records retrieval dates, dataset versions, endpoints, ISO 3166-1 alpha-3 mapping rules, and survey-year lag specifications for all external macro open datasets used in this study.

Update the retrieval date and file checksums every time you execute `notebooks/01_macro_open_data_pipeline.ipynb` (`mode: "full"`).

---

## 1. Snapshot Metadata

- **Project Slug**: `2026_digital_government_citizen_trust`
- **Frozen Snapshot Date**: *(record ISO-8601 date YYYY-MM-DD upon full run)*
- **Pipeline Script**: `src/01_build_macro_master.py`
- **Random Seed**: `42` (configured in `config/search_config.yaml`)
- **Primary Merge Key**: `iso3_country_code` (ISO 3166-1 alpha-3) × `year`

---

## 2. Dataset Registry

| Dataset | Provider | Official Endpoint / URL | Version / Coverage | Variables Retained | Retrieval Date | Local Raw Path (gitignored) | SHA-256 / Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **UN E-Government Survey / Knowledgebase (EKAP)** | UN DESA | https://ekap.desa.un.org/ | Biennial editions 2003–2026 (193 UN Member States; legacy `publicadministration.un.org/egovkb/` deprecated) | `EGDI`, `OSI`, `TII`, `HCI`, `EPI`, `LOSI` | *(fill on run)* | `data/raw/un_ekap/` | *(fill on run)* |
| **Worldwide Governance Indicators (WGI)** | World Bank / Data360 | https://data360.worldbank.org/en/dataset/WB_WGI (API v2 `source=3`) | 1996–2025 re-estimated edition (200+ economies) | `GE.EST`, `CC.EST`, `VA.EST`, `RL.EST`, `RQ.EST`, `PV.EST` | *(fill on run)* | `data/raw/wgi/` | *(fill on run)* |
| **World Development Indicators (WDI)** | World Bank | https://api.worldbank.org/v2/country/all/indicator/NY.GDP.PCAP.PP.KD | Annual series (PPP constant 2021 international USD) | `NY.GDP.PCAP.PP.KD` (`gdp_pc_ppp`, `log_gdp_pc`) | *(fill on run)* | `data/raw/wdi/` | *(fill on run)* |
| **OECD Survey on Drivers of Trust in Public Institutions** | OECD | https://www.oecd.org/en/data/datasets/oecd-trust-survey-data.html | Waves 2021, 2023 (published 2024), 2025 (published June 2026) | `trust_national_gov`, `trust_local_gov`, `trust_civil_service`, `service_satisfaction`, `responsiveness`, `fairness`, `political_voice` | *(fill on run)* | `data/raw/oecd_trust/` | *(fill on run)* |

---

## 3. Harmonization & Lag Specification

1. **Country Code Harmonization (`iso3_country_code`)**
   - All datasets are standardized to uppercase 3-letter ISO 3166-1 alpha-3 codes (`^[A-Z]{3}$`).
   - Regional aggregates (e.g., `WLD`, `OECD`, `EUU`, `EAS`) and non-sovereign aggregate rows are dropped before merging.
   - Multi-country primary studies are coded per country effect when disaggregated, or marked for separate exclusion/sensitivity check if only pooled cross-national estimates are reported.

2. **UN EKAP Biennial-to-Annual Alignment**
   - Because UN E-Government Survey waves are published approximately every two years (e.g., 2003, 2004, 2005, 2008, 2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024, 2026):
     - **Primary alignment (`*_prior`)**: Carry forward the most recent wave published on or before the target year (avoids look-ahead bias).
     - **Sensitivity alignment (`*_interp`)**: Linear interpolation between adjacent survey waves within each country.

3. **WGI Smoothing & Moving Averages**
   - Raw annual point estimates (`wgi_ge`, `wgi_cc`, `wgi_va`, `wgi_rl`, `wgi_rq`, `wgi_pv`) and a composite mean index (`wgi_composite`) are preserved.
   - Backward-looking 3-year moving averages (`*_ma3`, window `[t-2, t]`) are computed per country for robustness checks against single-year measurement noise.

4. **Primary Study Merge Rule (Cross-Level Meta-Regression)**
   - Merge key: `country_iso3 × data_year`.
   - When a primary study explicitly reports fieldwork/data collection year(s), record the midpoint (rounded down for even spans) and set `data_year_source = "reported"`.
   - When unreported, impute `data_year = pub_year - 2` (configured via `macro_open_data.fallback_year_lag: 2` in `config/search_config.yaml`) and set `data_year_source = "imputed_pub_minus_2"`.
   - Sensitivity check re-estimates core meta-regressions restricted to `data_year_source == "reported"`.

5. **OECD Trust Survey Panel Lag Rule (Macro Triangulation)**
   - For each survey wave `t` ∈ `{2021, 2023, 2025}`:
     - **Primary specification**: 1-year lagged macro predictors (`egdi_lag1`, `wgi_*_lag1`, `log_gdp_pc_lag1`, and interaction `egdi_lag1 × wgi_ge_lag1`).
     - **Sensitivity specification**: contemporaneous predictors (`t`) and 2-year lagged predictors (`t-2`).
