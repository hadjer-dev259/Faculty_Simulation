
import pandas as pd
import matplotlib.pyplot as plt

# Load results
experiments = pd.read_csv("experiments_results.csv")
co2 = pd.read_csv("co2_results.csv")
labs = pd.read_csv("lab_results.csv")

# 1. Cafeteria Waiting Time
plt.figure(figsize=(9, 5))
plt.bar(experiments["Scenario"], experiments["Mean Waiting Time"])
plt.ylabel("Waiting Time (minutes)")
plt.title("Cafeteria Waiting Time by Scenario")
plt.xticks(rotation=15)
plt.grid(axis="y")
plt.tight_layout()
plt.savefig("cafeteria_comparison.png")
plt.show()

# 2. CO2 Concentration
plt.figure(figsize=(8, 5))
plt.bar(co2["Method"], co2["Final_CO2_ppm"])
plt.axhline(y=1000, linestyle="--", label="CO2 Limit")
plt.ylabel("CO2 Concentration (ppm)")
plt.title("Final CO2 Concentration")
plt.legend()
plt.tight_layout()
plt.savefig("co2_comparison.png")
plt.show()


# 3. Computer Lab Utilization with 95% Confidence Intervals

plt.figure(figsize=(9, 5))

means = labs["Mean Utilization"]

lower_errors = means - labs["Utilization CI Lower"]
upper_errors = labs["Utilization CI Upper"] - means

plt.bar(
    labs["Scenario"],
    means,
    yerr=[lower_errors, upper_errors],
    capsize=6
)

plt.ylabel("Computer Utilization (%)")
plt.title("Computer Lab Utilization with 95% Confidence Intervals")
plt.ylim(0, 45)
plt.grid(axis="y")
plt.tight_layout()

plt.savefig("lab_closure_comparison.png")
plt.show()

