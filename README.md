# Improvement of "Winners and Losers of Generative AI: Early Evidence of Shifts in Freelancer Demand" (Teutloff and others)

Journal of Economic Behavior and Organization, 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 9 December 2026. It holds code, the prompt printed in the paper's appendix, notes and a test on
made-up data, and no data.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: what the authors published and where we looked | (no code of the authors' to copy) |
| `improved/` | Code for the chain to Table 2, model (1): skill clustering, the labelling requests, the cluster-week panel and the regressions, every unstated choice a switch | the census project; `inputs/prompt.txt` is the authors' prompt, typed from their online appendix |

## How to get the data

The job postings (project descriptions and skill tags from one freelancing platform, collected through the Online Labour
Index project) are not public: the authors state they do not have permission to share them. The labelling step used
paid calls to OpenAI's GPT-4o. The empty input files `improved/inputs/merge_map.csv` and `high_confidence.csv` are for
a holder of the data (the authors' merge of 286 clusters into 116, and their 55 hand-labelled clusters).

## Running

Python 3 for the clustering and the labelling requests (`improved/code/requirements.txt`; the clustering has not been
run, see the report), R with data.table and fixest for the panel and the regressions. The test, from `improved/`:

    bash test/run_test.sh

It builds made-up postings, runs the panel and the regressions, checks them and deletes everything it made.
