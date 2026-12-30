"""Dashboard figures (Chourouk's part), corrected version.

Reads, from the project root (this file's folder when integrated):
  experiments_results.csv   cafeteria scenarios + 95% CI
  lab_results.csv           lab loss scenarios: blocking/utilisation + CI
  co2_time_series.csv       CO2 curves (closed vs open windows)
  co2_results.csv           Euler/RK4/Exact final CO2
  results/students_present_over_time.csv  Hadjer's simulation output
  simulation_results.csv    Hadjer's per-resource statistics

Hadjer's two files are read-only inputs; if they are missing the
corresponding panels are skipped with a warning instead of crashing.
All paths are relative to this file, not the working directory.
Figures are saved next to this file; no plt.show() so it runs headless.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent


def _read(relative):
    path = HERE / relative
    if not path.exists():
        print(f"WARNING: {relative} not found, panel skipped")
        return None
    return pd.read_csv(path)


def _bar_with_ci(ax, df, label_col, mean_col, low_col, high_col,
                 ylabel, title):
    means = df[mean_col]
    yerr = [means - df[low_col], df[high_col] - means]
    ax.bar(df[label_col], means, yerr=yerr, capsize=6)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.tick_params(axis="x", rotation=15)
    ax.grid(axis="y", alpha=0.3)


def main():
    experiments = _read("experiments_results.csv")
    labs = _read("lab_results.csv")
    co2_series = _read("co2_time_series.csv")
    present = _read("results/students_present_over_time.csv")
    resources = _read("simulation_results.csv")

    # ---- Individual figures (original filenames preserved) ----
    if experiments is not None:
        fig, ax = plt.subplots(figsize=(9, 5))
        _bar_with_ci(ax, experiments, "Scenario", "Mean Waiting Time",
                     "CI Lower", "CI Upper", "Waiting Time (minutes)",
                     "Cafeteria Waiting Time by Scenario (95% CI)")
        fig.tight_layout()
        fig.savefig(HERE / "cafeteria_comparison.png", dpi=150)
        plt.close(fig)

    if co2_series is not None:
        fig, ax = plt.subplots(figsize=(9, 5))
        ax.plot(co2_series["time_min"], co2_series["CO2_Q100_closed_ppm"],
                label="Q=100 m3/h (closed windows)")
        ax.plot(co2_series["time_min"], co2_series["CO2_Q1500_open_ppm"],
                label="Q=1500 m3/h (open windows)")
        ax.axhline(1000, linestyle="--", color="red", label="1000 ppm limit")
        ax.set_xlabel("Minutes in session (n=40, full classroom)")
        ax.set_ylabel("CO2 Concentration (ppm)")
        ax.set_title("CO2 Concentration over a 1.5 h Session")
        ax.legend()
        ax.grid(alpha=0.3)
        fig.tight_layout()
        fig.savefig(HERE / "co2_comparison.png", dpi=150)
        plt.close(fig)

    if labs is not None:
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        _bar_with_ci(axes[0], labs, "Scenario", "Mean Blocking %",
                     "Blocking CI Lower", "Blocking CI Upper",
                     "Blocked requests (%)",
                     "Lab Blocking, M/M/c/c Loss (95% CI)")
        axes[0].plot(labs["Scenario"], labs["Erlang B Blocking %"],
                     "ro--", label="Erlang B theory")
        axes[0].set_ylim(0, 1)  # blocking is negligible (<1e-8 %)
        axes[0].legend()
        _bar_with_ci(axes[1], labs, "Scenario", "Mean Utilization",
                     "Utilization CI Lower", "Utilization CI Upper",
                     "Computer Utilization (%)",
                     "Computer Lab Utilization (95% CI)")
        fig.tight_layout()
        fig.savefig(HERE / "lab_closure_comparison.png", dpi=150)
        plt.close(fig)

    # ---- One overview dashboard (2x3) ----
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    axes = axes.ravel()

    if present is not None:
        axes[0].plot(present["time_min_after_0730"],
                     present["students_present"])
        axes[0].set_xlabel("Minutes after 07:30")
        axes[0].set_ylabel("Students present")
        axes[0].set_title("Students Present (Hadjer simulation, seed 42)")
        axes[0].grid(alpha=0.3)
    else:
        axes[0].set_title("Students present: input missing")

    if resources is not None:
        axes[1].bar(resources["resource"],
                    resources["average_utilisation"] * 100)
        axes[1].set_ylabel("Average utilisation (%)")
        axes[1].set_title("Resource Utilisation (Hadjer simulation)")
        axes[1].tick_params(axis="x", rotation=25)
        axes[1].grid(axis="y", alpha=0.3)
    else:
        axes[1].set_title("Resource utilisation: input missing")

    if experiments is not None:
        _bar_with_ci(axes[2], experiments, "Scenario", "Mean Waiting Time",
                     "CI Lower", "CI Upper", "Waiting (min)",
                     "Cafeteria Scenarios (95% CI)")

    if labs is not None:
        _bar_with_ci(axes[3], labs, "Scenario", "Mean Blocking %",
                     "Blocking CI Lower", "Blocking CI Upper",
                     "Blocked (%)", "Lab Blocking M/M/c/c (95% CI)")
        axes[3].plot(labs["Scenario"], labs["Erlang B Blocking %"],
                     "ro--", label="Erlang B")
        axes[3].set_ylim(0, 1)  # blocking is negligible (<1e-8 %)
        axes[3].legend()
        _bar_with_ci(axes[4], labs, "Scenario", "Mean Utilization",
                     "Utilization CI Lower", "Utilization CI Upper",
                     "Utilisation (%)", "Lab Utilisation (95% CI)")

    if co2_series is not None:
        axes[5].plot(co2_series["time_min"],
                     co2_series["CO2_Q100_closed_ppm"], label="Q=100")
        axes[5].plot(co2_series["time_min"],
                     co2_series["CO2_Q1500_open_ppm"], label="Q=1500")
        axes[5].axhline(1000, linestyle="--", color="red",
                        label="1000 ppm")
        axes[5].set_xlabel("Minutes in session")
        axes[5].set_ylabel("CO2 (ppm)")
        axes[5].set_title("CO2 Time Series (n=40)")
        axes[5].legend()
        axes[5].grid(alpha=0.3)

    fig.suptitle("Simulating the Faculty — Dashboard (Chourouk)")
    fig.tight_layout()
    fig.savefig(HERE / "dashboard_overview.png", dpi=150)
    plt.close(fig)
    print("Dashboard figures saved in", HERE)


if __name__ == "__main__":
    main()
