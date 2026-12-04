import unittest
from ttc_recovery.fault_metrics import generate_fault_schedule, SeededExperimentConfig
from study_j import run_study_j as j


class StudyJTests(unittest.TestCase):
    def test_attempt1_variant_moves_message_faults_and_dedupes(self):
        for seed in range(100001, 100101):
            cfg = SeededExperimentConfig(seed=seed, **j.BASE)
            sched = generate_fault_schedule(cfg)
            out = j.attempt1_variant(sched)
            self.assertLessEqual(len(out), len(sched))
            keys = [(a.phase.value, a.attempt, a.kind.value) for a in out]
            self.assertEqual(len(keys), len(set(keys)))
            for a in out:
                if a.phase in j.MSG_PHASES:
                    self.assertEqual(a.attempt, 1)

    def test_run_one_is_deterministic(self):
        self.assertEqual(j.run_one(100001, "as_generated"), j.run_one(100001, "as_generated"))
        self.assertLessEqual(j.run_one(100002, "attempt1")["fired"], 4)


if __name__ == "__main__":
    unittest.main()
