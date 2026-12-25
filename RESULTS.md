# Mathematical results and explanations

Run: `pip install numpy scipy pandas matplotlib networkx jupyter`, then `python markov_chain.py`, `python queueing_models.py`, `python petri_net.py` and the notebook (seed 2026).

## 0. To decide as a group
1. **Amphitheaters:** 4 in the subject, 6 in the dataset (`params.py` uses 6; no result below depends on it).
2. **Arrivals:** 2160 entries in the day for 1280 people. Either assume repeated entries or reduce λ(t).
3. **Real measurements:** none yet. Week 1 requires at least one per group member.
4. Added assumptions: normal law truncated (not clipped) at 60 min; mean delay of 30 min before a session request (Petri net).

## 1. Probability and statistics
- Exponential: E = 1/λ, Var = 1/λ². Poisson: E = Var = λt. Truncated normal: E ≈ 301 min, Var ≈ 7852.
- λ(t) (students/min): 15 (7:30–8:00), 3 (8:00–9:30), 4 (9:30–11:20), 3 (11:20–13:00), 5 (13:00–14:40), 1 (14:40–18:00).
- E[arrivals 7:30–9:30] = 30×15 + 90×3 = **720**.
- Expected number present: ∫λ(s)·P(stay > t−s) ds; about 1164 at 14:00 (hourly values).
- Chi-square and KS: none of the three continuous laws is rejected at 5%, nor is Poisson by chi-square. **These samples are simulated:** this validates the code, not the model.

## 2. Markov chain (C, L, B, F, O)
- P is the default matrix; `estimate_matrix()` recomputes it from a survey.
- All P_ij > 0: irreducible. P_ii > 0: aperiodic.
- π = **(0.4395, 0.1667, 0.1508, 0.1319, 0.1111)**, reached within 10⁻³ in 6 steps (3 h).
- Out of 900 students: C 395.5; L 150; **B 135.7**; F 118.75; O 100.
- Interpretation: on average the library (80 seats) and the 90 lab computers would be saturated. This contradicts Erlang B below (about 22 busy computers): the two sets of default parameters are not consistent, which the report should state.

## 3. Queues
**Cafeteria at peak, M/M/c:** λ = 2, μ = 0.8333, a = 2.4.
π₀ = [Σₙ₍<c₎ aⁿ/n! + a^c/(c!(1−ρ))]⁻¹; P(wait) = π₀·a^c/(c!(1−ρ)); Lq = P(wait)·ρ/(1−ρ); Wq = Lq/λ.

| c | ρ | π₀ | P(wait) | Lq | Wq (min) | W (min) |
|---|---|---|---|---|---|---|
| 2 | 1.2 | unstable | | | | |
| 3 | 0.8 | 0.0562 | 0.647 | 2.59 | 1.29 | 2.49 |
| 4 | 0.6 | 0.0831 | 0.287 | 0.43 | 0.22 | 1.42 |

**3 counters are enough** for Wq < 2 min.

**Printing, M/M/1/10:** ρ = 0.8; πₙ = (1−ρ)ρⁿ/(1−ρ¹¹).
Rejection = **2.35%**; throughput = 0.3906/min; L = 2.97; W = **7.59 min**; Wq = 5.59 min.
Rejection is below 1% from **K = 14** jobs in the system (0.91%; K = 13 gives 1.15%).

**Free-access labs, Erlang B:** a = 0.5×45 = 22.5.

| computers | P(blocking) | utilization |
|---|---|---|
| 30 | 2.47% | 73.1% |
| 60 | 2.7·10⁻¹¹ | 37.5% |
| 90 | 5.7·10⁻²⁷ | 25.0% |

Sessions remove computers: with all 3 labs in session, no free access is possible.

**Little and operational laws:** printing L = X·W = 0.3906×7.594 = 2.97. Cafeteria U = X·S/c = 2×1.2/3 = 0.8; L = 2×2.494 = 4.99. The simulation in the notebook gives U = 0.798 and L = 4.91. The peak lasts only 2 h, so steady state is an approximation.

## 4. Petri net of one lab
Places: Comp (free computers), Used (computers in free access), Tech, Session.

| transition | Pre | Post |
|---|---|---|
| t1 start | N·Comp + Tech | Session |
| t2 end | Session | N·Comp + Tech |
| t3 entry | Comp | Used |
| t4 exit | Used | Comp |

C = Post − Pre (matrices in the notebook). The weight N means a session needs an empty lab; Comp = 0 during the session blocks free access.

**Reachability graph (N = 2):** see `reachability_base.png` and `reachability_booking.png`. For N = 30 there are 32 markings.

**P-invariants:** Comp + Used + N·Session = N; Tech + Session = 1. The net is therefore **bounded**. It is also **live**, reversible and **deadlock-free**.

**SPN → CTMC** (πQ = 0, Σπ = 1), N = 30, per lab: entries 0.5/3 per min, exit rate Used/45, session end 1/90, start 1/30.
- Base model: **0.17%** of the time in session. A session needs an empty lab, which almost never happens: **starvation**, although the net is live.
- Variant with booking (places Open and Requested, transition t0): entries close as soon as a session is requested. Request rate 1/30, start rate 1/min once the lab is empty (approximates an immediate transition). Added invariant: Open + Requested + Session = 1. Result: **47.7%** of the time in session; 7 markings for N = 2, 63 for N = 30.

The variant is an addition to the subject: present both, since the comparison justifies booking. The real timetable is deterministic, so exponential rates are an approximation.

## AI declaration
The subject requires declaring the use of AI tools: this code and these calculations were prepared with Claude. Each member must be able to explain them.
