# 1C Grey Literature & Recent Empirical Studies (2024–2026) Audit Report

- **Source Submitted**: Google Doc (`1C1tYn5Tr4uxJ16jLz7C_U9ztsYc0KKtj-fDwNAc4kIU`, Tab 1)
- **Audit Date**: 2026-12-29 (UTC)
- **Candidates Parsed**: **32 records** (Table 1 primary candidates: `22`; Table 2 separately flagged: `10`), saved in [`literature/1c_grey_and_recent_candidates.csv`](../literature/1c_grey_and_recent_candidates.csv)
- **API Verification Result (Crossref + DataCite)**:
  - **15 verified on-topic Table 1 primary DOIs** added to [`manuscript/references.bib`](../manuscript/references.bib) (`59 + 15 = 74` unique keys / `74` unique live DOIs / `0` duplicate keys / `0` XML tags)
  - **3 missing Emerald DOIs resolved** via Crossref title lookup: `C08` (`10.1108/tg-07-2025-0219`, first author `Ariansyah`), `C23` (`10.1108/tg-11-2023-0196`), `C26` (`10.1108/tg-01-2026-0026`)
  - **2 serious DOI/title mismatches caught and EXCLUDED**: `C18` & `C19` (details below)
  - **1 outcome-scope check required**: `C17` (`10.1108/OIR-02-2024-0074` — title targets health-crisis unverified information avoidance)
  - **1 OECD DOI unverified (404 on Crossref & DataCite)**: `C32` (`10.1787/8b6eb47e-en`) — excluded from `references.bib` until verified against the official OECD publication page
  - **10 non-DOI URLs** (journal OJS downloads, ResearchGate, AIS eLibrary, OECD report page) logged in CSV for manual PDF/DOI resolution

---

## 1. Critical Mismatches & Corrections Caught by Crossref Verification

| ID | Issue in 1C Submission | Verified Crossref / DataCite Ground Truth | Action Taken |
| :--- | :--- | :--- | :--- |
| **`C18`** | Claimed *"PLOS ONE AI Assistants — E-government AI assistants"* (`10.1371/journal.pone.0350394`) | Actual title: ***"Gauging support for autonomous delivery drones powered by artificial intelligence: A public survey in Singapore"*** | **Excluded** from `references.bib`; marked `EXCLUDE_TITLE_MISMATCH` in CSV |
| **`C19`** | Claimed *"PLOS ONE UAE E-Gov — E-government adoption"* (`10.1371/journal.pone.0342981`) | Actual title: ***"Role of ethics, meritocracy, and professionalism in public sector reforms: A Q methodology study"*** | **Excluded** from `references.bib`; marked `EXCLUDE_TITLE_MISMATCH` in CSV (wrong paper & Q-method) |
| **`C17`** | Listed under Table 1 institutional trust (`10.1108/OIR-02-2024-0074`) | Actual title: ***"Understanding the impact of government social media on citizens’ unverified information avoidance behavior during health crises: the health belief model"*** | Held out of `references.bib` pending PDF verification of whether institutional trust is measured |
| **`C08`** | Listed as `Muttaqin, M., et al.` with `DOI: VERIFY_FROM_PDF` | Resolved via Crossref to **`10.1108/tg-07-2025-0219`** (first author **`Ariansyah`**; *TG* 20(2), 2026) | Added to `references.bib` as `Ariansyah_2026` |
| **`C23` & `C26`** | Emerald URLs with `DOI: VERIFY_FROM_PDF` (Table 2, tech/e-gov trust only) | Resolved to **`10.1108/tg-11-2023-0196`** (`C23`) and **`10.1108/tg-01-2026-0026`** (`C26`) | Recorded in CSV (`FLAGGED_TECH_TRUST_ONLY`); held out of primary `references.bib` |
| **`C32`** | OECD Trust Survey 2024 report DOI `10.1787/8b6eb47e-en` | **HTTP 404** on both Crossref and DataCite | Excluded from `references.bib` until official DOI confirmed from OECD landing page |

---

## 2. Newly Merged Entries in `manuscript/references.bib` (+15, Total = 74)

- `Chen_2026` (`C01`, `10.1016/j.giq.2026.102161`, *GIQ* — Kenya *My County Hub* experiment, Tier 1)
- `Chen_2025` (`C02`, `10.1080/14719037.2025.2605469`, *PMR* — China longitudinal pilot panel, Tier 1)
- `Sadiq_2026` (`C04`, `10.7759/s44404-025-00031-7`)
- `Nurlinah_2025` (`C05`, `10.3389/fhumd.2025.1700582`)
- `Zhong_2026` (`C06`, `10.1080/23311886.2026.2758453`, hierarchical central–local trust, Tier 1)
- `Lin_2025` (`C07`, `10.1177/21582440251382154`, *SAGE Open*, Tier 1)
- `Ariansyah_2026` (`C08`, `10.1108/tg-07-2025-0219`, *TG*, Tier 1)
- `Fang_2025` (`C09`, `10.54254/2977-5701/2025.24546` — verify individual vs. provincial unit of analysis & RoB)
- `Nugmanova_2026` (`C12`, `10.1108/TG-03-2026-0125` — check reverse causality: trust → AI delegation)
- `Handayani_2026` (`C13`, `10.48084/etasr.15903` — check reverse causality: trust → adoption)
- `Kim_2026` (`C14`, `10.1108/OIR-11-2025-0909` — check moderator role)
- `Pande_2025` (`C15`, `10.1080/13876988.2025.2543546` — 3-city high-risk AI survey)
- `Pickering_2026` (`C16`, `10.1080/01900692.2026.2667201` — UK & Japan public AI comparison)
- `Kodali_2026` (`C20`, `10.1108/JSTPM-10-2025-0487`)
- `Hariyanto_2026` (`C22`, `10.20473/jsd.v21i2.2026.170-184` — check if inferential stats beyond descriptive % exist)

---

## 3. PICOS Coding & Next-Step Reminders

1. **Reverse-causality separation**: Several 2025–2026 AI/digital-civic studies (`C12`, `C13`, `C14`, `C16`) model institutional trust as an **IV or moderator**. Extract only zero-order `r` from correlation matrices if eligible, and clearly flag `trust_type` / direction during double coding.
2. **High-leverage exclusions already caught in 1C Table 3**:
   - `Mikkelsen (2026, GIQ)` (`10.1016/j.giq.2026.102135`): public servants only (`EX1_POPULATION`).
   - Synthetic-respondent paper (`n = 400`, Scientiva Press / JSR): non-human respondents (`EX1_POPULATION`).
3. **Full-text queue (`VERIFY_FROM_PDF`)**: Prioritize **Tier 1** PDFs (`C01`, `C02`, `C06`, `C07`, `C08`) plus **Tier 2** (`C04`, `C05`, `C09`) before unlocking `literature/coded_studies.csv`.
4. **Forward-citation snowballing leads** (7 records noted at end of 1C, e.g., `König et al. 2024 PMR`, `Hillo et al. 2025 PA`, `Alon-Barkat et al. 2025`, `Chen & Gasco-Hernandez 2024 PPMR`) should be retrieved inside **Notebook 02** / Scopus / WoS structured searches rather than manually transcribed.
