# Unresolved Issues — decisions for Chourouk (and the group)

1. **Full-simulation scenarios.** Baseline / +20% students / one lab
   closed / timetable +30 min are implemented as subsystem experiments.
   Running them inside Hadjer's SimPy simulation needs a parameter
   interface from Hadjer (population, lab capacity, timetable shift);
   her code currently reads the shared dataset and fixes population.
   Decide together; do not fork her model silently.
2. **CO2 occupancy.** n=40 (full classroom) is documented, with
   sensitivity n=20/30/40. Exact integration needs per-classroom
   occupancy n(t) output from the simulation; aggregate students
   present is not enough. `simulate_with_occupancy_series()` is ready.
3. **Lab blocking is negligible.** With offered load 22.5 Erlangs vs
   60–90 computers, blocking ≈ 0 even with one lab closed. Group must
   decide how to present this (spare capacity conclusion) and whether
   free-access demand should also include scheduled teaching use, which
   would raise occupancy.
4. **Cafeteria comparability.** Subsystem cafeteria uses continuous
   peak rate 2/min; Hadjer's simulation uses break-based demand
   (70 requests/day). Report must explain they are different streams.
5. **Real measurements.** No measured data yet; all parameters are
   teacher defaults except the amphitheatre count. Week 1 measurements
   or an explicit limitation statement still needed.
6. **Notebook FSM cells** were removed in cleaning; re-add if wanted
   for the report (needs networkx, also missing from requirements.txt).
7. **Integration approval.** These files are a proposal. Chourouk should
   review, then integrate herself; check column-name changes in
   lab_results.csv (waiting columns replaced by blocking columns) against
   anything else reading them.
