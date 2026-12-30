"""CO2 concentration model for one classroom (Chourouk's part).

Model:  V dC/dt = n*G*1e6 - Q*(C - C_out)
  C     CO2 concentration (ppm)
  n     number of students in the room
  G     CO2 production per student (m3/h)
  V     room volume (m3)
  Q     ventilation rate (m3/h)
  C_out outdoor concentration (ppm)

Fixed occupancy assumption: the default n=40 is a FULL classroom
(classroom capacity = 40 seats, teacher default in the shared dataset).
It is a worst-case / design occupancy for one 1.5 h session, not a
measurement. Hadjer's committed simulation results give aggregate
students present in the whole faculty, not per-classroom occupancy, so
an exact occupancy-driven CO2 curve cannot be derived from them without
inventing a room-allocation rule. Use `simulate_with_occupancy_series`
when per-room occupancy n(t) becomes available, and the n=20/30/40
sensitivity table for the effect of partial occupancy.

All parameter values are teacher defaults from the project PDF / shared
dataset (dataset-simulating-the-faculty/dataset.csv), not official
measurements.
"""
from pathlib import Path

import numpy as np
import pandas as pd

# CO2 model parameters (teacher defaults)
n = 40              # Students in room: full classroom capacity (assumption)
G = 0.018           # CO2 production per student (m3/h)
V = 200             # Classroom volume (m3)
C_out = 420         # Outdoor CO2 concentration (ppm)
C0 = 420            # Initial CO2 concentration (ppm)
Q = 1500            # Ventilation rate, open windows (m3/h)
Q_closed = 100      # Ventilation rate, closed windows (m3/h)
T = 1.5             # Session duration (hours)
CO2_LIMIT = 1000    # Comfort limit (ppm)


def co2_rate(C, n, G, V, Q, C_out):
    """dC/dt in ppm per hour."""
    return (n * G * 1e6 / V) - (Q / V) * (C - C_out)


def euler_method(n, G, V, Q, C_out, C0, T, dt):
    times = np.arange(0, T + dt / 2, dt)
    concentrations = [C0]
    for _ in range(len(times) - 1):
        C = concentrations[-1]
        concentrations.append(C + dt * co2_rate(C, n, G, V, Q, C_out))
    return times, np.array(concentrations)


def rk4_method(n, G, V, Q, C_out, C0, T, dt):
    times = np.arange(0, T + dt / 2, dt)
    concentrations = [C0]
    for _ in range(len(times) - 1):
        C = concentrations[-1]
        k1 = co2_rate(C, n, G, V, Q, C_out)
        k2 = co2_rate(C + dt * k1 / 2, n, G, V, Q, C_out)
        k3 = co2_rate(C + dt * k2 / 2, n, G, V, Q, C_out)
        k4 = co2_rate(C + dt * k3, n, G, V, Q, C_out)
        concentrations.append(C + (dt / 6) * (k1 + 2 * k2 + 2 * k3 + k4))
    return times, np.array(concentrations)


def exact_solution(t, n, G, V, Q, C_out, C0):
    """Exact solution for constant n and Q>0."""
    if Q == 0:
        return C0 + (n * G * 1e6 / V) * np.asarray(t, dtype=float)
    C_ss = C_out + (n * G * 1e6) / Q
    return C_ss + (C0 - C_ss) * np.exp(-Q * np.asarray(t, dtype=float) / V)


def time_above_limit(times_h, concentrations, limit=CO2_LIMIT):
    """Minutes spent above `limit`, linearly interpolated at crossings."""
    times_h = np.asarray(times_h, dtype=float)
    concentrations = np.asarray(concentrations, dtype=float)
    total_h = 0.0
    for i in range(len(times_h) - 1):
        t0, t1 = times_h[i], times_h[i + 1]
        c0, c1 = concentrations[i], concentrations[i + 1]
        above0, above1 = c0 > limit, c1 > limit
        if above0 and above1:
            total_h += t1 - t0
        elif above0 != above1 and c1 != c0:
            frac = (limit - c0) / (c1 - c0)  # crossing position in [0,1]
            total_h += (t1 - t0) * (frac if above0 else 1 - frac)
    return total_h * 60.0


def simulate_with_occupancy_series(times_min, occupancy, Q=Q, dt_min=1.0,
                                   C0=C0, G=G, V=V, C_out=C_out):
    """RK4 CO2 curve for a time-varying room occupancy n(t).

    times_min / occupancy: sampled occupancy of ONE room. This is ready
    for per-classroom occupancy output; it must not be fed aggregate
    faculty presence as if it were one room's occupancy.
    Returns (times_h, concentrations_ppm).
    """
    times_min = np.asarray(times_min, dtype=float)
    occupancy = np.asarray(occupancy, dtype=float)
    t_end = times_min[-1]
    grid_min = np.arange(times_min[0], t_end + dt_min / 2, dt_min)
    dt_h = dt_min / 60.0
    concentrations = [C0]
    for t_min in grid_min[:-1]:
        def rate(C, at_min):
            occ = np.interp(at_min, times_min, occupancy)
            return co2_rate(C, occ, G, V, Q, C_out)
        C = concentrations[-1]
        k1 = rate(C, t_min)
        k2 = rate(C + dt_h * k1 / 2, t_min + dt_min / 2)
        k3 = rate(C + dt_h * k2 / 2, t_min + dt_min / 2)
        k4 = rate(C + dt_h * k3, t_min + dt_min)
        concentrations.append(C + dt_h / 6 * (k1 + 2 * k2 + 2 * k3 + k4))
    return grid_min / 60.0, np.array(concentrations)


def build_result_tables(dt=0.01):
    """Recompute the three CSV tables (same columns as originals + extras)."""
    t_e, c_e = euler_method(n, G, V, Q, C_out, C0, T, dt)
    t_r, c_r = rk4_method(n, G, V, Q, C_out, C0, T, dt)
    c_x = exact_solution(t_r, n, G, V, Q, C_out, C0)
    summary = pd.DataFrame({
        "Method": ["Euler", "RK4", "Exact"],
        "Final_CO2_ppm": [c_e[-1], c_r[-1], c_x[-1]],
        "Maximum_Error": [np.max(np.abs(c_e - c_x)),
                          np.max(np.abs(c_r - c_x)), 0.0],
        "Mean_Error": [np.mean(np.abs(c_e - c_x)),
                       np.mean(np.abs(c_r - c_x)), 0.0],
        "Minutes_Above_1000ppm": [
            time_above_limit(t_e, c_e), time_above_limit(t_r, c_r),
            time_above_limit(t_r, c_x)],
        "Occupancy_n": [n, n, n],
        "Ventilation_Q_m3h": [Q, Q, Q],
    })

    rows = []
    for q in [100, 300, 500, 800, 1000, 1241.27, 1500]:
        _, ce = euler_method(n, G, V, q, C_out, C0, T, dt)
        tr, cr = rk4_method(n, G, V, q, C_out, C0, T, dt)
        cx = exact_solution(tr, n, G, V, q, C_out, C0)
        rows.append({
            "Ventilation Rate Q": q,
            "Euler Final CO2": ce[-1], "RK4 Final CO2": cr[-1],
            "Exact Final CO2": cx[-1],
            "Euler Max Error": np.max(np.abs(ce - cx)),
            "RK4 Max Error": np.max(np.abs(cr - cx)),
            "Minutes Above 1000 ppm (exact)": time_above_limit(tr, cx),
        })
    multiple_q = pd.DataFrame(rows)

    # Time series for the dashboard: closed vs open windows, n=40.
    series = {"time_h": t_r, "time_min": t_r * 60}
    for label, q in [("Q100_closed", Q_closed), ("Q1500_open", Q)]:
        _, cr = rk4_method(n, G, V, q, C_out, C0, T, dt)
        series[f"CO2_{label}_ppm"] = cr
    series["CO2_exact_Q1500_ppm"] = c_x
    time_series = pd.DataFrame(series)

    # Occupancy sensitivity at the end of a 1.5 h session (exact).
    sensitivity = pd.DataFrame([
        {"Occupancy_n": occ, "Ventilation_Q_m3h": q,
         "Final_CO2_ppm_exact": float(exact_solution(T, occ, G, V, q, C_out, C0)),
         "Minutes_Above_1000ppm": time_above_limit(
             t_r, exact_solution(t_r, occ, G, V, q, C_out, C0))}
        for occ in [20, 30, 40] for q in [Q_closed, Q]
    ])
    return summary, multiple_q, time_series, sensitivity


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    summary, multiple_q, time_series, sensitivity = build_result_tables()
    summary.to_csv(here / "co2_results.csv", index=False)
    multiple_q.to_csv(here / "co2_multiple_Q_results.csv", index=False)
    time_series.to_csv(here / "co2_time_series.csv", index=False)
    sensitivity.to_csv(here / "co2_occupancy_sensitivity.csv", index=False)
    print(summary.to_string(index=False))
    print()
    print(multiple_q.to_string(index=False))
    print()
    print(sensitivity.to_string(index=False))
