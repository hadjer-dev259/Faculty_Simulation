"""Experiments, replications and validation (Chourouk's part).

Corrected version. Main correction: free-access computer labs are an
M/M/c/c LOSS system (teacher default in services.csv: "loss system
M/M/c/c when all computers are busy"). A request that finds every
computer occupied is BLOCKED and leaves immediately; there is no waiting
queue. The original version queued students, so waiting time was always
reported as 0 and blocking was never measured.

Scope note: these are subsystem experiments (cafeteria M/M/c, labs
M/M/c/c) with continuous Poisson arrivals, 20 independent replications
and 95% t confidence intervals. They are NOT runs of Hadjer's full
SimPy faculty simulation, whose interface has no scenario parameters
(population, lab count and timetable are read from the shared dataset /
fixed in her code, which this file must not modify). The timetable-shift
scenario below is therefore a clearly labelled subsystem approximation:
it rescales cafeteria demand by the change in overlap between breaks
and the noon peak when sessions shift by +30 minutes. Integrating the
four scenarios into the full simulation needs an agreed parameter
interface from Hadjer (see UNRESOLVED_ISSUES.md).
"""
import heapq
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

REPLICATIONS = 20


# ==========================================
# 1. CAFETERIA SIMULATION (M/M/c, queueing)
# ==========================================

def simulate_cafeteria(arrival_rate, counters, seed, simulation_time=120,
                       service_mean=1.2):
    """Mean waiting time (min) over a 120 min noon-peak window."""
    rng = np.random.default_rng(seed)
    arrivals, t = [], 0.0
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
        waiting_times.append(start - arrival)
        heapq.heappush(servers, start + rng.exponential(service_mean))
    return float(np.mean(waiting_times)) if waiting_times else 0.0


# ==========================================
# 2. COMPUTER LAB SIMULATION (M/M/c/c, loss)
# ==========================================

def simulate_labs(number_of_labs, seed, arrival_rate=0.5,
                  simulation_time=630, session_mean=45,
                  computers_per_lab=30):
    """Free-access labs, M/M/c/c loss: blocked if all computers busy.

    Returns dict(requests, served, blocked, blocking_percent,
    utilization_percent) with requests = served + blocked.
    """
    rng = np.random.default_rng(seed)
    total_computers = number_of_labs * computers_per_lab
    free_at = [0.0] * total_computers
    heapq.heapify(free_at)
    # Arrivals generated first (original RNG order, reproducible results).
    arrivals, t = [], 0.0
    while True:
        t += rng.exponential(1 / arrival_rate)
        if t > simulation_time:
            break
        arrivals.append(t)
    requests = served = blocked = 0
    busy_time = 0.0
    for t in arrivals:
        requests += 1
        if free_at[0] > t:
            blocked += 1
            continue
        duration = rng.exponential(session_mean)
        finish = t + duration
        heapq.heapreplace(free_at, finish)
        served += 1
        busy_time += min(finish, simulation_time) - t
    return {
        "requests": requests,
        "served": served,
        "blocked": blocked,
        "blocking_percent": 100.0 * blocked / requests if requests else 0.0,
        "utilization_percent": 100.0 * busy_time
        / (total_computers * simulation_time),
    }



def erlang_b(offered_load, servers):
    """Erlang B blocking probability (stable recursion).

    offered_load a = arrival_rate * mean session (Erlangs).
    Implemented here for comparison; Serine's queueing_models.py has the
    same formula and was not modified.
    """
    b = 1.0
    for c in range(1, servers + 1):
        b = offered_load * b / (c + offered_load * b)
    return b


# ==========================================
# 3. CONFIDENCE INTERVAL
# ==========================================

def confidence_interval(values, confidence=0.95):
    values = np.asarray(values, dtype=float)
    mean = float(np.mean(values))
    if len(values) < 2:
        return mean, mean, mean
    sem = stats.sem(values)
    margin = stats.t.ppf((1 + confidence) / 2, len(values) - 1) * sem
    return mean, mean - margin, mean + margin


# ==========================================
# 4. ANALYTICAL VALIDATION - M/M/c MODEL
# ==========================================

def analytical_waiting_time(arrival_rate, service_rate, counters):
    a = arrival_rate / service_rate
    rho = arrival_rate / (counters * service_rate)
    if rho >= 1:
        return float("inf")
    sum_terms = sum(a ** k / math.factorial(k) for k in range(counters))
    last_term = a ** counters / (math.factorial(counters) * (1 - rho))
    p0 = 1 / (sum_terms + last_term)
    probability_wait = last_term * p0
    return probability_wait / (counters * service_rate - arrival_rate)


def simulate_cafeteria_validation(arrival_rate, counters, seed,
                                  warmup=1000, observation_time=10000):
    rng = np.random.default_rng(seed)
    service_mean = 1.2
    total_time = warmup + observation_time
    servers = [0.0] * counters
    heapq.heapify(servers)
    waiting_times = []
    t = 0.0
    while True:
        t += rng.exponential(1 / arrival_rate)
        if t > total_time:
            break
        available = heapq.heappop(servers)
        start = max(t, available)
        if t >= warmup:
            waiting_times.append(start - t)
        heapq.heappush(servers, start + rng.exponential(service_mean))
    return float(np.mean(waiting_times)) if waiting_times else 0.0


# ==========================================
# 5. TIMETABLE-SHIFT APPROXIMATION
# ==========================================

# Sessions (minutes after 07:30) from the shared timetable.csv.
SESSIONS = [(30, 120), (130, 220), (230, 320),
            (330, 420), (430, 520), (530, 620)]
# Cafeteria rate intervals (minutes after 07:30): peak 11:30-13:30.
CAFETERIA_RATES = [(0, 240, 0.3), (240, 360, 2.0), (360, 630, 0.3)]


def expected_break_cafeteria_demand(shift_min=0):
    """Expected cafeteria requests during breaks, sessions shifted.

    Breaks are the gaps between sessions (plus before first / after
    last). Demand = sum over breaks of rate x overlap with each rate
    interval. This mirrors Hadjer's break-based demand logic in
    aggregate; it is an approximation, not a full-simulation run.
    """
    sessions = [(s + shift_min, e + shift_min) for s, e in SESSIONS]
    breaks = []
    prev_end = 0
    for start, end in sessions:
        if start > prev_end:
            breaks.append((prev_end, min(start, 630)))
        prev_end = max(prev_end, end)
    if prev_end < 630:
        breaks.append((prev_end, 630))
    expected = 0.0
    for b_start, b_end in breaks:
        for r_start, r_end, rate in CAFETERIA_RATES:
            overlap = max(0.0, min(b_end, r_end) - max(b_start, r_start))
            expected += rate * overlap
    return expected


def break_intervals(shift_min=0):
    sessions = [(s + shift_min, e + shift_min) for s, e in SESSIONS]
    breaks, prev_end = [], 0
    for start, end in sessions:
        if start > prev_end:
            breaks.append((prev_end, min(start, 630)))
        prev_end = max(prev_end, end)
    if prev_end < 630:
        breaks.append((prev_end, 630))
    return breaks


def simulate_cafeteria_breaks(seed, shift_min=0, counters=3,
                              service_mean=1.2):
    """Cafeteria arrivals only during breaks (subsystem approximation).

    Arrivals are Poisson with the services.csv rate of each interval,
    restricted to break minutes. Servers keep working into the next
    session if a queue remains. Returns (mean waiting, requests).
    Comparing shift_min=0 vs 30 isolates the timetable effect on
    break/peak overlap. This is not a run of the full faculty simulation.
    """
    rng = np.random.default_rng(seed)
    arrivals = []
    for b_start, b_end in break_intervals(shift_min):
        for r_start, r_end, rate in CAFETERIA_RATES:
            lo, hi = max(b_start, r_start), min(b_end, r_end)
            if hi <= lo:
                continue
            t = lo
            while True:
                t += rng.exponential(1 / rate)
                if t >= hi:
                    break
                arrivals.append(t)
    arrivals.sort()
    servers = [0.0] * counters
    heapq.heapify(servers)
    waiting = []
    for arrival in arrivals:
        available = heapq.heappop(servers)
        start = max(arrival, available)
        waiting.append(start - arrival)
        heapq.heappush(servers, start + rng.exponential(service_mean))
    return (float(np.mean(waiting)) if waiting else 0.0, len(arrivals))


# ==========================================
# 6. RUN ALL EXPERIMENTS
# ==========================================

def run_all(output_dir=None):
    here = Path(output_dir) if output_dir else Path(__file__).resolve().parent

    # --- Cafeteria scenarios (incl. timetable-shift approximation) ---
    base_demand = expected_break_cafeteria_demand(0)
    shifted_demand = expected_break_cafeteria_demand(30)
    shift_factor = shifted_demand / base_demand
    cafeteria_scenarios = {
        "Baseline": (2.0, 3),
        "20% More Students": (2.4, 3),
        "One Extra Counter": (2.0, 4),
    }
    cafeteria_rows, cafeteria_reps = [], []
    for scenario, (rate, counters) in cafeteria_scenarios.items():
        values = [simulate_cafeteria(rate, counters, seed=100 + i)
                  for i in range(REPLICATIONS)]
        mean, low, high = confidence_interval(values)
        cafeteria_rows.append({
            "Scenario": scenario, "Arrival Rate (per min)": rate,
            "Counters": counters, "Replications": REPLICATIONS,
            "Mean Waiting Time": mean, "CI Lower": low, "CI Upper": high})
        cafeteria_reps += [{"Scenario": scenario, "Replication": i + 1,
                            "Mean Waiting Time": v}
                           for i, v in enumerate(values)]
    cafeteria_df = pd.DataFrame(cafeteria_rows)
    cafeteria_df.to_csv(here / "experiments_results.csv", index=False)
    pd.DataFrame(cafeteria_reps).to_csv(
        here / "cafeteria_replications.csv", index=False)

    # --- Lab loss scenarios ---
    lab_scenarios = {
        "Baseline": (3, 0.5),
        "One Lab Closed": (2, 0.5),
        "20% More Students": (3, 0.6),
    }
    lab_reps, lab_rows = [], []
    for scenario, (labs, rate) in lab_scenarios.items():
        results = [simulate_labs(labs, seed=100 + i, arrival_rate=rate)
                   for i in range(REPLICATIONS)]
        for i, r in enumerate(results):
            assert r["requests"] == r["served"] + r["blocked"]
            lab_reps.append({"Scenario": scenario, "Replication": i + 1,
                             **r})
        b_mean, b_low, b_high = confidence_interval(
            [r["blocking_percent"] for r in results])
        u_mean, u_low, u_high = confidence_interval(
            [r["utilization_percent"] for r in results])
        offered = rate * 45  # Erlangs
        lab_rows.append({
            "Scenario": scenario, "Labs": labs, "Computers": labs * 30,
            "Arrival Rate (per min)": rate, "Replications": REPLICATIONS,
            "Mean Requests": np.mean([r["requests"] for r in results]),
            "Mean Served": np.mean([r["served"] for r in results]),
            "Mean Blocked": np.mean([r["blocked"] for r in results]),
            "Mean Blocking %": b_mean, "Blocking CI Lower": b_low,
            "Blocking CI Upper": b_high,
            "Erlang B Blocking %": 100.0 * erlang_b(offered, labs * 30),
            "Mean Utilization": u_mean, "Utilization CI Lower": u_low,
            "Utilization CI Upper": u_high})
    pd.DataFrame(lab_reps).to_csv(here / "lab_replications.csv", index=False)
    lab_df = pd.DataFrame(lab_rows)
    lab_df.to_csv(here / "lab_results.csv", index=False)

    # --- Analytical validation (long run + warm-up, with CI) ---
    validation_rows = []
    for scenario, (rate, counters) in {
            "Baseline": (2.0, 3), "20% More Students": (2.4, 3),
            "One Extra Counter": (2.0, 4)}.items():
        theoretical = analytical_waiting_time(rate, 1 / 1.2, counters)
        values = [simulate_cafeteria_validation(rate, counters, seed=500 + i)
                  for i in range(REPLICATIONS)]
        mean, low, high = confidence_interval(values)
        validation_rows.append({
            "Scenario": scenario, "Simulation Mean": mean,
            "CI Lower": low, "CI Upper": high,
            "Analytical Mean": theoretical,
            "Absolute Error": abs(mean - theoretical),
            "Analytical Inside CI": bool(low <= theoretical <= high)})
    validation_df = pd.DataFrame(validation_rows)
    validation_df.to_csv(here / "analytical_validation.csv", index=False)

    # --- One scenario comparison table for the report/dashboard ---
    scenario_df = pd.concat([
        cafeteria_df.assign(Subsystem="Cafeteria (M/M/c)")[
            ["Subsystem", "Scenario", "Mean Waiting Time",
             "CI Lower", "CI Upper"]],
        lab_df.assign(Subsystem="Labs (M/M/c/c loss)").rename(columns={
            "Mean Blocking %": "Mean Waiting Time",
            "Blocking CI Lower": "CI Lower",
            "Blocking CI Upper": "CI Upper"})[
            ["Subsystem", "Scenario", "Mean Waiting Time",
             "CI Lower", "CI Upper"]],
    ], ignore_index=True)
    timetable_rows = []
    for label, shift in [("Baseline timetable", 0),
                         ("Timetable +30 min", 30)]:
        runs = [simulate_cafeteria_breaks(seed=100 + i, shift_min=shift)
                for i in range(REPLICATIONS)]
        mean, low, high = confidence_interval([r[0] for r in runs])
        timetable_rows.append({
            "Scenario": label, "Shift (min)": shift,
            "Expected Break Requests": expected_break_cafeteria_demand(shift),
            "Mean Requests": float(np.mean([r[1] for r in runs])),
            "Mean Waiting Time": mean, "CI Lower": low, "CI Upper": high,
            "Replications": REPLICATIONS,
            "Method": "break-only subsystem approximation"})
    timetable_df = pd.DataFrame(timetable_rows)
    timetable_df.to_csv(here / "timetable_scenario.csv", index=False)

    scenario_df = pd.concat([scenario_df, timetable_df.assign(
        Subsystem="Cafeteria breaks (timetable)")[
        ["Subsystem", "Scenario", "Mean Waiting Time",
         "CI Lower", "CI Upper"]]], ignore_index=True)
    scenario_df = scenario_df.rename(columns={
        "Mean Waiting Time": "Key Metric (wait min / blocking %)"})
    scenario_df.to_csv(here / "scenario_results.csv", index=False)

    print(f"Break cafeteria demand: baseline={base_demand:.1f} expected, "
          f"timetable+30={shifted_demand:.1f} expected, "
          f"factor={shift_factor:.3f}")
    print("\nCAFETERIA RESULTS:")
    print(cafeteria_df.to_string(index=False))
    print("\nCOMPUTER LAB RESULTS (M/M/c/c loss):")
    print(lab_df.to_string(index=False))
    print("\nTIMETABLE SCENARIO (break-only approximation):")
    print(timetable_df.to_string(index=False))
    print("\nANALYTICAL VALIDATION RESULTS:")
    print(validation_df.to_string(index=False))
    return cafeteria_df, lab_df, validation_df, scenario_df, timetable_df


if __name__ == "__main__":
    run_all()
