# Study J results (EXPLORATORY, post hoc, same-author, AI-implemented, not pre-registered)

Protocol-in-code: study_j/run_study_j.py (1,000 seeds, 100001-101000, fresh range; overlap with
Study C seeds not checked). Part I generator and runner unchanged; base parameters from
experiments/configs/paper-final-experiment.json (max_faults 4, max_transmissions 3, candidate
lifetime 3, compromised active keys). Bootstrap: 10,000 resamples, seed 20261204, percentile 95%.
Two variants: as generated, and attempt1 (every message-phase fault moved to attempt 1, then
de-duplicated). Rerun gives a byte-identical summary. rows sha256
cf3d8dc9dcd6a0714e9c24e196b18cff0602398f6026466c93d4e9ad7e9b1f01 (study_j/out/study_j_rows.json, committed with the summary).

Fired / scheduled faults: as generated 835 / 2000 (41.8%); attempt1 1745 / 1948 (89.6%).

Runs with at least one scheduled fault (n = 794 each), outcome proportion (95% CI):
- as generated: SUCCESS 70.2% (66.9-73.2); INDETERMINATE 18.4% (15.7-21.2); EXPIRED 7.4% (5.7-9.3); SECURE_DEGRADED 4.0% (2.8-5.4)
- attempt1: SUCCESS 56.2% (52.6-59.7); EXPIRED 17.9% (15.2-20.7); INDETERMINATE 15.1% (12.6-17.6); SECURE_DEGRADED 10.8% (8.7-13.0)
Endpoints SYNC but verification incomplete: 146 of 1,000 (as generated), 120 of 1,000 (attempt1); counts only.

Limits: the subset where every scheduled fault fired conditions on a post-treatment variable and
is descriptive only. The attempt1 variant changes the fault-timing distribution. Code outcome
labels differ from the paper's names; map them before citing. Synthetic, software-only; no
claim about real links, CCSDS conformance, or cryptographic security.
