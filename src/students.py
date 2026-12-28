"""Student behaviour for the faculty simulation.

Time is measured in minutes after 07:30.  For example, 0 means 07:30,
30 means 08:00 and 630 means 18:00.
"""

from dataclasses import dataclass
import random


@dataclass
class Student:
    student_id: int
    arrival_time: float
    departure_time: float


def minutes_from_0730(clock):
    """Convert 'HH:MM' to minutes after 07:30."""
    hour, minute = map(int, clock.split(":"))
    return (hour * 60 + minute) - (7 * 60 + 30)


def clock_from_minutes(minutes):
    """Convert minutes after 07:30 to 'HH:MM'."""
    total = int(round(7 * 60 + 30 + minutes))
    return f"{total // 60:02d}:{total % 60:02d}"


def sample_time_in_faculty(rng):
    """Sample one visit duration for one student.

    Teacher default: Normal(mean=5h, std=1.5h). Values below 1h are
    resampled (truncation/minimum rule). The caller caps departure at
    18:00, so a late arrival may realise less than the sampled duration.
    Each student has one visit only; there are no re-entries.
    """
    while True:
        hours = rng.gauss(5.0, 1.5)
        if hours >= 1.0:
            return hours * 60.0


def current_session(now, timetable):
    """Return the timetable row containing now, or None during a break."""
    for _, row in timetable.iterrows():
        start = minutes_from_0730(row["start_time"])
        end = minutes_from_0730(row["end_time"])
        if start <= now < end:
            return row, start, end
    return None


def next_session_start(now, timetable):
    starts = [minutes_from_0730(t) for t in timetable["start_time"]]
    future = [start for start in starts if start > now]
    return min(future) if future else None


def teaching_resource_name(student_id, slot_id):
    """Simple deterministic rotation between teaching resources.

    This is an operational modelling choice, not a dataset value.  It avoids
    inventing group sizes while still using amphitheatres, classrooms and labs.
    """
    slot_number = int(str(slot_id).split("_")[-1])
    # Capacity proportions are approximately 1200:480:90 = 40:16:3.
    choice = (student_id + slot_number * 7) % 59
    if choice < 40:
        return "amphitheatres"
    if choice < 56:
        return "classrooms"
    return "computer_labs"
