# Code for "Winners and Losers of Generative AI: Early Evidence of Shifts in Freelancer Demand"

Teutloff, Einsiedler, Kassi, Braesemann, Mishkin and del Rio-Chanona, Journal of Economic Behavior and Organization 235 (2025), article 106845.

The authors published no code and no data ("The authors do not have permission to share data"). This code was written
from the paper and its online appendix by the census of quantitative analyses of AI and the US economy, on 2026-12-09.
**It has never been run on the authors' data.** It has only been run on invented postings, to show that it executes
(test/). No number from those runs is a result, and none is kept.

## The chain, and what each script does
1. `code/01_cluster.py` (Python): from the postings' skill tags, builds the text "Expert in ..." per posting, embeds it with
   the sentence transformer all-MiniLM-L6-v2, reduces it with UMAP, clusters it with HDBSCAN (minimum cluster size 1000),
   reduces outliers, and names clusters with cTF-IDF (paper Section 2.3). Applies first the sample dates and the rare-skill
   filter of appendix page 2. Writes posting_cluster.csv, clusters.csv (the prompt inputs) and hierarchy.csv.
   Needs `code/requirements.txt`, whose version pins are unchecked. Compile-checked only; never run.
2. `code/02_label_requests.py` (Python): `write` turns clusters.csv and `inputs/prompt.txt` into one labelling request per
   cluster; it makes no model call. `read` turns the saved replies (answers.jsonl) into labels A, B, C (substitutable,
   complementary, unaffected) and, given `inputs/high_confidence.csv`, prints the accuracy on that set.
3. `inputs/merge_map.csv` (to fill): the map from the 286 clusters to the final 116 and their labels.
4. `code/03_panel.R` (R, data.table): postings, their clusters and the merge map to a cluster-week panel of new postings,
   with logs, After, the label dummies, the duration and experience shares and split counts; writes Table 1 (Panels A to C).
5. `code/04_estimate.R` (R, fixest 0.14.0): Table 2 models (1) to (11) and Equation 2, standard errors clustered by skill
   cluster, percent = 100 x (exp(b) - 1).

Data layout: `code/00_layout.md` (all names are ours). Every unprinted choice is a switch with a default and its source:
`CHOICES.md`. The chain in seven lines, and what the appendix settles: `notes.md`.

## What is missing and must come from a holder of the data
- The postings (several million, from one unnamed platform, collected by the authors).
- `inputs/merge_map.csv`: the manual revision of the labels (appendix Tables A3 and A4) and the merge of 286 clusters into
  116 follow no printed rule. Header only.
- `inputs/high_confidence.csv`: the 55 hand-labelled clusters. Header only.
- The replies of GPT-4o to the requests (answers.jsonl). The prompt itself is printed in appendix B and is in
  `inputs/prompt.txt`, typed from the appendix pages. `inputs/definitions.txt` holds the paper's wording of the categories,
  which differs from the prompt's.
- The cluster absent from the regression (see CHOICES.md, switch 4f): name it in a file passed as `exclude_clusters`.

## Run order (with data)
    python3 code/01_cluster.py --postings postings.csv --out-dir work/
    python3 code/02_label_requests.py write --clusters work/clusters.csv --prompt inputs/prompt.txt --out work/requests.jsonl
    (send the requests, save the replies as answers.jsonl, fill inputs/merge_map.csv)
    python3 code/02_label_requests.py read --answers answers.jsonl --out work/gpt_labels.csv --high-confidence inputs/high_confidence.csv
    Rscript code/03_panel.R postings=postings.csv posting_cluster=work/posting_cluster.csv merge_map=inputs/merge_map.csv out_dir=out/ [exclude_clusters=...]
    Rscript code/04_estimate.R panel=out/panel.csv out_dir=out/
Test on invented data: `bash test/run_test.sh` (prints PASS or FAIL per check and deletes its outputs).

## Standard errors
With 12 substitutable clusters, and one treated cluster in each Equation 2 regression, errors clustered by skill cluster are
unreliable. The authors also report randomization inference (appendix H); it is not built here.

## Printed targets to compare with (in the order of the chain)
1. Postings: "several million" (paper line 217), "more than 3 million" (line 128), "over 3 million" (line 1004); median of six
   skills per posting (line 191) or five (line 378). The rare-skill filter drops about one percent (appendix page 2).
2. Clusters: 286 after HDBSCAN (line 268); high-confidence set 55 (17, 14, 24; lines 302 to 303); GPT-4o labels on 286:
   31, 164, 91 (line 320; appendix Table A3); 93 percent accuracy on the high-confidence set (line 318; prompt 5 in Table A2);
   manual revision 32, 128, 126 with 52 changes (appendix Tables A3, A4); final 116: 12, 59, 45 (line 330).
3. Table 1 Panel A (PDF page 8), weekly postings per cluster, mean (log), median (log), s.d. (log): unaffected 45 clusters,
   451 (5.3), 208 (5.3), 707 (1.3); complementary 59, 295 (5.2), 185 (5.2), 316 (1.1); substitutable 12, 402 (5.2), 166 (5.1),
   660 (1.2). Panels B and C on the same page.
4. Table 2 model (1) (PDF page 10): intercept 5.21 (0.19); Substitutable 0.05 (0.37); Complemented -0.10 (0.24); After 0.16
   (0.04); Substitutable x After -0.28 (0.09); Complemented x After -0.05 (0.05); 11,960 observations; R2 0.005. To three
   decimals (appendix Table A8, same values): 5.213, 0.050, -0.096, 0.160, -0.277 (0.088), -0.053 (0.049). Observations of
   models (2) to (11): 11,524, 11,960, 11,960, 11,955, 11,847, 11,443, 11,615, 11,552, 11,960, 11,942.
5. Decomposition: unaffected clusters +17 percent (exp(0.16), line 735); substitutable -7 percent as -24 + 17 (line 736).
6. Equation 2 (Figure 5): real estate writing -52 percent, About us pages -59 percent (line 781), content writing for blogs
   -20 percent (line 782), Western European translation -23 percent (line 783), AI-powered chatbots +179 percent (line 784),
   machine learning +29 percent (line 785).
7. Robustness in the appendix: without the week of 2022-01-31, 11,845 observations and Substitutable x After -0.269 (Table A6);
   placebo at 2022-05-30 on 2021-09-01 to 2022-11-21, 7,360 observations (Table A7).
8. Our arithmetic on printed counts: 115 clusters x 104 weeks = 11,960 (see CHOICES.md); Table 1 means x clusters x 104 weeks
   give about 4.4 million postings against "over 3 million".

Match rule proposed for the main output: Substitutable x After of model (1) rounds to -0.28 (between -0.285 and -0.275),
same sign, with intercept 5.21, After 0.16, 11,960 observations and R2 0.005.
