# Cluster-week panel of new job postings (Teutloff et al. 2025, Sections 2.5 and 3.1.3, Table 1).
#
# Written from the paper and its online appendix by the census project; the authors published no code.
# Never run on the authors' data. Every choice the paper does not print is a switch; see CHOICES.md.
#
# Usage (arguments as key=value; an environment variable of the same name in upper case also works):
#   Rscript 03_panel.R postings=<postings.csv> posting_cluster=<posting_cluster.csv> \
#           merge_map=<merge_map.csv> out_dir=<folder> [exclude_clusters=<csv>] [switches]
# Switches and defaults:
#   week_start=monday        weeks start on Monday (online appendix pages 8 and 9 name weeks starting 2022-01-31
#                            and 2022-05-30, both Mondays); alternative: wednesday (30 November 2022 was a Wednesday)
#   window_from=2021-09-01   the window starts with the first week that starts on or after this day (lines 509, 757)
#   n_weeks=104              September 2021 to August 2023 (switch 4d)
#   launch_date=2022-11-30   After = 1 from the week that holds this day on (line 343)
#   empty_cells=drop         a cell with zero postings has no log and leaves the regression (switch 4f, second part);
#                            alternative: log1p, log(1 + count) for every cell
#   exclude_clusters=        a CSV with a column final_cluster: clusters left out of the panel (switch 4f, first part)
#   share_denominator=filled shares of duration and experience classes over postings with the field filled (switch 4g);
#                            alternative: all, over every posting of the cell
# Input layout: 00_layout.md. Output: panel.csv, table1.csv, panel_report.txt in out_dir.

suppressPackageStartupMessages(library(data.table))

get_args <- function() {
  a <- commandArgs(trailingOnly = TRUE)
  kv <- list()
  for (x in a) {
    p <- regexpr("=", x, fixed = TRUE)
    if (p > 0) kv[[substr(x, 1, p - 1)]] <- substr(x, p + 1, nchar(x))
  }
  defaults <- list(week_start = "monday", window_from = "2021-09-01", n_weeks = "104",
                   launch_date = "2022-11-30", empty_cells = "drop", exclude_clusters = "",
                   share_denominator = "filled")
  getv <- function(k) {
    if (!is.null(kv[[k]])) return(kv[[k]])
    e <- Sys.getenv(toupper(k), unset = NA)
    if (!is.na(e)) return(e)
    if (!is.null(defaults[[k]])) return(defaults[[k]])
    stop("missing argument: ", k)
  }
  keys <- c("postings", "posting_cluster", "merge_map", "out_dir", names(defaults))
  setNames(lapply(keys, getv), keys)
}

# Read a CSV whose first lines may be comments starting with "#".
read_csv_skip_comments <- function(path, ...) {
  head_lines <- readLines(path, n = 50L, warn = FALSE)
  k <- 0L
  while (k < length(head_lines) && startsWith(head_lines[k + 1L], "#")) k <- k + 1L
  fread(path, skip = k, ...)
}

DUR <- c("up_to_3w", "3_9w", "9_18w", "18_52w")       # lines 223 to 224
EXP <- c("novice", "intermediate", "veteran")         # lines 230 to 232
DAYNUM <- c(monday = 1L, tuesday = 2L, wednesday = 3L, thursday = 4L, friday = 5L, saturday = 6L, sunday = 7L)

week_of <- function(d, k) d - ((as.integer(format(d, "%u")) - k) %% 7L)

main <- function() {
  A <- get_args()
  dir.create(A$out_dir, showWarnings = FALSE, recursive = TRUE)
  k <- DAYNUM[[tolower(A$week_start)]]
  n_weeks <- as.integer(A$n_weeks)
  stopifnot(A$empty_cells %in% c("drop", "log1p"), A$share_denominator %in% c("filled", "all"))

  win_from <- as.IDate(A$window_from)
  first_week <- win_from + ((k - as.integer(format(win_from, "%u"))) %% 7L)
  weeks <- first_week + 7L * (0:(n_weeks - 1L))
  after_from <- week_of(as.IDate(A$launch_date), k)

  po <- read_csv_skip_comments(A$postings, colClasses = list(character = c("posting_id", "duration_class", "experience_class")),
                               select = c("posting_id", "date_posted", "duration_class", "experience_class"))
  pc <- read_csv_skip_comments(A$posting_cluster, colClasses = list(character = "posting_id"))
  mm <- read_csv_skip_comments(A$merge_map)
  if (nrow(mm) == 0L) stop("merge_map has no rows: it must be filled by a holder of the data (see inputs/merge_map.csv)")
  stopifnot(all(mm$final_label %in% c("substitutable", "complementary", "unaffected")))
  fm <- unique(mm[, .(final_cluster, final_label)])
  if (anyDuplicated(fm$final_cluster)) stop("a final cluster carries two labels in merge_map")

  n_read <- nrow(po)
  po[, date := as.IDate(date_posted)]
  po[, week := week_of(date, k)]
  if (!"kept" %in% names(pc)) pc[, kept := 1L]
  po <- merge(po, pc[kept == 1L, .(posting_id, cluster_original)], by = "posting_id", all.x = FALSE)
  n_clustered <- nrow(po)
  po <- merge(po, mm[, .(cluster_original = original_cluster, final_cluster)], by = "cluster_original", all.x = FALSE)
  n_mapped <- nrow(po)
  in_window <- po$week %in% weeks
  po <- po[in_window]

  excluded <- integer(0)
  if (nzchar(A$exclude_clusters)) {
    ex <- read_csv_skip_comments(A$exclude_clusters)
    excluded <- unique(ex$final_cluster)
  }
  clusters <- setdiff(sort(unique(fm$final_cluster)), excluded)
  po <- po[final_cluster %in% clusters]

  # Counts per cell, on the full grid of kept clusters by weeks, zeros filled.
  grid <- CJ(final_cluster = clusters, week = weeks)
  cnt <- po[, .(n_posts = .N), by = .(final_cluster, week)]
  for (d in DUR) {
    x <- po[duration_class == d, .N, by = .(final_cluster, week)]
    setnames(x, "N", paste0("n_dur_", d))
    cnt <- merge(cnt, x, by = c("final_cluster", "week"), all.x = TRUE)
  }
  for (e in EXP) {
    x <- po[experience_class == e, .N, by = .(final_cluster, week)]
    setnames(x, "N", paste0("n_exp_", e))
    cnt <- merge(cnt, x, by = c("final_cluster", "week"), all.x = TRUE)
  }
  pan <- merge(grid, cnt, by = c("final_cluster", "week"), all.x = TRUE)
  ncols <- grep("^n_", names(pan), value = TRUE)
  for (cname in ncols) set(pan, which(is.na(pan[[cname]])), cname, 0L)

  # Shares (model 2 controls, lines 726 to 730).
  dcols <- paste0("n_dur_", DUR)
  ecols <- paste0("n_exp_", EXP)
  den_d <- if (A$share_denominator == "filled") rowSums(pan[, ..dcols]) else pan$n_posts
  den_e <- if (A$share_denominator == "filled") rowSums(pan[, ..ecols]) else pan$n_posts
  for (d in DUR) pan[, (paste0("share_dur_", d)) := ifelse(den_d > 0, get(paste0("n_dur_", d)) / den_d, NA_real_)]
  for (e in EXP) pan[, (paste0("share_exp_", e)) := ifelse(den_e > 0, get(paste0("n_exp_", e)) / den_e, NA_real_)]

  # Logs under the empty-cell rule.
  lg <- function(n) if (A$empty_cells == "drop") ifelse(n > 0, log(n), NA_real_) else log1p(n)
  pan[, log_posts := lg(n_posts)]
  for (cname in c(dcols, ecols)) pan[, (sub("^n_", "log_", cname)) := lg(get(cname))]

  pan <- merge(pan, fm, by = "final_cluster", all.x = TRUE)
  setnames(pan, "final_label", "label")
  pan[, `:=`(subst = as.integer(label == "substitutable"), comp = as.integer(label == "complementary"))]
  pan[, `:=`(treated = subst + comp, after = as.integer(week >= after_from))]
  setcolorder(pan, c("final_cluster", "label", "week", "n_posts", "log_posts", "after", "subst", "comp", "treated"))
  setorder(pan, final_cluster, week)
  fwrite(pan, file.path(A$out_dir, "panel.csv"))

  # Table 1 (PDF page 8): Panel A over the cells kept, Panels B and C over pooled postings.
  kept_cells <- pan[!is.na(log_posts)]
  ta <- kept_cells[, .(clusters = as.numeric(uniqueN(final_cluster)), mean = mean(n_posts), median = as.numeric(median(n_posts)),
                       sd = sd(n_posts), mean_log = mean(log_posts), median_log = median(log_posts),
                       sd_log = sd(log_posts)), by = label]
  ta <- melt(ta, id.vars = "label", variable.name = "stat", variable.factor = FALSE)[, panel := "A"]
  tb <- pan[, lapply(.SD, sum), by = label, .SDcols = dcols]
  tb <- melt(tb, id.vars = "label", variable.name = "stat", variable.factor = FALSE)[, value := as.numeric(value)][, value := value / sum(value), by = label][, panel := "B"]
  tc <- pan[, lapply(.SD, sum), by = label, .SDcols = ecols]
  tc <- melt(tc, id.vars = "label", variable.name = "stat", variable.factor = FALSE)[, value := as.numeric(value)][, value := value / sum(value), by = label][, panel := "C"]
  t1 <- rbind(ta, tb, tc, use.names = TRUE)
  setcolorder(t1, c("panel", "label", "stat", "value"))
  fwrite(t1, file.path(A$out_dir, "table1.csv"))

  # Report.
  per_cluster <- kept_cells[, .N, by = final_cluster]
  balanced <- nrow(per_cluster) == length(clusters) && all(per_cluster$N == n_weeks)
  drops <- sapply(c("n_posts", dcols, ecols), function(cname) sum(pan[[cname]] == 0L))
  rep <- c(
    sprintf("switches: week_start=%s window_from=%s n_weeks=%d launch_date=%s empty_cells=%s share_denominator=%s exclude_clusters=%s",
            A$week_start, A$window_from, n_weeks, A$launch_date, A$empty_cells, A$share_denominator,
            if (nzchar(A$exclude_clusters)) A$exclude_clusters else "(none)"),
    sprintf("weeks: %d, first %s, last %s; After = 1 from %s", length(weeks), format(min(weeks)), format(max(weeks)), format(after_from)),
    sprintf("postings read %d; clustered and kept %d; with a final cluster %d; in the window %d; in kept clusters %d",
            n_read, n_clustered, n_mapped, sum(in_window), nrow(po)),
    sprintf("final clusters in merge_map %d; excluded %d; kept %d (by label: %s)", nrow(fm), length(intersect(excluded, fm$final_cluster)),
            length(clusters), paste(sprintf("%s %d", names(table(fm[final_cluster %in% clusters]$final_label)),
                                            table(fm[final_cluster %in% clusters]$final_label)), collapse = ", ")),
    sprintf("cells in grid %d; cells with zero postings %d; cells kept for the total %d", nrow(pan), drops[["n_posts"]], nrow(kept_cells)),
    sprintf("zero cells by split outcome: %s", paste(sprintf("%s %d", names(drops)[-1], drops[-1]), collapse = ", ")),
    sprintf("cells with an undefined duration share %d; with an undefined experience share %d",
            sum(is.na(pan[[paste0("share_dur_", DUR[1])]])), sum(is.na(pan[[paste0("share_exp_", EXP[1])]]))),
    sprintf("balanced panel (every kept cluster has %d kept weeks): %s", n_weeks, balanced)
  )
  writeLines(rep, file.path(A$out_dir, "panel_report.txt"))
  cat(rep, sep = "\n")
}

main()
