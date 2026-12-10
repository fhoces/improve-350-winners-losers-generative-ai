"""MADE UP, FOR EXECUTION ONLY. Builds invented postings to show that 03_panel.R and 04_estimate.R run.

Nothing here comes from the authors' data, and no number from a run on these files is a result.
Writes to the folder given as the first argument:
  MADE_UP_postings.csv, MADE_UP_posting_cluster.csv, MADE_UP_merge_map.csv, MADE_UP_exclude_clusters.csv,
  MADE_UP_planted.txt (what was planted, for the checks).
Design: 15 final clusters (3 substitutable, 6 complementary, 6 unaffected), each made of two original clusters,
plus a 16th final cluster with no postings at all, listed in the exclude file. About 20,000 postings inside the
104 Monday weeks from 6 September 2021, at least one per cell except a few planted empty cells, plus a few
postings outside the window and a few left out by the rare-skill filter (kept = 0).
"""

import csv
import datetime as dt
import os
import random
import sys

HEAD = "# MADE UP, FOR EXECUTION ONLY: invented postings, not the authors' data; no number from them is a result"


def main(out):
    os.makedirs(out, exist_ok=True)
    rng = random.Random(20261209)
    labels = ["substitutable"] * 3 + ["complementary"] * 6 + ["unaffected"] * 6
    first = dt.date(2021, 9, 6)
    weeks = [first + dt.timedelta(days=7 * i) for i in range(104)]
    planted = {(1, 10), (4, 50), (9, 80), (12, 3), (12, 4)}  # (final cluster, week index) left empty
    dur = ["up_to_3w", "3_9w", "9_18w", "18_52w", ""]
    exp_ = ["novice", "intermediate", "veteran", ""]
    rows, pcl = [], []
    pid = 0
    for c in range(1, 16):
        for wi, w in enumerate(weeks):
            if (c, wi) in planted:
                continue
            n = 1 + rng.randint(0, 24)
            for _ in range(n):
                pid += 1
                day = w + dt.timedelta(days=rng.randint(0, 6))
                rows.append([f"p{pid}", day.isoformat(), "made up skill|other made up skill",
                             rng.choices(dur, [45, 23, 10, 18, 4])[0], rng.choices(exp_, [9, 58, 29, 4])[0], ""])
                pcl.append([f"p{pid}", 2 * c - 1 + rng.randint(0, 1), 1])
    # Outside the window (before and after) and not kept by the rare-skill filter.
    for day, kept in [(dt.date(2021, 9, 2), 1), (dt.date(2023, 9, 5), 1), (dt.date(2022, 3, 9), 0)]:
        for _ in range(5):
            pid += 1
            rows.append([f"p{pid}", day.isoformat(), "made up skill", "up_to_3w", "novice", ""])
            pcl.append([f"p{pid}", 1 if kept else -1, kept])
    with open(os.path.join(out, "MADE_UP_postings.csv"), "w", newline="") as f:
        f.write(HEAD + "\n")
        w = csv.writer(f)
        w.writerow(["posting_id", "date_posted", "skills", "duration_class", "experience_class", "budget"])
        w.writerows(rows)
    with open(os.path.join(out, "MADE_UP_posting_cluster.csv"), "w", newline="") as f:
        f.write(HEAD + "\n")
        w = csv.writer(f)
        w.writerow(["posting_id", "cluster_original", "kept"])
        w.writerows(pcl)
    with open(os.path.join(out, "MADE_UP_merge_map.csv"), "w", newline="") as f:
        f.write(HEAD + "\n")
        w = csv.writer(f)
        w.writerow(["original_cluster", "final_cluster", "final_label", "reason"])
        for c in range(1, 16):
            for o in (2 * c - 1, 2 * c):
                w.writerow([o, c, labels[c - 1], "made up"])
        w.writerow([31, 16, "complementary", "made up, no postings, excluded"])
    with open(os.path.join(out, "MADE_UP_exclude_clusters.csv"), "w", newline="") as f:
        f.write(HEAD + "\n")
        f.write("final_cluster\n16\n")
    with open(os.path.join(out, "MADE_UP_planted.txt"), "w") as f:
        f.write(HEAD + "\n")
        f.write(f"postings {len(rows)}\nempty_cells {len(planted)}\n")
        f.write("planted " + " ".join(f"{c}:{weeks[wi].isoformat()}" for c, wi in sorted(planted)) + "\n")
    print(f"made-up postings written: {len(rows)}; planted empty cells: {len(planted)}")


if __name__ == "__main__":
    main(sys.argv[1])
