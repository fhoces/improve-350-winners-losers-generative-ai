# Improvement report: Winners and Losers of Generative AI

| | |
|---|---|
| Study | Winners and Losers of Generative AI: Early Evidence of Shifts in Freelancer Demand |
| Authors | Ole Teutloff, Johanna Einsiedler, Otto Kässi, Fabian Braesemann, Pamela Mishkin and R. Maria del Rio-Chanona, Journal of Economic Behavior and Organization, 2025 |
| Version used | The published article (online January 2025) and its online appendix |
| Census score before | 3 of 7: method described in detail; no code or data published |
| Census score after | 4 of 7: code exists, but the postings cannot be shared, so it cannot be run to the paper's result; mark "our code" |
| Date | 9 December 2026 |
| Done by | Claude Opus 5.5, as the agent that wrote the code and as a second agent that advised it and checked the work, under the census project's improvement protocol |
| Cost | 7.38 dollars at list prices (writing the code and its test 5.44; search for materials, advice and checks 1.94). Writing the improvement plan cost 2.92 more |

## 1. Summary
The authors published no code and cannot share their data. This repository adds code, written from the article and its
online appendix, for the chain to the main output: Table 2, model (1), where weekly postings for skill clusters that
generative AI can substitute fell by about 24 percent (coefficient -0.28) against unaffected clusters after ChatGPT's
launch. It covers the clustering of skills, the labelling requests to the model, the cluster-week panel and the
regressions. It has run only on made-up data. The score rises from 3 to 4 of 7.

## 2. What the authors published
The article and its online appendix, which prints the labelling prompt. No code; the data statement says the authors may
not share the data. Details in `original/README.md`.

## 3. What was improved
- **Clustering** (`improved/code/01_cluster.py`): skill tags turned into short texts, embedded, reduced and clustered as
  the paper describes, after the sample dates and the appendix's rule that drops postings with only rare skills.
- **Labelling requests** (`02_label_requests.py`): one request per cluster with the appendix prompt, and a reader of the
  model's answers. It makes no model call.
- **Panel** (`03_panel.R`): weekly new postings per cluster, 104 weeks from September 2021, the post-launch indicator,
  the label dummies and the shares of project length and experience level.
- **Regressions** (`04_estimate.R`): Table 2, models (1) to (11), and the per-cluster equation 2, with errors clustered by
  skill cluster.
- **Every unstated choice as a switch**, with its paper or appendix line (`improved/CHOICES.md`).

## 4. How it was checked
- A test on made-up postings (`improved/test/`), run by the agent that wrote the code and again by the second agent from
  a fresh copy of this repository: 14 of 14 checks pass. They include the panel's size, the empty cells, hand counts of
  postings in two cluster-weeks, the start of the post-launch period, every model and term in the output, and two runs
  with other switch values.
- The prompt file matches the appendix text word for word.
- From the printed counts alone: the panel's 11,960 cells, the placebo's 7,360 and the 115 cells lost when one week is
  dropped all divide by 115, not 116. So the main regression most likely has 115 clusters over 104 weeks, with one
  cluster absent. The code leaves that cluster to be named by a holder of the data.
- No check against the paper's estimates was possible.

## 5. What it does not do
- It does not reproduce the paper's results: the postings were not available.
- The clustering script has never been executed (its software was not installed); its library calls were written from
  the documentation as remembered and are flagged as unchecked.
- It does not build the randomization inference of the appendix, nor its other robustness tables. With one treated
  cluster per regression in equation 2, ordinary clustered errors are unreliable; the README of the code says so.

## 6. Choices the paper does not state
All in `improved/CHOICES.md`. The main ones: weeks starting on Mondays, the absent cluster, empty cells dropped or kept
with a log of one plus the count, one regression per treated cluster or a pooled one, which length and experience class
is left out of the controls, and how the rare-skill rule reads "less than 1,000 mentions in any year".

## 7. How to get the data
Not public; see the top README.

## 8. How to run it
Commands in the top README.

## 9. Files
- `original/`: a README on what the authors published and where we looked.
- `improved/`: the code, the prompt and definitions from the appendix, empty input files for a holder of the data, the
  test, the code's README, the choices and notes.
