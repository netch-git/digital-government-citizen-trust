#!/usr/bin/env Rscript
# 04_global_open_panel.R
# 4-Layer Zero-Paywall Open-Data Panel & Cross-National Analysis Pipeline
#
# Tracks:
#   Track 1  : OECD How's Life 20-year TWFE panel (2006-2025, 47 countries)
#   Track 2a : OECD Trust Survey multi-level trust (2021-2023, 32 countries: National/Local/Civil Service)
#   Track 2b : Eurostat actual citizen e-gov usage vs. trust (2008-2025, 30 European countries: one-way info vs. two-way forms)
#   Track 3  : Wellcome Global Monitor / OWID global cross-section (106 countries worldwide, HC3 robust SE)
#
# Usage:
#   Rscript src/04_global_open_panel.R \
#     --config config/search_config.yaml \
#     --data-dir data/processed \
#     --tables audited_outputs/tables \
#     --figures audited_outputs/figures

suppressPackageStartupMessages({
  library(fixest)
  library(dplyr)
  library(readr)
  library(ggplot2)
  library(yaml)
})

parse_args <- function(args) {
  opts <- list(
    config = "config/search_config.yaml",
    data_dir = "data/processed",
    tables = "audited_outputs/tables",
    figures = "audited_outputs/figures"
  )
  i <- 1
  while (i <= length(args)) {
    a <- args[[i]]
    if (a %in% c("--config", "--data-dir", "--tables", "--figures")) {
      key <- gsub("-", "_", sub("^--", "", a))
      opts[[key]] <- args[[i + 1]]
      i <- i + 2
    } else {
      stop(paste("Unknown argument:", a))
    }
  }
  opts
}

center_col <- function(df, col_name) {
  out_name <- paste0(col_name, "_c")
  if (col_name %in% names(df)) {
    vals <- suppressWarnings(as.numeric(df[[col_name]]))
    df[[out_name]] <- vals - mean(vals, na.rm = TRUE)
  } else {
    df[[out_name]] <- NA_real_
  }
  df
}

extract_feols <- function(m, label, is_twfe = TRUE) {
  if (is.null(m)) return(NULL)
  tryCatch({
    ct <- as.data.frame(fixest::coeftable(m))
    ct$term <- rownames(ct)
    names(ct) <- c("estimate", "std_error", "t_value", "p_value", "term")
    ct$model <- label
    ct$n_obs <- m$nobs
    r2_key <- if (is_twfe) "wr2" else "r2"
    r2_val <- tryCatch(as.numeric(fixest::fitstat(m, r2_key)[[1]]), error = function(e) NA_real_)
    ct$r2_within <- r2_val
    ct$ci_lb <- ct$estimate - 1.96 * ct$std_error
    ct$ci_ub <- ct$estimate + 1.96 * ct$std_error
    ct %>% select(model, term, estimate, std_error, t_value, p_value, ci_lb, ci_ub, n_obs, r2_within)
  }, error = function(e) {
    message(sprintf("[WARN] extract_feols failed for %s: %s", label, conditionMessage(e)))
    NULL
  })
}

safe_feols_twfe <- function(fml_str, data_df, label, min_obs = 15) {
  tryCatch({
    fml <- as.formula(fml_str)
    m <- fixest::feols(fml, data = data_df, vcov = ~iso3_country_code)
    if (is.null(m$nobs) || m$nobs < min_obs) {
      message(sprintf("[INFO] Skipping %s (n_obs=%s < %d)", label, as.character(m$nobs), min_obs))
      return(NULL)
    }
    extract_feols(m, label, is_twfe = TRUE)
  }, error = function(e) {
    message(sprintf("[WARN] Model %s failed: %s", label, conditionMessage(e)))
    NULL
  })
}

safe_feols_hc3 <- function(fml_str, data_df, label, min_obs = 15) {
  tryCatch({
    fml <- as.formula(fml_str)
    m <- fixest::feols(fml, data = data_df, vcov = "HC3")
    if (is.null(m$nobs) || m$nobs < min_obs) {
      message(sprintf("[INFO] Skipping %s (n_obs=%s < %d)", label, as.character(m$nobs), min_obs))
      return(NULL)
    }
    extract_feols(m, label, is_twfe = FALSE)
  }, error = function(e) {
    message(sprintf("[WARN] Model %s failed: %s", label, conditionMessage(e)))
    NULL
  })
}

safe_write_csv <- function(rows_list, out_path) {
  non_null <- Filter(Negate(is.null), rows_list)
  if (length(non_null) == 0) {
    message(sprintf("[WARN] No valid rows for %s — skipping write.", out_path))
    return(invisible(NULL))
  }
  df <- bind_rows(non_null)
  write_csv(df, out_path)
  message(sprintf("[OK] Wrote %s (%d rows)", out_path, nrow(df)))
  invisible(df)
}

main <- function() {
  opts <- parse_args(commandArgs(trailingOnly = TRUE))
  if (file.exists(opts$config)) {
    cfg <- yaml::read_yaml(opts$config)
    seed <- as.integer(cfg$project$random_seed)
  } else {
    seed <- 42L
  }
  set.seed(seed)

  dir.create(opts$tables, recursive = TRUE, showWarnings = FALSE)
  dir.create(opts$figures, recursive = TRUE, showWarnings = FALSE)

  # =========================================================================
  # TRACK 1: OECD How's Life 20-year TWFE Panel (2006-2025, 47 countries)
  # =========================================================================
  t1_path <- file.path(opts$data_dir, "panel_oecd_hsl_20yr.csv")
  if (file.exists(t1_path)) {
    t1 <- read_csv(t1_path, show_col_types = FALSE)
    for (v in c(
      "egdi_lag1", "egdi_t0", "egdi_lag2", "egdi_interp_lag1", "egdi_lead1",
      "osi_lag1", "epi_lag1", "tii_lag1", "hci_lag1",
      "wgi_ge_lag1", "wgi_ge_t0", "wgi_ge_lag2", "wgi_cc_lag1", "wgi_va_lag1", "wgi_composite_lag1",
      "log_gdp_pc_lag1", "log_gdp_pc_t0", "log_gdp_pc_lag2"
    )) {
      t1 <- center_col(t1, v)
    }

    t1_main <- list(
      safe_feols_twfe("trust_gov ~ egdi_lag1_c + wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t1, "M1_Main"),
      safe_feols_twfe("trust_gov ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t1, "M2_Interaction_H2"),
      safe_feols_twfe("trust_gov ~ egdi_lag1_c + I(egdi_lag1_c^2) + wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t1, "M3_Nonlinear_H3"),
      safe_feols_twfe("trust_gov ~ osi_lag1_c + epi_lag1_c + tii_lag1_c + hci_lag1_c + wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t1, "M4_Subindex_Decomp"),
      safe_feols_twfe("trust_gov ~ egdi_lead1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t1, "M5_Placebo_Lead1"),
      safe_feols_twfe("trust_police ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t1, "M6_AltDV_Police"),
      safe_feols_twfe("corruption_pct ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t1, "M7_AltDV_Corruption")
    )
    safe_write_csv(t1_main, file.path(opts$tables, "table1_track1_twfe_main.csv"))

    # Robustness checks + Leave-One-Country-Out (LOCO) range
    t1_rob <- list(
      safe_feols_twfe("trust_gov ~ egdi_t0_c * wgi_ge_t0_c + log_gdp_pc_t0 | iso3_country_code + year", t1, "R1_Contemporaneous_t0"),
      safe_feols_twfe("trust_gov ~ egdi_lag2_c * wgi_ge_lag2_c + log_gdp_pc_lag2 | iso3_country_code + year", t1, "R2_Lag2"),
      safe_feols_twfe("trust_gov ~ egdi_interp_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t1, "R3_Interpolated_EGDI"),
      safe_feols_twfe("trust_gov ~ egdi_lag1_c * wgi_cc_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t1, "R4_AltWGI_CC"),
      safe_feols_twfe("trust_gov ~ egdi_lag1_c * wgi_va_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t1, "R5_AltWGI_VA"),
      safe_feols_twfe("trust_gov ~ egdi_lag1_c * wgi_composite_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t1, "R6_AltWGI_Composite"),
      safe_feols_twfe("trust_gov ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t1 %>% filter(year <= 2019), "R7_PreCOVID_le2019")
    )

    loco_row <- tryCatch({
      d_sub <- t1 %>% filter(!is.na(trust_gov), !is.na(egdi_lag1_c), !is.na(wgi_ge_lag1_c), !is.na(log_gdp_pc_lag1))
      ctries <- unique(d_sub$iso3_country_code)
      loco_est <- sapply(ctries, function(cc) {
        m_c <- tryCatch(
          fixest::feols(trust_gov ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year,
                        data = d_sub %>% filter(iso3_country_code != cc), vcov = ~iso3_country_code),
          error = function(e) NULL
        )
        if (is.null(m_c)) return(NA_real_)
        cf <- coef(m_c)
        if ("egdi_lag1_c:wgi_ge_lag1_c" %in% names(cf)) as.numeric(cf[["egdi_lag1_c:wgi_ge_lag1_c"]]) else NA_real_
      })
      loco_est <- loco_est[!is.na(loco_est)]
      if (length(loco_est) >= 5) {
        data.frame(
          model = "R8_LOCO_Interaction_Range",
          term = "egdi_lag1_c:wgi_ge_lag1_c",
          estimate = mean(loco_est),
          std_error = sd(loco_est),
          t_value = NA_real_,
          p_value = NA_real_,
          ci_lb = min(loco_est),
          ci_ub = max(loco_est),
          n_obs = length(loco_est),
          r2_within = NA_real_,
          stringsAsFactors = FALSE
        )
      } else NULL
    }, error = function(e) {
      message(sprintf("[WARN] R8_LOCO failed: %s", conditionMessage(e)))
      NULL
    })
    t1_rob[[length(t1_rob) + 1]] <- loco_row
    safe_write_csv(t1_rob, file.path(opts$tables, "table2_track1_robustness.csv"))

    # Figure 1: Track 1 Marginal / Predicted Trust across EGDI at Low/Med/High WGI GE
    tryCatch({
      d_p1 <- t1 %>% filter(!is.na(trust_gov), !is.na(egdi_lag1), !is.na(wgi_ge_lag1))
      wgi_q <- quantile(d_p1$wgi_ge_lag1, probs = c(0.15, 0.50, 0.85), na.rm = TRUE)
      d_p1 <- d_p1 %>%
        mutate(wgi_tier = case_when(
          wgi_ge_lag1 <= wgi_q[1] ~ "Low WGI (<=P15)",
          wgi_ge_lag1 >= wgi_q[3] ~ "High WGI (>=P85)",
          TRUE ~ "Middle WGI (P15-P85)"
        ))
      d_p1$wgi_tier <- factor(d_p1$wgi_tier, levels = c("Low WGI (<=P15)", "Middle WGI (P15-P85)", "High WGI (>=P85)"))
      m_fig1 <- fixest::feols(trust_gov ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year,
                              data = t1, vcov = ~iso3_country_code)
      egdi_seq <- seq(min(d_p1$egdi_lag1, na.rm = TRUE), max(d_p1$egdi_lag1, na.rm = TRUE), length.out = 60)
      egdi_mean <- mean(t1$egdi_lag1, na.rm = TRUE)
      wgi_mean <- mean(t1$wgi_ge_lag1, na.rm = TRUE)
      base_y <- mean(d_p1$trust_gov, na.rm = TRUE)
      cf <- coef(m_fig1)
      b_e <- as.numeric(cf[["egdi_lag1_c"]])
      b_w <- as.numeric(cf[["wgi_ge_lag1_c"]])
      b_ew <- as.numeric(cf[["egdi_lag1_c:wgi_ge_lag1_c"]])
      vc <- vcov(m_fig1)
      grid_df <- expand.grid(egdi = egdi_seq, tier_idx = 1:3) %>%
        mutate(
          wgi_val = as.numeric(wgi_q[tier_idx]),
          wgi_tier = factor(c("Low WGI (<=P15)", "Middle WGI (P15-P85)", "High WGI (>=P85)")[tier_idx],
                            levels = c("Low WGI (<=P15)", "Middle WGI (P15-P85)", "High WGI (>=P85)")),
          ec = egdi - egdi_mean,
          wc = wgi_val - wgi_mean,
          fit = base_y + b_e * ec + b_w * wc + b_ew * ec * wc,
          se_pred = sqrt(pmax(0,
            ec^2 * vc["egdi_lag1_c", "egdi_lag1_c"] +
            wc^2 * vc["wgi_ge_lag1_c", "wgi_ge_lag1_c"] +
            (ec * wc)^2 * vc["egdi_lag1_c:wgi_ge_lag1_c", "egdi_lag1_c:wgi_ge_lag1_c"] +
            2 * ec * wc * vc["egdi_lag1_c", "wgi_ge_lag1_c"] +
            2 * ec * (ec * wc) * vc["egdi_lag1_c", "egdi_lag1_c:wgi_ge_lag1_c"] +
            2 * wc * (ec * wc) * vc["wgi_ge_lag1_c", "egdi_lag1_c:wgi_ge_lag1_c"]
          )),
          ci_lb = fit - 1.96 * se_pred,
          ci_ub = fit + 1.96 * se_pred
        )
      p1 <- ggplot(grid_df, aes(x = egdi, y = fit, color = wgi_tier, fill = wgi_tier)) +
        geom_ribbon(aes(ymin = ci_lb, ymax = ci_ub), alpha = 0.14, color = NA) +
        geom_line(linewidth = 1.05) +
        scale_color_manual(values = c("#c0392b", "#2980b9", "#1e8449"), name = "Institutional Quality (WGI GE)") +
        scale_fill_manual(values = c("#c0392b", "#2980b9", "#1e8449"), name = "Institutional Quality (WGI GE)") +
        labs(
          title = "Track 1: TWFE Predicted Trust in Government Across UN EGDI by WGI Tier",
          subtitle = "47 economies (2006-2025), country & year fixed effects, country-clustered 95% CI",
          x = "UN EGDI (t-1)",
          y = "Predicted Trust in Government (%)"
        ) +
        theme_minimal(base_size = 10) +
        theme(legend.position = "bottom")
      ggsave(file.path(opts$figures, "fig1_track1_marginal_effects.png"), p1, width = 7.8, height = 5.2, dpi = 300)
      message("[OK] Saved fig1_track1_marginal_effects.png")
    }, error = function(e) message(sprintf("[WARN] fig1 failed: %s", conditionMessage(e))))
  } else {
    message(sprintf("[WARN] Track 1 file missing: %s", t1_path))
  }

  # =========================================================================
  # TRACK 2a: OECD Trust Survey Multi-Level Trust (2021-2023, 32 countries)
  # =========================================================================
  t2a_path <- file.path(opts$data_dir, "panel_oecd_trust_multilevel.csv")
  if (file.exists(t2a_path)) {
    t2a <- read_csv(t2a_path, show_col_types = FALSE)
    for (v in c("egdi_lag1", "wgi_ge_lag1", "log_gdp_pc_lag1", "service_satisfaction", "responsiveness")) {
      t2a <- center_col(t2a, v)
    }
    t2a_res <- list(
      safe_feols_twfe("trust_national_gov ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t2a, "National_Gov_Interaction", min_obs = 12),
      safe_feols_twfe("trust_local_gov ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t2a, "Local_Gov_Interaction", min_obs = 12),
      safe_feols_twfe("trust_civil_service ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t2a, "Civil_Service_Interaction", min_obs = 12),
      safe_feols_twfe("trust_national_gov ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 + service_satisfaction + responsiveness | iso3_country_code + year", t2a, "National_Gov_Mechanism_Controls", min_obs = 12)
    )
    t2a_df <- safe_write_csv(t2a_res, file.path(opts$tables, "table3_track2a_oecd_levels.csv"))

    # Figure 2: National vs Local vs Civil Service interaction coefficient comparison
    tryCatch({
      if (!is.null(t2a_df) && nrow(t2a_df) > 0) {
        plot_d <- t2a_df %>%
          filter(
            model %in% c("National_Gov_Interaction", "Local_Gov_Interaction", "Civil_Service_Interaction"),
            term %in% c("egdi_lag1_c", "wgi_ge_lag1_c", "egdi_lag1_c:wgi_ge_lag1_c")
          ) %>%
          mutate(
            model_lbl = recode(model,
                               "National_Gov_Interaction" = "National Gov.",
                               "Local_Gov_Interaction" = "Local Gov.",
                               "Civil_Service_Interaction" = "Civil Service"),
            term_lbl = recode(term,
                              "egdi_lag1_c" = "EGDI (t-1)",
                              "wgi_ge_lag1_c" = "WGI GE (t-1)",
                              "egdi_lag1_c:wgi_ge_lag1_c" = "EGDI x WGI GE")
          )
        p2 <- ggplot(plot_d, aes(x = estimate, y = model_lbl, color = model_lbl)) +
          geom_vline(xintercept = 0, linetype = "dashed", color = "grey45") +
          geom_errorbarh(aes(xmin = ci_lb, xmax = ci_ub), height = 0.22, linewidth = 0.8) +
          geom_point(size = 2.8) +
          facet_wrap(~ term_lbl, scales = "free_x", ncol = 3) +
          scale_color_manual(values = c("#1f5a8a", "#c0392b", "#27ae60")) +
          labs(
            title = "Track 2a: Central vs. Local vs. Civil Service Trust (OECD Trust Survey, 2021-2023)",
            subtitle = "TWFE coefficients with 95% country-clustered CI",
            x = "Coefficient Estimate",
            y = NULL
          ) +
          theme_minimal(base_size = 10) +
          theme(legend.position = "none")
        ggsave(file.path(opts$figures, "fig2_track2a_central_vs_local.png"), p2, width = 8.4, height = 4.2, dpi = 300)
        message("[OK] Saved fig2_track2a_central_vs_local.png")
      }
    }, error = function(e) message(sprintf("[WARN] fig2 failed: %s", conditionMessage(e))))
  } else {
    message(sprintf("[WARN] Track 2a file missing: %s", t2a_path))
  }

  # =========================================================================
  # TRACK 2b: Eurostat Actual Citizen E-Gov Usage vs. Trust (2008-2025)
  # =========================================================================
  t2b_path <- file.path(opts$data_dir, "panel_eurostat_usage_trust.csv")
  if (file.exists(t2b_path)) {
    t2b <- read_csv(t2b_path, show_col_types = FALSE)
    for (v in c(
      "egov_any_use", "egov_info_oneway", "egov_forms_twoway",
      "egov_any_use_lag1", "egov_info_oneway_lag1", "egov_forms_twoway_lag1",
      "egdi_lag1", "wgi_ge_lag1", "log_gdp_pc_lag1"
    )) {
      t2b <- center_col(t2b, v)
    }
    t2b_res <- list(
      safe_feols_twfe("trust_gov ~ egov_any_use_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t2b, "C1_AnyUse_x_WGI"),
      safe_feols_twfe("trust_gov ~ egov_info_oneway_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t2b, "C2_OneWay_Info_x_WGI"),
      safe_feols_twfe("trust_gov ~ egov_forms_twoway_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t2b, "C3_TwoWay_Forms_x_WGI"),
      safe_feols_twfe("trust_gov ~ egov_info_oneway_lag1_c + egov_forms_twoway_lag1_c + wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t2b, "C4_HorseRace_OneWay_vs_TwoWay"),
      safe_feols_twfe("trust_gov ~ egdi_lag1_c + egov_forms_twoway_lag1_c + wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year", t2b, "C5_SupplyEGDI_vs_DemandForms")
    )
    safe_write_csv(t2b_res, file.path(opts$tables, "table4_track2b_eurostat_channels.csv"))

    # Figure 3: Eurostat one-way info vs two-way forms usage vs trust
    tryCatch({
      d_long <- bind_rows(
        t2b %>% filter(!is.na(egov_info_oneway), !is.na(trust_gov)) %>%
          transmute(iso3_country_code, year, usage_pct = egov_info_oneway, trust_gov, channel = "One-Way: Obtaining Info (I_IGOV12IF)"),
        t2b %>% filter(!is.na(egov_forms_twoway), !is.na(trust_gov)) %>%
          transmute(iso3_country_code, year, usage_pct = egov_forms_twoway, trust_gov, channel = "Two-Way: Submitting Forms (I_IGOV12RT)")
      )
      if (nrow(d_long) >= 20) {
        p3 <- ggplot(d_long, aes(x = usage_pct, y = trust_gov, color = channel, fill = channel)) +
          geom_point(alpha = 0.35, size = 1.6) +
          geom_smooth(method = "lm", formula = y ~ x, se = TRUE, alpha = 0.16, linewidth = 1.0) +
          scale_color_manual(values = c("#7f8c8d", "#1f5a8a"), name = NULL) +
          scale_fill_manual(values = c("#7f8c8d", "#1f5a8a"), name = NULL) +
          facet_wrap(~ channel, ncol = 2) +
          labs(
            title = "Track 2b: Actual Citizen E-Government Usage vs. Trust (Eurostat, 30 Countries)",
            subtitle = "Comparing one-way information access vs. two-way form submission (2008-2021)",
            x = "Share of Individuals Using E-Government (%)",
            y = "Trust in Government (%)"
          ) +
          theme_minimal(base_size = 10) +
          theme(legend.position = "none")
        ggsave(file.path(opts$figures, "fig3_track2b_oneway_vs_twoway.png"), p3, width = 8.2, height = 4.6, dpi = 300)
        message("[OK] Saved fig3_track2b_oneway_vs_twoway.png")
      }
    }, error = function(e) message(sprintf("[WARN] fig3 failed: %s", conditionMessage(e))))
  } else {
    message(sprintf("[WARN] Track 2b file missing: %s", t2b_path))
  }

  # =========================================================================
  # TRACK 3: Global 106-Country Cross-Section (Wellcome / OWID, HC3 SE)
  # =========================================================================
  t3_path <- file.path(opts$data_dir, "crosssec_global_107.csv")
  if (file.exists(t3_path)) {
    t3 <- read_csv(t3_path, show_col_types = FALSE)
    for (v in c("egdi_lag1", "wgi_ge_lag1", "log_gdp_pc_lag1")) {
      t3 <- center_col(t3, v)
    }
    wgi_med <- median(t3$wgi_ge_lag1, na.rm = TRUE)
    t3_res <- list(
      safe_feols_hc3("trust_national_gov ~ egdi_lag1_c + wgi_ge_lag1_c + log_gdp_pc_lag1", t3, "G1_Main"),
      safe_feols_hc3("trust_national_gov ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1", t3, "G2_Interaction_H2"),
      safe_feols_hc3("trust_national_gov ~ egdi_lag1_c + I(egdi_lag1_c^2) + wgi_ge_lag1_c + log_gdp_pc_lag1", t3, "G3_Nonlinear_H3"),
      safe_feols_hc3("trust_national_gov ~ egdi_lag1_c + log_gdp_pc_lag1", t3 %>% filter(wgi_ge_lag1 <= wgi_med), "G4_LowWGI_Subsample"),
      safe_feols_hc3("trust_national_gov ~ egdi_lag1_c + log_gdp_pc_lag1", t3 %>% filter(wgi_ge_lag1 > wgi_med), "G5_HighWGI_Subsample")
    )
    safe_write_csv(t3_res, file.path(opts$tables, "table5_track3_global_107.csv"))

    # Figure 4: Global 106-country EGDI vs Trust scatter colored by WGI GE with quadratic fit
    tryCatch({
      d_g <- t3 %>% filter(!is.na(trust_national_gov), !is.na(egdi_lag1), !is.na(wgi_ge_lag1))
      if (nrow(d_g) >= 20) {
        p4 <- ggplot(d_g, aes(x = egdi_lag1, y = trust_national_gov, color = wgi_ge_lag1)) +
          geom_point(size = 2.6, alpha = 0.85) +
          geom_smooth(method = "lm", formula = y ~ poly(x, 2), se = TRUE, color = "#2c3e50", fill = "#bdc3c7", alpha = 0.25, linewidth = 0.9) +
          scale_color_viridis_c(option = "C", name = "WGI GE (t-1)") +
          labs(
            title = "Track 3: Global Cross-Section of UN EGDI vs. Trust in National Government",
            subtitle = sprintf("Wellcome Global Monitor / OWID (2020, n = %d economies), quadratic OLS fit with 95%% CI", nrow(d_g)),
            x = "UN EGDI (2019, t-1)",
            y = "Share Trusting National Government (%)"
          ) +
          theme_minimal(base_size = 10) +
          theme(legend.position = "right")
        ggsave(file.path(opts$figures, "fig4_track3_global_107_scatter.png"), p4, width = 7.8, height = 5.2, dpi = 300)
        message("[OK] Saved fig4_track3_global_107_scatter.png")
      }
    }, error = function(e) message(sprintf("[WARN] fig4 failed: %s", conditionMessage(e))))
  } else {
    message(sprintf("[WARN] Track 3 file missing: %s", t3_path))
  }

  message("[DONE] 4-Layer Open-Data Panel R Pipeline complete.")
}

main()
