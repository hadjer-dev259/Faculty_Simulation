# Simulating the Faculty — Modeling and Simulation Project

University Ferhat Abbas Sétif 1, Faculty of Sciences, Computer Science.
Academic year 2026–2027.

This repository contains the group project **“Simulating the Faculty”**: a
discrete-event simulation of one working day (07:30–18:00) in the faculty,
with student arrivals, teaching sessions, and services (cafeteria, printing,
library, free-access computer labs).

The project is divided between three students. This README mainly documents
**Hadjer's part: Simulation & Python Development**. Teammates' parts
(stochastic modelling, distribution fitting, Markov chains, analytical
queueing models, Petri nets, CO2 modelling, experiments/confidence intervals,
scenarios and dashboard) are in their own files and are not described here.

## Hadjer's part — Simulation & Python Development

Files:

| File | Description |
| --- | --- |
| `main.py` | Run the simulation (fixed seed 42) |
| `src/students.py` | Student behaviour, timetable helpers, time-in-faculty sampling |
| `src/resources.py` | Tracked SimPy resources and statistics |
| `src/simulation.py` | Arrivals, student processes, break services, outputs and figures |
| `notebooks/Hadjer_Simulation.ipynb` | Notebook explaining and running the simulation |
| `dataset-simulating-the-faculty/` | Dataset (official context + teacher defaults, labelled by source) |
| `results/` | Generated CSV results |
| `figures/` | Generated figures |
| `simulation_results.csv` | One row per resource, at project root |

## How to run

```bash
pip install -r requirements.txt
python main.py
```

Outputs are written to `results/`, `figures/` and `simulation_results.csv`.
The notebook can be opened from the project root:

```bash
jupyter notebook notebooks/Hadjer_Simulation.ipynb
```

All paths are relative to the project directory.

## Model and assumptions (Hadjer's simulation)

- **Population and arrivals.** Reduced teacher model: 1,200 enrolled
  students. Entrances follow the piecewise non-homogeneous Poisson rates in
  `dataset-simulating-the-faculty/arrivals.csv`. Each student enters **once
  only** (no re-entries); generation stops when 1,200 unique students have
  entered or the day ends. The unrestricted integral of the rates is 2,160
  expected arrivals over the day (720 expected between 07:30 and 09:30),
  while the finite model is capped at 1,200 unique students, so the rates
  apply until the population cap is reached, normally before noon.
- **Time in faculty.** One sampled duration per student:
  Normal(mean = 5 h, SD = 1.5 h), values below 1 h resampled
  (truncation/minimum rule), departure capped at 18:00. One visit only.
- **Teaching resources.** Amphitheatres (6 rooms, 200 seats each — room count
  official, seat capacity teacher default), classrooms and computer labs are
  represented by their total number of places (pooled seats/computers), not
  as individual rooms. Utilisation is therefore seat/computer utilisation.
- **Break services.** Students are the only entities; a student is never in
  a classroom and a service at the same time. Cafeteria, printing and
  free-access lab demand uses a break-based approximation: expected requests
  during a break are computed from `services.csv` rates using the actual
  overlap between the break and each rate interval, then shared among
  students present. Each student makes at most one service choice per break.
  Realised break requests are **not** directly equivalent to a continuous
  M/M/c analytical arrival stream. Library visits use a documented
  assumption (5% choice probability per break, 30-minute visit) because the
  dataset gives no library arrival rate.
- **Free-access labs.** M/M/c/c loss system: if all computers are occupied,
  a free-access request is rejected immediately with no waiting queue.
  Scheduled teaching use of the labs still queues for a place.
- **Printing.** One printer, maximum 10 jobs in the system. Immediate
  rejections (system full) are counted separately from timed-out requests
  (waited in queue but not served before the break/departure deadline).
  `requests = served + immediate rejections + timed-out requests`.
  Average waiting time is over served requests; timed-out waiting is
  reported separately.
- **Statistics.** Students present over time, arrivals/departures, waiting
  times, queue lengths, served/rejected requests and whole-day average
  utilisation. The final 18:00 time-series row agrees with the summary:
  arrivals = departures + students still present, and students present
  never exceed 1,200.
- **Data sources.** Official faculty values are context only; the simulation
  uses the teacher's reduced model. Every dataset value is labelled
  official, teacher default, or assumed in
  `dataset-simulating-the-faculty/dataset.csv`.

## Technologies

Python, SimPy, pandas, Matplotlib, Jupyter Notebook.
