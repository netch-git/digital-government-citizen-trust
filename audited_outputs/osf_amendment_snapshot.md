# OSF Transparent Amendment Snapshot — Pivot to 4-Layer Open-Data Panel Design

- **Parent Registration**: `https://osf.io/b8twn` (Embargoed until Dec 30, 2028)
- **Amendment Snapshot Timestamp (UTC)**: `2026-12-30T06:20:05Z`
- **Random Seed**: `42`
- **Verified BibTeX Reference Pool**: `74` DOI-verified entries (`manuscript/references.bib`)
- **Primary Pipeline Scripts**: `src/01_build_open_panel_master.py` + `src/04_global_open_panel.R`

## 1. Rationale for Methodological Pivot (Plan B)
During post-registration feasibility auditing prior to confirmatory modeling, the automated open-access-only literature coding pool exhibited severe geographic and temporal selection bias (absence of high-WGI OECD economies, concentration in 2025-2026 articles, duplicate dataset overlap, and insufficient zero-order `r` correlations) due to lack of institutional access to paywalled subscription databases (WoS/Scopus) and full-text articles. To maximize causal credibility, geographic coverage, reproducibility, and zero-paywall openness, the primary empirical strategy is transparently amended to a **4-layer official open-data panel and cross-national design**:

1. **Track 1 (Primary 20-Year TWFE Panel)**: OECD How's Life SDMX (`DF_HSL_FWB`) x UN EKAP x WB WGI/WDI (2006-2025, 47-48 countries), testing institutional moderation (H2a vs. H2b), nonlinear maturity (H3), subindex decomposition, lead-1 placebo, alternative DVs (police trust, corruption perception), alternative WGI dimensions, pre-COVID restriction, and Leave-One-Country-Out (LOCO) stability.
2. **Track 2a (Multi-Level Proximity Test)**: OECD Trust Survey SDMX (2021-2023, 32 countries), comparing National Government, Local Government, and Civil Service trust with service-satisfaction and responsiveness mechanism controls (H1).
3. **Track 2b (Supply vs. Actual Citizen Usage & Channel Differentiation)**: Eurostat `isoc_ciegi_ac` x OECD How's Life (2008-2025, 30 European countries), comparing one-way information access (`I_IGOV12IF`) vs. two-way form submission (`I_IGOV12RT`) (H4).
4. **Track 3 (Global External Validity)**: Wellcome Global Monitor / OWID x UN EKAP x WB WGI/WDI (2020, 106 countries worldwide), OLS with HC3 heteroskedasticity-consistent standard errors and low/high-WGI split checks.

## 2. Live Dataset Coverage (`table_s1_open_panel_coverage.csv`)
| dataset | variable | n_obs | n_countries | year_min | year_max | source |
| --- | --- | --- | --- | --- | --- | --- |
| open_macro_country_year | egdi | 4633 | 194 | 2003 | 2026 | UN EKAP + WB WGI/WDI |
| open_macro_country_year | osi | 4633 | 194 | 2003 | 2026 | UN EKAP + WB WGI/WDI |
| open_macro_country_year | epi | 4633 | 194 | 2003 | 2026 | UN EKAP + WB WGI/WDI |
| open_macro_country_year | wgi_ge | 5373 | 205 | 1996 | 2025 | UN EKAP + WB WGI/WDI |
| open_macro_country_year | wgi_composite | 5508 | 207 | 1996 | 2025 | UN EKAP + WB WGI/WDI |
| open_macro_country_year | log_gdp_pc | 5958 | 202 | 1996 | 2025 | UN EKAP + WB WGI/WDI |
| open_macro_country_year | internet_users_pct | 5727 | 213 | 1996 | 2025 | UN EKAP + WB WGI/WDI |
| Track1_OECD_HSL_20yr | trust_gov | 887 | 47 | 2006 | 2025 | OECD.WISE.WDP DF_HSL_FWB |
| Track1_OECD_HSL_20yr | trust_police | 84 | 32 | 2006 | 2024 | OECD.WISE.WDP DF_HSL_FWB |
| Track1_OECD_HSL_20yr | corruption_pct | 672 | 48 | 2012 | 2025 | OECD.WISE.WDP DF_HSL_FWB |
| Track1_OECD_HSL_20yr | egdi_lag1 | 909 | 48 | 2006 | 2025 | OECD.WISE.WDP DF_HSL_FWB |
| Track1_OECD_HSL_20yr | wgi_ge_lag1 | 909 | 48 | 2006 | 2025 | OECD.WISE.WDP DF_HSL_FWB |
| Track2a_OECD_Trust_Levels | trust_national_gov | 50 | 32 | 2021 | 2023 | OECD.GOV.GIP Trust Survey |
| Track2a_OECD_Trust_Levels | trust_local_gov | 51 | 32 | 2021 | 2023 | OECD.GOV.GIP Trust Survey |
| Track2a_OECD_Trust_Levels | trust_civil_service | 52 | 32 | 2021 | 2023 | OECD.GOV.GIP Trust Survey |
| Track2a_OECD_Trust_Levels | service_satisfaction | 49 | 32 | 2021 | 2023 | OECD.GOV.GIP Trust Survey |
| Track2a_OECD_Trust_Levels | responsiveness | 48 | 28 | 2021 | 2023 | OECD.GOV.GIP Trust Survey |
| Track2b_Eurostat_Usage_x_Trust | trust_gov | 479 | 30 | 2008 | 2025 | Eurostat isoc_ciegi_ac x OECD HSL |
| Track2b_Eurostat_Usage_x_Trust | egov_any_use | 479 | 30 | 2008 | 2025 | Eurostat isoc_ciegi_ac x OECD HSL |
| Track2b_Eurostat_Usage_x_Trust | egov_info_oneway | 371 | 30 | 2008 | 2021 | Eurostat isoc_ciegi_ac x OECD HSL |
| Track2b_Eurostat_Usage_x_Trust | egov_forms_twoway | 371 | 30 | 2008 | 2021 | Eurostat isoc_ciegi_ac x OECD HSL |
| Track2b_Eurostat_Usage_x_Trust | egov_forms_twoway_lag1 | 368 | 29 | 2009 | 2022 | Eurostat isoc_ciegi_ac x OECD HSL |
| Track3_Global_107_CrossSec | trust_national_gov | 106 | 106 | 2020 | 2020 | Wellcome Global Monitor / OWID |
| Track3_Global_107_CrossSec | egdi_lag1 | 104 | 104 | 2020 | 2020 | Wellcome Global Monitor / OWID |
| Track3_Global_107_CrossSec | wgi_ge_lag1 | 105 | 105 | 2020 | 2020 | Wellcome Global Monitor / OWID |
| Track3_Global_107_CrossSec | log_gdp_pc_lag1 | 104 | 104 | 2020 | 2020 | Wellcome Global Monitor / OWID |

## 3. Processed Panel Input Checksums (Local/Drive, Gitignored)
| File | Rows | Bytes | SHA-256 (prefix) |
| :--- | ---: | ---: | :--- |
| `data/processed/open_macro_country_year.csv` | 6,794 | 2,016,591 | `4239473425ee1031...` |
| `data/processed/panel_oecd_hsl_20yr.csv` | 909 | 435,850 | `402fb113674892a0...` |
| `data/processed/panel_oecd_trust_multilevel.csv` | 52 | 25,525 | `6daba1813db05cae...` |
| `data/processed/panel_eurostat_usage_trust.csv` | 479 | 229,852 | `576aefc18a8165f4...` |
| `data/processed/crosssec_global_107.csv` | 106 | 47,845 | `0fb5538ef4a97491...` |

## 4. Audited Outputs Generated in This Run
| Output | Bytes | SHA-256 (prefix) |
| :--- | ---: | :--- |
| `audited_outputs/tables/table1_track1_twfe_main.csv` | 4,989 | `a1580174f6ca54d3...` |
| `audited_outputs/tables/table2_track1_robustness.csv` | 5,005 | `1dccc44289337507...` |
| `audited_outputs/tables/table3_track2a_oecd_levels.csv` | 3,322 | `3659a50db1a4d556...` |
| `audited_outputs/tables/table4_track2b_eurostat_channels.csv` | 3,767 | `f224571827acd723...` |
| `audited_outputs/tables/table5_track3_global_107.csv` | 3,441 | `ddbd9407256dd937...` |
| `audited_outputs/figures/fig1_track1_marginal_effects.png` | 166,166 | `ee9866f0a6e6a822...` |
| `audited_outputs/figures/fig2_track2a_central_vs_local.png` | 81,095 | `1b30f00185d59e81...` |
| `audited_outputs/figures/fig3_track2b_oneway_vs_twoway.png` | 510,910 | `439b4bb3bc9c74da...` |
| `audited_outputs/figures/fig4_track3_global_107_scatter.png` | 234,707 | `96628280defa716e...` |
