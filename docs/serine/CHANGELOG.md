# Change log — Serine corrected integrated work (base 794ae01)
Integrated on main (commit 670181f); Hadjer and Chourouk files not modified.
- queueing_models.py: added explicit mm1() with rho, pi0, L, Lq, W, Wq, utilisation and instability case; main prints printing M/M/1 and unstable one-counter cafeteria. Existing mmc/mm1k/erlang_b formulas verified unchanged.
- params.py: 6 amphitheatres agreed assumption; STATE_NAMES definitions; Markov P labelled assumed not estimated.
- markov_chain.py / petri_net.py: state/place/transition/token meanings documented in docstrings; logic unchanged.
- RESULTS.md: stale "to decide" replaced by agreed assumptions (6 amphitheatres, 1200 unique, one entry no re-entry, break-based cafeteria, loss labs); Markov states defined; explicit M/M/1 case; Petri token meaning; new section 5 analytical vs Hadjer SimPy comparison.
- stochastic_model.ipynb: repeated-entries text replaced by agreed cap assumption; Markov state definitions; new M/M/1 + Little comparison cells; re-executed clean, 25 cells, 0 errors.
- analytical_vs_simulation.csv (new): comparison table with comparability flags and explanations.
- validation_checks.py (new): formula, Little, NHPP integral, Markov row-sum checks.
- requirements.txt: added networkx (imported by markov_chain.py and petri_net.py but missing). Shared file — group should review before integrating.
