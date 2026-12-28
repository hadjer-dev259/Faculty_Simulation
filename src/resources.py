"""Tracked SimPy resources.

Each resource records requests, served students, rejected/timed-out students,
waiting times, queue lengths and utilisation samples.
"""

import simpy


class TrackedResource:
    def __init__(self, env, name, capacity, system_capacity=None):
        self.env = env
        self.name = name
        self.capacity = int(capacity)
        self.system_capacity = system_capacity
        self.resource = simpy.Resource(env, capacity=self.capacity)

        self.requests = 0
        self.served = 0
        # Immediate rejections never enter a queue (printing system full,
        # or free-access lab M/M/c/c loss). Timed-out requests waited in a
        # queue but were not served before the student's deadline.
        self.immediate_rejections = 0
        self.timed_out = 0
        self.waiting_times = []          # served requests only
        self.timeout_waiting_times = []  # timed-out requests only
        self.queue_samples = []
        self.utilisation_samples = []
        self.max_queue_length = 0

    @property
    def in_system(self):
        return self.resource.count + len(self.resource.queue)

    def request(self):
        return self.resource.request()

    def record_sample(self):
        queue_length = len(self.resource.queue)
        self.queue_samples.append(queue_length)
        self.max_queue_length = max(self.max_queue_length, queue_length)
        self.utilisation_samples.append(self.resource.count / self.capacity)

    def summary(self):
        average_wait = (
            sum(self.waiting_times) / len(self.waiting_times)
            if self.waiting_times else 0.0
        )
        average_timeout_wait = (
            sum(self.timeout_waiting_times) / len(self.timeout_waiting_times)
            if self.timeout_waiting_times else 0.0
        )
        average_queue = (
            sum(self.queue_samples) / len(self.queue_samples)
            if self.queue_samples else 0.0
        )
        average_utilisation = (
            sum(self.utilisation_samples) / len(self.utilisation_samples)
            if self.utilisation_samples else 0.0
        )
        return {
            "resource": self.name,
            "capacity": self.capacity,
            "requests": self.requests,
            "served": self.served,
            "immediate_rejections": self.immediate_rejections,
            "timed_out_requests": self.timed_out,
            "rejected_or_timed_out": self.immediate_rejections + self.timed_out,
            "average_waiting_time_min": round(average_wait, 4),
            "average_timeout_waiting_time_min": round(average_timeout_wait, 4),
            "maximum_queue_length": self.max_queue_length,
            "average_queue_length": round(average_queue, 4),
            "average_utilisation": round(average_utilisation, 4),
        }


def build_resources(env, resources_df):
    """Build resources from resources.csv.

    Teaching rooms and labs are represented by their total number of places.
    The cafeteria capacity is its number of counters.  The printer has one
    server and a maximum of 10 jobs in the system.
    """
    rows = {row["resource_id"]: row for _, row in resources_df.iterrows()}

    def total(resource_id):
        return int(rows[resource_id]["total_capacity"])

    return {
        "amphitheatres": TrackedResource(env, "amphitheatres", total("amphitheatre")),
        "classrooms": TrackedResource(env, "classrooms", total("classroom")),
        "computer_labs": TrackedResource(env, "computer_labs", total("computer_lab")),
        "library": TrackedResource(env, "library", total("library")),
        "cafeteria": TrackedResource(env, "cafeteria", total("cafeteria_counter")),
        "printing": TrackedResource(
            env, "printing", total("printer"), system_capacity=10
        ),
    }
