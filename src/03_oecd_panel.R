#!/usr/bin/env Rscript
# 03_oecd_panel.R
# Two-Way Fixed-Effects Panel Triangulation (OECD Trust Survey 2021 / 2023 / 2025)
#
# Usage:
#   Rscript src/03_oecd_panel.R \
#     --config config/search_config.yaml \
#     --panel data/processed/oecd_panel_master.csv \
#     --tables audited_outputs/tables \
#     --figures audited_outputs/figures
#
# Dry-run environment check (non-audited synthetic data):
#   Rscript src/03_oecd_panel.R --dry-run-synthetic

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
    panel = "data/processed/oecd_panel_master.csv",
    tables = "audited_outputs/tables",
    figures = "audited_outputs/figures",
    dry_run = FALSE
  )
  i <- 1
  while (i <= length(args)) {
    a <- args[[i]]
    if (a == "--dry-run-synthetic") {
      opts$dry_run <- TRUE
      i <- i + 1
    } else if (a %in% c("--config", "--panel", "--tables", "--figures")) {
      key <- sub("^--", "", a)
      opts[[key]] <- args[[i + 1]]
      i <- i + 2
    } else {
      stop(paste("Unknown argument:", a))
    }
  }
  opts
}

make_synthetic_panel <- function(seed) {
  set.seed(seed)
  countries <- sprintf("C%02d", 1:30)
  waves <- c(2021, 2023, 2025)
  grid <- expand.grid(iso3_country_code = countries, year = waves, stringsAsFactors = FALSE)
  c_fe <- setNames(rnorm(length(countries), 0, 0.8), countries)
  w_fe <- setNames(c(0, -0.15, 0.05), as.character(waves))
  grid <- grid %>%
    mutate(
      egdi_lag1 = pmin(pmax(0.75 + 0.08 * (year - 2021) / 4 + rnorm(n(), 0, 0.09), 0.45), 0.98),
      egdi_t0 = pmin(pmax(egdi_lag1 + rnorm(n(), 0.01, 0.02), 0.45), 0.98),
      wgi_ge_lag1 = 1.0 + 0.3 * c_fe[iso3_country_code] + rnorm(n(), 0, 0.2),
      wgi_cc_lag1 = wgi_ge_lag1 + rnorm(n(), 0, 0.15),
      wgi_va_lag1 = wgi_ge_lag1 + rnorm(n(), 0, 0.18),
      log_gdp_pc_lag1 = 10.6 + 0.15 * c_fe[iso3_country_code] + rnorm(n(), 0, 0.08),
      service_satisfaction = 5.5 + 0.8 * egdi_lag1 + rnorm(n(), 0, 0.4),
      responsiveness = 4.6 + 0.6 * wgi_ge_lag1 + rnorm(n(), 0, 0.4),
      trust_national_gov = 4.5 + c_fe[iso3_country_code] + w_fe[as.character(year)] +
        1.1 * (egdi_lag1 - 0.78) + 0.6 * wgi_ge_lag1 + 1.4 * (egdi_lag1 - 0.78) * wgi_ge_lag1 + rnorm(n(), 0, 0.28),
      trust_local_gov = trust_national_gov + 0.55 + 0.4 * (egdi_lag1 - 0.78) + rnorm(n(), 0, 0.22),
      trust_civil_service = trust_national_gov + 0.35 + rnorm(n(), 0, 0.20)
    )
  grid
}

tidy_feols <- function(model, label) {
  ct <- as.data.frame(coeftable(model))
  ct$term <- rownames(ct)
  names(ct) <- c("estimate", "std_error", "t_value", "p_value", "term")
  ct$model <- label
  ct$n_obs <- model$nobs
  ct$r2_within <- as.numeric(fitstat(model, "wr2")[[1]])
  ct$ci_lb <- ct$estimate - 1.96 * ct$std_error
  ct$ci_ub <- ct$estimate + 1.96 * ct$std_error
  ct %>% select(model, term, estimate, std_error, t_value, p_value, ci_lb, ci_ub, n_obs, r2_within)
}

main <- function() {
  opts <- parse_args(commandArgs(trailingOnly = TRUE))
  cfg <- yaml::read_yaml(opts$config)
  seed <- as.integer(cfg$project$random_seed)
  set.seed(seed)

  dir.create(opts$tables, recursive = TRUE, showWarnings = FALSE)
  dir.create(opts$figures, recursive = TRUE, showWarnings = FALSE)
  tag <- ifelse(opts$dry_run, "SYNTHETIC_DRYRUN_", "")

  panel <- if (opts$dry_run) {
    message("[WARN] Running --dry-run-synthetic mode. Outputs are NOT empirical findings!")
    make_synthetic_panel(seed)
  } else {
    read_csv(opts$panel, show_col_types = FALSE)
  }

  # Mean-center predictors for clean interaction interpretation
  panel <- panel %>%
    mutate(
      egdi_lag1_c = egdi_lag1 - mean(egdi_lag1, na.rm = TRUE),
      egdi_t0_c = if ("egdi_t0" %in% names(.)) egdi_t0 - mean(egdi_t0, na.rm = TRUE) else NA_real_,
      wgi_ge_lag1_c = wgi_ge_lag1 - mean(wgi_ge_lag1, na.rm = TRUE),
      wgi_cc_lag1_c = if ("wgi_cc_lag1" %in% names(.)) wgi_cc_lag1 - mean(wgi_cc_lag1, na.rm = TRUE) else NA_real_,
      wgi_va_lag1_c = if ("wgi_va_lag1" %in% names(.)) wgi_va_lag1 - mean(wgi_va_lag1, na.rm = TRUE) else NA_real_
    )

  # Primary TWFE models across three trust outcomes
  main_models <- list(
    "National_Gov_Interaction" = feols(trust_national_gov ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year, data = panel, cluster = ~ iso3_country_code),
    "Local_Gov_Interaction"    = feols(trust_local_gov ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year, data = panel, cluster = ~ iso3_country_code),
    "Civil_Service_Interaction"= feols(trust_civil_service ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year, data = panel, cluster = ~ iso3_country_code),
    "National_Gov_Nonlinear"   = feols(trust_national_gov ~ egdi_lag1_c + I(egdi_lag1_c^2) + wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year, data = panel, cluster = ~ iso3_country_code)
  )
  table5 <- bind_rows(lapply(names(main_models), function(nm) tidy_feols(main_models[[nm]], nm)))
  write_csv(table5, file.path(opts$tables, paste0(tag, "table5_oecd_panel_twfe.csv")))

  # Robustness checks
  rob_models <- list()
  if ("egdi_t0_c" %in% names(panel) && sum(!is.na(panel$egdi_t0_c)) > 15) {
    rob_models[["R1_Contemporaneous_EGDI"]] <- feols(trust_national_gov ~ egdi_t0_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year, data = panel, cluster = ~ iso3_country_code)
  }
  if ("wgi_cc_lag1_c" %in% names(panel) && sum(!is.na(panel$wgi_cc_lag1_c)) > 15) {
    rob_models[["R2_AltWGI_ControlCorruption"]] <- feols(trust_national_gov ~ egdi_lag1_c * wgi_cc_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year, data = panel, cluster = ~ iso3_country_code)
  }
  if ("wgi_va_lag1_c" %in% names(panel) && sum(!is.na(panel$wgi_va_lag1_c)) > 15) {
    rob_models[["R3_AltWGI_VoiceAccountability"]] <- feols(trust_national_gov ~ egdi_lag1_c * wgi_va_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year, data = panel, cluster = ~ iso3_country_code)
  }
  if ("service_satisfaction" %in% names(panel) && sum(!is.na(panel$service_satisfaction)) > 15) {
    rob_models[["R4_Control_ServiceSat_Resp"]] <- feols(trust_national_gov ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 + service_satisfaction + responsiveness | iso3_country_code + year, data = panel, cluster = ~ iso3_country_code)
  }
  table_s2 <- bind_rows(lapply(names(rob_models), function(nm) tidy_feols(rob_models[[nm]], nm)))

  # Leave-one-country-out check on interaction term
  ctries <- unique(panel$iso3_country_code)
  loco_est <- sapply(ctries, function(cc) {
    m_c <- tryCatch(
      feols(trust_national_gov ~ egdi_lag1_c * wgi_ge_lag1_c + log_gdp_pc_lag1 | iso3_country_code + year, data = panel[panel$iso3_country_code != cc, ], cluster = ~ iso3_country_code),
      error = function(e) NULL
    )
    if (is.null(m_c)) NA_real_ else as.numeric(coef(m_c)["egdi_lag1_c:wgi_ge_lag1_c"])
  })
  loco_row <- data.frame(
    model = "R5_LOCO_Interaction_Range",
    term = "egdi_lag1_c:wgi_ge_lag1_c",
    estimate = mean(loco_est, na.rm = TRUE),
    std_error = sd(loco_est, na.rm = TRUE),
    t_value = NA_real_, p_value = NA_real_,
    ci_lb = min(loco_est, na.rm = TRUE), ci_ub = max(loco_est, na.rm = TRUE),
    n_obs = sum(!is.na(loco_est)), r2_within = NA_real_
  )
  table_s2 <- bind_rows(table_s2, loco_row)
  write_csv(table_s2, file.path(opts$tables, paste0(tag, "table_s2_oecd_panel_robustness.csv")))

  # Fig 5: Marginal effect of lagged EGDI across WGI GE levels
  m_nat <- main_models[["National_Gov_Interaction"]]
  b_egdi <- as.numeric(coef(m_nat)["egdi_lag1_c"])
  b_int <- as.numeric(coef(m_nat)["egdi_lag1_c:wgi_ge_lag1_c"])
  V <- vcov(m_nat)
  wgi_seq <- seq(quantile(panel$wgi_ge_lag1_c, 0.1, na.rm = TRUE),
                 quantile(panel$wgi_ge_lag1_c, 0.9, na.rm = TRUE), length.out = 50)
  me <- b_egdi + b_int * wgi_seq
  se_me <- sqrt(V["egdi_lag1_c", "egdi_lag1_c"] +
                  (wgi_seq^2) * V["egdi_lag1_c:wgi_ge_lag1_c", "egdi_lag1_c:wgi_ge_lag1_c"] +
                  2 * wgi_seq * V["egdi_lag1_c", "egdi_lag1_c:wgi_ge_lag1_c"])
  plot_df <- data.frame(wgi_c = wgi_seq, me = me, lb = me - 1.96 * se_me, ub = me + 1.96 * se_me)
  p_int <- ggplot(plot_df, aes(x = wgi_c, y = me)) +
    geom_hline(yintercept = 0, linetype = "dashed", color = "grey50") +
    geom_ribbon(aes(ymin = lb, ymax = ub), alpha = 0.2, fill = "#1f5a8a") +
    geom_line(color = "#1f5a8a", linewidth = 0.9) +
    labs(title = "Marginal Effect of Lagged UN EGDI on Trust in National Government",
         subtitle = "Conditional on Centered World Bank WGI Government Effectiveness (TWFE, 95% CI)",
         x = "Centered WGI Government Effectiveness (t - 1)",
         y = "Marginal Effect of EGDI (t - 1)") +
    theme_minimal(base_size = 10)
  ggsave(file.path(opts$figures, paste0(tag, "fig5_oecd_panel_interaction.png")), p_int, width = 7.5, height = 5, dpi = 300)

  message("[DONE] OECD panel tables and 300 DPI figure saved.")
}

main()
