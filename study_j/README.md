# study_j (EXPLORATORY, post hoc, same-author, AI-implemented, not pre-registered)
Conditioned fault population with bootstrap intervals, answering the Study C reachability
limit (77 of 191 scheduled faults fire). Adds files only; nothing under src/, tests/,
results/, paper/, study_e/, study_f/ or study_g/ is edited. Reuses the Part I generator and
runner unchanged. Results: docs/study_j/STUDY_J_RESULTS.md.

Run: `PYTHONPATH=src:. python3 -m study_j.run_study_j --out OUT`
Tests: `PYTHONPATH=src:. python3 -m unittest discover -s study_j/tests -p 'test_*.py' -t .`
