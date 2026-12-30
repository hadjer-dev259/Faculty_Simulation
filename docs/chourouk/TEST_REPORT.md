# Test Report — what was actually executed

Environment: Python 3.12, pandas 2.1.4, numpy 1.26.4, scipy 1.11.4,
matplotlib 3.6.3 (notebook kernel used matplotlib >=3.8 in a venv with
nbconvert 7.18.0 + ipykernel). Cloned repository code was read as text
only; all executed code is the corrected code in this package.
Hadjer's committed CSV outputs were used as read-only dashboard inputs.

## Commands and outcomes
1. `python3 co2_model.py` — OK.
   Euler final 899.996 ppm (max err 6.838), RK4 899.994 (max err
   4.95e-05), exact 899.994; identical to original co2_results.csv.
   Q=100: exact final 4218.96 ppm, 79.9 min above 1000 ppm.
   Q=1241.27: final 1000.00 ppm. Sensitivity n=20/30/40 computed.
2. `python3 experiments.py` — OK (~4 s).
   Cafeteria baseline 0.904 [0.727, 1.082], +20% 2.239 [1.790, 2.687],
   extra counter 0.174 [0.137, 0.212] — identical to original.
   Labs: baseline utilisation 22.679% [22.099, 23.259], one lab closed
   34.018% [33.148, 34.888] — identical to original; blocked 0 in all
   scenarios; Erlang B 5.7e-25 % (90 PCs), 2.7e-9 % (60 PCs).
   Timetable: expected break requests 44.0 → 67.0; mean break waiting
   0.277 [0.087, 0.468] → 0.297 [0.164, 0.431] min.
   Validation: analytical M/M/c inside simulation 95% CI in 3/3 cases.
3. Verification script — OK:
   - lab identity requests = served + blocked on all 60 replication rows;
   - lab and cafeteria CIs recomputed from replication CSVs match summaries;
   - forced-blocking sanity (2 computers, rate 5/min): 3206 requests =
     31 served + 3175 blocked (99.0%), proving the loss path works;
   - faculty_data.csv amphitheatres = 6.
4. `python3 dashboard.py` in a test folder containing Hadjer's
   `results/students_present_over_time.csv` and `simulation_results.csv`
   — OK, 4 PNGs generated; overview visually inspected (students
   present peak ~1055, utilisation bars, CI bars, CO2 curves).
   Blocking panel y-axis fixed to 0–1% (values are ~1e-9 %).
5. Notebook: `python -m nbconvert --to notebook --execute
   data_analysis.ipynb` from a clean kernel — OK, 21 cells, code
   execution counts 1–10 sequential, 0 errors.
   Note: in the corrected-files folder the dashboard cell warns that
   Hadjer's input CSVs are absent; in the real repo root they exist.

## Not tested
- Hadjer's SimPy simulation was not rerun (her files untouched; committed
  outputs used). Full-simulation scenarios therefore not executed.
- Serine's modules were not executed or modified.
- Fresh-clone integration (dropping corrected files into the repo) was
  not performed, to avoid overwriting Chourouk's original work.
