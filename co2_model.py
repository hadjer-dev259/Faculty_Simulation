
import numpy as np

# CO2 model parameters
n = 40              # Number of students
G = 0.018           # CO2 production per student (m3/h)
V = 200             # Classroom volume (m3)
C_out = 420         # Outdoor CO2 concentration (ppm)
C0 = 420            # Initial CO2 concentration (ppm)
Q = 1500            # Ventilation rate (m3/h)
T = 1.5             # Session duration (hours)


# Differential equation
def co2_rate(C, n, G, V, Q, C_out):
    return (n * G * 1e6 / V) - (Q / V) * (C - C_out)


# Euler Method
def euler_method(n, G, V, Q, C_out, C0, T, dt):
    times = np.arange(0, T + dt, dt)
    concentrations = [C0]

    for i in range(len(times) - 1):
        C = concentrations[-1]
        C_next = C + dt * co2_rate(C, n, G, V, Q, C_out)
        concentrations.append(C_next)

    return times[:len(concentrations)], np.array(concentrations)


# Runge-Kutta 4 Method
def rk4_method(n, G, V, Q, C_out, C0, T, dt):
    times = np.arange(0, T + dt, dt)
    concentrations = [C0]

    for i in range(len(times) - 1):
        C = concentrations[-1]

        k1 = co2_rate(C, n, G, V, Q, C_out)
        k2 = co2_rate(C + dt*k1/2, n, G, V, Q, C_out)
        k3 = co2_rate(C + dt*k2/2, n, G, V, Q, C_out)
        k4 = co2_rate(C + dt*k3, n, G, V, Q, C_out)

        C_next = C + (dt/6)*(k1 + 2*k2 + 2*k3 + k4)
        concentrations.append(C_next)

    return times[:len(concentrations)], np.array(concentrations)


# Exact Solution
def exact_solution(t, n, G, V, Q, C_out, C0):
    C_ss = C_out + (n * G * 1e6) / Q

    return C_ss + (C0 - C_ss) * np.exp(-Q * t / V)


print("CO2 model functions created successfully!")
