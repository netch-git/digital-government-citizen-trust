#!/usr/bin/env python3
"""Build 4-layer zero-paywall open-data panel master tables for digital government & citizen trust.

Sources (100% free, zero-login official open APIs):
  - UN EKAP (2003-2026, 194 economies): https://ekap.desa.un.org/api/export/csv?year=...
  - World Bank WGI (1996-2025, 207 economies, source=3, 2026 revision): GOV_WGI_*.EST
  - World Bank WDI (1996-2025, 202 economies): NY.GDP.PCAP.PP.KD, IT.NET.USER.ZS, SP.URB.TOTL.IN.ZS
  - Track 1: OECD How's Life SDMX (2006-2025, 47 countries, ~887 country-years): 14_3 Trust in government, 14_2 Police, 14_6 Corruption, 14_4 Stakeholder
  - Track 2a: OECD Trust Survey SDMX (2021-2023, 32 countries): National/Local/Civil Service trust + service satisfaction/responsiveness/fairness/voice
  - Track 2b: Eurostat isoc_ciegi_ac (2008-2026, 44 European countries): actual citizen e-gov usage (one-way info vs two-way forms)
  - Track 3: Wellcome Global Monitor / OWID (2020, 107 countries worldwide): share who trust national government

Outputs:
  - data/processed/open_macro_country_year.csv
  - data/processed/panel_oecd_hsl_20yr.csv          (Track 1)
  - data/processed/panel_oecd_trust_multilevel.csv  (Track 2a)
  - data/processed/panel_eurostat_usage_trust.csv   (Track 2b)
  - data/processed/crosssec_global_107.csv          (Track 3)
  - data/processed/open_panel_manifest.json
  - audited_outputs/tables/table_s1_open_panel_coverage.csv
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

WB_API_BASE = "https://api.worldbank.org/v2"
WGI_INDICATORS = {
    "GOV_WGI_GE.EST": "wgi_ge",
    "GOV_WGI_CC.EST": "wgi_cc",
    "GOV_WGI_VA.EST": "wgi_va",
    "GOV_WGI_RL.EST": "wgi_rl",
    "GOV_WGI_RQ.EST": "wgi_rq",
    "GOV_WGI_PV.EST": "wgi_pv",
}
WDI_INDICATORS = {
    "NY.GDP.PCAP.PP.KD": "gdp_pc_ppp",
    "IT.NET.USER.ZS": "internet_users_pct",
    "SP.URB.TOTL.IN.ZS": "urban_pct",
}
UN_EKAP_WAVES = [2003, 2004, 2005, 2008, 2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024, 2026]
ISO3_RE = re.compile(r"^[A-Z]{3}$")

AGGREGATE_CODES = {
    "WLD", "EAS", "ECS", "LCN", "MEA", "NAC", "SAS", "SSF", "OED", "EUU", "EMU",
    "HIC", "UMC", "LMC", "LIC", "ARB", "CEB", "CSS", "EAP", "ECA", "EAR", "FCS",
    "HPC", "IBD", "IBT", "IDA", "IDB", "IDX", "LAC", "LDC", "LMY", "LTE", "MNA",
    "MIC", "NOC", "OEC", "OSS", "PRE", "PSS", "PST", "SSA", "SST", "TEA", "TEC",
    "TLA", "TMN", "TSA", "TSS",
}

EUROSTAT_ISO2_TO_ISO3 = {
    "AL": "ALB", "AT": "AUT", "BA": "BIH", "BE": "BEL", "BG": "BGR",
    "CH": "CHE", "CY": "CYP", "CZ": "CZE", "DE": "DEU", "DK": "DNK",
    "EE": "EST", "EL": "GRC", "ES": "ESP", "FI": "FIN", "FR": "FRA",
    "HR": "HRV", "HU": "HUN", "IE": "IRL", "IS": "ISL", "IT": "ITA",
    "LT": "LTU", "LU": "LUX", "LV": "LVA", "ME": "MNE", "MK": "MKD",
    "MT": "MLT", "NL": "NLD", "NO": "NOR", "PL": "POL", "PT": "PRT",
    "RO": "ROU", "RS": "SRB", "SE": "SWE", "SI": "SVN", "SK": "SVK",
    "TR": "TUR", "UK": "GBR", "XK": "XKX", "UA": "UKR",
}


def is_valid_iso3(code: Any) -> bool:
    if not isinstance(code, str):
        return False
    c = code.strip().upper()
    return bool(ISO3_RE.match(c)) and c not in AGGREGATE_CODES


def fetch_text(url: str, timeout: int = 35, retries: int = 3) -> str:
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Academic Reproducible Open-Data Pipeline)"},
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8-sig", errors="replace")
        except Exception as exc:
            last_err = exc
            time.sleep(0.8 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def to_float(v: Any) -> float | None:
    if v is None:
        return None
    s = str(v).strip()
    if not s or s.lower() in ("nan", "none", "null", "na"):
        return None
    try:
        val = float(s)
        return val if math.isfinite(val) else None
    except ValueError:
        return None


def fetch_world_bank(
    indicator: str,
    source_id: int | None,
    year_min: int,
    year_max: int,
) -> dict[tuple[str, int], float]:
    out: dict[tuple[str, int], float] = {}
    page = 1
    while True:
        params: dict[str, Any] = {
            "format": "json",
            "per_page": 20000,
            "date": f"{year_min}:{year_max}",
            "page": page,
        }
        if source_id is not None:
            params["source"] = source_id
        url = f"{WB_API_BASE}/country/all/indicator/{indicator}?{urllib.parse.urlencode(params)}"
        payload = json.loads(fetch_text(url, timeout=45))
        if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
            break
        meta, records = payload[0], payload[1]
        for rec in records:
            iso3 = str(rec.get("countryiso3code") or "").strip().upper()
            if not is_valid_iso3(iso3):
                continue
            val = to_float(rec.get("value"))
            if val is None:
                continue
            try:
                yr = int(rec.get("date"))
            except Exception:
                continue
            out[(iso3, yr)] = val
        if page >= int(meta.get("pages", 1)):
            break
        page += 1
    return out


def fetch_un_ekap_annual(raw_cache_dir: Path, year_min: int, year_max: int) -> dict[tuple[str, int], dict[str, float]]:
    """Load UN EKAP from local cache if present, else fetch all 13 official waves from ekap.desa.un.org."""
    raw_by_country: dict[str, dict[int, dict[str, float]]] = {}
    local_files = sorted(raw_cache_dir.glob("*.csv")) if raw_cache_dir.exists() else []

    if local_files:
        print(f"[UN EKAP] Loading local CSV cache: {local_files[0].name}")
        raw_rows = list(csv.reader(local_files[0].open("r", encoding="utf-8-sig")))
        header = [h.strip() for h in raw_rows[0]]
        n_cols = len(header)
        idx_map = {h.lower(): i for i, h in enumerate(header)}
        for row in raw_rows[1:]:
            if not row or not any(row):
                continue
            if len(row) > n_cols:
                extra = len(row) - n_cols
                row = [row[0], ",".join(row[1 : 2 + extra]).strip()] + row[2 + extra :]
            if len(row) != n_cols:
                continue
            iso3 = row[idx_map.get("country code", 0)].strip().upper()
            if not is_valid_iso3(iso3):
                continue
            yr_v = to_float(row[idx_map.get("year", 5)])
            if yr_v is None:
                continue
            yr = int(round(yr_v))
            metrics = {}
            for m in ("egdi", "osi", "tii", "hci", "epi"):
                if m in idx_map:
                    mv = to_float(row[idx_map[m]])
                    if mv is not None:
                        metrics[m] = mv
            if metrics:
                raw_by_country.setdefault(iso3, {})[yr] = metrics
    else:
        print("[UN EKAP] Fetching 13 official waves (2003-2026) from https://ekap.desa.un.org/api/export/csv ...")
        for yr in UN_EKAP_WAVES:
            txt = fetch_text(f"https://ekap.desa.un.org/api/export/csv?year={yr}", timeout=30)
            raw_rows = list(csv.reader(io.StringIO(txt)))
            if not raw_rows:
                continue
            header = [h.strip() for h in raw_rows[0]]
            n_cols = len(header)
            idx_map = {h.lower(): i for i, h in enumerate(header)}
            for row in raw_rows[1:]:
                if not row or not any(row):
                    continue
                if len(row) > n_cols:
                    extra = len(row) - n_cols
                    row = [row[0], ",".join(row[1 : 2 + extra]).strip()] + row[2 + extra :]
                if len(row) != n_cols:
                    continue
                iso3 = row[idx_map.get("country code", 0)].strip().upper()
                if not is_valid_iso3(iso3):
                    continue
                metrics = {}
                for m in ("egdi", "osi", "tii", "hci", "epi"):
                    if m in idx_map:
                        mv = to_float(row[idx_map[m]])
                        if mv is not None:
                            metrics[m] = mv
                if metrics:
                    raw_by_country.setdefault(iso3, {})[yr] = metrics
            time.sleep(0.1)

    # Expand to annual grid: nearest-prior wave (no look-ahead) + linear interpolation sensitivity
    annual: dict[tuple[str, int], dict[str, float]] = {}
    for iso3, wave_map in raw_by_country.items():
        obs_years = sorted(wave_map.keys())
        for yr in range(year_min, year_max + 1):
            rec: dict[str, float] = {}
            rec["egdi_wave_observed"] = 1.0 if yr in wave_map else 0.0
            for m in ("egdi", "osi", "tii", "hci", "epi"):
                # Nearest prior wave <= yr
                prior_yrs = [y for y in obs_years if y <= yr and m in wave_map[y]]
                if prior_yrs:
                    rec[m] = wave_map[prior_yrs[-1]][m]
                # Linear interpolation inside observed span
                next_yrs = [y for y in obs_years if y >= yr and m in wave_map[y]]
                if prior_yrs and next_yrs:
                    y0, y1 = prior_yrs[-1], next_yrs[0]
                    if y0 == y1:
                        rec[f"{m}_interp"] = wave_map[y0][m]
                    else:
                        v0, v1 = wave_map[y0][m], wave_map[y1][m]
                        rec[f"{m}_interp"] = v0 + (v1 - v0) * ((yr - y0) / (y1 - y0))
            if len(rec) > 1:
                annual[(iso3, yr)] = rec
    return annual


def build_macro_master(raw_dir: Path, year_min: int = 1996, year_max: int = 2026) -> dict[tuple[str, int], dict[str, float]]:
    macro: dict[tuple[str, int], dict[str, float]] = {}

    print("[WB WGI] Fetching 6 WGI dimensions (source=3, 1996-2025)...")
    for code, col in WGI_INDICATORS.items():
        series = fetch_world_bank(code, source_id=3, year_min=year_min, year_max=year_max)
        for k, v in series.items():
            macro.setdefault(k, {})[col] = v
        print(f"  {col}: {len(series)} obs")

    print("[WB WDI] Fetching GDP per capita PPP, Internet users %, Urbanization %...")
    for code, col in WDI_INDICATORS.items():
        series = fetch_world_bank(code, source_id=None, year_min=year_min, year_max=year_max)
        for k, v in series.items():
            macro.setdefault(k, {})[col] = v
            if col == "gdp_pc_ppp" and v > 0:
                macro[k]["log_gdp_pc"] = math.log(v)
        print(f"  {col}: {len(series)} obs")

    ekap = fetch_un_ekap_annual(raw_dir / "un_ekap", year_min=2003, year_max=year_max)
    for k, d in ekap.items():
        macro.setdefault(k, {}).update(d)
    print(f"[UN EKAP] Harmonized annual grid: {len(ekap)} country-year rows")

    # Compute wgi_composite and backward 3-year moving averages
    wgi_cols = list(WGI_INDICATORS.values())
    by_iso: dict[str, list[int]] = {}
    for iso3, yr in macro:
        by_iso.setdefault(iso3, []).append(yr)
    for iso3, yrs in by_iso.items():
        for yr in sorted(yrs):
            row = macro[(iso3, yr)]
            vals = [row[c] for c in wgi_cols if c in row]
            if vals:
                row["wgi_composite"] = sum(vals) / len(vals)
        for yr in sorted(yrs):
            row = macro[(iso3, yr)]
            for c in [*wgi_cols, "wgi_composite"]:
                win = [macro[(iso3, y)][c] for y in (yr - 2, yr - 1, yr) if (iso3, y) in macro and c in macro[(iso3, y)]]
                if win:
                    row[f"{c}_ma3"] = sum(win) / len(win)

    return macro


def fetch_oecd_hsl_track1() -> dict[tuple[str, int], dict[str, float]]:
    """Track 1: OECD How's Life SDMX (2006-2025, 47 countries)."""
    print("[Track 1] Fetching OECD How's Life SDMX (14_3 Trust in gov, 14_2 Police, 14_6 Corruption, 14_4 Stakeholder)...")
    url = "https://sdmx.oecd.org/public/rest/data/OECD.WISE.WDP,DSD_HSL@DF_HSL_FWB,1.2/.14_3+14_2+14_6+14_4.......?startPeriod=2006&format=csvfilewithlabels"
    txt = fetch_text(url, timeout=45)
    m_map = {
        "14_3": "trust_gov",
        "14_2": "trust_police",
        "14_6": "corruption_pct",
        "14_4": "stakeholder_engagement",
    }
    panel: dict[tuple[str, int], dict[str, float]] = {}
    for r in csv.DictReader(io.StringIO(txt)):
        if r.get("SEX") != "_T" or r.get("AGE") != "_T" or r.get("EDUCATION_LEV") != "_T":
            continue
        code = (r.get("MEASURE") or "").strip()
        if code not in m_map:
            continue
        iso3 = (r.get("REF_AREA") or "").strip().upper()
        if not is_valid_iso3(iso3):
            continue
        yr_v = to_float(r.get("TIME_PERIOD"))
        val = to_float(r.get("OBS_VALUE"))
        if yr_v is None or val is None:
            continue
        panel.setdefault((iso3, int(round(yr_v))), {})[m_map[code]] = round(val, 4)
    print(f"  Track 1 parsed: {len(panel)} country-years across {len({k[0] for k in panel})} countries")
    return panel


def fetch_oecd_trust_track2a() -> dict[tuple[str, int], dict[str, float]]:
    """Track 2a: OECD Trust Survey (2021-2023, 32 countries)."""
    print("[Track 2a] Fetching OECD Trust Survey (2021/2023) SDMX...")
    flows = [
        "https://sdmx.oecd.org/public/rest/data/OECD.GOV.GIP,DSD_GOV_INT@DF_GOV_TDG_2025,1.1/all?format=csvfilewithlabels",
        "https://sdmx.oecd.org/public/rest/data/OECD.GOV.GIP,DSD_GOV_INT@DF_GOV_SPS_2025,1.1/all?format=csvfilewithlabels",
        "https://sdmx.oecd.org/public/rest/data/OECD.GOV.GIP,DSD_GOV_TDG_SPS_GPC@DF_GOV_TDG_SPS_GPC_2023,1.0/all?format=csvfilewithlabels",
    ]
    target_map = {
        ("TRUST_NG", "HMH"): "trust_national_gov",
        ("TRUST_LG", "HMH"): "trust_local_gov",
        ("TRUST_CS", "HMH"): "trust_civil_service",
        ("TRUST_S_AS", "SAT"): "service_satisfaction",
        ("TRUST_CONS", "LIK"): "responsiveness",
        ("TRUST_AD_F", "LIK"): "fairness",
        ("TRUST_PE_EXT", "CON"): "political_voice",
    }
    panel: dict[tuple[str, int], dict[str, float]] = {}
    for url in flows:
        txt = fetch_text(url, timeout=45)
        for r in csv.DictReader(io.StringIO(txt)):
            key_ms = ((r.get("MEASURE") or "").strip(), (r.get("SCALE") or "").strip())
            if key_ms not in target_map:
                continue
            iso3 = (r.get("REF_AREA") or "").strip().upper()
            if not is_valid_iso3(iso3):
                continue
            yr_s = (r.get("TIME_PERIOD") or "").strip()
            if yr_s not in ("2021", "2023", "2025"):
                continue
            val = to_float(r.get("OBS_VALUE"))
            if val is None:
                continue
            cell = panel.setdefault((iso3, int(yr_s)), {})
            col = target_map[key_ms]
            if col not in cell:
                cell[col] = round(val, 4)
    print(f"  Track 2a parsed: {len(panel)} country-waves across {len({k[0] for k in panel})} countries")
    return panel


def fetch_eurostat_usage_track2b() -> dict[tuple[str, int], dict[str, float]]:
    """Track 2b: Eurostat isoc_ciegi_ac (2008-2026, 44 European countries)."""
    print("[Track 2b] Fetching Eurostat isoc_ciegi_ac (citizen e-gov interaction: info vs forms)...")
    url = (
        "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/isoc_ciegi_ac"
        "?format=JSON&lang=en&unit=PC_IND&ind_type=IND_TOTAL"
        "&indic_is=I_IUGOV12&indic_is=I_IUGOV1&indic_is=I_IGOV12IF&indic_is=I_IGOV12RT"
    )
    d = json.loads(fetch_text(url, timeout=35))
    dim_ids = d["id"]
    dim_sizes = d["size"]
    cat_maps = []
    for dim in dim_ids:
        idx_dict = d["dimension"][dim]["category"]["index"]
        inv = {pos: code for code, pos in idx_dict.items()}
        cat_maps.append(inv)

    strides = [1] * len(dim_sizes)
    for i in range(len(dim_sizes) - 2, -1, -1):
        strides[i] = strides[i + 1] * dim_sizes[i + 1]

    ind_to_col = {
        "I_IUGOV12": "egov_any_use",
        "I_IUGOV1": "egov_any_use",
        "I_IGOV12IF": "egov_info_oneway",
        "I_IGOV12RT": "egov_forms_twoway",
    }
    panel: dict[tuple[str, int], dict[str, float]] = {}
    for flat_k, raw_v in (d.get("value") or {}).items():
        val = to_float(raw_v)
        if val is None:
            continue
        idx = int(flat_k)
        coords = {}
        for i, dim in enumerate(dim_ids):
            pos = (idx // strides[i]) % dim_sizes[i]
            coords[dim] = cat_maps[i][pos]
        geo2 = coords.get("geo", "")
        iso3 = EUROSTAT_ISO2_TO_ISO3.get(geo2)
        if not iso3:
            continue
        ind = coords.get("indic_is", "")
        col = ind_to_col.get(ind)
        if not col:
            continue
        yr_v = to_float(coords.get("time"))
        if yr_v is None:
            continue
        panel.setdefault((iso3, int(round(yr_v))), {})[col] = round(val, 4)

    print(f"  Track 2b parsed: {len(panel)} country-years across {len({k[0] for k in panel})} European countries")
    return panel


def fetch_global_107_track3() -> dict[tuple[str, int], dict[str, float]]:
    """Track 3: Wellcome Global Monitor / OWID share-who-trust-government (107 countries)."""
    print("[Track 3] Fetching OWID / Wellcome Global Monitor (107 countries worldwide)...")
    url = "https://ourworldindata.org/grapher/share-who-trust-government.csv?v=1&csvType=full&useColumnShortNames=true"
    txt = fetch_text(url, timeout=30)
    out: dict[tuple[str, int], dict[str, float]] = {}
    for r in csv.DictReader(io.StringIO(txt)):
        iso3 = (r.get("code") or "").strip().upper()
        if not is_valid_iso3(iso3):
            continue
        yr_v = to_float(r.get("year"))
        val = to_float(r.get("trust_the_national_government_in_this_country"))
        if yr_v is None or val is None:
            continue
        out[(iso3, int(round(yr_v)))] = {"trust_national_gov": round(val, 4)}
    print(f"  Track 3 parsed: {len(out)} country obs across {len({k[0] for k in out})} countries")
    return out


def attach_macro_lags(
    base_panel: dict[tuple[str, int], dict[str, float]],
    macro: dict[tuple[str, int], dict[str, float]],
    include_lead1: bool = False,
) -> list[dict[str, Any]]:
    macro_vars = [
        "egdi", "egdi_interp", "osi", "tii", "hci", "epi",
        "wgi_ge", "wgi_cc", "wgi_va", "wgi_rl", "wgi_rq", "wgi_pv", "wgi_composite", "wgi_ge_ma3",
        "log_gdp_pc", "internet_users_pct", "urban_pct",
    ]
    rows: list[dict[str, Any]] = []
    for (iso3, yr) in sorted(base_panel.keys()):
        row: dict[str, Any] = {"iso3_country_code": iso3, "year": yr}
        row.update(base_panel[(iso3, yr)])
        m_t0 = macro.get((iso3, yr), {})
        m_l1 = macro.get((iso3, yr - 1), {})
        m_l2 = macro.get((iso3, yr - 2), {})
        for v in macro_vars:
            if v in m_t0:
                row[f"{v}_t0"] = round(m_t0[v], 6)
            if v in m_l1:
                row[f"{v}_lag1"] = round(m_l1[v], 6)
            if v in m_l2:
                row[f"{v}_lag2"] = round(m_l2[v], 6)
        if include_lead1:
            m_f1 = macro.get((iso3, yr + 1), {})
            for v in ("egdi", "osi", "epi", "wgi_ge"):
                if v in m_f1:
                    row[f"{v}_lead1"] = round(m_f1[v], 6)
        rows.append(row)
    return rows


def write_dict_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    cols: list[str] = []
    seen: set[str] = set()
    for pref in ("iso3_country_code", "year"):
        if pref in rows[0]:
            cols.append(pref)
            seen.add(pref)
    for r in rows:
        for k in r.keys():
            if k not in seen:
                cols.append(k)
                seen.add(k)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def summarize_dataset(name: str, rows: list[dict[str, Any]], key_vars: list[str], source_note: str) -> list[dict[str, Any]]:
    out = []
    for var in key_vars:
        valid = [r for r in rows if r.get(var) not in (None, "")]
        ctries = {r["iso3_country_code"] for r in valid}
        yrs = [int(r["year"]) for r in valid]
        out.append({
            "dataset": name,
            "variable": var,
            "n_obs": len(valid),
            "n_countries": len(ctries),
            "year_min": min(yrs) if yrs else "",
            "year_max": max(yrs) if yrs else "",
            "source": source_note,
        })
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Build 4-layer zero-paywall open-data panels.")
    parser.add_argument("--raw-dir", default="data/raw")
    parser.add_argument("--out-dir", default="data/processed")
    parser.add_argument("--tables-dir", default="audited_outputs/tables")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    out_dir = Path(args.out_dir)
    tables_dir = Path(args.tables_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    tables_dir.mkdir(parents=True, exist_ok=True)

    macro = build_macro_master(raw_dir)
    macro_rows = [{"iso3_country_code": k[0], "year": k[1], **v} for k, v in sorted(macro.items())]
    write_dict_csv(out_dir / "open_macro_country_year.csv", macro_rows)

    # Track 1: OECD How's Life 20-year panel (47 countries, 2006-2025)
    t1_raw = fetch_oecd_hsl_track1()
    t1_rows = attach_macro_lags(t1_raw, macro, include_lead1=True)
    write_dict_csv(out_dir / "panel_oecd_hsl_20yr.csv", t1_rows)

    # Track 2a: OECD Trust Survey (32 countries, 2021-2023)
    t2a_raw = fetch_oecd_trust_track2a()
    t2a_rows = attach_macro_lags(t2a_raw, macro, include_lead1=False)
    write_dict_csv(out_dir / "panel_oecd_trust_multilevel.csv", t2a_rows)

    # Track 2b: Eurostat actual citizen e-gov usage merged with Track 1 trust_gov
    t2b_usage = fetch_eurostat_usage_track2b()
    t2b_merged: dict[tuple[str, int], dict[str, float]] = {}
    for k, u_vals in t2b_usage.items():
        if k in t1_raw and "trust_gov" in t1_raw[k]:
            cell = dict(u_vals)
            cell["trust_gov"] = t1_raw[k]["trust_gov"]
            if "trust_police" in t1_raw[k]:
                cell["trust_police"] = t1_raw[k]["trust_police"]
            if "corruption_pct" in t1_raw[k]:
                cell["corruption_pct"] = t1_raw[k]["corruption_pct"]
            # Lagged usage (t-1) from Eurostat
            prev_u = t2b_usage.get((k[0], k[1] - 1), {})
            for uv in ("egov_any_use", "egov_info_oneway", "egov_forms_twoway"):
                if uv in prev_u:
                    cell[f"{uv}_lag1"] = prev_u[uv]
            t2b_merged[k] = cell
    t2b_rows = attach_macro_lags(t2b_merged, macro, include_lead1=False)
    write_dict_csv(out_dir / "panel_eurostat_usage_trust.csv", t2b_rows)

    # Track 3: Global 107 countries (Wellcome / OWID)
    t3_raw = fetch_global_107_track3()
    t3_rows = attach_macro_lags(t3_raw, macro, include_lead1=False)
    write_dict_csv(out_dir / "crosssec_global_107.csv", t3_rows)

    # Coverage summary table (audited output)
    cov_rows: list[dict[str, Any]] = []
    cov_rows.extend(summarize_dataset("open_macro_country_year", macro_rows, ["egdi", "osi", "epi", "wgi_ge", "wgi_composite", "log_gdp_pc", "internet_users_pct"], "UN EKAP + WB WGI/WDI"))
    cov_rows.extend(summarize_dataset("Track1_OECD_HSL_20yr", t1_rows, ["trust_gov", "trust_police", "corruption_pct", "egdi_lag1", "wgi_ge_lag1"], "OECD.WISE.WDP DF_HSL_FWB"))
    cov_rows.extend(summarize_dataset("Track2a_OECD_Trust_Levels", t2a_rows, ["trust_national_gov", "trust_local_gov", "trust_civil_service", "service_satisfaction", "responsiveness"], "OECD.GOV.GIP Trust Survey"))
    cov_rows.extend(summarize_dataset("Track2b_Eurostat_Usage_x_Trust", t2b_rows, ["trust_gov", "egov_any_use", "egov_info_oneway", "egov_forms_twoway", "egov_forms_twoway_lag1"], "Eurostat isoc_ciegi_ac x OECD HSL"))
    cov_rows.extend(summarize_dataset("Track3_Global_107_CrossSec", t3_rows, ["trust_national_gov", "egdi_lag1", "wgi_ge_lag1", "log_gdp_pc_lag1"], "Wellcome Global Monitor / OWID"))
    write_dict_csv(tables_dir / "table_s1_open_panel_coverage.csv", cov_rows)

    manifest = {
        "built_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "track1_rows": len(t1_rows),
        "track2a_rows": len(t2a_rows),
        "track2b_rows": len(t2b_rows),
        "track3_rows": len(t3_rows),
    }
    (out_dir / "open_panel_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"\n[DONE] 4-Layer Open Panel Master Built: {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
