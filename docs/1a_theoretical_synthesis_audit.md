# 1A Theoretical Synthesis Audit Report

- **Source Submitted**: Google Doc (`1phZbeQuOjFdq941_k4WivI7zgftm-uXgqa-DWjsMB1I`, Tab 1)
- **Audit Date**: 2026-12-28 (UTC)
- **Citation Verification Result**: **39 / 39 DOIs verified live via Crossref API** (`FAIL = 0`)
- **BibTeX Saved**: [`manuscript/references.bib`](../manuscript/references.bib) (39 verified entries, cleaned of Crossref XML/metadata quirks)
- **Style Audit (`config/style_audit_rules.yaml`)**: `PLACEHOLDER: NONE`, `AI_CLICHE: NONE`, `EXAGGERATION: NONE`

---

## 1. BibTeX Metadata Corrections Applied

When exporting Crossref BibTeX into `manuscript/references.bib`, 4 minor publisher-metadata quirks were corrected after cross-checking Crossref JSON and OpenAlex:

| Entry | Issue in Raw Crossref BibTeX | Resolution Applied |
| :--- | :--- | :--- |
| `Welch_2005` (`10.1093/jopart/mui021`) | Online-first year `2004`; co-authors omitted by OUP metadata | Restored full authors (`Welch, Eric W. and Hinnant, Charles C. and Moon, M. Jae`) and print issue year `2005` (`15(3), 371–391`) verified via OpenAlex |
| `James_2009` (`10.1093/jopart/mum034`) | Online-first year `2007`; first name truncated to `O.` | Restored `James, Oliver` and print issue year `2009` (`19(1), 107–123`) |
| `Mayer_1995` (`10.5465/amr.1995.9508080335`) | Crossref returned alternate JSTOR DOI `10.2307/258792` and start page `709` only | Set canonical AOM DOI `10.5465/amr.1995.9508080335` and page range `709–734` |
| `Zhang_2022` (`10.1111/puar.13368`) | Wiley XML `<scp>Expectancy‐Disconfirmation</scp>` tag and multiline title break | Stripped `<scp>` tags and collapsed multiline whitespace |

*(Note: `Grimmelikhuijsen & Meijer (2014)` `10.1093/jopart/mus048` had a harmless leading `"The "` difference in the 1A table; Crossref canonical title starts with `"Effects of Transparency..."` and is preserved in `references.bib`.)*

---

## 2. Actionable Fixes Required Before Drafting / OSF Freeze

### A. Hypothesis Numbering Alignment (Critical)
1A and [`protocol/osf_preregistration_prisma_p.md`](../protocol/osf_preregistration_prisma_p.md) / [`protocol/handoff.md`](../protocol/handoff.md) swap H1, H3, and H4:

| Construct | `protocol/handoff.md` & OSF Draft | 1A Submission | Action |
| :--- | :--- | :--- | :--- |
| Main effect & local/agency > central | **H1** | H4 (merged with mediation) | **Keep H1–H4 numbering locked to OSF draft** when integrating into `manuscript.qmd` |
| Complementary vs. Substitutive WGI moderation | **H2a / H2b** | H2a / H2b | Already aligned |
| Nonlinear / inverted-U / threshold (EDT × EGDI/HCI) | **H3** | H1 | Renumber 1A H1 → **H3** |
| Channel differentiation (interactive > one-way portal) | **H4** | H3 | Renumber 1A H3 → **H4** |

> **Scope check on mediation (1A H4)**: Our primary meta-analysis (`src/02_meta_analysis.R`) tests direct/subgroup effects (`gov_level`, `channel_type`, `predictor_type`) and cross-level moderation (`WGI`, `EGDI`/`HCI`). It does *not* run MASEM mediation unless mediated correlation matrices are extracted from all primary studies. Frame trustworthiness dimensions (competence, benevolence, integrity, fairness, accountability) as the **theoretical mechanism** explaining H1 (local/agency > central) and H4 (channel divergence) rather than a formally tested mediation hypothesis.

### B. Two Uncited Empirical Claims to Verify or Soften
1. **OECD archival claim** (Section *Institutional Complementarity Moderation*):
   > *"Furthermore, macro-level OECD archival analysis indicates that e-government exerts no direct effect on trust in government unless it first strengthens governance quality—specifically effectiveness, rule of law, and control of corruption."*
   - Likely corresponds to raw bibliography link #19 or #29 (*Transforming Government: People, Process and Policy*). Verify its exact DOI and add to `references.bib` before citing, or remove the claim until verified.
2. **Government social media broadcasting claim** (Section *Interactive Two-Way E-Participation and Government Social Media*):
   > *"content analyses indicate that many public agencies deploy social media predominantly for one-way broadcasting and self-promotion rather than genuine dialogue."*
   - Add a verified DOI citation (e.g., Mergel, 2013 or equivalent — verify live via Crossref/OpenAlex first!) or narrow to the cited evidence.

### C. Specific Quantitative Figures Cited in 1A Prose
Verify exact numbers directly from the PDFs (or publisher abstracts) prior to final camera-ready submission:
- Wang & Guan (2023): `436` effect sizes, `r = 0.131` (`95% CI: 0.096–0.167`), range `−0.735 to 1.046`, Egger `2.24`
- Li & Shang (2023): `N = 1,668`, five Chinese cities
- Van Ryzin (2013): `N = 905`
- Morgeson (2013): `N = 1,480`
- Buell, Porter, & Norton (2021): `371,992` monthly obs, `21,786` reporters, `+14%` trust, `+12%` support, `12,865 / 92,707` open requests
- Porumbescu (2016a): `N = 907` (Seoul)
- Pérez-Morote et al. (2020): `27` European countries, `2010–2018`
