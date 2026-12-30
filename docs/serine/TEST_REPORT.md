# Test report — actually executed
Environment: Python 3.12, local target libs networkx 3.7, nbconvert 7.18, upgraded matplotlib/pandas/scipy for notebook compatibility.
- python3 validation_checks.py -> ALL VALIDATION CHECKS PASSED (M/M/1 rho .8 L4 Lq3.2 W10 Wq8; M/M/c c=1 equals M/M/1; cafeteria Wq1.2944; M/M/1/K rejection .0235 W7.5942; Erlang B 2.472e-02/2.749e-11/5.661e-27; NHPP 2160/720; Markov rows sum 1).
- python3 queueing_models.py -> success, values above.
- python3 markov_chain.py -> irreducible True, period 1, stationary C.4395 L.1667 B.1508 F.1319 O.1111; transition_graph.png regenerated.
- python3 petri_net.py -> base N=30 32 markings live reversible deadlock-free session 0.1657%; booking 63 markings session 47.6917%; reachability figures regenerated.
- Notebook: nbconvert --execute --inplace, clean kernel, 25 cells, execution counts 1-13, 0 errors. Earlier attempts failed from stale kernel spec and local matplotlib/IPython/numpy version conflicts; fixed locally, not notebook errors.
Not tested: Hadjer simulation rerun, Chourouk files, fresh-clone integration (integrated work only).
