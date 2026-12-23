# Screening, Full-Text PDF Extraction & Double-Coding Adjudication Prompts

Use these prompts with **Colab/Local LLMs** or your preferred hands-on AI session on individual papers. Never commit raw copyrighted PDFs to Git, and **always run `scripts/validate_coding_sheet.py`** on your final CSV before running R analyses.

---

## Prompt 3A — Title & Abstract PICOS Screening (Strict JSON)

```text
Role: Systematic review screener applying a preregistered PICOS protocol (PRISMA 2020).

Input record:
- record_id: {{RECORD_ID}}
- year: {{YEAR}}
- title: {{TITLE}}
- abstract: {{ABSTRACT}}

Eligibility Criteria (ALL must hold for INCLUDE):
- P (Population): General citizens, voters, or local residents. Exclude if ONLY government employees/civil servants/IT vendors are surveyed. (EX1)
- I/E (Exposure): Quantitative measure of digital government / e-government use, service quality, online transparency, or e-participation / government social media. (EX2)
- O (Outcome): Institutional trust in government, local government, or public agencies. NOTE: If ONLY "trust in e-government technology" or "intention to use" is measured with no institutional trust construct, exclude as EX3 (unless flagging as `technical_trust_comparison`).
- S (Study Design): Quantitative empirical study (2003–2026) likely to report statistical effect size (r, beta, t, F, chi2) with sample size N. Exclude conceptual papers, pure qualitative studies, pure literature reviews/meta-analyses (tag reviews as `EX5_REVIEW` so we can snowball references!). (EX4 / EX5)

Exclusion Codes:
- NONE (if decision is "INCLUDE" or "UNCERTAIN")
- EX1_POPULATION (employees-only / non-citizen sample)
- EX2_EXPOSURE (not digital government service/transparency/participation)
- EX3_OUTCOME (technology trust / adoption intention only, no institutional trust)
- EX4_DESIGN (qualitative / conceptual / simulation / non-empirical)
- EX5_REVIEW (systematic review / meta-analysis — keep for backward citation snowballing)

Output STRICT JSON only (no markdown fences, no commentary):
{
  "record_id": "{{RECORD_ID}}",
  "decision": "INCLUDE" | "EXCLUDE" | "UNCERTAIN",
  "exclusion_code": "NONE" | "EX1_POPULATION" | "EX2_EXPOSURE" | "EX3_OUTCOME" | "EX4_DESIGN" | "EX5_REVIEW",
  "mentions_zero_order_corr_likely": true | false,
  "detected_country": "Country name or UNKNOWN",
  "confidence": 0.0,
  "rationale_one_sentence": "..."
}
```

---

## Prompt 3B — Full-Text PDF Data Extraction (Strict CSV + Audit Quote)

Attach a single PDF (or extracted text) in your hands-on tool and run:

```text
Role: Quantitative meta-analysis coder. Accuracy is critical; NEVER estimate, guess, or fabricate missing statistics.

Extract EVERY independent effect size linking digital government services to citizen trust in government from the attached paper.

Output TWO parts:
Part 1: Strict CSV row(s) matching the exact header of `literature/coding_sheet_template.csv`:
study_id,effect_id,authors_year,doi,pub_year,pub_type,country_name,country_iso3,data_year,data_year_source,sample_n,effect_metric,r_zero_order,beta_std,test_stat,predictor_type,channel_type,gov_level,trust_type,design_type,coder_id,extraction_notes

Allowed enum values (must match EXACTLY):
- pub_type: peer_reviewed | conference | working_paper | dissertation | report
- data_year_source: reported | imputed_pub_minus_2 (use imputed ONLY if fieldwork year is nowhere in the text, setting data_year = pub_year - 2)
- effect_metric: r | beta | t | F | chi2 (prefer zero-order Pearson r whenever a correlation matrix is reported!)
- predictor_type: use_frequency | service_quality | transparency | e_participation | composite
- channel_type: web_portal | social_media_eparticipation | mixed_general
- gov_level: central | local | agency_specific | mixed
- trust_type: institutional_trust | technical_trust_comparison
- design_type: cross_sectional | longitudinal_panel | experimental_quasi | iv_causal
- country_iso3: 3-letter uppercase ISO 3166-1 alpha-3 code (e.g., USA, JPN, KOR, DEU, CHN, GBR)
- r_zero_order: strictly between -1 and 1 (leave empty if not reported; NEVER copy standardized beta into r_zero_order!)
- sample_n: exact analytic sample size N (>= 4)

Part 2: Verbatim Audit Trail table (so a human reviewer can verify every number in 15 seconds):
effect_id | PDF Page # | Table/Section # | Verbatim Quote / Table Cell for N & Effect Size | Verbatim Quote for Data Collection Year | Notes on Multiple Subsamples or Reverse Coding
```

---

## Prompt 3C — Double-Coding Discrepancy Adjudication

```text
Role: Independent meta-analysis adjudicator resolving coding disagreements between Coder A and Coder B.

Study: {{STUDY_ID}} ({{AUTHORS_YEAR}}, DOI: {{DOI}})
Field(s) with mismatch: {{FIELD_LIST}}

Coder A extraction:
{{CODER_A_ROW_AND_QUOTE}}

Coder B extraction:
{{CODER_B_ROW_AND_QUOTE}}

Relevant PDF excerpt / table:
{{EXCERPT}}

Task:
1. Determine the authoritative value according to `config/coding_schema.yaml` and `protocol/osf_preregistration_prisma_p.md`.
2. Explicitly verify: (a) analytic sample N vs. total recruited N, (b) zero-order Pearson r vs. partial/standardized beta, (c) institutional trust vs. technical trust, (d) midpoint fieldwork year vs. publication year - 2.
3. Provide the final reconciled CSV row plus a 1–2 sentence adjudication log entry for `extraction_notes`.
```
