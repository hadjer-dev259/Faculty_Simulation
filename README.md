# Simulating the Faculty — Modeling and Simulation Project

University Ferhat Abbas Sétif 1, Faculty of Sciences, Computer Science.
Academic year 2026–2027.

Discrete-event simulation of one working day (07:30–18:00): student
arrivals, teaching sessions, and services (cafeteria, printing, library,
free-access computer labs). Reduced teacher model: 1,200 students,
80 teachers, 6 amphitheatres (official count; 200 seats each is a teacher
default). Every dataset value is labelled official / teacher default /
assumed in `dataset-simulating-the-faculty/dataset.csv` and
`faculty_data.csv`.

## Parts and files

- **Hadjer — Simulation & Python Development:** `main.py`, `src/`,
  `notebooks/Hadjer_Simulation.ipynb`, `results/`, `figures/`,
  `simulation_results.csv`.
- **Serine — mathematical/stochastic modelling:** `params.py`,
  `queueing_models.py`, `markov_chain.py`, `petri_net.py`,
  `validation_checks.py`, `stochastic_model.ipynb`, `RESULTS.md`,
  `analytical_vs_simulation.csv`. Notes in `docs/serine/`.
- **Chourouk — data, CO2, experiments, dashboard:** `faculty_data.csv`,
  `co2_model.py`, `experiments.py`, `dashboard.py`,
  `data_analysis.ipynb`, experiment/CO2 CSVs and dashboard figures.
  Notes in `docs/chourouk/`.

## How to run

```bash
pip install -r requirements.txt

# Hadjer: main simulation (fixed seed 42)
python main.py
jupyter notebook notebooks/Hadjer_Simulation.ipynb

# Serine: analytical models and checks
python validation_checks.py
python queueing_models.py
python markov_chain.py
python petri_net.py
jupyter notebook stochastic_model.ipynb

# Chourouk: CO2, experiments, dashboard
python co2_model.py
python experiments.py
python dashboard.py
jupyter notebook data_analysis.ipynb
```

Run `experiments.py` and `co2_model.py` before `dashboard.py` so the
dashboard figures use fresh CSVs. All paths are relative to the project
root.

## Agreed assumptions

- Arrivals: piecewise Poisson rates from `arrivals.csv`, capped at 1,200
  unique students, one entry each, no re-entries. Unrestricted rate
  integral is 2,160/day (720 expected 07:30–09:30); rates apply until the
  cap is reached.
- Time in faculty: one Normal(5 h, SD 1.5 h) duration, minimum 1 h,
  departure capped at 18:00.
- Break services: students only, never in class and a service at once;
  break-based demand from `services.csv` rates, one service choice per
  student per break. Not directly equivalent to a continuous M/M/c stream.
- Free-access labs: M/M/c/c loss, immediate rejection when all computers
  are busy, no waiting queue.
- Printing: 1 printer, max 10 jobs in system;
  requests = served + immediate rejections + timed-out.
- CO2: fixed occupancy n=40 (full classroom, teacher default) is a
  worst-case assumption, not a measurement.
- Markov transition matrix is assumed, not estimated from measurements;
  Week 1 real measurements are still missing (see docs/*/UNRESOLVED_ISSUES.md).

## Technologies

Python, SimPy, NumPy, SciPy, pandas, Matplotlib, NetworkX, Jupyter.
