# Database Search Strings (PRISMA 2020 Compliant)

All queries below implement the exact terms and date bounds (`2003`–`2026`) defined in [`config/search_config.yaml`](../config/search_config.yaml) and [`protocol/handoff.md`](../protocol/handoff.md). Record the **exact retrieval date** and **raw hit count** for every database in `literature/prisma_flow_counts.csv`.

---

## 1. Web of Science Core Collection (SSCI / ESCI)

**Field**: `TS=` (Topic: Title, Abstract, Author Keywords, Keywords Plus)  
**Document Types**: Article, Proceedings Paper, Early Access, Review (flag reviews separately during screening)  
**Timespan**: `2003-01-01` to `2026-12-31`

```text
TS=(("e-government" OR "electronic government" OR "digital government" OR "digital public service*" OR "municipal DX" OR "smart governance")
AND
("trust in government" OR "public trust" OR "citizen trust" OR "institutional trust" OR "political trust")
AND
("survey" OR "empirical" OR "structural equation" OR "regression" OR "correlation" OR "experiment"))
AND PY=(2003-2026)
```

*Export format*: Tab-delimited or RIS / BibTeX (**Full Record and Cited References**). Save locally under Google Drive / `data/raw/lit_exports/wos_*.ris` (never commit raw exports if copyrighted).

---

## 2. Scopus

**Field**: `TITLE-ABS-KEY()`  
**Timespan**: `PUBYEAR > 2002 AND PUBYEAR < 2027`

```text
TITLE-ABS-KEY(("e-government" OR "electronic government" OR "digital government" OR "digital public service*" OR "municipal DX" OR "smart governance")
AND
("trust in government" OR "public trust" OR "citizen trust" OR "institutional trust" OR "political trust")
AND
("survey" OR "empirical" OR "structural equation" OR "regression" OR "correlation" OR "experiment"))
AND PUBYEAR > 2002 AND PUBYEAR < 2027
```

*Export format*: CSV or RIS including DOI, Title, Authors, Year, Source title, Abstract, Author Keywords, Document Type. Save as `data/raw/lit_exports/scopus_*.csv`.

---

## 3. ProQuest / EBSCOhost (Business Source Complete / Academic Search Complete)

### EBSCOhost (Boolean/Phrase, TX/AB/TI)
```text
(TI("e-government" OR "electronic government" OR "digital government" OR "digital public service*" OR "municipal DX" OR "smart governance") OR AB("e-government" OR "electronic government" OR "digital government" OR "digital public service*" OR "municipal DX" OR "smart governance"))
AND
(TI("trust in government" OR "public trust" OR "citizen trust" OR "institutional trust" OR "political trust") OR AB("trust in government" OR "public trust" OR "citizen trust" OR "institutional trust" OR "political trust"))
AND
AB("survey" OR "empirical" OR "structural equation" OR "regression" OR "correlation" OR "experiment")
```
*Limiters*: Published Date `200301-202612`.

### ProQuest
```text
noft(("e-government" OR "electronic government" OR "digital government" OR "digital public service*" OR "municipal DX" OR "smart governance"))
AND
noft(("trust in government" OR "public trust" OR "citizen trust" OR "institutional trust" OR "political trust"))
AND
ab(("survey" OR "empirical" OR "structural equation" OR "regression" OR "correlation" OR "experiment"))
```
*Limiters*: `2003-01-01` to `2026-12-31`.

---

## 4. OpenAlex API (Structured `filter=` + `select=` — Executed in Notebook 02)

Per `GEMINI.md`, do **NOT** use ambiguous top-level `search=`. Notebook 02 uses structured `filter=` with `title_and_abstract.search:` inside `filter` and minimal `select=`:

- **Endpoint**: `https://api.openalex.org/works`
- **Auth**: `OPENALEX_API_KEY` from environment variable / Colab Secrets (never hardcoded)
- **Filter structure**:
  ```text
  title_and_abstract.search:("e-government" OR "electronic government" OR "digital government" OR "digital public service" OR "smart governance") AND ("trust in government" OR "public trust" OR "citizen trust" OR "institutional trust" OR "political trust") AND ("survey" OR "empirical" OR "structural equation" OR "regression" OR "correlation" OR "experiment"),publication_year:2003-2026
  ```
- **Select fields**:
  ```text
  id,doi,title,publication_year,type,authorships,primary_location,cited_by_count,abstract_inverted_index
  ```

---

## 5. Grey Literature (SSRN, OSF Preprints, dg.o, EGOV)

- **SSRN** (`https://www.ssrn.com/`): Search `"digital government" "trust"` and `"e-government" "citizen trust"`, date `2003–2026`.
- **OSF Preprints** (`https://osf.io/preprints/`): Search `("e-government" OR "digital government") AND ("trust in government" OR "citizen trust")`.
- **ACM Digital Library (dg.o Proceedings)** & **Springer (EGOV / IFIP WG 8.5)**: Use the Scopus/WoS core Boolean string scoped to proceedings title `"dg.o"` or `"EGOV"` / `"Electronic Government"`.

---

## 6. Search Log Template

| Database | Exact Date Run | Filters / Limits Applied | Raw Records Returned | Export Filename |
| :--- | :--- | :--- | :--- | :--- |
| Web of Science Core Collection | YYYY-MM-DD | SSCI/ESCI, 2003–2026 | | `wos_export.ris` |
| Scopus | YYYY-MM-DD | TITLE-ABS-KEY, 2003–2026 | | `scopus_export.csv` |
| ProQuest / EBSCOhost | YYYY-MM-DD | TI/AB, 2003–2026 | | `ebsco_export.ris` |
| OpenAlex API | YYYY-MM-DD | `filter=` + `select=`, 2003–2026 | | `openalex_works.jsonl` |
| Grey Literature (SSRN/OSF/dg.o/EGOV) | YYYY-MM-DD | 2003–2026 | | `grey_lit.csv` |
