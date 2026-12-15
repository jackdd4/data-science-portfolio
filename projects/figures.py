"""Rebuild portfolio figures from checksum-verified inputs. Run with --help."""

import argparse
import hashlib
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent
CREDIT = ROOT / "Credit-Approval-ML"
AMAZON = ROOT / "RNN-SentimentAnalysis-AMZN"
PARKS = ROOT / "Parks-Health"
INK, MUTED, GRID = "#102941", "#40576C", "#DBE4EB"
BLUE, TEAL, GRAY = "#2359A4", "#007367", "#637487"
SHADES = LinearSegmentedColormap.from_list("frequency", ["#EFF5FA", "#8AC4CE", "#124779"])
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 12,
        "text.color": INK,
        "axes.labelcolor": INK,
        "axes.labelpad": 9,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "pdf.fonttype": 42,
    }
)


def verify(reference: Path, supplied: Path | None = None):
    path = supplied or reference
    manifest = (ROOT.parent / "reference-inputs.sha256").read_text().splitlines()
    checksums = {line.split()[1]: line.split()[0] for line in manifest}
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != checksums[str(reference.relative_to(ROOT.parent))]:
        raise ValueError(f"Unexpected input checksum for {path}")
    return path


def page(section, title, subtitle, footer, height=6):
    fig = plt.figure(figsize=(12, height), facecolor="white")
    fig.text(0.055, 0.922, section.upper(), weight="bold", fontsize=11, color=TEAL)
    fig.text(0.055, 0.825, title, weight="bold", fontsize=22)
    fig.text(0.055, 0.759, subtitle, fontsize=13, color=MUTED)
    fig.text(0.055, 0.044, footer, color=MUTED, fontsize=10.5)
    return fig


def save(fig, project, name):
    directory = project / "results"
    directory.mkdir(exist_ok=True)
    fig.savefig(directory / f"{name}.png", dpi=300)
    plt.close(fig)


def matrix(ax, counts, labels):
    shares = counts / counts.sum(axis=1, keepdims=True)
    ax.imshow(shares, cmap=SHADES, vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(labels)), labels)
    ax.set_yticks(range(len(labels)), labels)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    for (row, col), count in np.ndenumerate(counts):
        share = shares[row, col]
        percentage = "<0.1%" if 0 < share < 0.001 else f"{share:.1%}"
        ax.text(
            col,
            row,
            f"{count:,}\n{percentage}",
            ha="center",
            va="center",
            fontsize=15 if len(labels) == 2 else 11,
            weight="bold" if row == col else "normal",
            color="white" if share > 0.72 else INK,
        )


def credit(path):
    from sklearn.metrics import confusion_matrix, roc_auc_score, roc_curve

    sys.path.insert(0, str(CREDIT))
    from evaluate_credit import load_applications, predict_out_of_fold

    features, labels = load_applications(verify(CREDIT / "crx.data", path))
    predictions = predict_out_of_fold(features, labels)
    groups = dict(tuple(predictions.groupby("model", sort=False)))
    models = [
        ("fixed logistic", "Logistic regression", BLUE),
        ("inner CV winner", "Nested selection", TEAL),
    ]
    matrices = []
    for key, _, _ in models:
        group = groups[key]
        if len(group) != len(features) or not group.row.is_unique:
            raise ValueError("Incomplete outer folds")
        matrices.append(confusion_matrix(group.actual, group.predicted))
    np.testing.assert_array_equal(matrices, [[[327, 56], [40, 267]], [[334, 49], [47, 260]]])
    fig = page(
        "Credit approval   /   Error analysis",
        "Equal accuracy, different approval errors",
        "Model selection traded seven fewer false approvals for seven more false denials.",
        "UCI Credit Approval   •   690 out-of-fold predictions per model   •   Shading and percentages use each actual decision as the denominator.",
    )
    for i, ((_, name, color), counts) in enumerate(zip(models, matrices, strict=True)):
        ax = fig.add_axes([0.155 + i * 0.462, 0.23, 0.318, 0.425])
        ax.set_title(
            f"{name}   ·   {np.trace(counts) / counts.sum():.2%}",
            color=color,
            weight="bold",
            pad=10,
            fontsize=13,
        )
        matrix(ax, counts, ["Denied", "Approved"])
    save(fig, CREDIT, "approval-errors")
    fig = page(
        "Credit approval   /   ROC curves",
        "Both models rank applications similarly",
        "Each curve pools predictions from five outer folds. The positive class is historical approval.",
        "UCI Credit Approval   •   The diagonal represents chance ranking. AUC summarizes discrimination across thresholds.",
        6.65,
    )
    ax = fig.add_axes([0.119, 0.205, 0.53, 0.49])
    ax.grid()
    ax.plot([0, 1], [0, 1], color=GRAY, ls=":", lw=2)
    for i, (key, name, color) in enumerate(models):
        group = groups[key]
        fpr, tpr, _ = roc_curve(group.actual, group.probability)
        auc = roc_auc_score(group.actual, group.probability)
        np.testing.assert_almost_equal(auc, [0.9296, 0.9235][i], decimal=4)
        ax.plot(fpr, tpr, color=color, lw=2.5, ls=["-", "--"][i], label=name)
        fig.text(
            0.71, 0.55 - 0.16 * i, f"{auc:.4f} AUC", color=color, weight="bold", fontsize=18
        )
        fig.text(0.71, 0.50 - 0.16 * i, name + [" (solid)", " (dashed)"][i], fontsize=11)
    ax.set(
        xlim=(-0.012, 1.012),
        ylim=(-0.012, 1.012),
        xlabel="False positive rate",
        ylabel="True positive rate",
    )
    for axis in [ax.xaxis, ax.yaxis]:
        axis.set_major_formatter(PercentFormatter(1, 0))
    save(fig, CREDIT, "approval-roc")


def review_figures(scores, matrices):
    order = ["TF-IDF logistic", "GRU", "majority"]
    scores = scores.loc[order, ["accuracy", "macro_F1", "MAE"]]
    np.testing.assert_allclose(
        scores,
        [[0.6352, 0.3678, 0.6013], [0.5861, 0.2865, 0.6766], [0.5688, 0.145, 0.8308]],
        atol=0.00005,
    )
    fig = page(
        "Amazon reviews   /   Model comparison",
        "TF-IDF leads on all three measures",
        "All models predict the same 5,195 ratings for products excluded from training and validation.",
        "Stanford Amazon cell phone reviews   •   Macro F1 weights each rating equally. Mean absolute error measures distance in stars.",
        5.3,
    )
    for i, (col, title) in enumerate(
        zip(scores.columns, ["Accuracy ↑", "Macro F1 ↑", "Mean absolute error ↓"], strict=True)
    ):
        ax = fig.add_axes([0.19 + i * 0.266, 0.235, 0.218, 0.407])
        ax.set_title(title, loc="left", weight="bold", fontsize=13, pad=12)
        values = scores[col]
        ax.barh(range(3), values, height=0.48, color=[BLUE, TEAL, GRAY])
        ax.set(xlim=(0, 1.08), ylim=(2.5, -0.5), xticks=[0, 0.5, 1])
        ax.set_yticks(range(3), ["TF-IDF logistic", "GRU", "Majority"] if i == 0 else [])
        ax.grid(axis="x")
        ax.tick_params(labelsize=11, pad=7)
        for j, value in enumerate(values):
            ax.text(
                value + 0.025,
                j,
                f"{value:.1%}" if i == 0 else f"{value:.3f}",
                va="center",
                fontsize=11,
                weight="bold",
            )
        if i == 0:
            ax.xaxis.set_major_formatter(PercentFormatter(1, 0))
    save(fig, AMAZON, "rating-models")
    counts = matrices["TF-IDF logistic"]
    actual = counts.sum(axis=1)
    np.testing.assert_array_equal(actual, [334, 273, 528, 1105, 2955])
    fig = page(
        "Amazon reviews   /   TF-IDF logistic regression",
        "Five-star reviews dominate predictions",
        f"Only {counts[1, 1]} of {actual[1]} two-star reviews received the correct rating. The model assigned five stars to {counts[1, 4]} of them.",
        "Stanford Amazon cell phone reviews   •   Cell labels show counts and percentages within each actual rating. Darker cells indicate larger shares.",
        7.6,
    )
    ax = fig.add_axes([0.112, 0.184, 0.516, 0.498])
    matrix(ax, counts, range(1, 6))
    ax.set_xlabel("Predicted stars")
    ax.set_ylabel("Actual stars")
    ax = fig.add_axes([0.74, 0.184, 0.198, 0.498])
    ax.set_title("Recall by rating", loc="left", weight="bold", pad=12, fontsize=13)
    recall = counts.diagonal() / actual
    ax.barh(range(5), recall, height=0.4, color=TEAL)
    ax.set(ylim=(4.5, -0.5), xlim=(0, 1.34), xticks=[0, 0.5, 1], xlabel="Correct share")
    ax.set_yticks(range(5), ["1 star", "2 stars", "3 stars", "4 stars", "5 stars"])
    ax.xaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.grid(axis="x")
    for i, value in enumerate(recall):
        ax.text(value + 0.035, i, f"{value:.1%}", va="center", fontsize=11, weight="bold")
    save(fig, AMAZON, "rating-errors")


def parks_summary():
    """Render the published aggregates without distributing individual ranks."""
    summary = pd.read_csv(PARKS / "results/associations.csv").set_index("measure")
    summary = summary.loc[["obesity_adjprev", "lpa_adjprev"]]
    fig = page(
        "Parks and public health   /   2022",
        "Park rank correlates more strongly with inactivity",
        "A positive correlation means worse numerical ranks tend to accompany higher prevalence.",
        "Trust for Public Land ParkScore and CDC PLACES    •    Age-adjusted estimates    •    Descriptive associations only",
        5,
    )
    ax = fig.add_axes([0.25, 0.29, 0.665, 0.36])
    ax.set(
        xlim=(-1, 1),
        ylim=(-0.55, 1.55),
        xticks=[-1, -0.5, 0, 0.5, 1],
        xlabel="Spearman rank correlation",
    )
    ax.set_yticks([1, 0], ["Obesity", "Physical inactivity"])
    ax.grid(axis="x")
    ax.axvline(0, color=MUTED, lw=1)
    for y, row, color in zip([1, 0], summary.itertuples(), [BLUE, TEAL], strict=True):
        ax.barh(y, row.spearman_rho, height=0.39, color=color)
        ax.text(
            row.spearman_rho + 0.035,
            y,
            f"{row.spearman_rho:.4f}  ({row.cities} cities)",
            va="center",
            weight="bold",
            fontsize=11,
        )
    save(fig, PARKS, "park-associations")


def parks():
    sys.path.insert(0, str(PARKS / "scripts"))
    from compare import match, summarize_associations

    ranks = pd.read_csv(verify(PARKS / "data/2022_ParkScoreRank.csv"), header=7)
    places = pd.read_csv(verify(PARKS / "data/places.csv"), dtype={"placefips": str})
    matched = match(ranks, places)
    results = summarize_associations(matched)
    pd.testing.assert_frame_equal(results, pd.read_csv(PARKS / "results/associations.csv"))
    cities = matched[matched.matches == 1]
    fig = page(
        "Parks and public health   /   2022",
        "Worse park ranks align with higher inactivity",
        "Each point represents one matched city. The association is weaker for obesity.",
        "Trust for Public Land ParkScore   •   CDC PLACES 2024 release   •   Age-adjusted adult estimates. These associations do not establish causality.",
        6.4,
    )
    for i, row in enumerate(results.itertuples()):
        ax = fig.add_axes([0.109 + 0.466 * i, 0.224, 0.385, 0.422])
        color = [BLUE, TEAL][i]
        ax.scatter(
            cities.Rank,
            cities[row.measure],
            s=44,
            c=color,
            edgecolors="white",
            linewidths=0.6,
            alpha=0.84,
        )
        ax.set(
            xlim=(-3, 102),
            ylim=(8, 52),
            xticks=[1, 25, 50, 75, 98],
            yticks=[10, 20, 30, 40, 50],
            xlabel="ParkScore rank  (1 = best)",
        )
        if not cities[row.measure].dropna().between(8, 52).all():
            raise ValueError("Check prevalence limits")
        ax.yaxis.set_major_formatter(PercentFormatter(100, 0))
        if i == 0:
            ax.set_ylabel("Adult prevalence")
        ax.grid(axis="y")
        title = ["Obesity", "Physical inactivity"][i]
        ax.set_title(
            f"{title}   ·   {row.cities} cities", loc="left", fontsize=13, weight="bold", pad=10
        )
        ax.set_title(
            f"ρ = {row.spearman_rho:.4f}",
            loc="right",
            color=color,
            fontsize=13,
            weight="bold",
            pad=10,
        )
    save(fig, PARKS, "park-rank-health")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "project", choices=["credit", "amazon", "parks", "parks-summary", "all"]
    )
    parser.add_argument("--credit-data", type=Path)
    parser.add_argument("--reviews", type=Path)
    args = parser.parse_args()
    if args.project in ("parks-summary", "parks", "all"):
        parks_summary()
    if args.project in ("parks", "all"):
        parks()
    if args.project in ("credit", "all"):
        credit(args.credit_data)
    if args.project in ("amazon", "all"):
        sys.path.insert(0, str(AMAZON))
        from evaluate_reviews import evaluate

        review_figures(*evaluate(verify(AMAZON / "reviews.gz", args.reviews)))
