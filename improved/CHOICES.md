# Choices the paper does not print, as switches

Paper lines are lines of the text of the journal's version of record (Journal of Economic Behavior and Organization 235, 106845);
"appendix" is the online appendix (mmc1, 15 pages). The coordinating agent of the census project (adviser) ruled on 2026-12-09.

| Switch | Script and name | Default | Source | Alternatives |
|---|---|---|---|---|
| 4a UMAP | 01_cluster.py `--umap-n-neighbors`, `--umap-n-components`, `--umap-min-dist`, `--umap-metric`, `--seed` | 15, 5, 0.0, cosine, seed 42 (BERTopic's defaults as far as we know, not checked offline; seed ours) | lines 248 to 255 print no settings | any value |
| 4b HDBSCAN and outliers | 01_cluster.py `--min-cluster-size`, `--hdbscan-metric`, `--hdbscan-selection`, `--outlier-strategy` | 1000 (printed), euclidean, eom, distributions | line 260 (1000); line 261 names "an outlier reduction function", no strategy | probabilities, c-tf-idf, embeddings, none |
| 4c text per posting | 01_cluster.py `--prefix`, `--separator`, `--hyphen` | "Expert in ", ", ", hyphen to space | lines 242 to 244 (example) | any |
| 4c' cTF-IDF terms and frequent skills | 01_cluster.py `--top-n-words`, `--n-freq-skills` | 10 (printed), 3 | line 316 (top ten); the number of frequent skills is not printed, the prompt's examples show three; the prompt calls the first list "Important words", so terms are words | any |
| Sample dates for clustering | 01_cluster.py `--date-from`, `--date-to` | 2021-09-01 to 2023-09-30 | appendix page 2 | any |
| Rare-skill filter | 01_cluster.py `--rare-filter`, `--rare-threshold`, `--rare-year-rule`, `--rare-posting-rule`, `--rare-count-sample` | on, 1000, never_reaches, all_rare, all_dates | appendix page 2: drop "jobs that require only highly specialized skills, i. e. those that have less than 1,000 mentions in any year between 2021 and 2023" (about one percent of postings). Not in the paper. | off; below_in_some_year; any_rare; sample_dates |
| 4d window | 03_panel.R `window_from`, `n_weeks` | first Monday on or after 2021-09-01 (6 Sep 2021), 104 weeks (to the week of 28 Aug 2023) | lines 509, 757; appendix page 5 ("between September 2021 and August 2023") | any |
| 4e week start and After | 03_panel.R `week_start`, `launch_date` | monday; After = 1 from the week holding 30 Nov 2022 (Monday 28 Nov 2022) | line 343; appendix pages 8 and 9 name weeks starting 2022-01-31 and 2022-05-30, both Mondays | wednesday (30 Nov 2022 was a Wednesday) |
| 4f, first part: clusters in the panel | 03_panel.R `exclude_clusters` | empty list | see the arithmetic below | a file naming the absent cluster |
| 4f, second part: empty cells | 03_panel.R `empty_cells` | drop (the log of zero is undefined) | not printed; the split models (5) to (9) and (11) have fewer than 11,960 cells | log1p |
| 4g shares, model (2) | 03_panel.R `share_denominator` | filled: over postings with the field filled; a cell with none has no share and leaves model (2) | lines 727 to 730; 11,524 cells against 11,960 (line 695) | all: over every posting of the cell |
| 4g' share left out, model (2) | 04_estimate.R `control_ref` | first (up to 3 weeks; novice) | not printed; the shares of a set sum to one | last (18 to 52 weeks; veteran) |
| 4h Equation 2 | 04_estimate.R `eq2_form` | per_cluster: one regression per treated cluster against the unaffected clusters | line 354; footnote 5 (line 822), "identical sample sizes across clusters" | pooled: one regression with a Treated_i x After term per treated cluster |
| Labelling request | 02_label_requests.py `--model`, `--temperature` | gpt-4o (line 305); temperature left out | not printed | any |

## The adviser's answers (2026-12-09), two lines each
- 4d, 4e, 4f: Monday weeks is the default, since the two week starts the appendix prints are Mondays. After runs from the week holding 30 November 2022; the appendix's "30th of November 2023" is a copy error.
- 4f: the 115-cluster reading is the likely one (arithmetic below). exclude_clusters stays empty by default: a holder of the data names the absent cluster. Empty cells are dropped by default, log1p is the alternative.
- 4h: one regression per treated cluster against the 45 unaffected clusters is the default (footnote 5); the pooled form is the switch.
- Errors: with one treated cluster per Equation 2 regression, clustered errors are unreliable. The authors report randomization inference (appendix H: p = 0.01 and 0.16; its figure labels the first Substitutable x After, which Equation 1 names delta 2), which is not built here.
- Rare-skill filter: on by default, with never_reaches and all_rare. "Less than 1,000 mentions in any year" reads two ways: a skill that never reaches 1,000 in any year (default), or one below 1,000 in at least one year. Mentions are counted over all dates in the postings file (2021 to 2023), not only over the sample dates; a switch changes that.
- 4g': the share left out of each set changes only the intercept (printed 7.21) and the share coefficients, not the difference-in-differences terms.

## Arithmetic behind the 115-cluster reading (script, 2026-12-09)
- Appendix Table A6 drops the week starting 2022-01-31: 11,960 - 11,845 = 115 and 11,524 - 11,409 = 115 cells.
- Appendix Table A7 (placebo, "2021-09-01 to 2022-11-21"): Monday 6 Sep 2021 to Monday 21 Nov 2022 is 64 weeks; 64 x 115 = 7,360, as printed. 64 x 116 = 7,424.
- Table 2 model (1): 104 weeks x 115 = 11,960, as printed. 104 x 116 = 12,064.
- Footnote 4 (line 820) counts 70 treated clusters; Figure 5 draws 70 dots (12 substitutable, 58 complementary). The paper counts 71 treated (12 + 59, line 330).
- Reading: the regression panel is balanced, 115 clusters by 104 Monday weeks, with one complementary cluster of the 116 absent. No count fits 116 clusters with empty cells dropped. Which cluster is absent is not printed.
