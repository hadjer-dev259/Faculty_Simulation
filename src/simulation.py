"""Complete SimPy simulation for Simulating the Faculty.

Scope: student arrivals, movement, resources, statistics and basic graphs.
This file intentionally does not contain distribution fitting, hypothesis
tests, Markov chains, analytical queueing formulas, Petri nets, CO2 modelling,
confidence intervals, scenario analysis or a dashboard.
"""

from pathlib import Path
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import simpy

try:
    from .resources import build_resources
    from .students import (
        Student,
        clock_from_minutes,
        current_session,
        minutes_from_0730,
        next_session_start,
        sample_time_in_faculty,
        teaching_resource_name,
    )
except ImportError:  # Allows running this file directly.
    from resources import build_resources
    from students import (
        Student,
        clock_from_minutes,
        current_session,
        minutes_from_0730,
        next_session_start,
        sample_time_in_faculty,
        teaching_resource_name,
    )


START_TIME = 0.0       # 07:30
END_TIME = 630.0       # 18:00
POPULATION = 1200      # Teacher reduced-model enrolled population

# Library has no arrival rate in services.csv. These two values are a
# documented operational assumption for break visits only.
LIBRARY_BREAK_PROBABILITY = 0.05
LIBRARY_VISIT_MINUTES = 30.0


class FacultySimulation:
    def __init__(self, project_dir, seed=42):
        self.project_dir = Path(project_dir)
        # The user's existing dataset folder is named
        # "dataset-simulating-the-faculty".  Support that name first, then
        # the shorter names "dataset" and "data".
        possible_dataset_dirs = [
            self.project_dir / "dataset-simulating-the-faculty",
            self.project_dir / "dataset",
            self.project_dir / "data",
        ]
        self.dataset_dir = next(
            (folder for folder in possible_dataset_dirs if folder.exists()),
            possible_dataset_dirs[0],
        )
        self.results_dir = self.project_dir / "results"
        self.figures_dir = self.project_dir / "figures"
        self.seed = seed
        self.rng = random.Random(seed)
        self.env = simpy.Environment()

        self.arrivals_df = pd.read_csv(self.dataset_dir / "arrivals.csv")
        self.resources_df = pd.read_csv(self.dataset_dir / "resources.csv")
        self.services_df = pd.read_csv(self.dataset_dir / "services.csv")
        self.timetable_df = pd.read_csv(self.dataset_dir / "timetable.csv")

        self.resources = build_resources(self.env, self.resources_df)

        self.generated_students = 0
        self.total_arrivals = 0
        self.total_departures = 0
        self.students_present = 0
        self.max_students_present = 0
        self.arrival_times = []
        self.departure_times = []
        self.time_series = []

    def arrival_rate(self, now):
        for _, row in self.arrivals_df.iterrows():
            start = minutes_from_0730(row["start_time"])
            end = minutes_from_0730(row["end_time"])
            if start <= now < end:
                return float(row["arrival_rate_per_min"]), end
        return 0.0, END_TIME

    def service_rows(self, service_name):
        return self.services_df[self.services_df["service"] == service_name]

    def expected_service_requests(self, service_name, start, end):
        """Expected requests in [start, end) from services.csv rates.

        Each rate interval contributes rate x overlap minutes. This is
        used only for the break-based demand approximation: the expected
        number of requests during a break is shared among the students
        present, giving one choice probability per student per break.
        Realised break requests are therefore not the same stream as a
        continuous M/M/c analytical arrival process.
        """
        expected = 0.0
        for _, row in self.service_rows(service_name).iterrows():
            rate_start = minutes_from_0730(row["start_time"])
            rate_end = minutes_from_0730(row["end_time"])
            overlap = max(0.0, min(end, rate_end) - max(start, rate_start))
            expected += float(row["arrival_rate_per_min"]) * overlap
        return expected

    def service_mean(self, service_name, start, end):
        """Overlap-weighted service mean from services.csv for [start, end)."""
        weighted = 0.0
        total_overlap = 0.0
        for _, row in self.service_rows(service_name).iterrows():
            rate_start = minutes_from_0730(row["start_time"])
            rate_end = minutes_from_0730(row["end_time"])
            overlap = max(0.0, min(end, rate_end) - max(start, rate_start))
            weighted += float(row["service_mean_min"]) * overlap
            total_overlap += overlap
        if total_overlap == 0:
            rows = self.service_rows(service_name)
            return float(rows.iloc[0]["service_mean_min"])
        return weighted / total_overlap

    def student_generator(self):
        """Piecewise non-homogeneous Poisson entrance generator.

        Rates come from arrivals.csv and apply until either the finite
        population cap of 1,200 unique students is reached or the day
        ends. Each student enters once only (no re-entries). The
        unrestricted integral of the rates is 2,160 expected arrivals
        over the day (720 expected between 07:30 and 09:30), while this
        finite-population model is capped at 1,200 unique students, so
        generation normally stops before noon.
        """
        while self.generated_students < POPULATION and self.env.now < END_TIME:
            rate, interval_end = self.arrival_rate(self.env.now)
            if rate <= 0:
                yield self.env.timeout(max(0.0, interval_end - self.env.now))
                continue

            interarrival = self.rng.expovariate(rate)

            # If the next arrival would cross into the next rate interval,
            # advance to the boundary and draw again with the new rate.
            if self.env.now + interarrival > interval_end:
                yield self.env.timeout(interval_end - self.env.now)
                continue
            if self.env.now + interarrival > END_TIME:
                break

            yield self.env.timeout(interarrival)
            self.generated_students += 1
            student_id = self.generated_students
            departure = min(
                END_TIME,
                self.env.now + sample_time_in_faculty(self.rng),
            )
            student = Student(student_id, self.env.now, departure)
            self.env.process(self.student_process(student))

    def use_resource(self, resource_name, holding_time, latest_finish,
                     no_wait=False):
        """Request a resource and hold it, respecting the student's deadline.

        no_wait=True is the free-access lab M/M/c/c loss rule: if every
        computer is occupied the request is rejected immediately and no
        queue is formed. Scheduled teaching use keeps queueing behaviour.
        Waiting time is recorded separately for served and timed-out
        requests; immediate rejections have no waiting time.
        """
        resource = self.resources[resource_name]
        resource.requests += 1

        # Printing is a finite-capacity system: maximum 10 jobs in total.
        if (
            resource.system_capacity is not None
            and resource.in_system >= resource.system_capacity
        ):
            resource.immediate_rejections += 1
            return False

        # Free-access labs: M/M/c/c, immediate rejection, no waiting queue.
        if no_wait and resource.resource.count >= resource.capacity:
            resource.immediate_rejections += 1
            return False

        request = resource.request()
        request_start = self.env.now
        timeout = max(0.0, latest_finish - self.env.now)
        result = yield request | self.env.timeout(timeout)

        if request not in result:
            request.cancel()
            resource.timed_out += 1
            resource.timeout_waiting_times.append(self.env.now - request_start)
            return False

        resource.waiting_times.append(self.env.now - request_start)
        resource.served += 1
        try:
            actual_holding = min(
                holding_time,
                max(0.0, latest_finish - self.env.now),
            )
            if actual_holding > 0:
                yield self.env.timeout(actual_holding)
        finally:
            resource.resource.release(request)
        return True

    def student_process(self, student):
        self.total_arrivals += 1
        self.students_present += 1
        self.max_students_present = max(
            self.max_students_present, self.students_present
        )
        self.arrival_times.append(self.env.now)

        break_number = 0
        try:
            while self.env.now < student.departure_time:
                session = current_session(self.env.now, self.timetable_df)

                if session is not None:
                    row, _, session_end = session
                    resource_name = teaching_resource_name(
                        student.student_id, row["slot_id"]
                    )
                    finish = min(session_end, student.departure_time)
                    yield from self.use_resource(
                        resource_name,
                        holding_time=finish - self.env.now,
                        latest_finish=finish,
                    )
                    # Avoid an infinite loop if the student could not enter.
                    if self.env.now < finish:
                        yield self.env.timeout(finish - self.env.now)
                else:
                    break_number += 1
                    next_start = next_session_start(
                        self.env.now, self.timetable_df
                    )
                    break_end = min(
                        student.departure_time,
                        next_start if next_start is not None else END_TIME,
                    )
                    if break_end <= self.env.now:
                        break

                    # Convert the dataset service arrival rates into a small
                    # visit probability for each present student during this
                    # break.  This keeps cafeteria, printing and free-access
                    # lab demand close to the rates in services.csv instead
                    # of sending every student to a service at every break.
                    break_duration = break_end - self.env.now
                    present = max(1, self.students_present)
                    # Break-based demand approximation. Students are the
                    # only entities, so nobody is in a classroom and a
                    # service at the same time. Expected requests during
                    # this break are computed from services.csv using the
                    # actual overlap with each rate interval, then shared
                    # among present students. Each student makes at most
                    # one service choice per break. Realised requests are
                    # not directly equivalent to a continuous M/M/c
                    # analytical arrival stream.
                    probabilities = {
                        "cafeteria": self.expected_service_requests(
                            "cafeteria", self.env.now, break_end) / present,
                        "printing": self.expected_service_requests(
                            "printing", self.env.now, break_end) / present,
                        "computer_labs": self.expected_service_requests(
                            "free_access_computer_lab",
                            self.env.now, break_end) / present,
                        "library": LIBRARY_BREAK_PROBABILITY,
                    }
                    draw = self.rng.random()
                    cumulative = 0.0
                    resource_name = None
                    for name, probability in probabilities.items():
                        cumulative += probability
                        if draw < cumulative:
                            resource_name = name
                            break
                    if resource_name is None:
                        yield self.env.timeout(break_duration)
                        continue

                    service_names = {
                        "cafeteria": "cafeteria",
                        "printing": "printing",
                        "computer_labs": "free_access_computer_lab",
                    }
                    if resource_name in service_names:
                        mean = self.service_mean(
                            service_names[resource_name],
                            self.env.now, break_end)
                        holding = self.rng.expovariate(1.0 / mean)
                    else:  # Library: documented 30-minute visit assumption.
                        holding = LIBRARY_VISIT_MINUTES

                    used = yield from self.use_resource(
                        resource_name,
                        holding_time=min(holding, break_end - self.env.now),
                        latest_finish=break_end,
                        # Free-access lab use is M/M/c/c (no waiting);
                        # scheduled teaching lab use above still queues.
                        no_wait=(resource_name == "computer_labs"),
                    )
                    if not used and self.env.now < break_end:
                        # Wait for the next session instead of retrying forever.
                        yield self.env.timeout(break_end - self.env.now)
        finally:
            self.students_present -= 1
            self.total_departures += 1
            self.departure_times.append(self.env.now)

    def monitor(self):
        """Record students present and resource state every minute."""
        while self.env.now <= END_TIME:
            self.time_series.append(
                {
                    "time_min_after_0730": self.env.now,
                    "clock_time": clock_from_minutes(self.env.now),
                    "students_present": self.students_present,
                    "total_arrivals": self.total_arrivals,
                    "total_departures": self.total_departures,
                }
            )
            for resource in self.resources.values():
                resource.record_sample()
            if self.env.now >= END_TIME:
                break
            yield self.env.timeout(1.0)

    def run(self):
        self.env.process(self.student_generator())
        self.env.process(self.monitor())
        # Run just past 18:00 so departures scheduled exactly at 18:00
        # are processed; save_results then aligns the final 18:00 row
        # with the summary.
        self.env.run(until=END_TIME + 0.001)
        return self.save_results()

    def save_results(self):
        self.results_dir.mkdir(parents=True, exist_ok=True)
        self.figures_dir.mkdir(parents=True, exist_ok=True)

        # Align the final 18:00 time-series row with the summary state
        # after 18:00 departures have been processed.
        if self.time_series and self.time_series[-1]["time_min_after_0730"] == END_TIME:
            self.time_series[-1].update({
                "students_present": self.students_present,
                "total_arrivals": self.total_arrivals,
                "total_departures": self.total_departures,
            })
        time_series = pd.DataFrame(self.time_series)
        resource_results = pd.DataFrame(
            [resource.summary() for resource in self.resources.values()]
        )
        summary = pd.DataFrame(
            [
                {
                    "seed": self.seed,
                    "simulation_start": "07:30",
                    "simulation_end": "18:00",
                    "defined_population": POPULATION,
                    "unique_students_generated": self.generated_students,
                    "total_arrivals": self.total_arrivals,
                    "total_departures": self.total_departures,
                    "students_present_at_end": self.students_present,
                    "maximum_students_present": self.max_students_present,
                }
            ]
        )

        time_series.to_csv(self.results_dir / "students_present_over_time.csv", index=False)
        resource_results.to_csv(self.results_dir / "resource_statistics.csv", index=False)
        summary.to_csv(self.results_dir / "simulation_summary.csv", index=False)

        # Required file at the project root: one row per resource.
        root_results = resource_results.copy()
        root_results.insert(0, "seed", self.seed)
        root_results.to_csv(self.project_dir / "simulation_results.csv", index=False)

        self.create_graphs(time_series, resource_results)
        return summary, resource_results, time_series

    def create_graphs(self, time_series, resource_results):
        # Students present and cumulative arrivals/departures.
        plt.figure(figsize=(10, 5))
        plt.plot(time_series["time_min_after_0730"], time_series["students_present"], label="Students present")
        plt.plot(time_series["time_min_after_0730"], time_series["total_arrivals"], label="Cumulative arrivals")
        plt.plot(time_series["time_min_after_0730"], time_series["total_departures"], label="Cumulative departures")
        plt.xlabel("Minutes after 07:30")
        plt.ylabel("Students")
        plt.title("Student arrivals, departures and presence")
        plt.legend()
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig(self.figures_dir / "students_present.png", dpi=150)
        plt.close()

        # Arrivals per 15 minutes.
        bins = list(range(0, int(END_TIME) + 16, 15))
        counts, edges = pd.cut(
            pd.Series(self.arrival_times), bins=bins, include_lowest=True
        ).value_counts(sort=False), bins
        plt.figure(figsize=(10, 5))
        plt.bar(edges[:-1], counts.values, width=14, align="edge")
        plt.xlabel("Minutes after 07:30")
        plt.ylabel("Arrivals per 15 minutes")
        plt.title("Student arrivals")
        plt.grid(axis="y", alpha=0.3)
        plt.tight_layout()
        plt.savefig(self.figures_dir / "student_arrivals.png", dpi=150)
        plt.close()

        # Resource utilisation.
        plt.figure(figsize=(10, 5))
        plt.bar(
            resource_results["resource"],
            resource_results["average_utilisation"] * 100,
        )
        plt.ylabel("Average utilisation (%)")
        plt.title("Resource utilisation")
        plt.xticks(rotation=25, ha="right")
        plt.grid(axis="y", alpha=0.3)
        plt.tight_layout()
        plt.savefig(self.figures_dir / "resource_utilisation.png", dpi=150)
        plt.close()


def run_simulation(project_dir=None, seed=42):
    if project_dir is None:
        project_dir = Path(__file__).resolve().parents[1]
    simulation = FacultySimulation(project_dir, seed=seed)
    return simulation.run()


if __name__ == "__main__":
    summary, resources, _ = run_simulation()
    print(summary.to_string(index=False))
    print()
    print(resources.to_string(index=False))
