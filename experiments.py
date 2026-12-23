import numpy as np
import pandas as pd
import heapq
import math
from scipy import stats


# ==========================================
# 1. CAFETERIA SIMULATION
# ==========================================

def simulate_cafeteria(arrival_rate, counters, seed):

    rng = np.random.default_rng(seed)

    simulation_time = 120
    service_mean = 1.2

    arrivals = []
    t = 0

    while True:
        t += rng.exponential(1 / arrival_rate)

        if t > simulation_time:
            break

        arrivals.append(t)

    servers = [0.0] * counters
    heapq.heapify(servers)

    waiting_times = []

    for arrival in arrivals:

        available = heapq.heappop(servers)

        start = max(arrival, available)
        waiting = start - arrival

        service = rng.exponential(service_mean)
        finish = start + service

        waiting_times.append(waiting)

        heapq.heappush(servers, finish)

    return np.mean(waiting_times) if waiting_times else 0


# ==========================================
# 2. COMPUTER LAB SIMULATION
# ==========================================

def simulate_labs(number_of_labs, seed):

    rng = np.random.default_rng(seed)

    simulation_time = 630
    arrival_rate = 0.5
    session_mean = 45

    total_computers = number_of_labs * 30

    # Generate student arrival times
    arrivals = []
    t = 0

    while True:

        t += rng.exponential(1 / arrival_rate)

        if t > simulation_time:
            break

        arrivals.append(t)

    # Each computer has an availability time
    computers = [0.0] * total_computers
    heapq.heapify(computers)

    waiting_times = []
    busy_computer_time = 0

    for arrival in arrivals:

        # Get the earliest available computer
        available = heapq.heappop(computers)

        # Student waits if all computers are occupied
        start = max(arrival, available)

        waiting = start - arrival
        waiting_times.append(waiting)

        # Generate computer session duration
        duration = rng.exponential(session_mean)

        finish = start + duration

        # Count occupied time within simulation period
        busy_start = min(start, simulation_time)
        busy_end = min(finish, simulation_time)

        if busy_end > busy_start:
            busy_computer_time += busy_end - busy_start

        # Update computer availability
        heapq.heappush(computers, finish)

    # Calculate computer utilization
    utilization = (
        busy_computer_time /
        (total_computers * simulation_time)
    ) * 100

    mean_waiting = (
        np.mean(waiting_times) if waiting_times else 0
    )

    return mean_waiting, utilization


# ==========================================
# 3. CONFIDENCE INTERVAL
# ==========================================

def confidence_interval(values):

    mean = np.mean(values)
    sem = stats.sem(values)

    margin = (
        stats.t.ppf(0.975, len(values) - 1) * sem
    )

    return mean, mean - margin, mean + margin


# ==========================================
# 4. RUN CAFETERIA EXPERIMENTS
# ==========================================

cafeteria_scenarios = {
    "Baseline": (2.0, 3),
    "20% More Students": (2.4, 3),
    "One Extra Counter": (2.0, 4)
}

cafeteria_results = []

for scenario, (rate, counters) in cafeteria_scenarios.items():

    values = []

    for i in range(20):

        result = simulate_cafeteria(
            rate,
            counters,
            seed=100 + i
        )

        values.append(result)

    mean, low, high = confidence_interval(values)

    cafeteria_results.append({
        "Scenario": scenario,
        "Mean Waiting Time": mean,
        "CI Lower": low,
        "CI Upper": high
    })


cafeteria_df = pd.DataFrame(cafeteria_results)

cafeteria_df.to_csv(
    "experiments_results.csv",
    index=False
)


# ==========================================
# 5. RUN COMPUTER LAB EXPERIMENTS
# ==========================================

lab_scenarios = {
    "Baseline": 3,
    "One Lab Closed": 2
}

lab_replications = []
lab_summary = []

for scenario, number_of_labs in lab_scenarios.items():

    waiting_values = []
    utilization_values = []

    for i in range(20):

        waiting, utilization = simulate_labs(
            number_of_labs,
            seed=100 + i
        )

        waiting_values.append(waiting)
        utilization_values.append(utilization)

        lab_replications.append({
            "Scenario": scenario,
            "Replication": i + 1,
            "Waiting Time": waiting,
            "Utilization": utilization
        })

    mean_w, low_w, high_w = confidence_interval(
        waiting_values
    )

    mean_u, low_u, high_u = confidence_interval(
        utilization_values
    )

    lab_summary.append({
        "Scenario": scenario,
        "Mean Waiting Time": mean_w,
        "Waiting CI Lower": low_w,
        "Waiting CI Upper": high_w,
        "Mean Utilization": mean_u,
        "Utilization CI Lower": low_u,
        "Utilization CI Upper": high_u
    })


pd.DataFrame(lab_replications).to_csv(
    "lab_replications.csv",
    index=False
)

lab_df = pd.DataFrame(lab_summary)

lab_df.to_csv(
    "lab_results.csv",
    index=False
)


# ==========================================
# 6. DISPLAY EXPERIMENT RESULTS
# ==========================================

print("ALL EXPERIMENTS COMPLETED SUCCESSFULLY!")

print("\nCAFETERIA RESULTS:")
print(cafeteria_df.to_string(index=False))

print("\nCOMPUTER LAB RESULTS:")
print(lab_df.to_string(index=False))


# ==========================================
# 7. ANALYTICAL VALIDATION - M/M/c MODEL
# ==========================================

def analytical_waiting_time(
    arrival_rate,
    service_rate,
    counters
):

    a = arrival_rate / service_rate
    rho = arrival_rate / (counters * service_rate)

    if rho >= 1:
        return float("inf")

    sum_terms = sum(
        (a ** n) / math.factorial(n)
        for n in range(counters)
    )

    last_term = (
        (a ** counters) /
        (math.factorial(counters) * (1 - rho))
    )

    p0 = 1 / (sum_terms + last_term)

    probability_wait = last_term * p0

    waiting_time = probability_wait / (
        counters * service_rate - arrival_rate
    )

    return waiting_time


# ==========================================
# 8. LONG SIMULATION WITH WARM-UP
# ==========================================

def simulate_cafeteria_validation(
    arrival_rate,
    counters,
    seed,
    warmup=1000,
    observation_time=10000
):

    rng = np.random.default_rng(seed)

    service_mean = 1.2
    total_time = warmup + observation_time

    servers = [0.0] * counters
    heapq.heapify(servers)

    waiting_times = []

    t = 0

    while True:

        t += rng.exponential(1 / arrival_rate)

        if t > total_time:
            break

        available = heapq.heappop(servers)

        start = max(t, available)
        waiting = start - t

        service = rng.exponential(service_mean)
        finish = start + service

        if t >= warmup:
            waiting_times.append(waiting)

        heapq.heappush(servers, finish)

    return np.mean(waiting_times) if waiting_times else 0


# ==========================================
# 9. COMPARE SIMULATION WITH THEORY
# ==========================================

validation_scenarios = {
    "Baseline": (2.0, 3),
    "20% More Students": (2.4, 3),
    "One Extra Counter": (2.0, 4)
}

validation_results = []

for scenario, (rate, counters) in validation_scenarios.items():

    service_rate = 1 / 1.2

    theoretical = analytical_waiting_time(
        rate,
        service_rate,
        counters
    )

    simulation_values = []

    for i in range(20):

        result = simulate_cafeteria_validation(
            rate,
            counters,
            seed=500 + i
        )

        simulation_values.append(result)

    simulation_mean = np.mean(simulation_values)

    validation_results.append({
        "Scenario": scenario,
        "Simulation Mean": simulation_mean,
        "Analytical Mean": theoretical,
        "Absolute Error": abs(
            simulation_mean - theoretical
        )
    })


validation_df = pd.DataFrame(validation_results)

validation_df.to_csv(
    "analytical_validation.csv",
    index=False
)


# ==========================================
# 10. DISPLAY ANALYTICAL VALIDATION
# ==========================================

print("\nANALYTICAL VALIDATION RESULTS:")
print(validation_df.to_string(index=False))

print("\nAll result files have been saved successfully!")