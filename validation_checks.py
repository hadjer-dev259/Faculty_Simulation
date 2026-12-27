"""Validation checks for Serine's analytical models.
Run: python validation_checks.py
Checks formulas against known values and Little's law identities."""
import params as p
import queueing_models as qm


def close(a, b, tol=1e-6):
    return abs(a - b) < tol


# M/M/1 printing reference: rho=0.8, L=4, Lq=3.2, W=10, Wq=8
r = qm.mm1(p.PRINT_LAMBDA, p.PRINT_MU)
assert close(r["rho"], 0.8) and close(r["L"], 4.0) and close(r["Lq"], 3.2)
assert close(r["W"], 10.0) and close(r["Wq"], 8.0)
assert close(r["L"], p.PRINT_LAMBDA * r["W"])          # Little
assert close(r["Lq"], p.PRINT_LAMBDA * r["Wq"])        # Little
print("M/M/1 printing OK:", {k: round(v, 4) for k, v in r.items() if isinstance(v, float)})

# M/M/1 unstable when rho >= 1 (cafeteria one counter at peak)
assert qm.mm1(p.CAF_LAMBDA_PEAK, p.CAF_MU)["stable"] is False
print("M/M/1 instability check OK")

# M/M/c must reduce to M/M/1 when c=1
a, b = qm.mmc(0.4, 0.5, 1), qm.mm1(0.4, 0.5)
for k in ("rho", "L", "Lq", "W", "Wq"):
    assert close(a[k], b[k], 1e-9), k
print("M/M/c with c=1 equals M/M/1 OK")

# M/M/c cafeteria peak c=3 known values + Little
r = qm.mmc(p.CAF_LAMBDA_PEAK, p.CAF_MU, 3)
assert close(r["Wq"], 1.2944, 1e-3) and close(r["Lq"], p.CAF_LAMBDA_PEAK * r["Wq"])
print("M/M/c cafeteria OK: Wq=%.4f Lq=%.4f" % (r["Wq"], r["Lq"]))

# M/M/1/K printing: probabilities sum to 1, rejection, Little with throughput
r = qm.mm1k(p.PRINT_LAMBDA, p.PRINT_MU, p.PRINT_K)
assert close(sum(r["pi"]), 1.0) and close(r["P_reject"], 0.02349, 1e-4)
assert close(r["L"], r["throughput"] * r["W"], 1e-9)
print("M/M/1/K printing OK: rejection=%.4f W=%.4f" % (r["P_reject"], r["W"]))

# Erlang B: monotone decreasing in c, known value at c=30
vals = [qm.erlang_b(22.5, c) for c in (30, 60, 90)]
assert vals[0] > vals[1] > vals[2] and close(vals[0], 0.02472, 1e-4)
print("Erlang B OK:", ["%.3e" % v for v in vals])

# NHPP integral of entrance rates
total = sum(rate * (end - start) for start, end, rate in p.ENTRANCE)
morning = sum(rate * (min(end, 570) - start) for start, end, rate in p.ENTRANCE if start < 570)
assert total == 2160 and morning == 720
print("NHPP integrals OK: day=2160, 07:30-09:30=720 (before 1200 cap)")

# Markov matrix rows sum to 1
assert all(close(sum(row), 1.0) for row in p.P)
print("Markov P rows sum to 1 OK")
print("ALL VALIDATION CHECKS PASSED")
