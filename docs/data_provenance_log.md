# Data Provenance & Linkage Log

This document records retrieval dates, dataset versions, endpoints, ISO 3166-1 alpha-3 mapping rules, and survey-year lag specifications for all external macro open datasets used in this study.

Update the retrieval date and file checksums every time you execute `notebooks/01_macro_open_data_pipeline.ipynb` (`mode: "full"`).

---

## 1. Snapshot Metadata

- **Project Slug**: `2026_digital_government_citizen_trust`
- **Frozen Snapshot Date**: `2026-12-29` (`2026-12-29T21:06:23Z`; OSF Registration: `https://osf.io/b8twn`)
- **Pipeline Script**: `src/01_build_macro_master.py`
- **Random Seed**: `42` (configured in `config/search_config.yaml`)
- **Primary Merge Key**: `iso3_country_code` (ISO 3166-1 alpha-3) × `year`

---

## 2. Dataset Registry

| Dataset | Provider | Official Endpoint / URL | Version / Coverage | Variables Retained | Retrieval Date | Local Raw Path (gitignored) | SHA-256 / Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **UN E-Government Survey / Knowledgebase (EKAP)** | UN DESA | https://ekap.desa.un.org/ (`api/export/csv?year=...`) | Biennial editions 2003–2026 (194 economies; 4,633 annual-grid obs; legacy `publicadministration.un.org/egovkb/` deprecated) | `EGDI`, `OSI`, `TII`, `HCI`, `EPI` | `2026-12-29` | `data/raw/un_ekap/un_ekap_egdi_2003_2026.csv` | `68f77d35aa237960...` (2,510 raw rows; unquoted comma in `VEN` repaired) |
| **Worldwide Governance Indicators (WGI)** | World Bank / Data360 | https://data360.worldbank.org/en/dataset/WB_WGI (API v2 `source=3`) | 1996–2025 revision (`2026-09-25`; 205–207 economies; 5,373–5,508 obs) | `GOV_WGI_GE.EST`, `GOV_WGI_CC.EST`, `GOV_WGI_VA.EST`, `GOV_WGI_RL.EST`, `GOV_WGI_RQ.EST`, `GOV_WGI_PV.EST` | `2026-12-29` | *(World Bank API v2 direct)* | `world_bank_api_v2` |
| **World Development Indicators (WDI)** | World Bank | https://api.worldbank.org/v2/country/all/indicator/NY.GDP.PCAP.PP.KD | 1996–2025 annual series (PPP constant 2021 international USD; 202 economies; 5,958 obs) | `NY.GDP.PCAP.PP.KD` (`gdp_pc_ppp`, `log_gdp_pc`) | `2026-12-29` | *(World Bank API v2 direct)* | `world_bank_api_v2` |
| **OECD Survey on Drivers of Trust in Public Institutions** | OECD | https://www.oecd.org/en/data/datasets/oecd-trust-survey-data.html (SDMX `OECD.GOV.GIP`: `DF_GOV_TDG_2025`, `DF_GOV_SPS_2025`, `DF_GOV_TDG_SPS_GPC_2023`) | Waves 2021 & 2023 (32 countries; 50–52 country-wave obs) | `trust_national_gov`, `trust_local_gov`, `trust_civil_service`, `service_satisfaction`, `responsiveness`, `fairness`, `political_voice` | `2026-12-29` | `data/raw/oecd_trust/oecd_trust_survey_sdmx_2021_2023.csv` | `682e54841f97f6db...` (2025 wave not yet exposed in SDMX API) |
| **OECD How's Life? Future Well-Being (`DF_HSL_FWB`, v1.2)** | OECD | https://sdmx.oecd.org/public/rest/data/OECD.WISE.WDP,DSD_HSL@DF_HSL_FWB,1.2/ | 2006–2025 (47–48 countries; 887 `trust_gov`, 672 `corruption_pct`, 84 `trust_police` obs) | `14_3` (`trust_gov`, % aged 15+), `14_6` (`corruption_pct`, 0–100 CPI-direction), `14_2` (`trust_police`, 0–10 scale; PER anomalous unit noted), `14_4` (`stakeholder_engagement`, 0–4) | `2026-12-30` | *(OECD SDMX API direct; `panel_oecd_hsl_20yr.csv`)* | Plan B Track 1 primary 20-year panel (`src/01_build_open_panel_master.py`) |
| **Eurostat E-Government Activities of Individuals (`isoc_ciegi_ac`)** | Eurostat | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/isoc_ciegi_ac | 2008–2025 (30 overlapping European countries; 479 rows, 371 channel obs 2008–2021) | `I_IUGOV12`/`I_IUGOV1` (`egov_any_use`), `I_IGOV12IF` (`egov_info_oneway`), `I_IGOV12RT` (`egov_forms_twoway`) | `2026-12-30` | *(Eurostat JSON API direct; `panel_eurostat_usage_trust.csv`)* | Plan B Track 2b actual citizen usage & channel differentiation |
| **Wellcome Global Monitor / Our World in Data** | Wellcome Trust / OWID | https://ourworldindata.org/grapher/share-who-trust-government.csv | 2020 global cross-section (106 countries; 103 complete-case regression obs) | `trust_national_gov` (% trusting national government) | `2026-12-30` | *(OWID CSV direct; `crosssec_global_107.csv`)* | Plan B Track 3 global external validity |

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
