# OSF Preregistration Protocol (PRISMA-P 2015 Compliant Draft)

> **Instructions**: Review this draft after confirming pilot search hit counts in `notebooks/02_literature_search_and_screening.ipynb`, then upload/register on [OSF Registries](https://osf.io/registries) **before** completing full-text extraction and confirmatory modeling.

---

## Administrative Information

1. **Title**: *When Does Digital Government Build Citizen Trust? A Cross-Level Meta-Regression and Panel Analysis of Institutional Governance and Digital Maturity*
2. **Registration Status**: Registered & Frozen on OSF Registries (`https://osf.io/b8twn`, Open-Ended Registration, CC0 1.0 Universal; registered `2026-12-29T21:42Z` / `2026-12-30 06:42 JST`, under embargo for double-blind peer review; Track 1 full-text extraction & meta-regression locked prior to coding)
3. **Target Journals**: *Government Information Quarterly* (GIQ), *Public Management Review* (PMR), *Information Technology & People* (ITP)
4. **Authors / Contact**: *(Keep anonymized during blind review; attach OSF anonymized View-Only Link in manuscript)*
5. **Funding / Conflicts of Interest**: None declared.
6. **Protocol Guidelines**: PRISMA-P 2015 for protocol; PRISMA 2020 for reporting.

---

## Introduction & Rationale

Empirical research on the relationship between digital government services and citizen trust in government exhibits persistent inconsistency—the **e-government paradox**—with positive associations (e.g., Welch et al., 2005; Tolbert & Mossberger, 2006) coexisting with null or negative associations (e.g., Morgeson et al., 2011; Song & Lee, 2016; Li & Shang, 2023). Prior meta-analyses focus largely on study-level features while leaving cross-national institutional governance and digital maturity unmodeled.

This study combines a **three-level cross-level meta-regression** (merging primary study effect sizes with UN EGDI and World Bank WGI by country-year) with **macro-level panel triangulation** using the OECD Survey on Drivers of Trust in Public Institutions (2021, 2023, and 2025 waves).

---

## Research Questions & Hypotheses

### Research Questions
- **RQ1**: What is the pooled effect size of digital government services (use frequency, service quality, online transparency, e-participation) on citizen trust in government, and how does it vary across government levels (central vs. local) and channels (web portals vs. social media/e-participation)?
- **RQ2**: To what extent is between-study heterogeneity explained by objective country-year institutional governance quality (World Bank WGI) and digital maturity (UN EGDI)?
- **RQ3**: Do the institutional moderation patterns observed in the cross-level meta-regression replicate in macro-level country-wave panel data (OECD Trust Survey, 2021/2023/2025)?

### Confirmatory Hypotheses (Institutional Trust Theory × Expectancy-Disconfirmation Theory)
- **H1 (Main Effect & Proximity)**: Digital government use/quality is positively correlated with citizen trust in government, with stronger effects for trust in local governments/service agencies than for general trust in central government.
- **H2 (Competing Institutional Moderation Hypotheses)**:
  - **H2a (Complementary Hypothesis)**: Higher institutional governance quality (WGI) amplifies the positive effect of digital government on citizen trust.
  - **H2b (Substitutive / Catch-Up Hypothesis)**: Lower baseline institutional governance quality yields larger marginal trust gains from digitalization-driven transparency.
- **H3 (Expectancy-Disconfirmation Nonlinearity)**: The relationship between digital maturity (UN EGDI / HCI) and trust effect sizes is nonlinear (inverted-U or threshold), such that below minimal infrastructure/human-capital thresholds digitalization fails to build trust.
- **H4 (Channel Differentiation)**: Interactive, two-way digital channels (e-participation, government social media) produce larger effect sizes on trust than one-way informational portals.

---

## Eligibility Criteria (PICOS)

| Criterion | Inclusion | Exclusion |
| :--- | :--- | :--- |
| **Population (P)** | General citizens, voters, or local residents | Samples consisting exclusively of public-sector employees or IT vendors |
| **Intervention / Exposure (I/E)** | Quantitative measures of digital government use, service quality, online transparency, or e-participation | Conceptual essays, pure technical usability metrics without public-service framing |
| **Outcome (O)** | Institutional trust in central government, local government, or public agencies | Pure technology trust or adoption intention (excluded from primary pool; coded separately as `technical_trust_comparison` if useful for discriminant sensitivity analysis) |
| **Study Design & Effect Size (S)** | Quantitative empirical studies (2003–2026) reporting zero-order correlation `r`, standardized `beta`, or convertible `t`, `F`, `chi2` with sample size `N >= 4` | Pure qualitative studies, simulation-only papers, duplicate publications of identical datasets |
| **Publication Types** | Peer-reviewed journal articles, conference proceedings (e.g., dg.o, EGOV), working papers/preprints (SSRN, OSF), dissertations, policy reports (used to test publication bias) | Non-empirical commentaries, news articles, book reviews |

---

## Information Sources & Search Strategy

- **Databases**: Web of Science Core Collection (SSCI/ESCI), Scopus, ProQuest / EBSCOhost, OpenAlex API (structured `filter=` + `select=` query), Grey literature (SSRN, OSF Preprints, dg.o / EGOV proceedings).
- **Date Range**: Publication years `2003`–`2026`.
- **Canonical Boolean Structure**:
  `("e-government" OR "electronic government" OR "digital government" OR "digital public service*" OR "municipal DX" OR "smart governance")` AND `("trust in government" OR "public trust" OR "citizen trust" OR "institutional trust" OR "political trust")` AND `("survey" OR "empirical" OR "structural equation" OR "regression" OR "correlation" OR "experiment")`.
- Exact database-specific queries are archived in `prompts/02_database_search_strings.md` and `config/search_config.yaml`.

---

## Study Selection, Coding & Data Linkage

1. **Deduplication**: Automated matching by normalized DOI and fuzzy/exact normalized title.
2. **Screening**: Title/abstract screening followed by full-text assessment with structured exclusion codes (`EX1`–`EX5`).
3. **Independent Double Coding**: At least 20% random subsample (or full set where feasible) independently coded by two coders/passes. Target reliability: **Cohen's $\kappa \ge 0.80$** for inclusion and categorical moderators. Discrepancies adjudicated before unlocking analysis.
4. **Standardized Coding Schema**: Defined in `config/coding_schema.yaml` and validated automatically by `scripts/validate_coding_sheet.py`.
5. **External Macro Data Linkage**:
   - **UN E-Government Survey / EKAP** (2003–2026): `https://ekap.desa.un.org/` (`EGDI`, `OSI`, `TII`, `HCI`, `EPI`, `LOSI`).
   - **World Bank WGI** (1996–2025 re-estimated edition): `https://data360.worldbank.org/en/dataset/WB_WGI` (`GE`, `CC`, `VA`, `RL`, `RQ`, `PV`).
   - **World Bank WDI**: `NY.GDP.PCAP.PP.KD` (log GDP per capita PPP).
   - **OECD Trust Survey** (2021, 2023, 2025 waves): `https://www.oecd.org/en/data/datasets/oecd-trust-survey-data.html`.
   - Merge key: `country_iso3 × data_year` (imputed `pub_year - 2` only when fieldwork year is unreported, flagged via `data_year_source`).

---

## Statistical Analysis Plan (Reproducible R Pipeline)

Random seed fixed at `42` (`config/search_config.yaml`).

1. **Effect Size Calculation (`src/02_meta_analysis.R`)**:
   - Primary metric: Zero-order Pearson `r` transformed to Fisher's `z` ($z = 0.5 \ln\frac{1+r}{1-r}$, $v_z = \frac{1}{N-3}$); back-transformed to `r` for reporting.
   - Sensitivity metric: Standardized `beta` converted via Peterson & Brown (2005) approximation in a separate sensitivity track (excluded from primary `r` model).
2. **Three-Level Random-Effects Meta-Analysis & Meta-Regression**:
   - REML estimation via `metafor::rma.mv` modeling Level 1 (sampling error), Level 2 (within-study effect sizes), Level 3 (between-study / country variance).
   - Cluster-robust variance estimation (RVE) with CR2 small-sample correction (`clubSandwich::coef_test(..., vcov = "CR2")`).
   - Moderators tested: `gov_level`, `channel_type`, `predictor_type`, `trust_type`, `design_type`, `pub_type`, plus continuous WGI dimensions, linear & quadratic/spline `EGDI`/`HCI`, and `EGDI × WGI`.
3. **Heterogeneity, Publication Bias & Influence Diagnostics**:
   - Heterogeneity: Cochran's $Q$, Cheung level-specific $I^2_{\text{Level 2}}$ and $I^2_{\text{Level 3}}$, 95% prediction interval (PI).
   - Publication bias: Multilevel Egger regression (RVE), contour-enhanced funnel plot, PET-PEESE, three-parameter selection model (`metafor::selmodel` 3PSM), peer-reviewed vs. grey literature subgroup comparison.
   - Influence / sensitivity: Cook's distance, leave-one-study-out, leave-one-country-out, explicit `data_year` only, 3-year moving-average WGI, and `technical_trust_comparison` separation.
4. **Macro-Level Panel Triangulation (`src/03_oecd_panel.R`)**:
   - Two-way fixed-effects regression (`fixest::feols`, country FE + wave FE, country-clustered SE) on OECD Trust Survey (2021/2023/2025).
   - Dependent variables: `trust_national_gov`, `trust_local_gov`, `trust_civil_service`.
   - Core predictors: lagged `EGDI_{t-1}`, `WGI_{t-1}`, interaction `EGDI_{t-1} × WGI_{t-1}`, quadratic `EGDI_{t-1}^2`, and `log_gdp_pc_{t-1}`.
   - Robustness checks: contemporaneous vs. `t-1` lag, alternative WGI dimensions (`CC`, `VA`), service satisfaction/responsiveness controls, and leave-one-country-out checks.

---

## Deviations Policy

Any deviation from this registered protocol during execution (e.g., handling sparse subgroups or alternative spline knots) will be explicitly logged in the manuscript's *Transparent Changes* appendix and tagged as exploratory.
