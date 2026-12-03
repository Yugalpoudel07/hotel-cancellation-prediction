"""
Evaluation helpers: metrics, business cost, threshold selection, standard plots
and the shared chart style used by every notebook.

Colour rule used everywhere: BLUE = booking kept, ORANGE = booking cancelled.
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)

from src import config

# ---------------------------------------------------------------- chart style
KEPT = "#257de0"
CANCELLED = "#f47230"
CATEGORICAL = ["#257de0", "#f47230", "#00b894", "#f2a600",
               "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT = "#191919"
TEXT_2 = "#666666"
TARGET_PALETTE = {0: KEPT, 1: CANCELLED, "Kept": KEPT, "Cancelled": CANCELLED}


def apply_style():
    """Consistent look for all figures: light grid, neutral text, fixed colour order."""
    sns.set_theme(style="whitegrid", palette=CATEGORICAL)
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 130, "savefig.bbox": "tight",
        "axes.edgecolor": "#cccccc", "axes.labelcolor": TEXT, "axes.titleweight": "bold",
        "axes.titlesize": 12, "axes.spines.top": False, "axes.spines.right": False,
        "grid.color": "#ececec", "grid.linewidth": 0.8,
        "xtick.color": TEXT_2, "ytick.color": TEXT_2, "text.color": TEXT,
        "lines.linewidth": 2, "legend.frameon": False,
    })


# ---------------------------------------------------------------- metrics
def classification_metrics(y_true, proba, threshold: float = 0.5) -> dict:
    """All the metrics we report, for one set of predicted probabilities."""
    pred = (proba >= threshold).astype(int)
    return {
        "roc_auc": roc_auc_score(y_true, proba),        # ranking quality, threshold-free
        "pr_auc": average_precision_score(y_true, proba),  # better than ROC when classes are imbalanced
        "accuracy": accuracy_score(y_true, pred),
        "precision": precision_score(y_true, pred, zero_division=0),
        "recall": recall_score(y_true, pred),
        "f1": f1_score(y_true, pred),
        "threshold": threshold,
    }


def business_cost(y_true, proba, threshold: float,
                  c_fn: float = config.COST_FALSE_NEGATIVE,
                  c_fp: float = config.COST_FALSE_POSITIVE) -> float:
    """Average cost per booking (in 'booking revenue' units) of acting at this threshold."""
    pred = (proba >= threshold).astype(int)
    _, fp, fn, _ = confusion_matrix(y_true, pred, labels=[0, 1]).ravel()
    return float((c_fn * fn + c_fp * fp) / len(y_true))


def best_threshold(y_true, proba, c_fn=config.COST_FALSE_NEGATIVE, c_fp=config.COST_FALSE_POSITIVE):
    """Scan thresholds and return (best_threshold, table of cost per threshold).

    Vectorised: one boolean matrix (thresholds x bookings) instead of a Python loop.
    """
    grid = np.round(np.arange(0.05, 0.96, 0.01), 2)
    y = np.asarray(y_true).astype(bool)
    flagged = np.asarray(proba)[None, :] >= grid[:, None]
    fn = (~flagged & y).sum(axis=1)
    fp = (flagged & ~y).sum(axis=1)
    table = pd.DataFrame({"threshold": grid, "cost_per_booking": (c_fn * fn + c_fp * fp) / len(y)})
    return float(table.loc[table["cost_per_booking"].idxmin(), "threshold"]), table


def plot_confusion(y_true, proba, threshold, ax=None, title="Confusion matrix"):
    ax = ax or plt.gca()
    cm = confusion_matrix(y_true, (proba >= threshold).astype(int))
    ax.grid(False)
    ax.imshow(cm, cmap="Blues")
    labels = [["True negative\n(kept, predicted kept)", "False positive\n(kept, flagged)"],
              ["False negative\n(cancelled, missed)", "True positive\n(cancelled, caught)"]]
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]:,}\n{labels[i][j]}", ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black", fontsize=9)
    ax.set_xticks([0, 1], ["Predicted: kept", "Predicted: cancel"])
    ax.set_yticks([0, 1], ["Actual: kept", "Actual: cancel"])
    ax.set_title(f"{title} (threshold={threshold:.2f})")
    return ax


def plot_roc_pr(y_true, probas: dict, axes=None):
    """ROC and precision-recall curves for several models on the same axes."""
    if axes is None:
        _, axes = plt.subplots(1, 2, figsize=(12, 5))
    for name, p in probas.items():
        fpr, tpr, _ = roc_curve(y_true, p)
        prec, rec, _ = precision_recall_curve(y_true, p)
        axes[0].plot(fpr, tpr, label=f"{name} (AUC={roc_auc_score(y_true, p):.3f})")
        axes[1].plot(rec, prec, label=f"{name} (AP={average_precision_score(y_true, p):.3f})")
    axes[0].plot([0, 1], [0, 1], "k--", lw=1)
    axes[0].set(xlabel="False positive rate", ylabel="True positive rate (recall)", title="ROC curve")
    axes[1].axhline(np.mean(y_true), color="k", ls="--", lw=1, label="No-skill baseline")
    axes[1].set(xlabel="Recall", ylabel="Precision", title="Precision-recall curve")
    for ax in axes:
        ax.legend(fontsize=8)
    return axes
