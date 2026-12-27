"""Parameters SHARED by the whole group (time unit: minute).
Source: project subject (MSim_Project) and dataset-simulating-the-faculty."""
SEED = 2026
DAY_START, DAY_END = 7 * 60 + 30, 18 * 60

# (start, end, students/min): arrivals.csv
ENTRANCE = [(450, 480, 15), (480, 570, 3), (570, 680, 4),
            (680, 780, 3), (780, 880, 5), (880, 1080, 1)]

STUDENTS, TEACHERS = 1200, 80
STAY_MEAN, STAY_STD, STAY_MIN = 300, 90, 60

# Agreed group assumption: 6 amphitheatres (officially named Amphi 1-6;
# 200 seats each is the teacher default capacity, not an official capacity)
N_AMPHI, AMPHI_SEATS = 6, 200
N_CLASSROOMS, CLASSROOM_SEATS = 12, 40
N_LABS, PCS_PER_LAB, LIBRARY_SEATS = 3, 30, 80

CAF_LAMBDA_PEAK, CAF_LAMBDA_OFF = 2.0, 0.3
CAF_MU, CAF_SERVERS = 1 / 1.2, 3
PRINT_LAMBDA, PRINT_MU, PRINT_K = 0.4, 1 / 2.0, 10
LAB_LAMBDA, LAB_MU = 0.5, 1 / 45
SESSION_MEAN = 90

# ASSUMPTION (stochastic Petri net): mean delay before a session is requested
SESSION_REQUEST_DELAY = 30

# Markov states (one step = 30 minutes). P below is an ASSUMED default matrix,
# not estimated from observations; estimate_matrix() replaces it when survey
# paths are available. Rows = current state, columns = state 30 min later.
STATE_NAMES = {"C": "Classroom / teaching session", "L": "Library",
               "B": "Break / cafeteria area", "F": "Free-access computer lab",
               "O": "Outside the faculty"}
STATES = ["C", "L", "B", "F", "O"]
P = [[0.60, 0.10, 0.10, 0.10, 0.10],
     [0.20, 0.50, 0.10, 0.10, 0.10],
     [0.30, 0.10, 0.40, 0.10, 0.10],
     [0.40, 0.10, 0.10, 0.30, 0.10],
     [0.40, 0.10, 0.15, 0.15, 0.20]]
PI0 = [0, 0, 0, 0, 1]
