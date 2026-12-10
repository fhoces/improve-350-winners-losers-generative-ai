"""Skill clusters from the skill tags of job postings (Teutloff et al. 2025, Section 2.3).

Written from the paper and its online appendix by the census project; the authors published no code.
Never run on the authors' data. Every choice the paper does not print is a switch; see CHOICES.md.

Steps (paper lines 239 to 282; online appendix page 2):
  0. Sample: postings from --date-from to --date-to; drop postings that require only rare skills (switch).
  1. Text per posting: "Expert in " + skills, lower-cased and unhyphenated, joined by ", " (lines 242 to 244).
  2. Embedding with the sentence transformer all-MiniLM-L6-v2 (lines 244 to 245).
  3. UMAP (lines 248 to 255; settings not printed, switch 4a).
  4. HDBSCAN, minimum cluster size 1000 (line 260), then outlier reduction (line 261; strategy not named, switch 4b).
  5. cTF-IDF names (lines 273 to 282). Outputs the top ten terms and the most frequent skills per cluster,
     the inputs of the labelling prompt (lines 316 to 317).

Usage:
  python3 01_cluster.py --postings <postings.csv> --out-dir <folder> [switches]
Input layout: code/00_layout.md. Requirements: code/requirements.txt.
"""

import argparse
import collections
import os
import sys


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--postings", required=True, help="postings.csv (layout in 00_layout.md)")
    p.add_argument("--out-dir", required=True, help="folder for posting_cluster.csv, clusters.csv, hierarchy.csv")
    # Sample (online appendix page 2: "between September 2021 and September 2023").
    p.add_argument("--date-from", default="2021-09-01")
    p.add_argument("--date-to", default="2023-09-30")
    # Rare skills (online appendix page 2): drop jobs that "require only highly specialized skills,
    # i. e. those that have less than 1,000 mentions in any year between 2021 and 2023".
    p.add_argument("--rare-filter", choices=["on", "off"], default="on")
    p.add_argument("--rare-threshold", type=int, default=1000)
    p.add_argument("--rare-year-rule", choices=["never_reaches", "below_in_some_year"], default="never_reaches",
                   help="never_reaches: a skill is rare when its mentions stay below the threshold in every year "
                        "2021 to 2023; below_in_some_year: rare when below it in at least one year")
    p.add_argument("--rare-posting-rule", choices=["all_rare", "any_rare"], default="all_rare",
                   help="all_rare: drop a posting when all its skills are rare ('require only'); any_rare: when one is")
    p.add_argument("--rare-years", default="2021,2022,2023")
    p.add_argument("--rare-count-sample", choices=["all_dates", "sample_dates"], default="all_dates",
                   help="count mentions over every posting in the file (all_dates) or only over the sample dates")
    # Text per posting (switch 4c).
    p.add_argument("--prefix", default="Expert in ")
    p.add_argument("--separator", default=", ")
    p.add_argument("--hyphen", default=" ", help="what replaces a hyphen ('unhyphenated', line 243)")
    # Embedding.
    p.add_argument("--embedding-model", default="all-MiniLM-L6-v2",
                   help="name or local folder of the sentence transformer")
    p.add_argument("--batch-size", type=int, default=256)
    # UMAP (switch 4a): BERTopic's defaults of the pinned version, as far as we know (not checked offline).
    p.add_argument("--umap-n-neighbors", type=int, default=15)
    p.add_argument("--umap-n-components", type=int, default=5)
    p.add_argument("--umap-min-dist", type=float, default=0.0)
    p.add_argument("--umap-metric", default="cosine")
    p.add_argument("--seed", type=int, default=42, help="random_state of UMAP; the authors' seed is not printed")
    # HDBSCAN (switch 4b).
    p.add_argument("--min-cluster-size", type=int, default=1000)
    p.add_argument("--hdbscan-metric", default="euclidean")
    p.add_argument("--hdbscan-selection", default="eom")
    p.add_argument("--outlier-strategy", default="distributions",
                   choices=["distributions", "probabilities", "c-tf-idf", "embeddings", "none"],
                   help="strategy of BERTopic reduce_outliers; 'none' skips the step")
    # cTF-IDF terms and frequent skills (prompt inputs, lines 316 to 317).
    p.add_argument("--top-n-words", type=int, default=10)
    p.add_argument("--n-freq-skills", type=int, default=3,
                   help="number of most frequent skills per cluster; not printed, the prompt's examples show three")
    p.add_argument("--no-hierarchy", action="store_true", help="skip hierarchy.csv")
    return p.parse_args(argv)


def read_postings(path):
    import pandas as pd
    df = pd.read_csv(path, dtype={"posting_id": str, "skills": str, "date_posted": str}, keep_default_na=False)
    need = {"posting_id", "date_posted", "skills"}
    miss = need - set(df.columns)
    if miss:
        sys.exit("postings file lacks columns: " + ", ".join(sorted(miss)))
    df["skill_list"] = df["skills"].map(lambda s: [t.strip() for t in s.split("|") if t.strip()])
    df["date"] = pd.to_datetime(df["date_posted"], format="%Y-%m-%d")
    return df


def rare_skills(df, args):
    years = [int(y) for y in args.rare_years.split(",")]
    counts = {y: collections.Counter() for y in years}
    for yr, skills in zip(df["date"].dt.year, df["skill_list"]):
        if yr in counts:
            counts[yr].update(set(skills))
    allskills = set().union(*[set(c) for c in counts.values()]) if counts else set()
    rare = set()
    for s in allskills:
        per_year = [counts[y].get(s, 0) for y in years]
        if args.rare_year_rule == "never_reaches":
            is_rare = max(per_year) < args.rare_threshold
        else:
            is_rare = min(per_year) < args.rare_threshold
        if is_rare:
            rare.add(s)
    return rare


def text_of(skills, args):
    cleaned = [s.lower().replace("-", args.hyphen) for s in skills]
    return args.prefix + args.separator.join(cleaned)


def main(argv=None):
    args = parse_args(argv)
    import pandas as pd

    os.makedirs(args.out_dir, exist_ok=True)
    df = read_postings(args.postings)
    in_dates = (df["date"] >= pd.Timestamp(args.date_from)) & (df["date"] <= pd.Timestamp(args.date_to))

    kept = in_dates.copy()
    if args.rare_filter == "on":
        base = df if args.rare_count_sample == "all_dates" else df[in_dates]
        rare = rare_skills(base, args)
        if args.rare_posting_rule == "all_rare":
            drop = df["skill_list"].map(lambda ss: len(ss) > 0 and all(s in rare for s in ss))
        else:
            drop = df["skill_list"].map(lambda ss: any(s in rare for s in ss))
        kept = kept & ~drop
    kept = kept & (df["skill_list"].map(len) > 0)

    sample = df[kept].reset_index(drop=True)
    docs = [text_of(ss, args) for ss in sample["skill_list"]]
    print(f"postings read {len(df)}, in dates {int(in_dates.sum())}, kept for clustering {len(sample)}")

    # Imports here so --help works without the clustering software.
    from sentence_transformers import SentenceTransformer
    from umap import UMAP
    from hdbscan import HDBSCAN
    from bertopic import BERTopic

    embedder = SentenceTransformer(args.embedding_model)
    embeddings = embedder.encode(docs, batch_size=args.batch_size, show_progress_bar=True)

    umap_model = UMAP(n_neighbors=args.umap_n_neighbors, n_components=args.umap_n_components,
                      min_dist=args.umap_min_dist, metric=args.umap_metric, random_state=args.seed)
    hdbscan_model = HDBSCAN(min_cluster_size=args.min_cluster_size, metric=args.hdbscan_metric,
                            cluster_selection_method=args.hdbscan_selection, prediction_data=True)
    topic_model = BERTopic(embedding_model=embedder, umap_model=umap_model, hdbscan_model=hdbscan_model,
                           top_n_words=args.top_n_words, calculate_probabilities=False)
    topics, _ = topic_model.fit_transform(docs, embeddings)
    n_before = len(set(topics) - {-1})
    print(f"clusters before outlier reduction {n_before}, outliers {sum(t == -1 for t in topics)}")

    if args.outlier_strategy != "none":
        topics = topic_model.reduce_outliers(docs, topics, strategy=args.outlier_strategy, embeddings=embeddings)
        topic_model.update_topics(docs, topics=topics, top_n_words=args.top_n_words)
    print(f"clusters after outlier reduction {len(set(topics) - {-1})}, outliers {sum(t == -1 for t in topics)}")

    # posting_cluster.csv: every posting of the file, with its cluster when kept.
    cl = pd.Series(-1, index=df.index, dtype="int64")
    cl[kept[kept].index] = list(topics)
    out = pd.DataFrame({"posting_id": df["posting_id"], "cluster_original": cl, "kept": kept.astype(int)})
    out.to_csv(os.path.join(args.out_dir, "posting_cluster.csv"), index=False)

    # clusters.csv: the prompt inputs.
    sample["cluster_original"] = list(topics)
    rows = []
    for c in sorted(set(topics)):
        if c == -1:
            continue
        words = [w for w, _ in (topic_model.get_topic(c) or [])][: args.top_n_words]
        freq = collections.Counter()
        for ss in sample.loc[sample["cluster_original"] == c, "skill_list"]:
            freq.update(ss)
        top_freq = [s for s, _ in freq.most_common(args.n_freq_skills)]
        rows.append({"cluster_original": c, "n_postings": int((sample["cluster_original"] == c).sum()),
                     "top_words": ", ".join(words), "freq_skills": ", ".join(top_freq)})
    pd.DataFrame(rows).to_csv(os.path.join(args.out_dir, "clusters.csv"), index=False)

    if not args.no_hierarchy:
        hier = topic_model.hierarchical_topics(docs)
        hier.to_csv(os.path.join(args.out_dir, "hierarchy.csv"), index=False)

    with open(os.path.join(args.out_dir, "cluster_settings.txt"), "w") as f:
        for k, v in sorted(vars(args).items()):
            f.write(f"{k}={v}\n")
    print("written:", args.out_dir)


if __name__ == "__main__":
    main()
