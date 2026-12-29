"""Publication-style plots for generated experiment outputs."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def plot_scenario_comparison(summary: pd.DataFrame, output: str | Path) -> None:
    metrics = ["completion_rate", "inpatient_occupancy", "stepdown_occupancy", "transfer_rate"]
    labels = ["Completion rate", "Inpatient occupancy", "Step-down occupancy", "Transfer rate"]
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    for ax, metric, label in zip(axes.flat, metrics, labels):
        ax.bar(summary["scenario"], summary[f"{metric}_mean"])
        ax.set_title(label)
        ax.set_ylabel("Proportion")
        ax.tick_params(axis="x", rotation=15)
        ax.grid(axis="y", alpha=0.25)
    fig.suptitle("Healthcare system scenario comparison")
    fig.tight_layout()
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_waiting_times(results: pd.DataFrame, output: str | Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    data = [results.loc[results.scenario == s, "mean_resource_wait_days"].dropna()
            for s in ["independent", "collaboration", "peak_collaboration"]]
    ax.boxplot(data, labels=["Independent", "Collaboration", "Peak collaboration"])
    ax.set_ylabel("Mean resource waiting time (days)")
    ax.set_title("Waiting-time variability across replications")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=160, bbox_inches="tight")
    plt.close(fig)
