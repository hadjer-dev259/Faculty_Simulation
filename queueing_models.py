"""Analytical models: M/M/1, M/M/c, M/M/1/K, Erlang B (time unit: minute)."""
from math import factorial
import params as p


def mm1(lam, mu):
    """M/M/1: one server, infinite queue. Stable only if rho = lam/mu < 1.
    L = rho/(1-rho), Lq = rho^2/(1-rho), W = 1/(mu-lam), Wq = W - 1/mu.
    Little's law check: L = lam*W and Lq = lam*Wq."""
    rho = lam / mu
    if rho >= 1:
        return dict(c=1, rho=rho, stable=False)
    L = rho / (1 - rho)
    Lq = rho**2 / (1 - rho)
    W = 1 / (mu - lam)
    Wq = W - 1 / mu
    return dict(c=1, rho=rho, stable=True, pi0=1-rho, P_wait=rho,
                L=L, Lq=Lq, W=W, Wq=Wq, utilization=rho)


def mmc(lam, mu, c):
    a, rho = lam / mu, lam / (c * mu)
    if rho >= 1:
        return dict(c=c, rho=rho, stable=False)
    head = sum(a**n / factorial(n) for n in range(c))
    tail = a**c / factorial(c) / (1 - rho)
    pi0 = 1 / (head + tail)
    pw = tail * pi0                      # Erlang C formula
    Lq = pw * rho / (1 - rho)
    Wq = Lq / lam
    return dict(c=c, rho=rho, stable=True, pi0=pi0, P_wait=pw, Lq=Lq, Wq=Wq,
                W=Wq + 1 / mu, L=Lq + a)


def min_counters(lam, mu, target_wq):
    c = 1
    while True:
        r = mmc(lam, mu, c)
        if r["stable"] and r["Wq"] < target_wq:
            return c
        c += 1


def mm1k(lam, mu, K):
    rho = lam / mu
    w = [rho**n for n in range(K + 1)]
    pi = [x / sum(w) for x in w]
    lam_eff = lam * (1 - pi[K])
    L = sum(n * x for n, x in enumerate(pi))
    Lq = L - (1 - pi[0])
    return dict(K=K, pi=pi, P_reject=pi[K], throughput=lam_eff, utilization=1 - pi[0],
                L=L, Lq=Lq, W=L / lam_eff, Wq=Lq / lam_eff)


def min_capacity(lam, mu, max_reject=0.01):
    K = 1
    while mm1k(lam, mu, K)["P_reject"] >= max_reject:
        K += 1
    return K


def erlang_b(a, c):
    """Numerically stable recursion."""
    B = 1.0
    for n in range(1, c + 1):
        B = a * B / (n + a * B)
    return B


if __name__ == "__main__":
    print("Printing as M/M/1 (infinite queue, for comparison with M/M/1/K):")
    print(" ", mm1(p.PRINT_LAMBDA, p.PRINT_MU))
    print("Cafeteria, one counter at peak (unstable):", mm1(p.CAF_LAMBDA_PEAK, p.CAF_MU))
    print("Cafeteria, peak:")
    for c in (2, 3, 4):
        print(" ", mmc(p.CAF_LAMBDA_PEAK, p.CAF_MU, c))
    print(" min counters (Wq < 2 min):", min_counters(p.CAF_LAMBDA_PEAK, p.CAF_MU, 2))
    print("Cafeteria, off-peak:", mmc(p.CAF_LAMBDA_OFF, p.CAF_MU, p.CAF_SERVERS))
    r = mm1k(p.PRINT_LAMBDA, p.PRINT_MU, p.PRINT_K)
    print("Printing:", {k: v for k, v in r.items() if k != "pi"})
    print(" pi_n :", [round(x, 4) for x in r["pi"]])
    K = min_capacity(p.PRINT_LAMBDA, p.PRINT_MU)
    for k in (K - 1, K):
        print(f" K={k} rejection={mm1k(p.PRINT_LAMBDA, p.PRINT_MU, k)['P_reject']:.5f}")
    a = p.LAB_LAMBDA / p.LAB_MU
    for c in (30, 60, 90):
        B = erlang_b(a, c)
        print(f"Erlang B a={a} c={c} : B={B:.3e}  L={a*(1-B):.3f}  U={a*(1-B)/c:.3f}")
