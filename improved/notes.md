# Row 350, the chain of Table 2 model (1), in seven lines

PAPER = the journal's version of record (text 2.txt, lines below; equations and Table 2 read on rendered PDF pages 6, 7 and 10).
APPENDIX = the online appendix mmc1 (15 pages, sha256 bea346c842a5c58368243a267f5d86dc03e2563c35e0834ab6d7557567ce6a57), filed in the row's materials folder on 2026-12-09; pages read on renders.

1. Postings: daily new job postings, January 2021 to September 2023, several million, from one unnamed global platform; each with skill tags (median six, line 191; five, line 378), expected duration (4 classes, lines 223 to 224), desired experience (3 classes, lines 230 to 232), budget (lines 237 to 238). Lines 211 to 236. APPENDIX page 2 adds a sample step: postings that require only skills with under 1,000 mentions in any year 2021 to 2023 are dropped (about one percent).
2. Text per posting: "Expert in " plus the skills, lower-cased and unhyphenated, comma and space between them (lines 242 to 244).
3. Embedding: sentence transformer all-MiniLM-L6-v2, 384 dimensions (lines 244 to 245).
4. UMAP, then HDBSCAN with minimum cluster size 1000 and an outlier reduction function: 286 clusters (lines 248 to 268). cTF-IDF names (lines 271 to 282).
5. Labels and merge: high-confidence set of 55 (17, 14, 24; lines 302 to 303); GPT-4o with the prompt of APPENDIX pages 4 to 5 on the top ten cTF-IDF skills and the most frequent skills, 93 percent accuracy, labels 31 / 164 / 91 (lines 316 to 320); manual revision (APPENDIX Table A3: 32 / 128 / 126; Table A4: 52 changes) and merge by the hierarchy to 116 clusters, 12 / 59 / 45 (lines 321 to 331). No rule printed for the merge.
6. Weekly counts: new postings per cluster and week (lines 492 to 496; Table 1, PDF page 8). Weeks start Monday (APPENDIX pages 8 and 9: "the week starting at 2022-01-31", placebo 2022-05-30, both Mondays). Window: September 2021 to August 2023 (lines 509, 757; APPENDIX page 5, project counts "between September 2021 and August 2023").
7. Equation 1 (PDF page 6, lines 338 to 347): log weekly postings on Complementary, Substitutable, After (1 from the week of 30 November 2022) and the two interactions, errors clustered by skill cluster (line 359). Table 2 model (1), PDF page 10: Substitutable x After -0.28 (0.09), 11,960 observations, R2 0.005.

## Checks of the notes against the plan
286 (line 268), 55 (line 302), 31/164/91 (line 320), 116 and 12/59/45 (line 330), 11,960 and -0.28 (PDF page 10): all present above.

## What the appendix settles, by arithmetic (script, 2026-12-09)
- 11,960 - 11,845 = 115 and 11,524 - 11,409 = 115 (APPENDIX Table A6 drops one week): 115 cells per week.
- Monday 6 Sep 2021 to Monday 21 Nov 2022 is 64 weeks; 64 x 115 = 7,360, the placebo's observations (Table A7, window "2021-09-01 to 2022-11-21"). 64 x 116 = 7,424 does not match.
- Monday 6 Sep 2021 to Monday 28 Aug 2023 is 104 weeks; 104 x 115 = 11,960.
- Footnote 4 of PAPER (line 820) speaks of "70 x 69 pairwise comparisons": 70 treated clusters, as the 70 dots of Figure 5.
- Reading: model (1) is a balanced panel of 115 clusters by 104 Monday weeks (one complementary cluster of the 116 absent). Split models (5) to (9) and (11) have fewer cells, so empty cells are dropped there (the log of zero).
- Models (5) to (8) are four disjoint duration classes, not cumulative ("x weeks or less" labels each bin by its upper bound): the observations fall from 11,955 (3) to 11,847 (9), which a cumulative split could not do; the text says "the four data subsets" (line 744).

## Copy errors inside the appendix (not values that differ from PAPER)
- Table A5 (labels from the platform's categories, Appendix D) is titled "without Graphic Design" and prints the same numbers as Table A8 (Appendix G) and as Table 2 models (1) to (4), with 11,960 observations; its text says the estimates are attenuated. Table A8 also keeps 11,960 observations after dropping clusters.
- Appendix A writes the launch as "30th of November 2023" (2022 in PAPER) and the window as "September 2021 and September 2023".
- PAPER line 271 sends the cluster robustness checks to "Appendix E"; they are in Appendix A (Table A1).
- The prompt's categories say "A college educated person" where PAPER's definitions (lines 285 to 296) say "A non-expert person". Recorded, not reconciled.
