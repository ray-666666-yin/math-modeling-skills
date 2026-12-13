"""Render profiles, paired changes or classification diagnostics to a fresh directory."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap


def profile(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    names, groups = data["features"], data["groups"]
    sizes = [g["n"] for g in groups]
    if not names or not sizes or min(sizes) <= 0 or sum(sizes) != data["n"]:
        raise ValueError("Check group counts and features")
    if len(set(names)) != len(names) or len({g["label"] for g in groups}) != len(groups):
        raise ValueError("Duplicate feature or group")
    raw, z = (np.array([g[key] for g in groups], dtype=float) for key in ("raw", "z"))
    for values in (raw, z):
        if values.shape != (len(groups), len(names)) or not np.isfinite(values).all():
            raise ValueError("Expected a finite group-by-feature matrix")
    fig, ax = plt.subplots(figsize=(max(6, 1.65 * len(names) + 2), 1.05 * len(groups) + 1.7))
    bound = max(1, np.abs(z).max())
    cmap = LinearSegmentedColormap.from_list("contrast", ["#164d74", "#faf9f6", "#a73824"])
    im = ax.imshow(z, vmin=-bound, vmax=bound, cmap=cmap, aspect="auto", interpolation="none")
    ax.set_xticks(range(len(names)), names)
    ax.set_yticks(range(len(groups)), [f"{g['label']}  (n={g['n']})" for g in groups])
    ax.tick_params(length=0, pad=9, top=True, labeltop=True, labelbottom=False)
    ax.set_title("Group means  /  standardized difference", loc="left", pad=18, weight="bold")
    rows = [["group", "n", "feature", "mean", "z"]]
    for i, j in np.ndindex(z.shape):
        color = "white" if abs(z[i, j]) > 0.6 * bound else "#172635"
        ax.text(j, i, f"{raw[i, j]:.4g}\n{z[i, j]:+.2f} SD", ha="center", va="center", color=color)
        rows.append([groups[i]["label"], sizes[i], names[j], raw[i, j], z[i, j]])
    fig.colorbar(im, ax=ax, label="SD", shrink=0.88)
    return fig, rows


def paired(path, unit):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        pairs = list(csv.DictReader(stream))
    ids = [r["id"].strip() for r in pairs]
    if not ids or "" in ids or len(set(ids)) != len(ids):
        raise ValueError("Expected one row per unique pair")
    y = np.array([[r["before"], r["after"]] for r in pairs], dtype=float)
    if not np.isfinite(y).all():
        raise ValueError("Incomplete pair")
    delta = y[:, 1] - y[:, 0]
    med = np.median(delta)
    fig, (left, right) = plt.subplots(1, 2, figsize=(8, 4), gridspec_kw={"wspace": 0.35})
    for pair, change in zip(y, delta):
        color = "#b44d30" if change > 0 else "#226487" if change < 0 else "#707070"
        left.plot([0, 1], pair, "o-", color=color, alpha=0.65, lw=1.5)
    left.set_xticks([0, 1], ["Before", "After"])
    left.set_xlim(-0.2, 1.2)
    left.set_ylabel(unit)
    left.set_title(f"Paired values   (n={len(ids)})", loc="left", weight="bold")
    right.hist(delta, bins="sturges", color="#487797", edgecolor="white")
    right.axvline(0, color="#434343", ls=":")
    right.axvline(med, color="#a73824", ls="--", label=f"Median {med:+.3g}")
    right.legend(frameon=False)
    right.set_xlabel(f"After − before ({unit})")
    right.set_ylabel("Count")
    right.set_title("Within-pair change", loc="left", weight="bold")
    rows = [["n", "unit", "decrease", "unchanged", "increase", "median_delta"],
            [len(ids), unit, sum(delta < 0), sum(delta == 0), sum(delta > 0), med]]
    return fig, rows


def classifier(path):
    from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score, roc_curve

    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    ids = [r["id"].strip() for r in rows]
    y = np.array([int(r["y"]) for r in rows])
    p = np.array([float(r["prob"]) for r in rows])
    if "" in ids or len(set(ids)) != len(ids) or set(y) != {0, 1}:
        raise ValueError("Require unique prediction IDs and both binary classes")
    if not np.isfinite(p).all() or np.any((p < 0) | (p > 1)):
        raise ValueError("Invalid probability")
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.8), layout="constrained")
    auc, ap, brier = roc_auc_score(y, p), average_precision_score(y, p), np.mean((p - y) ** 2)
    fpr, tpr, _ = roc_curve(y, p)
    precision, recall, _ = precision_recall_curve(y, p)
    axes[0].plot(fpr, tpr, color="#164d74", lw=2)
    axes[1].step(recall, precision, where="post", color="#164d74", lw=2)
    axes[1].axhline(y.mean(), ls="--", color="#73797f")
    for ax in (axes[0], axes[2]):
        ax.plot([0, 1], [0, 1], ls="--", color="#73797f")
    axes[0].set(title=f"ROC   AUC {auc:.3f}", xlabel="False positive rate", ylabel="True positive rate")
    axes[1].set(title=f"Precision–recall   AP {ap:.3f}", xlabel="Recall", ylabel="Precision")
    axes[2].set(title=f"Calibration   Brier {brier:.3f}", xlabel="Mean prediction", ylabel="Observed fraction")
    table = [["bin_lower", "bin_upper", "n", "mean_prob", "fraction", "auc", "ap", "brier", "prevalence"]]
    bins = np.minimum((p * 5).astype(int), 4)
    xs, ys = [], []
    for i in range(5):
        mask = bins == i
        n = int(mask.sum())
        x, rate = (p[mask].mean(), y[mask].mean()) if n else (None, None)
        table.append([i / 5, (i + 1) / 5, n, x, rate, auc, ap, brier, y.mean()])
        if n:
            xs.append(x)
            ys.append(rate)
            axes[2].annotate(f"n={n}", (x, rate), xytext=(0, 8 if rate < 0.9 else -16),
                             textcoords="offset points", ha="center", fontsize=9,
                             bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    axes[2].scatter(xs, ys, color="#a73824", s=34)
    for ax in axes:
        ax.set(xlim=(-0.04, 1.04), ylim=(-0.04, 1.04), aspect="equal")
    fig.suptitle(f"Binary predictions   /   n={len(y)}   /   positive rate {y.mean():.1%}", weight="bold")
    return fig, table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["profile", "paired", "classifier"])
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--font", default="DejaVu Sans")
    parser.add_argument("--unit", default="units")
    args = parser.parse_args()
    plt.rcParams.update({"font.family": args.font, "svg.fonttype": "none",
                         "axes.spines.right": False, "axes.spines.top": False})
    if args.kind == "paired":
        fig, rows = paired(args.source, args.unit)
    elif args.kind == "classifier":
        fig, rows = classifier(args.source)
    else:
        fig, rows = profile(args.source)
    args.output.mkdir()
    for ext in ("png", "svg"):
        fig.savefig(args.output / f"{args.kind}.{ext}", bbox_inches="tight", dpi=240)
    plt.close(fig)
    with (args.output / "summary.csv").open("w", encoding="utf-8", newline="") as stream:
        csv.writer(stream).writerows(rows)


if __name__ == "__main__":
    main()
