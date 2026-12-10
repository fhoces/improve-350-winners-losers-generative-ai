"""Labelling requests for the skill clusters, and reading of the filled answers (Teutloff et al. 2025, Section 2.4).

Written from the paper and its online appendix by the census project; the authors published no code.
This script makes NO call to any model. It writes the requests a holder of the data would send to GPT-4o,
and, once that holder has saved the replies, turns them into labels.

  write: clusters.csv + inputs/prompt.txt -> requests.jsonl (one prompt per cluster)
  read:  answers.jsonl -> gpt_labels.csv; with --high-confidence, the accuracy on the hand-labelled set
         (paper line 318: 93 percent on 55 clusters).

The prompt is the template of online appendix pages 4 to 5. Lines starting with %% are notes and are stripped.
It is filled with Python str.format, so its doubled braces become single braces, as printed.
Each cluster gives the top ten cTF-IDF terms and its most frequent skills (lines 316 to 317), joined by ", "
as in the prompt's examples.

Usage:
  python3 02_label_requests.py write --clusters <clusters.csv> --prompt <prompt.txt> --out <requests.jsonl>
  python3 02_label_requests.py read --answers <answers.jsonl> --out <gpt_labels.csv> [--high-confidence <csv>]
"""

import argparse
import ast
import csv
import json
import re
import sys

LABELS = {"A": "substitutable", "B": "complementary", "C": "unaffected"}


def load_template(path):
    with open(path, encoding="utf-8") as f:
        lines = [l for l in f.read().split("\n") if not l.startswith("%%")]
    return "\n".join(lines).rstrip("\n")


def cmd_write(a):
    template = load_template(a.prompt)
    n = 0
    with open(a.clusters, newline="", encoding="utf-8") as f, open(a.out, "w", encoding="utf-8") as g:
        for row in csv.DictReader(f):
            prompt = template.format(top_skills=row["top_words"], freq_skills=row["freq_skills"])
            req = {"cluster_original": int(row["cluster_original"]), "model": a.model, "prompt": prompt}
            if a.temperature is not None:
                req["temperature"] = a.temperature
            g.write(json.dumps(req, ensure_ascii=False) + "\n")
            n += 1
    print(f"requests written: {n} -> {a.out}")


def parse_reply(text):
    """Category and reasoning from a reply. The prompt asks for {'reasoning': ..., 'category': ...},
    which is not strict JSON (single quotes), so try JSON, then a Python literal, then a pattern."""
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    for loader in (json.loads, ast.literal_eval):
        try:
            d = loader(t)
            if isinstance(d, dict) and "category" in d:
                return str(d["category"]).strip().strip("'\"").upper()[:1], str(d.get("reasoning", ""))
        except Exception:
            pass
    m = re.search(r"category['\"]?\s*:\s*['\"<]?\s*([ABC])", t, re.I)
    return (m.group(1).upper() if m else ""), t


def cmd_read(a):
    out = []
    with open(a.answers, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            d = json.loads(line)
            cat, why = parse_reply(d["response"])
            out.append({"cluster_original": d["cluster_original"], "category": cat,
                        "label": LABELS.get(cat, ""), "reasoning": why})
    with open(a.out, "w", newline="", encoding="utf-8") as g:
        w = csv.DictWriter(g, fieldnames=["cluster_original", "category", "label", "reasoning"])
        w.writeheader()
        w.writerows(out)
    bad = [r["cluster_original"] for r in out if not r["label"]]
    counts = {v: sum(r["label"] == v for r in out) for v in LABELS.values()}
    print(f"answers read {len(out)}; labels {counts}; unreadable {len(bad)} {bad[:10]}")
    if a.high_confidence:
        got = {int(r["cluster_original"]): r["label"] for r in out}
        hits = tot = 0
        with open(a.high_confidence, newline="", encoding="utf-8") as f:
            rows = [r for r in csv.reader(l for l in f if not l.startswith("#"))]
        for r in rows[1:]:
            c, lab = int(r[0]), r[1].strip().lower()
            if c in got:
                tot += 1
                hits += got[c] == lab
        if tot:
            print(f"accuracy on the high-confidence set: {hits} of {tot}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write")
    w.add_argument("--clusters", required=True)
    w.add_argument("--prompt", required=True)
    w.add_argument("--out", required=True)
    w.add_argument("--model", default="gpt-4o", help="model named in the paper (line 305); no call is made here")
    w.add_argument("--temperature", type=float, default=None, help="not printed in the paper; left out by default")
    r = sub.add_parser("read")
    r.add_argument("--answers", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--high-confidence", default=None)
    a = p.parse_args(argv)
    {"write": cmd_write, "read": cmd_read}[a.cmd](a)


if __name__ == "__main__":
    main()
