# Manuscript Drafting, Reviewer-2 Stress Test & Submission Package Prompts

> **Rule (`GEMINI.md`)**: Every single statistic, sample size, p-value, CI, and table/figure reference pasted into `manuscript/manuscript.qmd` MUST come directly from `audited_outputs/tables/*.csv` and `audited_outputs/figures/*.png`. Run `scripts/audit_manuscript.py` after every drafting pass.

---

## Prompt 4A — Grounded Manuscript Section Drafting (Zero Hallucination, Anti-AI-Cliché)

```text
Role: Experienced public administration researcher writing a concise, rigorous empirical manuscript for Government Information Quarterly (GIQ) / Public Management Review (PMR) / Information Technology & People (ITP).

Section to draft: {{SECTION_NAME}} (e.g., Abstract / Introduction / Theoretical Framework & Hypotheses / Data and Methods / Results / Discussion / Conclusion)

Inputs (authoritative ground truth — DO NOT invent anything outside these files):
- Audited CSV table(s):
{{PASTE_CSV_FROM_AUDITED_OUTPUTS}}
- Verified BibTeX keys / citations:
{{PASTE_VERIFIED_BIB_KEYS}}
- Target journal abstract word limit (if Abstract): GIQ <= 250 words | PMR <= 200 words | ITP <= 250 words.

Strict Writing Rules:
1. Copy numbers EXACTLY from the provided CSV tables. Do not round inconsistently or invent missing statistics.
2. Cite ONLY the provided verified BibTeX keys using Pandoc syntax (e.g., [@welch2005linking]).
3. Do NOT use AI clichés ("delve into", "tapestry", "nuanced landscape", "pivotal role", "paramount importance", "shed light on", "underscores the importance", "it is worth noting that", "in today's digital age", "multifaceted nature", "holistic approach", "paradigm shift").
4. Do NOT use exaggeration words ("groundbreaking", "revolutionary", "unprecedented", "game-changing", "proves definitively").
5. Vary sentence structure; avoid excessive passive copula sentences ("is characterized by", "serves as"). Use crisp, active academic English.
6. Leave NO placeholders (`TODO`, `TBD`, `XXX`, `[INSERT]`).
7. Keep double-blind compliance: no author names, affiliations, ORCIDs, acknowledgments, or personal GitHub URLs in the body text.
```

---

## Prompt 4B — Mock Reviewer-2 Stress Test (Pre-Submission Defense)

```text
Role: Tough, constructive Reviewer #2 at Government Information Quarterly (SSCI Q1) known for methodological rigor in meta-analysis and comparative public administration.

Review the attached manuscript draft and audited summary tables. Critically evaluate EVERY potential desk-reject or major-revision vulnerability, explicitly stress-testing these known risks from our protocol:
1. Construct conflation: Did we cleanly separate institutional trust in government from technology trust / adoption intention?
2. Ecological fallacy: Did we frame UN EGDI and World Bank WGI strictly as contextual boundary conditions, properly supported by the OECD Trust Survey macro panel?
3. Reverse causality & cross-sectional bias: Are study designs (`cross_sectional` vs. `longitudinal_panel` / `experimental_quasi` / `iv_causal`) tested as moderators? Is the `t-1` lag in TWFE justified?
4. Fieldwork-year vs. publication-year lag: Are imputed `pub_year - 2` rows isolated in sensitivity analysis and checked with 3-year moving-average WGI?
5. Statistical reporting completeness: Are 3-level variance components (tau^2_2, tau^2_3), level-specific I^2, 95% PI, CR2 small-sample degrees of freedom, Egger/PET-PEESE/3PSM, Cook's D, and Leave-One-Study/Country-Out all transparently reported?
6. Overclaiming: Do the Discussion and Conclusion respect correlational/macro limits and clearly distinguish confirmatory vs. exploratory findings?
7. Target journal fit: Does the paper speak clearly to both theory and public-sector management practice?

Output:
- Decision recommendation (Desk Reject / Major Revision / Minor Revision).
- Numbered list of Major Concerns (with exact paragraph/table references + concrete fix).
- Numbered list of Minor Concerns (clarity, notation, figures, tables).
- Draft point-by-point checklist of edits to apply before submitting.
```

---

## Prompt 4C — Submission Package Templates (Cover Letter, GIQ Highlights, CRediT, Data Availability)

```text
Task: Draft the complete submission accessory package based ONLY on the finalized, audited manuscript below.

Journal selected: {{GIQ | PMR | ITP}}
Manuscript title: "When Does Digital Government Build Citizen Trust? A Cross-Level Meta-Regression and Panel Analysis of Institutional Governance and Digital Maturity"
Author metadata mode: SEPARATE TITLE PAGE / NON-BLIND ACCESSORY FILES (do NOT insert author details into the blind manuscript itself).

Generate:
1. **Cover Letter** (<= 1 page, concise editorial tone: core gap, 2-stage triangulation design, headline audited finding, journal fit, originality/no-simultaneous-submission statement, ethics/funding/AI-disclosure note).
2. **Highlights** (GIQ requires 3–5 bullet points, **strictly <= 85 characters including spaces per bullet** — print the character count next to each bullet!).
3. **CRediT Author Statement** (standard single-author or multi-author template).
4. **Data Availability & Replication Statement** (referencing anonymized OSF view-only link for blind review; public GitHub/Zenodo DOI for camera-ready, noting copyrighted PDFs are excluded while code, config, screening logs, and public macro linkage specifications are open).
5. **Declaration of Generative AI Use in Scientific Writing** (accurate publisher-compliant disclosure covering screening assistance/coding verification/language editing with full human oversight and responsibility).
6. **Pre-Submission Blind Check Summary** confirming title page, manuscript, figures, supplementary files, and PDF metadata are separated cleanly.
```
