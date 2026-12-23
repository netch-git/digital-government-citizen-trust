# Deep Research Prompts: Theory, Prior Meta-Analyses, Grey Literature & Journal Guidelines

Copy each prompt block directly into **Gemini Deep Research** (or equivalent web-grounded research tool). Save outputs locally or in Google Drive, and **verify every DOI** using `scripts/verify_bib_dois.py` before adding any record to `manuscript/references.bib`.

---

## Prompt 1A — Theoretical Synthesis (Institutional Trust × Expectancy-Disconfirmation × E-Government Paradox)

```text
Role: Senior public administration and digital government scholar preparing a SSCI Q1 manuscript for Government Information Quarterly (GIQ) or Public Management Review (PMR).

Task: Conduct a rigorous, citation-verified theoretical synthesis explaining the "e-government paradox" (why digital public service modernization sometimes raises citizen trust in government, sometimes yields null results, and sometimes lowers trust).

Specifically address:
1. Institutional Trust Theory (how perceived competence, benevolence, integrity, fairness, and accountability mediate trust in central government vs. local governments/service agencies).
2. Expectancy-Disconfirmation Theory (EDT) applied to digital public services (how citizen expectations escalate with digital maturity, producing nonlinear, inverted-U, or threshold trust dynamics when service responsiveness or human capital lags behind portal sophistication).
3. Institutional Complementary vs. Substitutive Moderation (theoretical arguments for H2a: high baseline WGI amplifies digital trust gains vs. H2b: low baseline WGI yields larger marginal catch-up gains via transparency/anti-corruption).
4. Channel Differentiation (one-way informational web portals vs. interactive two-way e-participation / government social media).
5. Endogeneity and Measurement Pitfalls (conceptual distinction between technology trust / adoption intention vs. institutional trust in government).

Seed verified references to build upon (do not omit):
- Li & Shang (2023), Information & Management, DOI: 10.1016/j.im.2023.103844
- Morgeson, VanAmburg, & Mithas (2011), JPART, DOI: 10.1093/jopart/muq006
- Song & Lee (2016), Public Performance & Management Review, DOI: 10.1080/15309576.2015.1108798
- Tolbert & Mossberger (2006), Public Administration Review, DOI: 10.1111/j.1540-6210.2006.00594.x
- Welch, Hinnant, & Moon (2005), JPART, DOI: 10.1093/jopart/mui021

Strict Rules:
- Cite ONLY real, peer-reviewed works whose exact DOI you verify directly from publisher or Crossref/OpenAlex pages.
- For EVERY citation, output a table row: Authors | Year | Title | Journal | Volume(Issue) | Pages/Article# | Verified DOI | Core Theoretical Contribution.
- Flag clearly if a classic work lacks a DOI instead of fabricating one.
- Avoid hype words or AI clichés. Write in crisp academic prose ready to inform our Literature Review and Hypotheses (H1, H2a/H2b, H3, H4).
```

---

## Prompt 1B — Exhaustive Audit of Prior Meta-Analyses & Systematic Reviews

```text
Role: Systematic review methodologist specializing in public administration and information systems.

Task: Identify ALL published meta-analyses, systematic reviews, scoping reviews, and meta-regressions published between 2003 and 2026 examining the relationship between e-government / digital government / smart governance / government social media and citizen trust in government (or public/institutional trust).

For each identified review/meta-analysis, extract:
1. Full APA 7th citation + Verified DOI (MUST be verified; do not guess).
2. Review type (narrative / systematic / meta-analysis / meta-regression / umbrella review).
3. Search window, databases searched, number of primary studies (k) and effect sizes (m).
4. Outcome construct (institutional trust vs. trust in technology / e-gov adoption).
5. Pooled effect size (r or d or beta), 95% CI, and heterogeneity (I^2 / Q) if reported.
6. Moderators examined (study-level only vs. cross-national macro indices like UN EGDI, World Bank WGI, GDP, Hofstede, OECD data).
7. Statistical method (fixed/random effects, 2-level vs. 3-level, RVE/CR2, publication bias methods).
8. Specific gap our study fills (cross-level linkage of UN EKAP 2003–2026 + WGI 1996–2025 + OECD Trust Survey 2021/2023/2025 panel triangulation).

Output format:
- A structured comparison Markdown table.
- A concise 3-paragraph "Incremental Contribution & Positioning" memo showing precisely how our study goes beyond the latest existing meta-analyses without overclaiming.
```

---

## Prompt 1C — Grey Literature & Recent Empirical Studies (2024–2026)

```text
Role: Academic research assistant conducting supplementary forward-citation and grey-literature discovery for a PRISMA 2020 meta-analysis.

Task: Find quantitative empirical studies published or posted between 2024 and 2026 (including early-access journal articles, SSRN/OSF preprints, and dg.o / EGOV / ICIS / PACIS / AMCIS conference proceedings) that empirically test the relationship between digital government services (use, quality, transparency, e-participation, AI-enabled public services, government social media) and citizen trust in government.

Inclusion filter (PICOS):
- Population: General citizens / local residents (exclude government employees only).
- Outcome: Institutional trust in central/local government or public agencies (note separately if only "trust in e-gov technology" is measured).
- Evidence: Quantitative survey, panel, quasi-experiment, or experiment reporting sample size N and correlation r, standardized beta, t, F, or chi-square.

Output table columns:
Authors | Year | Outlet/Repository | Peer-Reviewed? | Country (ISO3) | Data Collection Year | Sample N | Effect Metric Reported | Channel/Level | Trust Construct | Verified DOI or Persistent URL.

Strict Rule: Do NOT fabricate DOIs, sample sizes, or correlations. If a number is behind a paywall and cannot be verified, write "VERIFY_FROM_PDF".
```

---

## Prompt 1D — 2026 Author Guidelines Audit (GIQ, PMR, ITP)

```text
Task: Verify the CURRENT (2026) official Guide for Authors / Submission Guidelines directly from the publisher pages for these three target journals:
1. Government Information Quarterly (Elsevier)
2. Public Management Review (Taylor & Francis)
3. Information Technology & People (Emerald)

For EACH journal, produce a verified checklist containing:
- Official Guide for Authors URL.
- Main manuscript word limit (min–max, whether references/tables/appendices count).
- Abstract word limit and structure (unstructured vs. structured headings).
- Keywords limit.
- Highlights / Practitioner points / Research implications requirement (exact character/word limits).
- Referencing style (APA 7th / Harvard / Taylor & Francis style details).
- Double-anonymous / double-blind review requirements (what must be stripped from main manuscript vs. separate title page).
- Mandatory declarations (CRediT authorship, Data Availability Statement, Funding, Competing Interests, Declaration of Generative AI in Scientific Writing).
- Figure resolution / file format rules (DPI, EPS/TIFF/PNG, separate upload vs. embedded).
- Current Hybrid vs. Gold OA APC pricing (confirm subscription/Green OA USD 0 option).
- Recommended file upload checklist for Editorial Manager / ScholarOne.

Cite the exact official URL visited for each requirement and note the date verified.
```
