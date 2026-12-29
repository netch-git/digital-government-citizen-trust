#!/usr/bin/env python3
"""Build country-year macro master tables (UN EKAP, World Bank WGI/WDI, OECD Trust Survey).

Usage:
  python3 src/01_build_macro_master.py --mode pilot
  python3 src/01_build_macro_master.py --mode full

Raw inputs (gitignored):
  - data/raw/un_ekap/*.csv or *.xlsx   (exported from https://ekap.desa.un.org/)
  - data/raw/wgi/*.csv or *.xlsx       (optional local fallback; otherwise World Bank API v2)
  - data/raw/wdi/*.csv                 (optional local fallback; otherwise World Bank API v2)
  - data/raw/oecd_trust/*.csv          (exported from https://www.oecd.org/en/data/datasets/oecd-trust-survey-data.html)

Outputs:
  - data/processed/macro_country_year_master.csv (+ .parquet if pyarrow installed)
  - data/processed/oecd_panel_master.csv (+ .parquet if pyarrow installed)
  - audited_outputs/tables/table_s1_macro_data_coverage.csv
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import requests
import yaml

WB_API_BASE = "https://api.worldbank.org/v2"
WGI_INDICATORS = {
    "GOV_WGI_GE.EST": "wgi_ge",
    "GOV_WGI_CC.EST": "wgi_cc",
    "GOV_WGI_VA.EST": "wgi_va",
    "GOV_WGI_RL.EST": "wgi_rl",
    "GOV_WGI_RQ.EST": "wgi_rq",
    "GOV_WGI_PV.EST": "wgi_pv",
}
WDI_GDP_INDICATOR = "NY.GDP.PCAP.PP.KD"
PILOT_COUNTRIES = ["USA", "JPN", "KOR", "DEU", "GBR", "FRA", "CHN", "BRA", "IND", "EST"]
ISO3_RE = re.compile(r"^[A-Z]{3}$")

# Common regional aggregate codes sometimes present in World Bank/UN tables
AGGREGATE_CODES = {
    "WLD", "EAS", "ECS", "LCN", "MEA", "NAC", "SAS", "SSF", "OED", "EUU", "EMU",
    "HIC", "UMC", "LMC", "LIC", "ARB", "CEB", "CSS", "EAP", "ECA", "EAR", "FCS",
    "HPC", "IBD", "IBT", "IDA", "IDB", "IDX", "LAC", "LDC", "LMY", "LTE", "MNA",
    "MIC", "NOC", "OEC", "OSS", "PRE", "PSS", "PST", "SSA", "SST", "TEA", "TEC",
    "TLA", "TMN", "TSA", "TSS",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def is_valid_iso3(code: Any) -> bool:
    if not isinstance(code, str):
        return False
    c = code.strip().upper()
    return bool(ISO3_RE.match(c)) and c not in AGGREGATE_CODES


def load_config(config_path: Path) -> dict[str, Any]:
    with config_path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def fetch_world_bank_indicator(
    indicator: str,
    col_name: str,
    source_id: int | None,
    year_min: int,
    year_max: int,
    countries: list[str] | None = None,
    timeout: int = 45,
) -> pd.DataFrame:
    """Fetch an indicator series from World Bank API v2."""
    country_seg = ";".join(countries) if countries else "all"
    url = f"{WB_API_BASE}/country/{country_seg}/indicator/{indicator}"
    params: dict[str, Any] = {
        "format": "json",
        "per_page": 20000,
        "date": f"{year_min}:{year_max}",
    }
    if source_id is not None:
        params["source"] = source_id

    rows: list[dict[str, Any]] = []
    page = 1
    while True:
        params["page"] = page
        resp = requests.get(url, params=params, timeout=timeout)
        resp.raise_for_status()
        payload = resp.json()
        if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
            break
        meta, records = payload[0], payload[1]
        for rec in records:
            iso3 = str(rec.get("countryiso3code") or "").strip().upper()
            if not is_valid_iso3(iso3):
                continue
            year_raw = rec.get("date")
            val = rec.get("value")
            if year_raw is None or val is None:
                continue
            try:
                year = int(year_raw)
                val_f = float(val)
            except (TypeError, ValueError):
                continue
            rows.append(
                {
                    "iso3_country_code": iso3,
                    "year": year,
                    col_name: val_f,
                }
            )
        pages = int(meta.get("pages", 1))
        if page >= pages:
            break
        page += 1
    return pd.DataFrame(rows, columns=["iso3_country_code", "year", col_name])


def load_local_wgi(raw_wgi_dir: Path, year_min: int, year_max: int) -> pd.DataFrame | None:
    """Optional local CSV/XLSX fallback for World Bank WGI."""
    if not raw_wgi_dir.exists():
        return None
    files = sorted(list(raw_wgi_dir.glob("*.csv")) + list(raw_wgi_dir.glob("*.xlsx")))
    if not files:
        return None
    frames = []
    for path in files:
        df = pd.read_excel(path) if path.suffix.lower() == ".xlsx" else pd.read_csv(path)
        cols_lower = {c.lower().strip(): c for c in df.columns}
        iso_col = next((cols_lower[k] for k in ("iso3_country_code", "countryiso3code", "iso3", "code", "ref_area") if k in cols_lower), None)
        yr_col = next((cols_lower[k] for k in ("year", "time_period", "date") if k in cols_lower), None)
        if not iso_col or not yr_col:
            continue
        out = pd.DataFrame()
        out["iso3_country_code"] = df[iso_col].astype(str).str.strip().str.upper()
        out["year"] = pd.to_numeric(df[yr_col], errors="coerce").astype("Int64")
        for api_code, std_col in WGI_INDICATORS.items():
            short = std_col.replace("wgi_", "")
            match = next(
                (cols_lower[k] for k in (std_col, api_code.lower(), short, f"{short}.est") if k in cols_lower),
                None,
            )
            if match:
                out[std_col] = pd.to_numeric(df[match], errors="coerce")
        out = out[out["iso3_country_code"].apply(is_valid_iso3)]
        out = out[(out["year"] >= year_min) & (out["year"] <= year_max)]
        if len(out.columns) > 2:
            frames.append(out)
    if not frames:
        return None
    merged = pd.concat(frames, ignore_index=True)
    return merged.groupby(["iso3_country_code", "year"], as_index=False).mean(numeric_only=True)


def build_wgi_and_wdi(
    raw_dir: Path,
    year_min: int,
    year_max: int,
    countries: list[str] | None,
) -> tuple[pd.DataFrame, dict[str, str]]:
    """Load WGI (local fallback or API) and WDI GDP per capita PPP."""
    notes: dict[str, str] = {}
    wgi_df = load_local_wgi(raw_dir / "wgi", year_min, year_max)
    if wgi_df is not None and not wgi_df.empty:
        notes["wgi"] = "local_file"
        if countries:
            wgi_df = wgi_df[wgi_df["iso3_country_code"].isin(countries)]
    else:
        print("[INFO] Fetching World Bank WGI via API v2 (source=3)...")
        wgi_parts = []
        for api_code, std_col in WGI_INDICATORS.items():
            try:
                part = fetch_world_bank_indicator(
                    indicator=api_code,
                    col_name=std_col,
                    source_id=3,
                    year_min=year_min,
                    year_max=year_max,
                    countries=countries,
                )
                wgi_parts.append(part)
            except Exception as exc:
                print(f"[WARN] Could not fetch {api_code} from WB API: {exc}")
        if wgi_parts:
            wgi_df = wgi_parts[0]
            for part in wgi_parts[1:]:
                wgi_df = wgi_df.merge(part, on=["iso3_country_code", "year"], how="outer")
            notes["wgi"] = "world_bank_api_v2"
        else:
            wgi_df = pd.DataFrame(columns=["iso3_country_code", "year", *WGI_INDICATORS.values()])
            notes["wgi"] = "unavailable"

    for col in WGI_INDICATORS.values():
        if col not in wgi_df.columns:
            wgi_df[col] = np.nan

    wgi_cols = list(WGI_INDICATORS.values())
    wgi_df["wgi_composite"] = wgi_df[wgi_cols].mean(axis=1, skipna=True)

    # World Bank WDI: GDP per capita, PPP (constant 2021 international $)
    print("[INFO] Fetching World Bank WDI GDP per capita (PPP) via API v2...")
    try:
        wdi_df = fetch_world_bank_indicator(
            indicator=WDI_GDP_INDICATOR,
            col_name="gdp_pc_ppp",
            source_id=None,
            year_min=year_min,
            year_max=year_max,
            countries=countries,
        )
        wdi_df["log_gdp_pc"] = np.where(wdi_df["gdp_pc_ppp"] > 0, np.log(wdi_df["gdp_pc_ppp"]), np.nan)
        notes["wdi"] = "world_bank_api_v2"
    except Exception as exc:
        print(f"[WARN] Could not fetch WDI {WDI_GDP_INDICATOR}: {exc}")
        wdi_df = pd.DataFrame(columns=["iso3_country_code", "year", "gdp_pc_ppp", "log_gdp_pc"])
        notes["wdi"] = "unavailable"

    merged = wgi_df.merge(wdi_df, on=["iso3_country_code", "year"], how="outer")
    merged = merged.sort_values(["iso3_country_code", "year"]).reset_index(drop=True)

    # Backward-looking 3-year moving averages for WGI robustness checks
    for col in [*wgi_cols, "wgi_composite"]:
        merged[f"{col}_ma3"] = (
            merged.groupby("iso3_country_code")[col]
            .transform(lambda s: s.rolling(window=3, min_periods=1).mean())
        )
    return merged, notes


def standardize_un_ekap(raw_ekap_dir: Path, year_min: int, year_max: int) -> tuple[pd.DataFrame, str]:
    """Load and harmonize biennial UN EKAP exports (https://ekap.desa.un.org/) to annual panel."""
    if not raw_ekap_dir.exists():
        print(f"[WARN] {raw_ekap_dir} not found. Place UN EKAP CSV/XLSX export from https://ekap.desa.un.org/ there.")
        return pd.DataFrame(columns=["iso3_country_code", "year", "egdi", "osi", "tii", "hci", "epi", "losi"]), "missing"

    files = sorted(list(raw_ekap_dir.glob("*.csv")) + list(raw_ekap_dir.glob("*.xlsx")))
    if not files:
        print(f"[WARN] No CSV/XLSX found in {raw_ekap_dir}. Download from https://ekap.desa.un.org/.")
        return pd.DataFrame(columns=["iso3_country_code", "year", "egdi", "osi", "tii", "hci", "epi", "losi"]), "missing"

    col_aliases = {
        "iso3_country_code": ("iso3_country_code", "iso3", "iso code", "country code", "iso_alpha3"),
        "year": ("year", "survey year", "edition"),
        "egdi": ("egdi", "e-government index", "e-government development index", "egov index"),
        "osi": ("osi", "online service index"),
        "tii": ("tii", "telecommunication infrastructure index", "telecom infrastructure index"),
        "hci": ("hci", "human capital index"),
        "epi": ("epi", "e-participation index", "eparticipation index"),
        "losi": ("losi", "local online service index"),
    }

    frames = []
    for path in files:
        df = pd.read_excel(path) if path.suffix.lower() == ".xlsx" else pd.read_csv(path)
        lower_map = {re.sub(r"\s+", " ", c.strip().lower()): c for c in df.columns}
        out = pd.DataFrame()
        for target, aliases in col_aliases.items():
            matched = next((lower_map[a] for a in aliases if a in lower_map), None)
            if matched:
                out[target] = df[matched]
        if "iso3_country_code" not in out.columns or "year" not in out.columns:
            continue
        out["iso3_country_code"] = out["iso3_country_code"].astype(str).str.strip().str.upper()
        out["year"] = pd.to_numeric(out["year"], errors="coerce").astype("Int64")
        out = out[out["iso3_country_code"].apply(is_valid_iso3)]
        for metric in ("egdi", "osi", "tii", "hci", "epi", "losi"):
            if metric in out.columns:
                out[metric] = pd.to_numeric(out[metric], errors="coerce")
            else:
                out[metric] = np.nan
        frames.append(out[["iso3_country_code", "year", "egdi", "osi", "tii", "hci", "epi", "losi"]])

    if not frames:
        return pd.DataFrame(columns=["iso3_country_code", "year", "egdi", "osi", "tii", "hci", "epi", "losi"]), "unparsed"

    raw_ekap = pd.concat(frames, ignore_index=True)
    raw_ekap = raw_ekap.dropna(subset=["year"]).copy()
    raw_ekap["year"] = raw_ekap["year"].astype(int)
    raw_ekap = raw_ekap.groupby(["iso3_country_code", "year"], as_index=False).mean(numeric_only=True)

    # Expand to annual grid per country: keep nearest-prior (no look-ahead) AND linear interpolation sensitivity
    all_rows = []
    years_grid = list(range(year_min, year_max + 1))
    metrics = ["egdi", "osi", "tii", "hci", "epi", "losi"]
    for iso3, grp in raw_ekap.groupby("iso3_country_code"):
        g = grp.set_index("year").reindex(years_grid)
        g.index.name = "year"
        out_g = pd.DataFrame(index=g.index)
        out_g["iso3_country_code"] = iso3
        for m in metrics:
            out_g[m] = g[m].ffill()  # primary: nearest-prior wave
            out_g[f"{m}_interp"] = g[m].interpolate(method="linear", limit_area="inside")
        out_g["egdi_wave_observed"] = g["egdi"].notna().astype(int)
        all_rows.append(out_g.reset_index())

    annual = pd.concat(all_rows, ignore_index=True)
    return annual, f"local_files:{len(files)}"


def load_oecd_trust(raw_oecd_dir: Path) -> tuple[pd.DataFrame, str]:
    """Load harmonized OECD Survey on Drivers of Trust in Public Institutions CSV(s)."""
    cols = [
        "iso3_country_code", "year",
        "trust_national_gov", "trust_local_gov", "trust_civil_service",
        "service_satisfaction", "responsiveness", "fairness", "political_voice",
    ]
    if not raw_oecd_dir.exists():
        print(f"[WARN] {raw_oecd_dir} not found. Place OECD Trust Survey CSV from https://www.oecd.org/en/data/datasets/oecd-trust-survey-data.html there.")
        return pd.DataFrame(columns=cols), "missing"

    files = sorted(list(raw_oecd_dir.glob("*.csv")) + list(raw_oecd_dir.glob("*.xlsx")))
    if not files:
        return pd.DataFrame(columns=cols), "missing"

    frames = []
    for path in files:
        df = pd.read_excel(path) if path.suffix.lower() == ".xlsx" else pd.read_csv(path)
        lower_map = {re.sub(r"\s+", " ", c.strip().lower()): c for c in df.columns}
        iso_col = next((lower_map[k] for k in ("iso3_country_code", "ref_area", "iso3", "location", "country_code") if k in lower_map), None)
        yr_col = next((lower_map[k] for k in ("year", "time_period", "wave", "survey_year") if k in lower_map), None)
        if not iso_col or not yr_col:
            continue
        out = pd.DataFrame()
        out["iso3_country_code"] = df[iso_col].astype(str).str.strip().str.upper()
        out["year"] = pd.to_numeric(df[yr_col], errors="coerce").astype("Int64")
        for c in cols[2:]:
            if c in lower_map:
                out[c] = pd.to_numeric(df[lower_map[c]], errors="coerce")
            else:
                out[c] = np.nan
        out = out[out["iso3_country_code"].apply(is_valid_iso3)]
        out = out[out["year"].isin([2021, 2023, 2025])]
        frames.append(out)

    if not frames:
        return pd.DataFrame(columns=cols), "unparsed"
    oecd = pd.concat(frames, ignore_index=True)
    oecd["year"] = oecd["year"].astype(int)
    oecd = oecd.groupby(["iso3_country_code", "year"], as_index=False).mean(numeric_only=True)
    return oecd, f"local_files:{len(files)}"


def save_dual(df: pd.DataFrame, base_path: Path) -> None:
    """Save DataFrame as CSV and (if pyarrow is available) Parquet."""
    base_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(base_path.with_suffix(".csv"), index=False)
    try:
        df.to_parquet(base_path.with_suffix(".parquet"), index=False)
    except Exception as exc:
        print(f"[INFO] Parquet export skipped for {base_path.name} ({exc}); CSV saved.")


def build_oecd_panel(oecd_df: pd.DataFrame, macro_df: pd.DataFrame) -> pd.DataFrame:
    """Merge 1-year lagged, contemporaneous, and 2-year lagged macro predictors onto OECD waves."""
    if oecd_df.empty:
        return oecd_df.copy()

    lag_vars = [
        "egdi", "osi", "tii", "hci", "epi",
        "wgi_ge", "wgi_cc", "wgi_va", "wgi_rl", "wgi_rq", "wgi_pv", "wgi_composite",
        "log_gdp_pc",
    ]
    available = [c for c in lag_vars if c in macro_df.columns]

    panel = oecd_df.copy()
    for lag, suffix in ((0, "_t0"), (1, "_lag1"), (2, "_lag2")):
        sub = macro_df[["iso3_country_code", "year", *available]].copy()
        sub["year"] = sub["year"] + lag
        rename_map = {c: f"{c}{suffix}" for c in available}
        sub = sub.rename(columns=rename_map)
        panel = panel.merge(sub, on=["iso3_country_code", "year"], how="left")

    if "egdi_lag1" in panel.columns and "wgi_ge_lag1" in panel.columns:
        panel["egdi_x_wgi_ge_lag1"] = panel["egdi_lag1"] * panel["wgi_ge_lag1"]
        panel["egdi_lag1_sq"] = panel["egdi_lag1"] ** 2
    return panel.sort_values(["iso3_country_code", "year"]).reset_index(drop=True)


def build_coverage_table(macro_df: pd.DataFrame, oecd_panel: pd.DataFrame, sources: dict[str, str]) -> pd.DataFrame:
    rows = []
    for col in ["wgi_ge", "wgi_cc", "wgi_va", "wgi_composite", "log_gdp_pc", "egdi", "osi", "tii", "hci", "epi", "losi"]:
        if col in macro_df.columns:
            valid = macro_df[macro_df[col].notna()]
            rows.append(
                {
                    "dataset": "macro_country_year_master",
                    "variable": col,
                    "n_obs": int(len(valid)),
                    "n_countries": int(valid["iso3_country_code"].nunique()) if not valid.empty else 0,
                    "year_min": int(valid["year"].min()) if not valid.empty else None,
                    "year_max": int(valid["year"].max()) if not valid.empty else None,
                    "source_status": sources.get("wgi" if col.startswith("wgi") else ("wdi" if "gdp" in col else "un_ekap"), ""),
                }
            )
    for col in ["trust_national_gov", "trust_local_gov", "trust_civil_service", "egdi_lag1", "wgi_ge_lag1"]:
        if col in oecd_panel.columns:
            valid = oecd_panel[oecd_panel[col].notna()]
            rows.append(
                {
                    "dataset": "oecd_panel_master",
                    "variable": col,
                    "n_obs": int(len(valid)),
                    "n_countries": int(valid["iso3_country_code"].nunique()) if not valid.empty else 0,
                    "year_min": int(valid["year"].min()) if not valid.empty else None,
                    "year_max": int(valid["year"].max()) if not valid.empty else None,
                    "source_status": sources.get("oecd_trust", ""),
                }
            )
    return pd.DataFrame(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build harmonized macro master datasets.")
    parser.add_argument("--config", default="config/search_config.yaml", help="Path to YAML config.")
    parser.add_argument("--mode", choices=["pilot", "full"], default=None, help="Override config mode.")
    parser.add_argument("--raw-dir", default="data/raw", help="Raw data root directory.")
    parser.add_argument("--out-dir", default="data/processed", help="Processed output directory.")
    parser.add_argument("--tables-dir", default="audited_outputs/tables", help="Audited tables directory.")
    args = parser.parse_args()

    cfg = load_config(Path(args.config))
    seed = int(cfg.get("project", {}).get("random_seed", 42))
    random.seed(seed)
    np.random.seed(seed)

    mode = args.mode or cfg.get("project", {}).get("mode", "pilot")
    year_min = 1996
    year_max = int(cfg.get("literature_search", {}).get("publication_year_max", 2026))
    countries = PILOT_COUNTRIES if mode == "pilot" else None

    raw_dir = Path(args.raw_dir)
    out_dir = Path(args.out_dir)
    tables_dir = Path(args.tables_dir)

    print(f"[INFO] Running macro pipeline in mode={mode}, seed={seed}, years={year_min}-{year_max}")
    wgi_wdi, src_notes = build_wgi_and_wdi(raw_dir, year_min, year_max, countries)
    ekap_df, ekap_note = standardize_un_ekap(raw_dir / "un_ekap", year_min, year_max)
    src_notes["un_ekap"] = ekap_note
    if countries and not ekap_df.empty:
        ekap_df = ekap_df[ekap_df["iso3_country_code"].isin(countries)]

    if not ekap_df.empty:
        macro_df = wgi_wdi.merge(ekap_df, on=["iso3_country_code", "year"], how="outer")
    else:
        macro_df = wgi_wdi.copy()
        for m in ("egdi", "osi", "tii", "hci", "epi", "losi"):
            macro_df[m] = np.nan
    macro_df = macro_df.sort_values(["iso3_country_code", "year"]).reset_index(drop=True)

    oecd_df, oecd_note = load_oecd_trust(raw_dir / "oecd_trust")
    src_notes["oecd_trust"] = oecd_note
    if countries and not oecd_df.empty:
        oecd_df = oecd_df[oecd_df["iso3_country_code"].isin(countries)]
    oecd_panel = build_oecd_panel(oecd_df, macro_df)

    save_dual(macro_df, out_dir / "macro_country_year_master")
    save_dual(oecd_panel, out_dir / "oecd_panel_master")

    coverage = build_coverage_table(macro_df, oecd_panel, src_notes)
    tables_dir.mkdir(parents=True, exist_ok=True)
    cov_path = tables_dir / "table_s1_macro_data_coverage.csv"
    coverage.to_csv(cov_path, index=False)

    manifest = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "mode": mode,
        "random_seed": seed,
        "sources": src_notes,
        "macro_rows": int(len(macro_df)),
        "oecd_panel_rows": int(len(oecd_panel)),
        "coverage_table_sha256": sha256_file(cov_path),
    }
    manifest_path = out_dir / "macro_build_manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"[DONE] Macro master: {len(macro_df)} rows | OECD panel: {len(oecd_panel)} rows")
    print(f"[DONE] Coverage table written to {cov_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
