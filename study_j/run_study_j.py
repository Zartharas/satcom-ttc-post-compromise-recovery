"""Study J (EXPLORATORY, post hoc, same-author, AI-implemented, not pre-registered).

Conditioned fault population with bootstrap intervals. Adds files only; nothing under
src/, tests/, results/, paper/, study_e/, study_f/ or study_g/ is edited. Reuses the Part I
generator and runner unchanged. Run from the repository root:
  PYTHONPATH=src:. python3 -m study_j.run_study_j --out OUT
"""
from __future__ import annotations
import argparse, json, random, hashlib
from collections import Counter
from dataclasses import replace
from pathlib import Path

from ttc_recovery.fault_metrics import (
    ExperimentPhase, FaultKind, SeededExperimentConfig, generate_fault_schedule,
    run_seeded_experiment,
)

SEED_START, N_SEEDS = 100001, 1000          # fresh seed range; overlap with Study C's seeds not checked
BOOT_B, BOOT_SEED = 10000, 20261204
MSG_PHASES = {ExperimentPhase.PREPARE, ExperimentPhase.RESPONSE,
              ExperimentPhase.COMMIT, ExperimentPhase.CONFIRM}
BASE = dict(ground_epoch=2, spacecraft_epoch=1, authority_epoch_floor=0, max_transmissions=3,
            candidate_lifetime_contacts=3, max_faults=4, compromise_active_keys=True)


def attempt1_variant(schedule):
    """Move every attempt-bearing fault to attempt 1 (reachable by construction); dedupe."""
    seen, out = set(), []
    for a in schedule:
        a2 = replace(a, attempt=1) if a.phase in MSG_PHASES else a
        key = (a2.phase.value, a2.attempt, a2.kind.value)
        if key not in seen:
            seen.add(key); out.append(a2)
    return out


def run_one(seed, variant):
    cfg = SeededExperimentConfig(seed=seed, **BASE)
    sched = generate_fault_schedule(cfg)
    if variant == "attempt1":
        sched = attempt1_variant(sched)
    res = run_seeded_experiment(cfg, schedule=sched)
    fired = sum(1 for e in res.event_log if e.get("event") == "phase07_fault_applied")
    m = res.metrics
    return dict(seed=seed, variant=variant, scheduled=len(sched), fired=fired,
                outcome=m.outcome, alignment=m.alignment, security=m.security_state,
                availability=m.availability_state, verified=bool(m.verification_complete),
                command_accepted=bool(m.command_accepted), telemetry=bool(m.telemetry_complete))


def boot_ci(flags, rng):
    n = len(flags)
    if n == 0: return (float("nan"),) * 3
    p = sum(flags) / n
    stats = sorted(sum(flags[rng.randrange(n)] for _ in range(n)) / n for _ in range(BOOT_B))
    return p, stats[int(0.025 * BOOT_B)], stats[int(0.975 * BOOT_B) - 1]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--seeds", type=int, default=N_SEEDS)
    a = ap.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    rows = [run_one(s, v) for v in ("as_generated", "attempt1")
            for s in range(SEED_START, SEED_START + a.seeds)]
    (a.out / "study_j_rows.json").write_text(json.dumps(rows, indent=1, sort_keys=True))
    rng = random.Random(BOOT_SEED); summary = {}
    for v in ("as_generated", "attempt1"):
        R = [r for r in rows if r["variant"] == v]
        pops = {"all": R, "with_faults": [r for r in R if r["scheduled"] > 0],
                "all_scheduled_fired": [r for r in R if r["scheduled"] > 0 and r["fired"] >= r["scheduled"]]}
        s = {}
        for name, P in pops.items():
            outs = sorted({r["outcome"] for r in P})
            s[name] = dict(n=len(P),
                scheduled_faults=sum(r["scheduled"] for r in P), fired_faults=sum(r["fired"] for r in P),
                outcome_counts=dict(Counter(r["outcome"] for r in P)),
                outcome_ci={o: dict(zip(("p", "lo", "hi"), boot_ci([r["outcome"] == o for r in P], rng))) for o in outs},
                verified_ci=dict(zip(("p", "lo", "hi"), boot_ci([r["verified"] for r in P], rng))),
                aligned_but_unverified=sum(1 for r in P if r["alignment"].startswith("SYNC") and not r["verified"]))
        summary[v] = s
    summary["meta"] = dict(seed_start=SEED_START, n_seeds=a.seeds, boot_b=BOOT_B, boot_seed=BOOT_SEED,
        base=BASE, rows_sha256=hashlib.sha256((a.out / "study_j_rows.json").read_bytes()).hexdigest())
    (a.out / "study_j_summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True))
    print(json.dumps({v: {k: (x["n"], x["fired_faults"], x["scheduled_faults"]) for k, x in summary[v].items()}
                      for v in ("as_generated", "attempt1")}, indent=1))

if __name__ == "__main__":
    main()
