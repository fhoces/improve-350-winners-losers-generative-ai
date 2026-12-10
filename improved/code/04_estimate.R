# Difference-in-differences of Table 2 (models 1 to 11) and Equation 2 (Teutloff et al. 2025, Sections 2.5 and 3.2).
#
# Written from the paper and its online appendix by the census project; the authors published no code.
# Never run on the authors' data. Every choice the paper does not print is a switch; see CHOICES.md.
#
# Usage (arguments as key=value; an environment variable of the same name in upper case also works):
#   Rscript 04_estimate.R panel=<panel.csv from 03_panel.R> out_dir=<folder> [switches]
# Switches and defaults:
#   eq2_form=per_cluster   Equation 2 (line 354) as one regression per treated cluster against the unaffected clusters
#                          (footnote 5, line 822: "identical sample sizes across clusters"); alternative: pooled, one
#                          regression with a Treated_i x After term for every treated cluster
#   control_ref=first      model (2): the share class left out of each set (shares sum to one); first = up to 3 weeks
#                          and novice, last = 18 to 52 weeks and veteran. Changes only the intercept and the share
#                          coefficients, not the difference-in-differences terms.
# Equation 1 (PDF page 6): log(Postings_it) = b0 + b1 Complementary_i + b2 Substitutable_i + g After_t
#                          + d1 Complementary_i x After_t + d2 Substitutable_i x After_t + e_it.
# Standard errors clustered by skill cluster (line 359). Percent = 100 x (exp(b) - 1) (footnote 3, line 752).
# Output: table2.csv (model, term, coefficient, std_error, pct, observations, clusters, r2) and eq2_clusters.csv.

suppressPackageStartupMessages({ library(data.table); library(fixest) })

get_args <- function() {
  a <- commandArgs(trailingOnly = TRUE)
  kv <- list()
  for (x in a) {
    p <- regexpr("=", x, fixed = TRUE)
    if (p > 0) kv[[substr(x, 1, p - 1)]] <- substr(x, p + 1, nchar(x))
  }
  defaults <- list(eq2_form = "per_cluster", control_ref = "first")
  getv <- function(k) {
    if (!is.null(kv[[k]])) return(kv[[k]])
    e <- Sys.getenv(toupper(k), unset = NA)
    if (!is.na(e)) return(e)
    if (!is.null(defaults[[k]])) return(defaults[[k]])
    stop("missing argument: ", k)
  }
  keys <- c("panel", "out_dir", names(defaults))
  setNames(lapply(keys, getv), keys)
}

DUR <- c("up_to_3w", "3_9w", "9_18w", "18_52w")
EXP <- c("novice", "intermediate", "veteran")
TERMS <- c("(Intercept)" = "Intercept", "subst" = "Substitutable", "comp" = "Complemented", "after" = "After",
           "subst:after" = "Substitutable x After", "comp:after" = "Complemented x After",
           # fixest may write an interaction in either order (it wrote after:subst under two fixed effects)
           "after:subst" = "Substitutable x After", "after:comp" = "Complemented x After")

tidy <- function(m, model, d) {
  ct <- coeftable(m)
  keep <- rownames(ct) %in% names(TERMS)
  data.table(model = model, term = unname(TERMS[rownames(ct)[keep]]), coefficient = ct[keep, 1],
             std_error = ct[keep, 2], pct = 100 * (exp(ct[keep, 1]) - 1), observations = nobs(m),
             clusters = uniqueN(d$final_cluster), r2 = unname(r2(m, "r2")))
}

fit <- function(d, y, rhs, fe = NULL, model) {
  vars <- unique(c(y, all.vars(rhs)))
  dd <- d[complete.cases(d[, ..vars])]
  f <- if (is.null(fe)) as.formula(paste(y, "~", deparse1(rhs[[2]]))) else
    as.formula(paste(y, "~", deparse1(rhs[[2]]), "|", fe))
  m <- feols(f, data = dd, cluster = ~final_cluster)
  tidy(m, model, dd)
}

main <- function() {
  A <- get_args()
  stopifnot(A$eq2_form %in% c("per_cluster", "pooled"), A$control_ref %in% c("first", "last"))
  dir.create(A$out_dir, showWarnings = FALSE, recursive = TRUE)
  pan <- fread(A$panel)
  for (v in c("subst", "comp", "after", "treated")) set(pan, j = v, value = as.integer(pan[[v]]))

  base <- ~ comp + subst + after + comp:after + subst:after
  drop_d <- if (A$control_ref == "first") DUR[1] else DUR[length(DUR)]
  drop_e <- if (A$control_ref == "first") EXP[1] else EXP[length(EXP)]
  ctrl <- c(paste0("share_dur_", setdiff(DUR, drop_d)), paste0("share_exp_", setdiff(EXP, drop_e)))
  ctrl_f <- as.formula(paste("~ comp + subst + after + comp:after + subst:after +", paste0("`", ctrl, "`", collapse = " + ")))

  res <- list(
    fit(pan, "log_posts", base, model = "(1)"),
    fit(pan, "log_posts", ctrl_f, model = "(2)"),
    fit(pan, "log_posts", ~ comp + subst + comp:after + subst:after, fe = "week", model = "(3)"),
    fit(pan, "log_posts", ~ comp:after + subst:after, fe = "final_cluster + week", model = "(4)")
  )
  for (i in seq_along(DUR)) res[[length(res) + 1]] <- fit(pan, paste0("log_dur_", DUR[i]), base, model = sprintf("(%d)", 4 + i))
  for (i in seq_along(EXP)) res[[length(res) + 1]] <- fit(pan, paste0("log_exp_", EXP[i]), base, model = sprintf("(%d)", 8 + i))
  t2 <- rbindlist(res)
  fwrite(t2, file.path(A$out_dir, "table2.csv"))

  # Equation 2.
  d <- pan[!is.na(log_posts)]
  treated_ids <- sort(unique(d[treated == 1L]$final_cluster))
  if (A$eq2_form == "per_cluster") {
    eq2 <- rbindlist(lapply(treated_ids, function(c) {
      dd <- d[final_cluster == c | treated == 0L]
      m <- feols(log_posts ~ treated + after + treated:after, data = dd, cluster = ~final_cluster)
      ct <- coeftable(m)
      r <- intersect(c("treated:after", "after:treated"), rownames(ct))[1]
      data.table(final_cluster = c, label = dd[final_cluster == c]$label[1], coefficient = ct[r, 1],
                 std_error = ct[r, 2], observations = nobs(m))
    }))
  } else {
    d[, tc := ifelse(treated == 1L, as.character(final_cluster), "control")]
    m <- feols(log_posts ~ treated + after + i(tc, after, ref = "control"), data = d, cluster = ~final_cluster)
    ct <- coeftable(m)
    rn <- grep("^tc::", rownames(ct), value = TRUE)
    ids <- sub("^tc::(.*):after$", "\\1", rn)
    lab <- unique(d[, .(final_cluster = as.character(final_cluster), label)])
    eq2 <- data.table(final_cluster = ids, coefficient = ct[rn, 1], std_error = ct[rn, 2], observations = nobs(m))
    eq2 <- merge(eq2, lab, by = "final_cluster", all.x = TRUE)
    setcolorder(eq2, c("final_cluster", "label"))
  }
  eq2[, pct := 100 * (exp(coefficient) - 1)]
  fwrite(eq2, file.path(A$out_dir, "eq2_clusters.csv"))
  cat(sprintf("written: table2.csv (%d lines, models %s), eq2_clusters.csv (%d clusters, form %s)\n",
              nrow(t2), paste(unique(t2$model), collapse = " "), nrow(eq2), A$eq2_form))
}

main()
