"""Run the complete faculty simulation.

Usage from the project folder:
    python main.py
"""

from pathlib import Path

from src.simulation import run_simulation


if __name__ == "__main__":
    project_dir = Path(__file__).resolve().parent
    summary, resources, _ = run_simulation(project_dir, seed=42)

    print("Simulation finished successfully.")
    print()
    print(summary.to_string(index=False))
    print()
    print(resources.to_string(index=False))
    print()
    print("Results saved in results/ and simulation_results.csv")
    print("Figures saved in figures/")
