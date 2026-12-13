"""Compare K-Means partitions without exporting row-level assignments."""
import argparse
import csv
import itertools
import json
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_samples
from sklearn.preprocessing import StandardScaler


def compare(z, k, runs):
    labels, inertia, scores, sizes = [], [], [], []
    for seed in range(runs):
        fit = KMeans(n_clusters=k, random_state=seed, n_init=10).fit(z)
        counts = np.bincount(fit.labels_, minlength=k)
        if not counts.min():
            raise ValueError("Collapsed cluster")
        labels.append(fit.labels_)
        inertia.append(float(fit.inertia_))
        scores.append(silhouette_samples(z, fit.labels_))
        sizes.append(int(counts.min()))
    pairs = list(itertools.combinations(range(runs), 2))
    agreement = np.zeros((runs, runs))
    for a, b in pairs:
        agreement[a, b] = agreement[b, a] = adjusted_rand_score(labels[a], labels[b])
    ari = [float(agreement[a, b]) for a, b in pairs]
    seed = min(range(runs), key=lambda i: (-agreement[i].sum(), inertia[i], i))
    mean_scores = np.mean(scores, axis=1)
    report = dict(k=k, runs=runs, ari_mean=float(np.mean(ari)), ari_min=min(ari),
                  silhouette_mean=float(mean_scores.mean()),
                  silhouette_range=[float(mean_scores.min()), float(mean_scores.max())],
                  smallest_clusters=sizes, representative_seed=seed, inertia=inertia[seed],
                  negative_share=float(np.mean(scores[seed] < 0)))
    return report, labels[seed]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--features", nargs="+", required=True)
    parser.add_argument("--k", nargs="+", required=True, type=int)
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--alternate", nargs="+", help="Alternative numeric columns on the same rows")
    parser.add_argument("--select", type=int)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.runs < 2 or len(set(args.features)) != len(args.features):
        parser.error("Need at least two runs and distinct feature names")
    if (args.select is None) != (args.output is None) or (
            args.select is not None and args.select not in args.k):
        parser.error("Pair --output with --select from candidate K values")
    alternate = args.alternate or []
    if len(set(alternate)) != len(alternate):
        parser.error("Duplicate alternate features")
    columns = args.features + alternate
    with args.csv.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames or []
        if len(set(fields)) != len(fields) or not set(columns) <= set(fields):
            parser.error("Missing or duplicate columns")
        rows = []
        for row in reader:
            if None in row or None in row.values():
                parser.error("Ragged CSV")
            try:
                rows.append([float(row[f]) for f in columns])
            except ValueError:
                parser.error(f"Missing or nonnumeric feature on line {reader.line_num}")
    x = np.asarray(rows)
    if not rows or not np.isfinite(x).all() or (np.ptp(x, axis=0) == 0).any():
        parser.error("Need finite observations with varying features")
    x, other = np.split(x, [len(args.features)], axis=1)
    if (min(args.k) < 2 or max(args.k) >= len(x) or max(args.k) > len(np.unique(x, axis=0))
            or (alternate and max(args.k) > len(np.unique(other, axis=0)))):
        parser.error("Check K against sample count and distinct observations")
    z = StandardScaler().fit_transform(x)
    report = dict(n=len(x), features=args.features, candidates=[])
    if alternate:
        report["alternate_features"] = alternate
        other_z = StandardScaler().fit_transform(other)
    for k in sorted(set(args.k)):
        diagnostics, labels = compare(z, k, args.runs)
        if alternate:
            alternative, other_labels = compare(other_z, k, args.runs)
            diagnostics["alternate"] = alternative
            diagnostics["between_specs_ari"] = float(adjusted_rand_score(labels, other_labels))
        report["candidates"].append(diagnostics)
        if k == args.select:
            report["selected_k"] = k
            report["groups"] = [
                dict(label=f"G{i + 1}", n=int(sum(labels == i)),
                     raw=x[labels == i].mean(axis=0).tolist(),
                     z=z[labels == i].mean(axis=0).tolist()) for i in range(k)
            ]
    payload = json.dumps(report, indent=2, allow_nan=False)
    if args.output:
        with args.output.open("x", encoding="utf-8") as target:
            target.write(payload + "\n")
    print(payload)


if __name__ == "__main__":
    main()
