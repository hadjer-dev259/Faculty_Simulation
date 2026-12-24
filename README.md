# Faculty Simulation — Simulation & Python Development

This project contains only the Simulation & Python Development section:
student arrivals and movement, SimPy resources, statistics and basic graphs.

## Project structure

```text
Faculty_Simulation/
├── dataset-simulating-the-faculty/  Existing dataset (not overwritten)
├── src/
│   ├── students.py          Student behaviour and timetable helpers
│   ├── resources.py         Tracked SimPy resources
│   └── simulation.py        Main simulation, statistics and graphs
├── main.py                  Run the complete simulation
├── notebooks/sama_Simulation.ipynb  Explained notebook
├── simulation_results.csv   Resource results
├── results/                 Detailed CSV results
└── figures/                 Generated graphs
```

## How to run

Open Anaconda Prompt or a terminal in `D:\Faculty_Simulation`, activate your
environment, then run:

```powershell
python main.py
```

To run the simulation module directly:

```powershell
python -m src.simulation
```

`students.py` and `resources.py` are support modules; they are not meant to be
executed alone. They are imported by `simulation.py`.

For the notebook, open `notebooks/sama_Simulation.ipynb` in Jupyter and choose
**Kernel → Restart & Run All**.

## Modelling choices

- Simulation day: 07:30–18:00.
- Unique students are capped at the teacher reduced-model population of 1,200.
- Entrance arrivals follow the piecewise Poisson rates in `arrivals.csv` until
  the population cap is reached.
- Time spent in the faculty follows the teacher default Normal distribution
  with mean 5 hours, standard deviation 1.5 hours and minimum 1 hour.
- Teaching resources use total places: 6 amphitheatres × 200, 12 classrooms
  × 40 and 3 computer labs × 30.
- Library capacity is 80 seats, cafeteria has 3 counters, and printing has
  1 printer with at most 10 jobs in the system.
- Teaching places are allocated approximately in proportion to capacity
  (amphitheatres:classrooms:labs = 40:16:3). During breaks, cafeteria,
  printing and free-access lab visit probabilities are calculated from the
  arrival rates in `services.csv`. These are simple operational assumptions,
  not additional dataset values.
- A library visit lasts 30 minutes. This is also a simple operational
  assumption because the dataset does not provide a library stay distribution.

## Outputs

- `simulation_results.csv`
- `results/simulation_summary.csv`
- `results/resource_statistics.csv`
- `results/students_present_over_time.csv`
- `figures/student_arrivals.png`
- `figures/students_present.png`
- `figures/resource_utilisation.png`
