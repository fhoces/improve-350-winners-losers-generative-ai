#!/bin/bash
# MADE UP, FOR EXECUTION ONLY. Builds invented postings, runs 03_panel.R and 04_estimate.R on them, checks the
# mechanics, then deletes every output. No number from this run is a result.
# Usage: bash run_test.sh   (PYTHON and RSCRIPT may be set; defaults python3 and Rscript)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; CODE="$HERE/../code"; OUT="$HERE/out_made_up"
PY="${PYTHON:-python3}"; RS="${RSCRIPT:-Rscript}"
mkdir -p "$OUT"
"$PY" -I "$HERE/make_test.py" "$HERE"
"$RS" "$CODE/03_panel.R" postings="$HERE/MADE_UP_postings.csv" posting_cluster="$HERE/MADE_UP_posting_cluster.csv" \
  merge_map="$HERE/MADE_UP_merge_map.csv" exclude_clusters="$HERE/MADE_UP_exclude_clusters.csv" out_dir="$OUT" > /dev/null 2>&1
"$RS" "$CODE/04_estimate.R" panel="$OUT/panel.csv" out_dir="$OUT" > /dev/null 2>&1
status=0; "$PY" -I "$HERE/check_test.py" "$HERE" "$OUT" || status=$?
# Switch runs: pooled Equation 2 and the other share reference; Wednesday weeks, log1p and no exclusion.
"$RS" "$CODE/04_estimate.R" panel="$OUT/panel.csv" out_dir="$OUT" eq2_form=pooled control_ref=last > /dev/null 2>&1 && echo "PASS switch run: eq2_form=pooled control_ref=last" || { echo "FAIL switch run 1"; status=1; }
"$RS" "$CODE/03_panel.R" postings="$HERE/MADE_UP_postings.csv" posting_cluster="$HERE/MADE_UP_posting_cluster.csv" \
  merge_map="$HERE/MADE_UP_merge_map.csv" out_dir="$OUT/sw" week_start=wednesday empty_cells=log1p share_denominator=all > /dev/null 2>&1 \
  && "$RS" "$CODE/04_estimate.R" panel="$OUT/sw/panel.csv" out_dir="$OUT/sw" > /dev/null 2>&1 \
  && echo "PASS switch run: week_start=wednesday empty_cells=log1p share_denominator=all, no exclusion" || { echo "FAIL switch run 2"; status=1; }
rm -rf "$OUT" "$HERE"/MADE_UP_*
echo "made-up inputs and outputs deleted"
exit $status
