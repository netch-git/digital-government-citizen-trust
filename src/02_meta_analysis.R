#!/usr/bin/env Rscript
# 02_meta_analysis.R
# Reproducible Three-Level Meta-Analysis & Cross-Level Meta-Regression (REML + CR2 RVE)
#
# Usage:
#   Rscript src/02_meta_analysis.R \
#     --config config/search_config.yaml \
#     --studies literature/coded_studies.csv \
#     --macro data/processed/macro_country_year_master.csv \
#     --tables audited_outputs/tables \
#     --figures audited_outputs/figures
#
# Dry-run environment check (non-audited synthetic data):
#   Rscript src/02_meta_analysis.R --dry-run-synthetic

suppressPackageStartupMessages({
  library(metafor)
  library(clubSandwich)
  library(dplyr)
  library(readr)
  library(ggplot2)
  library(yaml)
})

parse_args <- function(args) {
  opts <- list(
    config = "config/search_config.yaml",
    studies = "literature/coded_studies.csv",
    macro = "data/processed/macro_country_year_master.csv",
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
    } else if (a %in% c("--config", "--studies", "--macro", "--tables", "--figures")) {
      key <- sub("^--", "", a)
      opts[[key]] <- args[[i + 1]]
      i <- i + 2
    } else {
      stop(paste("Unknown argument:", a))
    }
  }
  opts
}

calc_i2_cheung <- function(model) {
  # Level-specific I^2 decomposition (Cheung, 2014) for 3-level meta-analysis
  W <- diag(1 / model$vi)
  X <- model.matrix(model)
  P <- W - W %*% X %*% solve(t(X) %*% W %*% X) %*% t(X) %*% W
  k <- model$k
  p <- model$p
  v_typ <- (k - p) / sum(diag(P))
  s2_total <- sum(model$sigma2) + v_typ
  data.frame(
    I2_level1_sampling = 100 * v_typ / s2_total,
    I2_level2_within = 100 * model$sigma2[2] / s2_total,
    I2_level3_between = 100 * model$sigma2[1] / s2_total,
    I2_total = 100 * sum(model$sigma2) / s2_total,
    tau2_between = model$sigma2[1],
    tau2_within = model$sigma2[2]
  )
}

make_synthetic_data <- function(seed) {
  set.seed(seed)
  countries <- c("USA", "JPN", "KOR", "DEU", "GBR", "CHN", "BRA", "EST", "FRA", "IND", "NLD", "CAN")
  n_studies <- 36
  study_rows <- list()
  eid <- 1
  for (s in seq_len(n_studies)) {
    ctry <- sample(countries, 1)
    py <- sample(2006:2025, 1)
    dy_src <- ifelse(runif(1) < 0.75, "reported", "imputed_pub_minus_2")
    dy <- ifelse(dy_src == "reported", py - sample(1:3, 1), py - 2)
    m_eff <- sample(1:3, 1)
    gov <- sample(c("central", "local", "agency_specific"), 1, prob = c(0.45, 0.35, 0.20))
    chan <- sample(c("web_portal", "social_media_eparticipation", "mixed_general"), 1)
    des <- sample(c("cross_sectional", "longitudinal_panel", "experimental_quasi"), 1, prob = c(0.70, 0.20, 0.10))
    ptype <- sample(c("peer_reviewed", "conference", "working_paper"), 1, prob = c(0.75, 0.15, 0.10))
    wgi_ge <- runif(1, -0.5, 2.0)
    egdi <- runif(1, 0.45, 0.96)
    base_z <- 0.22 + 0.08 * (gov == "local") + 0.06 * (chan == "social_media_eparticipation") +
      0.08 * wgi_ge - 0.5 * (egdi - 0.75)^2 + rnorm(1, 0, 0.12)
    for (j in seq_len(m_eff)) {
      n_i <- sample(250:3500, 1)
      z_ij <- base_z + rnorm(1, 0, 0.08)
      r_ij <- max(min(tanh(z_ij), 0.95), -0.95)
      study_rows[[eid]] <- data.frame(
        study_id = sprintf("S%03d", s),
        effect_id = sprintf("S%03d_E%02d", s, j),
        authors_year = paste0("SyntheticStudy", s, " (", py, ")"),
        pub_year = py,
        pub_type = ptype,
        country_iso3 = ctry,
        data_year = dy,
        data_year_source = dy_src,
        sample_n = n_i,
        effect_metric = ifelse(runif(1) < 0.85, "r", "beta"),
        r_zero_order = ifelse(runif(1) < 0.90, r_ij, NA_real_),
        beta_std = r_ij * 0.92,
        predictor_type = sample(c("use_frequency", "service_quality", "transparency", "e_participation"), 1),
        channel_type = chan,
        gov_level = gov,
        trust_type = ifelse(runif(1) < 0.90, "institutional_trust", "technical_trust_comparison"),
        design_type = des,
        wgi_ge = wgi_ge,
        wgi_cc = wgi_ge + rnorm(1, 0, 0.2),
        wgi_va = wgi_ge + rnorm(1, 0, 0.25),
        wgi_ge_ma3 = wgi_ge + rnorm(1, 0, 0.05),
        egdi = egdi,
        hci = min(max(egdi + rnorm(1, 0, 0.08), 0.3), 0.99),
        stringsAsFactors = FALSE
      )
      eid <- eid + 1
    }
  }
  df <- bind_rows(study_rows)
  df$r_zero_order <- ifelse(df$effect_metric == "r" & is.na(df$r_zero_order), tanh(rnorm(nrow(df), 0.22, 0.15)), df$r_zero_order)
  df
}

peterson_brown_r <- function(beta) {
  # Peterson & Brown (2005) approximation for sensitivity track only
  ifelse(is.na(beta), NA_real_, pmax(pmin(beta + 0.05 * ifelse(beta >= 0, 1, 0), 0.99), -0.99))
}

t_to_r <- function(t_val, n, beta_hint = NA_real_) {
  # Exact t-statistic to r conversion: r = sign * sqrt(t^2 / (t^2 + N - 2))
  sgn <- ifelse(!is.na(beta_hint) & beta_hint < 0, -1, ifelse(t_val < 0, -1, 1))
  ifelse(is.na(t_val) | is.na(n) | n <= 2, NA_real_, sgn * sqrt((t_val^2) / (t_val^2 + (n - 2))))
}

extract_cr2_row <- function(model, cluster_vec, label) {
  ct <- tryCatch(
    clubSandwich::coef_test(model, vcov = "CR2", cluster = cluster_vec),
    error = function(e) NULL
  )
  if (is.null(ct)) {
    df_out <- data.frame(
      model = label,
      term = rownames(model$b),
      beta = as.numeric(model$b),
      SE = as.numeric(model$se),
      df = NA_real_,
      ci_lb = as.numeric(model$ci.lb),
      ci_ub = as.numeric(model$ci.ub),
      p_Satt = as.numeric(model$pval),
      stringsAsFactors = FALSE
    )
    return(df_out)
  }
  df_out <- as.data.frame(ct)
  df_out$term <- rownames(df_out)
  df_out$model <- label
  if (!"df" %in% names(df_out)) {
    if ("df_Satt" %in% names(df_out)) {
      df_out$df <- as.numeric(df_out$df_Satt)
    } else if ("df_t" %in% names(df_out)) {
      df_out$df <- as.numeric(df_out$df_t)
    } else {
      df_out$df <- NA_real_
    }
  }
  if (!"p_Satt" %in% names(df_out)) {
    p_cand <- intersect(c("p_val", "p", "pval"), names(df_out))
    df_out$p_Satt <- if (length(p_cand) > 0) as.numeric(df_out[[p_cand[1]]]) else NA_real_
  }
  df_safe <- ifelse(is.na(df_out$df) | df_out$df < 1, 1, df_out$df)
  df_out$ci_lb <- df_out$beta - qt(0.975, df = df_safe) * df_out$SE
  df_out$ci_ub <- df_out$beta + qt(0.975, df = df_safe) * df_out$SE
  df_out %>% select(model, term, beta, SE, df, ci_lb, ci_ub, p_Satt)
}

fit_summary_row <- function(df_sub, label) {
  if (nrow(df_sub) < 4 || length(unique(df_sub$study_id)) < 2) {
    return(NULL)
  }
  m <- tryCatch(
    metafor::rma.mv(yi, vi, random = ~ 1 | study_id / effect_id, data = df_sub, method = "REML", test = "t"),
    error = function(e) NULL
  )
  if (is.null(m)) return(NULL)
  i2_tbl <- tryCatch(calc_i2_cheung(m), error = function(e) data.frame(
    I2_level2_within = NA_real_, I2_level3_between = NA_real_, I2_total = NA_real_,
    tau2_between = m$sigma2[1], tau2_within = m$sigma2[2]
  ))
  cr2 <- extract_cr2_row(m, df_sub$study_id, label)
  pred_int <- predict(m, transf = transf.ztor)
  list(
    model_obj = m,
    row = data.frame(
      model = label,
      k_studies = length(unique(df_sub$study_id)),
      m_effects = nrow(df_sub),
      pooled_z = as.numeric(m$b),
      pooled_r = as.numeric(transf.ztor(m$b)),
      cr2_se_z = cr2$SE[1],
      cr2_df = cr2$df[1],
      cr2_p = cr2$p_Satt[1],
      ci_lb_r = as.numeric(transf.ztor(cr2$ci_lb[1])),
      ci_ub_r = as.numeric(transf.ztor(cr2$ci_ub[1])),
      pi_lb_r = as.numeric(pred_int$pi.lb),
      pi_ub_r = as.numeric(pred_int$pi.ub),
      Q_stat = as.numeric(m$QE),
      Q_p = as.numeric(m$QEp),
      I2_level2_within = i2_tbl$I2_level2_within,
      I2_level3_between = i2_tbl$I2_level3_between,
      I2_total = i2_tbl$I2_total,
      tau2_between = i2_tbl$tau2_between,
      tau2_within = i2_tbl$tau2_within,
      stringsAsFactors = FALSE
    )
  )
}

main <- function() {
  opts <- parse_args(commandArgs(trailingOnly = TRUE))
  cfg <- yaml::read_yaml(opts$config)
  seed <- as.integer(cfg$project$random_seed)
  set.seed(seed)

  dir.create(opts$tables, recursive = TRUE, showWarnings = FALSE)
  dir.create(opts$figures, recursive = TRUE, showWarnings = FALSE)
  tag <- ifelse(opts$dry_run, "SYNTHETIC_DRYRUN_", "")

  if (opts$dry_run) {
    message("[WARN] Running --dry-run-synthetic mode. Outputs are NOT empirical findings!")
    dat <- make_synthetic_data(seed)
    dat$test_stat <- NA_real_
  } else {
    studies <- read_csv(opts$studies, show_col_types = FALSE)
    macro <- read_csv(opts$macro, show_col_types = FALSE)
    lag_fallback <- as.integer(cfg$macro_open_data$fallback_year_lag)
    if (!"test_stat" %in% names(studies)) studies$test_stat <- NA_real_
    studies <- studies %>%
      mutate(
        data_year = ifelse(is.na(data_year), pub_year - lag_fallback, data_year),
        data_year_source = ifelse(is.na(data_year_source), "imputed_pub_minus_2", data_year_source)
      )
    dat <- studies %>%
      left_join(macro, by = c("country_iso3" = "iso3_country_code", "data_year" = "year"))
  }

  # Build three transparent effect-size tracks (OSF preregistered)
  base_inst <- dat %>%
    filter(trust_type == "institutional_trust", sample_n >= 4) %>%
    mutate(
      r_from_t = t_to_r(test_stat, sample_n, beta_std),
      r_primary_rt = ifelse(!is.na(r_zero_order), r_zero_order, r_from_t),
      r_full_pb = ifelse(!is.na(r_primary_rt), r_primary_rt, peterson_brown_r(beta_std))
    )

  pool_r_only <- base_inst %>%
    filter(!is.na(r_zero_order)) %>%
    mutate(r_clamped = pmax(pmin(r_zero_order, 0.999), -0.999))
  if (nrow(pool_r_only) > 0) {
    pool_r_only <- metafor::escalc(measure = "ZCOR", ri = r_clamped, ni = sample_n, data = pool_r_only)
    pool_r_only$sei <- sqrt(pool_r_only$vi)
  }

  pool_rt <- base_inst %>%
    filter(!is.na(r_primary_rt)) %>%
    mutate(r_clamped = pmax(pmin(r_primary_rt, 0.999), -0.999))
  if (nrow(pool_rt) > 0) {
    pool_rt <- metafor::escalc(measure = "ZCOR", ri = r_clamped, ni = sample_n, data = pool_rt)
    pool_rt$sei <- sqrt(pool_rt$vi)
  }

  pool_full <- base_inst %>%
    filter(!is.na(r_full_pb)) %>%
    mutate(r_clamped = pmax(pmin(r_full_pb, 0.999), -0.999))
  if (nrow(pool_full) > 0) {
    pool_full <- metafor::escalc(measure = "ZCOR", ri = r_clamped, ni = sample_n, data = pool_full)
    pool_full$sei <- sqrt(pool_full$vi)
  }

  # 1. Three-level random-effects models across all three tracks (REML + CR2 RVE)
  res_r_only <- fit_summary_row(pool_r_only, "Track 1a: Zero-Order r Only (3-Level REML)")
  res_rt <- fit_summary_row(pool_rt, "Track 1b: Zero-Order r + Exact t->r (3-Level REML)")
  res_full <- fit_summary_row(pool_full, "Track 1c: Full Pool r + t->r + Peterson-Brown beta (3-Level REML)")

  t1_rows <- list()
  if (!is.null(res_r_only)) t1_rows[[length(t1_rows) + 1]] <- res_r_only$row
  if (!is.null(res_rt)) t1_rows[[length(t1_rows) + 1]] <- res_rt$row
  if (!is.null(res_full)) t1_rows[[length(t1_rows) + 1]] <- res_full$row
  table1 <- bind_rows(t1_rows)
  write_csv(table1, file.path(opts$tables, paste0(tag, "table1_meta_overall_summary.csv")))

  # Select primary pool for subgroup/meta-regression/bias/plots:
  # Prefer strict r if >= 15 effects, else r + exact t->r if >= 10 effects, else full Peterson-Brown pool
  if (nrow(pool_r_only) >= 15 && !is.null(res_r_only)) {
    prim <- pool_r_only
    m_base <- res_r_only$model_obj
    message(sprintf("[INFO] Using Track 1a (Zero-Order r only: m=%d, k=%d) for moderator/bias models.", nrow(prim), length(unique(prim$study_id))))
  } else if (nrow(pool_rt) >= 10 && !is.null(res_rt)) {
    prim <- pool_rt
    m_base <- res_rt$model_obj
    message(sprintf("[INFO] Using Track 1b (r + exact t->r: m=%d, k=%d) for moderator/bias models.", nrow(prim), length(unique(prim$study_id))))
  } else {
    prim <- pool_full
    m_base <- res_full$model_obj
    message(sprintf("[INFO] Using Track 1c (Full r + t->r + Peterson-Brown beta: m=%d, k=%d) for moderator/bias models.", nrow(prim), length(unique(prim$study_id))))
  }

  # 2. Subgroup moderator models (H1, H4, design, pub_type)
  subgroup_results <- list()
  for (mod_var in c("gov_level", "channel_type", "predictor_type", "design_type", "pub_type")) {
    sub_df <- prim %>% filter(!is.na(.data[[mod_var]]))
    if (length(unique(sub_df[[mod_var]])) < 2) next
    fml <- as.formula(paste0("~ 0 + factor(", mod_var, ")"))
    m_sub <- tryCatch(
      metafor::rma.mv(yi, vi, mods = fml, random = ~ 1 | study_id / effect_id, data = sub_df, method = "REML", test = "t"),
      error = function(e) NULL
    )
    if (is.null(m_sub)) next
    cr2_sub <- extract_cr2_row(m_sub, sub_df$study_id, mod_var)
    cr2_sub$r_equiv <- transf.ztor(cr2_sub$beta)
    cr2_sub$r_ci_lb <- transf.ztor(cr2_sub$ci_lb)
    cr2_sub$r_ci_ub <- transf.ztor(cr2_sub$ci_ub)
    subgroup_results[[mod_var]] <- cr2_sub
  }
  table2 <- bind_rows(subgroup_results)
  write_csv(table2, file.path(opts$tables, paste0(tag, "table2_subgroup_moderators.csv")))

  # 3. Cross-level meta-regressions (H2a/H2b WGI, H3 nonlinear EGDI/HCI, sensitivity)
  mr_results <- list()
  mr_specs <- list(
    "M1_WGI_GE" = ~ wgi_ge,
    "M2_EGDI_linear" = ~ egdi,
    "M3_EGDI_quad" = ~ egdi + I(egdi^2),
    "M4_HCI_quad" = ~ hci + I(hci^2),
    "M5_EGDI_x_WGI_GE" = ~ egdi * wgi_ge,
    "M6_WGI_CC" = ~ wgi_cc,
    "M7_WGI_VA" = ~ wgi_va,
    "M8_WGI_GE_MA3" = ~ wgi_ge_ma3
  )
  for (nm in names(mr_specs)) {
    vars_needed <- all.vars(mr_specs[[nm]])
    sub_df <- prim %>% filter(if_all(all_of(vars_needed), ~ !is.na(.)))
    if (nrow(sub_df) < 10) next
    # Mean-center continuous terms for interpretable interaction terms
    for (v in vars_needed) {
      sub_df[[v]] <- sub_df[[v]] - mean(sub_df[[v]], na.rm = TRUE)
    }
    m_mr <- tryCatch(
      metafor::rma.mv(yi, vi, mods = mr_specs[[nm]], random = ~ 1 | study_id / effect_id, data = sub_df, method = "REML", test = "t"),
      error = function(e) NULL
    )
    if (!is.null(m_mr)) {
      mr_results[[nm]] <- extract_cr2_row(m_mr, sub_df$study_id, nm)
    }
  }
  # Explicit data_year only sensitivity check
  sub_rep <- prim %>% filter(data_year_source == "reported", !is.na(egdi), !is.na(wgi_ge))
  if (nrow(sub_rep) >= 10) {
    sub_rep$egdi <- sub_rep$egdi - mean(sub_rep$egdi)
    sub_rep$wgi_ge <- sub_rep$wgi_ge - mean(sub_rep$wgi_ge)
    m_rep <- metafor::rma.mv(yi, vi, mods = ~ egdi * wgi_ge, random = ~ 1 | study_id / effect_id, data = sub_rep, method = "REML", test = "t")
    mr_results[["M9_ExplicitYearOnly_EGDIxWGI"]] <- extract_cr2_row(m_rep, sub_rep$study_id, "M9_ExplicitYearOnly_EGDIxWGI")
  }
  # Peterson & Brown (2005) beta sensitivity track
  sens_beta <- dat %>%
    filter(trust_type == "institutional_trust", sample_n >= 4) %>%
    mutate(r_pb = ifelse(!is.na(r_zero_order), r_zero_order, peterson_brown_r(beta_std))) %>%
    filter(!is.na(r_pb))
  if (nrow(sens_beta) >= 10) {
    sens_beta <- metafor::escalc(measure = "ZCOR", ri = pmax(pmin(r_pb, 0.999), -0.999), ni = sample_n, data = sens_beta)
    m_pb <- metafor::rma.mv(yi, vi, random = ~ 1 | study_id / effect_id, data = sens_beta, method = "REML", test = "t")
    mr_results[["M10_PetersonBrown_BetaSens"]] <- extract_cr2_row(m_pb, sens_beta$study_id, "M10_PetersonBrown_BetaSens")
  }
  table3 <- bind_rows(mr_results)
  write_csv(table3, file.path(opts$tables, paste0(tag, "table3_crosslevel_metaregression.csv")))

  # 4. Publication bias & sensitivity diagnostics (Egger RVE, PET-PEESE, 3PSM, LOO)
  m_egger <- metafor::rma.mv(yi, vi, mods = ~ sei, random = ~ 1 | study_id / effect_id, data = prim, method = "REML", test = "t")
  cr2_egger <- extract_cr2_row(m_egger, prim$study_id, "Egger_PET_RVE")
  m_peese <- metafor::rma.mv(yi, vi, mods = ~ vi, random = ~ 1 | study_id / effect_id, data = prim, method = "REML", test = "t")
  cr2_peese <- extract_cr2_row(m_peese, prim$study_id, "PEESE_RVE")

  # 3PSM on study-aggregated effects
  agg_study <- aggregate(escalc(yi = yi, vi = vi, data = prim), cluster = study_id, rho = 0.5)
  m_uni <- metafor::rma(yi, vi, data = agg_study, method = "REML")
  psm_row <- tryCatch({
    sm <- metafor::selmodel(m_uni, type = "stepfun", steps = 0.025)
    data.frame(model = "3PSM_step_0.025", term = "intrcpt", beta = as.numeric(sm$b), SE = as.numeric(sm$se),
               df = NA_real_, ci_lb = as.numeric(sm$ci.lb), ci_ub = as.numeric(sm$ci.ub), p_Satt = as.numeric(sm$pval))
  }, error = function(e) data.frame())

  # Leave-one-study-out summary range
  studies_u <- unique(prim$study_id)
  loo_vals <- sapply(studies_u, function(sid) {
    m_i <- tryCatch(
      metafor::rma.mv(yi, vi, random = ~ 1 | study_id / effect_id, data = prim[prim$study_id != sid, ], method = "REML"),
      error = function(e) NULL
    )
    if (is.null(m_i)) NA_real_ else as.numeric(transf.ztor(m_i$b))
  })
  loo_row <- data.frame(
    model = "LOSO_range",
    term = "pooled_r_min_max",
    beta = mean(loo_vals, na.rm = TRUE),
    SE = sd(loo_vals, na.rm = TRUE),
    df = sum(!is.na(loo_vals)),
    ci_lb = min(loo_vals, na.rm = TRUE),
    ci_ub = max(loo_vals, na.rm = TRUE),
    p_Satt = NA_real_
  )

  # Leave-one-country-out summary range
  ctries_u <- unique(prim$country_iso3)
  loco_vals <- sapply(ctries_u, function(cc) {
    m_c <- tryCatch(
      metafor::rma.mv(yi, vi, random = ~ 1 | study_id / effect_id, data = prim[prim$country_iso3 != cc, ], method = "REML"),
      error = function(e) NULL
    )
    if (is.null(m_c)) NA_real_ else as.numeric(transf.ztor(m_c$b))
  })
  loco_row <- data.frame(
    model = "LOCO_range",
    term = "pooled_r_min_max",
    beta = mean(loco_vals, na.rm = TRUE),
    SE = sd(loco_vals, na.rm = TRUE),
    df = sum(!is.na(loco_vals)),
    ci_lb = min(loco_vals, na.rm = TRUE),
    ci_ub = max(loco_vals, na.rm = TRUE),
    p_Satt = NA_real_
  )

  table4 <- bind_rows(cr2_egger, cr2_peese, psm_row, loo_row, loco_row)
  write_csv(table4, file.path(opts$tables, paste0(tag, "table4_publication_bias_sensitivity.csv")))

  # 5. Publication-quality 300 DPI Figures (fig2, fig3, fig4)
  # Fig 2: Forest plot of study-aggregated effects
  agg_plot <- agg_study %>%
    mutate(r_est = transf.ztor(yi), ci_lb = transf.ztor(yi - 1.96 * sqrt(vi)), ci_ub = transf.ztor(yi + 1.96 * sqrt(vi))) %>%
    arrange(r_est)
  agg_plot$label <- factor(agg_plot$study_id, levels = agg_plot$study_id)
  p_forest <- ggplot(agg_plot, aes(x = r_est, y = label)) +
    geom_vline(xintercept = 0, linetype = "dashed", color = "grey50") +
    geom_vline(xintercept = as.numeric(transf.ztor(m_base$b)), color = "#1f5a8a", linewidth = 0.7) +
    geom_errorbarh(aes(xmin = ci_lb, xmax = ci_ub), height = 0.25, color = "grey30") +
    geom_point(size = 1.9, color = "#1f5a8a") +
    labs(title = "Study-Level Forest Plot (Aggregated Effects)", x = "Correlation (r, 95% CI)", y = "Study ID") +
    theme_minimal(base_size = 10)
  ggsave(file.path(opts$figures, paste0(tag, "fig2_forest_plot.png")), p_forest, width = 7.5, height = max(5.5, 0.16 * nrow(agg_plot)), dpi = 300)

  # Fig 3: Cross-level bubble plot (EGDI vs Fisher's z)
  if ("egdi" %in% names(prim) && sum(!is.na(prim$egdi)) >= 5) {
    p_bubble <- ggplot(prim %>% filter(!is.na(egdi)), aes(x = egdi, y = yi, size = 1 / vi, color = wgi_ge)) +
      geom_hline(yintercept = 0, linetype = "dashed", color = "grey50") +
      geom_point(alpha = 0.72) +
      geom_smooth(method = "lm", formula = y ~ poly(x, 2), se = TRUE, color = "#1f5a8a", show.legend = FALSE) +
      scale_color_viridis_c(option = "C", name = "WGI GE") +
      scale_size_continuous(name = "Precision (1/v)", range = c(1.5, 6)) +
      labs(title = "Cross-Level Meta-Regression: UN EGDI vs. Citizen Trust Effect Size",
           x = "UN EGDI (Survey-Year Matched)", y = "Fisher's z") +
      theme_minimal(base_size = 10)
    ggsave(file.path(opts$figures, paste0(tag, "fig3_metaregression_egdi_wgi.png")), p_bubble, width = 7.5, height = 5.2, dpi = 300)
  }

  # Fig 4: Contour-enhanced funnel plot
  funnel_df <- prim %>% mutate(se = sqrt(vi))
  max_se <- max(funnel_df$se, na.rm = TRUE)
  se_seq <- seq(0, max_se * 1.05, length.out = 100)
  center <- as.numeric(m_base$b)
  contour_df <- data.frame(se = se_seq, lb95 = center - 1.96 * se_seq, ub95 = center + 1.96 * se_seq)
  p_funnel <- ggplot(funnel_df, aes(x = yi, y = se)) +
    geom_line(data = contour_df, aes(x = lb95, y = se), linetype = "dashed", color = "grey45") +
    geom_line(data = contour_df, aes(x = ub95, y = se), linetype = "dashed", color = "grey45") +
    geom_vline(xintercept = center, color = "#1f5a8a", linewidth = 0.6) +
    geom_point(alpha = 0.7, size = 2, color = "#333333") +
    scale_y_reverse() +
    labs(title = "Funnel Plot of Primary Effect Sizes (Fisher's z)", x = "Fisher's z", y = "Standard Error") +
    theme_minimal(base_size = 10)
  ggsave(file.path(opts$figures, paste0(tag, "fig4_funnel_contour.png")), p_funnel, width = 7, height = 5, dpi = 300)

  message("[DONE] Meta-analysis tables and 300 DPI figures saved.")
}

main()
