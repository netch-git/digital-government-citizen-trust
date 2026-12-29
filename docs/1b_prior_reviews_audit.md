# 1B Prior Reviews & Meta-Analyses Audit Report

- **Source Submitted**: Google Doc (`1Zeyn1I_uuMVmwyzrLre0DJMFIX8YeErvN6kJVya84PM`, Tab 1)
- **Audit Date**: 2026-12-29 (UTC)
- **Citation Verification Result**:
  - **Main tables (22 reviews: 11 quantitative, 11 qualitative)**: **22 / 22 DOIs verified live via Crossref API** (including `Chi et al., 2024`, whose full DOI was resolved via Crossref title lookup).
  - **Boundary note (3 excluded reviews)**: 2 verified live (`Hussain & Suryaningrum, 2026`, `Alcaide Muñoz et al., 2017`); **1 DOI returned HTTP 404** (`Wirtz & Daiser, 2018` — corrected DOI identified via Crossref below).
- **BibTeX Merged**: [`manuscript/references.bib`](../manuscript/references.bib) — **+20 newly added unique entries** (`Wang & Guan, 2023` and `Zhang et al., 2022` were already added in 1A). Total verified library: **59 unique entries / 59 unique live DOIs / 0 duplicate keys**.
- **Style Note**: 1B prose is in Japanese; `config/style_audit_rules.yaml` rules apply to English manuscript drafting (`manuscript/manuscript.qmd`). Avoid translating strong superlatives directly into English (e.g., do not write "unprecedented" or "groundbreaking" — use precise scoped phrasing such as *"to our knowledge, no published peer-reviewed meta-analysis..."*).

---

## 1. Key DOI & Metadata Corrections Caught by API Verification

| Record | Issue in 1B Submission | Verified Ground Truth (Crossref API) | Action Taken |
| :--- | :--- | :--- | :--- |
| **Chi, Kamarudin, & Abdul Rahman (2024)** (*Studies in Media and Communication*, 12(3), 201–217) | Prefix only (`10.11114/smc`); suffix unconfirmed | **`10.11114/smc.v12i3.6797`** | Added to `references.bib` as `Chi_2024` |
| **Peng et al. (2026)** (*Management and Organization Review*, 22(3), 654–679) | Listed 4 authors (`Peng, Wang, Li, & Peng`) | **6 authors**: `Lifang Peng, Suli Wang, Hui Jiang, Kaichao Wang, Gang Li, Yubo Peng` (`10.1017/mor.2025.10108`) | Full 6-author Crossref BibTeX saved as `Peng_2026` |
| **Wang & Guan (2023)** (*JPART*, 33(3), 453–467) | Co-author full name flagged unconfirmed | Confirmed: **`Qiushi Wang` and `Zhen Guan`** (`10.1093/jopart/muac040`) | Already verified in `references.bib` from 1A |
| **Wirtz & Daiser (2018)** *(boundary note, excluded from main tables)* | Listed DOI **`10.1177/0020852317699308`** (HTTP 404), pp. `71–90` | Actual Crossref record: **`10.1177/0020852315599047`**, *IRAS* `84(1), 144–163`, title: *"A meta-analysis of empirical e-government research and its future research implications"* | **Excluded from `references.bib`** (unverified original DOI never committed); use corrected DOI if cited later |
| **Hussain & Suryaningrum (2026)** & **Alcaide Muñoz et al. (2017)** *(boundary notes)* | Excluded from main tables (not trust outcomes) | Both verified live: `10.61656/pmar.v7i1.453`, `10.1177/0275074016629008` | Kept documented here only (not added to `references.bib`) |

### BibTeX Key Deduplication & Print-Year Normalization Applied
- Split pre-existing duplicate key `Porumbescu_2015` (from 1A online-first exports) into **`Porumbescu_2016a`** (`10.1080/14719037.2015.1100751`, print `2016`) and **`Porumbescu_2017`** (`10.1177/0275074015607301`, print `2017`).
- Normalized print-issue years and keys verified against Crossref JSON `published-print`:
  - `Gupta_2025a` (`10.1108/TG-01-2025-0006`, *TG* 2025) & `Gupta_2025b` (`10.1007/s10796-024-10497-8`, *ISF* print 2025 / online 2024)
  - `Rana_2015` (`10.1007/s10796-013-9431-z`, print 2015 / online 2013)
  - `Peng_2026` (`10.1017/mor.2025.10108`, print 2026 / online 2025)
  - `MacLean_2022` (`10.1111/puar.13413`, print 2022 / online 2021)
  - `Janssen_2018` (`10.1080/14719037.2017.1305689`, print 2018 / online 2017)
  - `Cucciniello_2017` (`10.1111/puar.12685`, print 2017 / online 2016)
- Also note: `references.bib` currently has zero XML tags (`<scp>` stripped) and zero multiline title artifacts.

---

## 2. Research Positioning & Incremental Novelty Verification

**Confirmed Structural Gap (No Design Change Needed)**:
- Among all **22 reviewed prior syntheses (2003–2026)**, **none** quantitatively pool `digital government / e-government → citizen institutional trust in government` with time-varying cross-national macro moderators (`UN EKAP` + `World Bank WGI`) and macro-panel triangulation (`OECD Trust Survey`).
- Existing literature cleanly splits into:
  1. **IS Quantitative Meta-Analyses / MASEM** (`Gupta & Chauhan, 2025`; `Gupta et al., 2025`; `Hooda et al., 2022, 2023`; `Saleh et al., 2024`; `Naranjo Zolotov et al., 2018`; `Rana et al., 2015`; `Peng et al., 2026`): model institutional trust as an **input/antecedent** predicting *e-gov platform trust* or *adoption/participation intention*.
  2. **Public Administration Qualitative Reviews (2024–2026)** (`Fifaliana, 2026`; `Nyadzi & Morris, 2026`; `Virnandes et al., 2025`; `Chi et al., 2024`): examine the `e-gov/SNS → institutional trust` direction **qualitatively** (no pooled effect size, no 3-level RVE/CR2, no publication bias tests, no macro linkage).
  3. **Closest Quantitative Benchmark** (`Wang & Guan, 2023`, *JPART*): tests *general government transparency → trust* through 2020 only (`k = 49, m = 436, r = 0.131, I² = 97.7%`), using study-level moderators and a US dummy only.

### Minor Positioning & Framing Enhancements for Manuscript / OSF
1. **Explicitly contrast against `Fifaliana (2026)`, `Nyadzi & Morris (2026)`, `Gupta & Chauhan (2025)`, `Peng et al. (2026)`, and `Wang & Guan (2023)`** in the Introduction gap table.
2. **Double-check unverified macro dataset edition details during Notebook 01 download**:
   - 1B notes `UN E-Government Survey 2026` (14th ed., Nov 2026) covers **194 economies** (193 UN Member States + Palestine).
   - 1B notes `World Bank WGI` 2025/2026 methodology revision (Sep 2026) covers **216 economies** with a **time-varying global mean and fixed-anchor 0–100 score**.
   - 1B notes `OECD Trust Survey 2025` wave (released Jun 2026) covers **33 member + 5 accession countries** (~77,000 respondents; vs. 22 countries in 2021 and 30 in 2023).
   - Verify each exact count, release date, and score scaling from the actual downloaded files when updating [`docs/data_provenance_log.md`](data_provenance_log.md) and `README.md`.
3. **Verify secondary stats from full PDFs before citing** (`Gupta & Chauhan, 2025` `I² = 97–99%`, `Peng et al., 2026` `k = 126, m = 517, r = 0.31`, `Fifaliana, 2026` `k = 49`, `Nyadzi & Morris, 2026` `k = 55`, `Wang & Guan, 2023` `Q = 2111.31, I² = 97.7%`).
4. **Use `H1–H4` numbering locked to [`protocol/osf_preregistration_prisma_p.md`](../protocol/osf_preregistration_prisma_p.md)** (and carry forward the 1A fix list in [`docs/1a_theoretical_synthesis_audit.md`](1a_theoretical_synthesis_audit.md)).
