# 2026 Target Journal Guidelines Audit (GIQ / PMR / ITP)

- **Source Submitted**: Google Doc (`14gll_26DUwmAeeKIav4SKDA2nQPRVIDBKRDbt8PAn3E`, Tab 1)
- **Verification Date**: 2026-12-29
- **Synced Config**: [`config/style_audit_rules.yaml`](../config/style_audit_rules.yaml) (`pmr` abstract limit tightened `200 → 150` words)

---

## 1. Cross-Journal Comparison (2026)

| Requirement | **GIQ** (*Government Information Quarterly*, Elsevier) | **PMR** (*Public Management Review*, Taylor & Francis) | **ITP** (*Information Technology & People*, Emerald) |
| :--- | :--- | :--- | :--- |
| **ISSN** | 0740-624X / 1872-9517 | 1471-9037 / 1471-9045 (`rpxm20`) | 0959-3845 / 1758-5813 |
| **Official URL** | [Elsevier Shop](https://shop.elsevier.com/journals/government-information-quarterly/0740-624X) / [GFA](https://www.sciencedirect.com/journal/government-information-quarterly/publish/guide-for-authors) *(GFA blocked — check in browser)* | [About Page](https://www.tandfonline.com/journals/rpxm20/about-this-journal) *(IFA details — check in browser)* | [Emerald ITP](https://www.emerald.com/itp) / [Author Guidelines](https://www.emerald.com/journals/author-guidance/1627/Emerald-Publishing-Author-Guidelines) |
| **OA / APC (2026)** | Hybrid — Subscription: **USD 0**; Gold OA: **USD 5,770** *(official Elsevier Excel)* | Hybrid (Open Select) — Subscription: **USD 0**; Gold OA: check APC Finder | Hybrid — Subscription / Green OA: **USD 0**; Gold OA: check Emerald APC list / ScholarOne |
| **Abstract Limit** | **250 words**, unstructured *(secondary — confirm on GFA)* | **150 words** English *(+ optional 150-word 2nd language)* — **official verified** | **250 words**, **structured mandatory** (`Purpose`, `Study design/methodology/approach`, `Findings`, `Originality/value` + max 3 optional) |
| **Keywords** | 1–7 *(secondary)* | 2–5 *(secondary)* | Max 6 *(official verified)* |
| **Main Word Limit** | No hard cap stated in secondary template *(confirm on GFA)* | ~8,000 words *(secondary — confirm inclusions on IFA)* | **10,000 words max** *(includes **280 words per figure/table**! Keep pure text ≤ 7,500–8,000 words if 6–8 floats)* |
| **Referencing** | APA 7th *(secondary — confirm on GFA)* | Format-free initial submission *(secondary — confirm on IFA)* | **Emerald Harvard** (`and` in-text, *et al.* italic, lowercase after colon, full page span) |
| **Review & Authorship** | Double-blind *(confirm details on GFA)* | Double-anonymous; **NO authorship changes allowed after submission** *(official verified)* | Double-anonymous; Word `.docx` required; unpublished works excluded from ref list |
| **Figures & Tables** | **PNG NOT recommended** — use **TIFF/EPS/PDF** or native Office (`300 dpi` photo, `500 dpi` combo, **`1,000 dpi` line art**); editable tables in text | Check IFA for DPI/format/separation | `.ai/.eps/.jpeg/.bmp/.tif` (highest res); **tables in SEPARATE file** (Roman numerals `Table I, II...`); **credit author-owned figures/tables in caption** |
| **Generative AI Policy** | Disclosure required (`Declaration of Generative AI...` before References; model/version/reason) | Disclosure in body text (tool name, version, how & why used); no unedited AI prose/synthetic data | **Strictest**: **NO AI drafting/copywriting of ANY section** (incl. abstract/lit review); English copy-editing of human prose ONLY + disclosure in Methods/Acknowledgements |

---

## 2. Lowest-Common-Denominator Rule for Retargeting

Because a manuscript submitted to GIQ or PMR may later be retargeted to ITP, follow the **strictest shared baseline** from day one:

1. **Generative AI compliance (Emerald ITP baseline)**:
   - Use AI tools for screening assistance, coding verification scripts, and **copy-editing human-drafted prose only** — never paste unedited AI-drafted paragraphs into `manuscript/manuscript.qmd`, and log tool names/versions/purposes from day one.
2. **Double-blind separation**:
   - Always maintain separate Title Page (`author`, `affiliation`, `ORCID`, `funding`, `COI`, `acknowledgements`, `author bios ≤ 100 words`) and anonymized main `.docx` (verified via `scripts/audit_manuscript.py --mode blind --journal <giq|pmr|itp>`).
3. **Authorship lock (PMR baseline)**:
   - Finalize the full author list/order **before** clicking submit on PMR.
4. **High-resolution vector/TIFF figure export (GIQ baseline)**:
   - Keep `audited_outputs/figures/*.png` (300 DPI) for Quarto previews, and generate **`.tiff` (`1,000 dpi` line art) or `.eps`/`.pdf` vector copies** before final GIQ Editorial Manager upload.
5. **Journal-switching checklist**:
   - **GIQ → PMR**: Compress abstract `250 → 150` words; narrow keywords to `2–5`; target `≤ 8,000` words; lock authors.
   - **GIQ/PMR → ITP**: Convert abstract to 4+3 **structured** headings (`≤ 250` words); check `text_words + 280 × n_floats ≤ 10,000`; convert refs to **Emerald Harvard**; move tables to a separate `.docx` (`Table I`, `II`...); add explicit author-ownership credits to all figure/table captions.

---

## 3. Four Items Requiring Direct Browser Check Immediately Before Submission

Because automated crawlers hit bot walls or dynamic UI tools, open these 4 pages directly in a browser before final submission:

1. **GIQ ScienceDirect Guide for Authors** (`https://www.sciencedirect.com/journal/government-information-quarterly/publish/guide-for-authors`): confirm latest word limit, Highlights requirement (`3–5 bullets ≤ 85 chars`?), CRediT requirement, and Editorial Manager link.
2. **PMR Taylor & Francis Instructions for Authors** (via `https://www.tandfonline.com/journals/rpxm20/about-this-journal`): confirm 8,000-word inclusion scope, figure DPI/formats, and data-sharing policy tier.
3. **PMR APC Finder** (if Gold OA is ever considered; subscription is verified USD 0).
4. **ITP Emerald APC Price List / ScholarOne** (if Gold OA is ever considered; Green OA / subscription is verified USD 0).
