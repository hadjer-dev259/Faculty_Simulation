# Mathematical results and explanations

Run: `pip install numpy scipy pandas matplotlib networkx jupyter`, then `python markov_chain.py`, `python queueing_models.py`, `python petri_net.py` and the notebook (seed 2026).

## 0. Agreed group assumptions
1. **Amphitheatres:** 6 (officially named Amphi 1-6; 200 seats each is the teacher default capacity).
2. **Population and arrivals:** 1200 enrolled students. In Hadjer's SimPy model each student enters once, with no re-entry, and arrivals stop when the 1200 cap is reached. The unrestricted integral of λ(t) is 2160 entries/day, so the analytical NHPP below describes the *potential* entrance intensity before the finite-population cap, not realised unique arrivals.
3. **Cafeteria:** analytical models use continuous demand (peak λ=2/min). Hadjer's SimPy cafeteria demand is break-based, so realised requests are much fewer; the two are not directly comparable (see comparison table).
4. **Free-access labs:** loss model M/M/c/c, immediate rejection when all computers are occupied, no waiting queue.
5. **Real measurements:** none yet. Week 1 requires at least one per group member; until then distribution fitting below validates method/code on simulated samples, not campus behaviour.
6. Added assumptions: normal law truncated (not clipped) at 60 min; mean delay of 30 min before a session request (Petri net); Markov matrix P is assumed, not estimated.

## 1. Probability and statistics
- Exponential: E = 1/λ, Var = 1/λ². Poisson: E = Var = λt. Truncated normal: E ≈ 301 min, Var ≈ 7852.
- λ(t) (students/min): 15 (7:30–8:00), 3 (8:00–9:30), 4 (9:30–11:20), 3 (11:20–13:00), 5 (13:00–14:40), 1 (14:40–18:00).
- E[arrivals 7:30–9:30] = 30×15 + 90×3 = **720**.
- Expected number present: ∫λ(s)·P(stay > t−s) ds; about 1164 at 14:00 (hourly values).
- Chi-square and KS: none of the three continuous laws is rejected at 5%, nor is Poisson by chi-square. **These samples are simulated:** this validates the code, not the model.

## 2. Markov chain (C, L, B, F, O)
States, one step = 30 minutes: **C** = classroom/teaching session, **L** = library, **B** = break/cafeteria area, **F** = free-access computer lab, **O** = outside the faculty. P_ij is the probability a student in state i is in state j 30 minutes later; each row sums to 1.
- P is the assumed default matrix, not estimated from observations; `estimate_matrix()` recomputes it from a survey.
- All P_ij > 0: irreducible. P_ii > 0: aperiodic.
- π = **(0.4395, 0.1667, 0.1508, 0.1319, 0.1111)**, reached within 10⁻³ in 6 steps (3 h).
- Out of 900 students present (illustrative scale): C 395.5; L 150; **B 135.7**; F 118.75; O 100.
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

**M/M/1 explicit case (printing, infinite queue):** λ=0.4/min, μ=0.5/min, ρ=λ/μ=0.8, π₀=0.2, L=ρ/(1−ρ)=4.0 jobs, Lq=ρ²/(1−ρ)=3.2, W=1/(μ−λ)=10 min, Wq=W−1/μ=8 min. Little check: L=λW=0.4×10=4.0. A single cafeteria counter at peak would be M/M/1 with ρ=2.4, unstable. Comparing M/M/1 with M/M/1/10 below shows finite capacity cuts W from 10 to 7.59 min at the cost of 2.35% rejection.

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
Places hold tokens: **Comp** = free computers, **Used** = computers in free access, **Tech** = teacher/lab available for a scheduled session, **Session** = session in progress. A marking such as (28,2,1,0) means 28 free computers, 2 in free access, lab available, no session. Transitions fire when their input places hold enough tokens.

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


## 5. Analytical results vs Hadjer's committed SimPy results (seed 42)
Full table: `analytical_vs_simulation.csv`. Summary:
- Cafeteria Wq/utilisation are **not directly comparable**: analytical continuous peak λ=2/min vs break-based SimPy demand (70 requests/day, Wq=2.29 min, utilisation 4.7%). Little check inside SimPy output is consistent: X=70/630=0.111/min, predicted Lq=0.255 vs sampled 0.274.
- Printing served Wq is similar (analytical M/M/1/K 5.59 min vs SimPy served 5.96 min), but rejection/utilisation differ because SimPy demand is break-based (57 requests/day) not continuous 0.4/min.
- Labs: Erlang B blocking at 90 computers is negligible and SimPy recorded 0 lab rejections; SimPy lab utilisation 30.5% includes teaching use, analytical free-access utilisation is 25.0%.
- Students present: analytical unrestricted peak about 1164 vs SimPy maximum 1055 under the 1200 unique-student cap. Difference is expected from the finite-population assumption, not a formula error.
Run `python validation_checks.py` for formula/Little/NHPP/Markov checks.
