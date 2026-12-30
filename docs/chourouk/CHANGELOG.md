# Change Log — Chourouk's corrected work (proposal for her review)

Base: GitHub `hadjer-dev259/Faculty_Simulation`, commit `794ae01`.
Prepared for integration on main; the ZIP file itself must be removed from the repo root. Hadjer's and Serine's files were read only and
are not included or modified in this package. Chourouk's original
design, function names, seeds and result columns were preserved wherever
possible; original cafeteria results and lab utilisations reproduce
exactly.

## faculty_data.csv
- Amphitheaters **4 → 6** (official count Amphi 1–6, shared dataset).
- Added `Unit`, `Source type`, `Source`, `Notes` columns: every value is
  now labelled official / teacher default / assumption.
- Ventilation split into closed-windows 100 and open-windows 1500 m3/h
  (original file had only 100 while co2_model.py used 1500).

## co2_model.py
- Same ODE, Euler, RK4, exact solution and parameters (verified: final
  values and errors identical to original CSVs).
- Documented fixed occupancy n=40 = full classroom capacity
  (teacher default), a worst-case assumption, not a measurement.
- Added `time_above_limit()` → minutes above 1000 ppm in both CSVs.
- Added `simulate_with_occupancy_series()` for future per-room n(t).
  Exact occupancy integration is NOT possible from Hadjer's committed
  aggregate students-present output without inventing room allocation;
  added n=20/30/40 sensitivity table instead.
- Added `co2_time_series.csv`, `co2_occupancy_sensitivity.csv`;
  running the file regenerates all CO2 CSVs (main guard, relative paths).
- Removed import-time print.

## experiments.py
- **Labs corrected to M/M/c/c loss**: blocked immediately when all
  computers busy, no queue. Records requests/served/blocked/blocking %;
  identity requests = served + blocked asserted every replication.
- Added Erlang B comparison (formula implemented here; Serine's file
  untouched). Result: blocking 0/60 replications, theory <1e-8 %.
- Lab utilisations reproduce original exactly (22.68% baseline,
  34.02% one lab closed); added "20% More Students" lab scenario.
- Cafeteria results reproduce original exactly; replication-level CSV
  added (`cafeteria_replications.csv`) so CIs can be recomputed.
- Analytical validation now includes 95% CI and inside-CI flag
  (all three scenarios pass).
- Timetable +30 min scenario added as labelled break-only subsystem
  approximation (`timetable_scenario.csv`): expected break demand
  44 → 67 requests, mean break waiting 0.28 → 0.30 min (CIs overlap).
- `scenario_results.csv`: one comparison table (cafeteria, labs,
  timetable) with CIs.
- All experiment code moved under `run_all()` / main guard: importing
  the module no longer reruns everything (original ran at import).

## dashboard.py
- Paths relative to the file, headless (no plt.show), missing-input
  warnings instead of crashes.
- Cafeteria chart now has 95% CI error bars; CO2 chart is a time series
  (closed vs open windows, 1000 ppm line) instead of final-value bars;
  lab chart shows blocking (with Erlang B) and utilisation with CIs.
- New `dashboard_overview.png` (2x3): students present and resource
  utilisation from Hadjer's committed outputs (read-only), cafeteria
  scenarios, lab blocking/utilisation, CO2 series.
- Original figure filenames preserved.

## data_analysis.ipynb
- Rebuilt clean: 82 cells → 21, no duplicates, no personal paths
  (`d:\Faculty_Simulation` removed), no %run clutter, sequential
  execution counts, conclusions added. Executed from a clean kernel.
- FSM diagram cells (classroom/lab) were dropped as duplicated
  decoration; Chourouk may re-add them if she wants them in the report.
