# Layout of the data the code expects

The authors published no data and print no variable names. Every file name, column name and value code below is ours.
All files are CSV with a header line, UTF-8, comma separated. Dates are YYYY-MM-DD.

## postings.csv (the platform's new job postings; not available)
One line per new job posting (paper, lines 211 to 238).
- posting_id: any unique id (text).
- date_posted: the day the posting was first seen.
- skills: the skill tags of the posting, in the order given, separated by "|" (a list; tags may hold spaces and hyphens).
- duration_class: expected project duration, one of up_to_3w, 3_9w, 9_18w, 18_52w, or empty when not given (lines 223 to 224).
- experience_class: desired worker experience, one of novice, intermediate, veteran, or empty when not given (lines 230 to 232).
- budget: the budget the employer declared (number, may be empty). Not used by Table 2; kept because the paper uses it later (line 237).

## Written by 01_cluster.py
- posting_cluster.csv: posting_id, cluster_original (integer; -1 for postings not kept, and for outliers when --outlier-strategy is none), kept (1 or 0 after the dates and the rare-skill filter). 03_panel.R drops -1 through kept and the merge map.
- clusters.csv: cluster_original, n_postings, top_words (the top ten cTF-IDF terms, joined by ", "), freq_skills (the most frequent skill tags, joined by ", ").
- hierarchy.csv: BERTopic's hierarchical merge of the clusters (Parent_ID, Parent_Name, Child_Left_ID, Child_Right_ID, Distance), to help fill merge_map.csv.

## Written by 02_label_requests.py
- requests.jsonl: one request per cluster (cluster_original, prompt).
- gpt_labels.csv (after a holder fills answers.jsonl): cluster_original, category (A, B or C), label, reasoning.

## Filled by a holder of the data (inputs/)
- answers.jsonl: one line per cluster, {"cluster_original": n, "response": "<the model's reply text>"}.
- high_confidence.csv: cluster_original, label (the 55 hand-labelled clusters, line 302).
- merge_map.csv: original_cluster, final_cluster, final_label, reason. final_label is one of substitutable, complementary, unaffected.
- exclude_clusters.csv (optional): final_cluster. Clusters left out of the regression panel (switch 4f, first part).

## Read by 03_panel.R
postings.csv (posting_id, date_posted, duration_class, experience_class), posting_cluster.csv (posting_id, cluster_original, kept), merge_map.csv (original_cluster, final_cluster, final_label), exclude_clusters.csv if given.

## Written by 03_panel.R (out/)
- panel.csv: one line per final cluster and week in the window: final_cluster, label, week (Monday date by default), n_posts, log_posts, after, subst, comp, treated, the count and log of each duration and experience class (n_dur_*, log_dur_*, n_exp_*, log_exp_*), and the shares (share_dur_*, share_exp_*). A log is empty where its count is zero and the empty-cell rule is "drop".
- table1.csv: Table 1 Panels A to C by label.
- panel_report.txt: clusters kept, weeks, cells, cells empty and dropped per outcome, balance check.

## Read by 04_estimate.R
panel.csv. Writes out/table2.csv (model, term, coefficient, std_error, pct, observations, clusters, r2) and out/eq2_clusters.csv (final_cluster, label, coefficient, std_error, pct, observations).
