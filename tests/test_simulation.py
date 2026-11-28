import unittest
from simulation.queue_model import run_single_simulation, minute_to_clock
from simulation.experiments import run_staffing_experiment


class SimulasiAntreanTests(unittest.TestCase):
    def test_clock_can_pass_nine(self):
        self.assertEqual(minute_to_clock(3), "08:03")
        self.assertEqual(minute_to_clock(75), "09:15")

    def test_one_hour_arrivals_all_completed(self):
        result = run_single_simulation(12, 4.0, 2, seed=42)
        self.assertEqual(result["arrivals"], 12)
        self.assertEqual(result["completed"], 12)
        self.assertEqual(len(result["detail"]), 12)

    def test_staff_identity_and_detail_fields(self):
        result = run_single_simulation(10, 5.0, 2, seed=7)
        self.assertTrue(all(row["Petugas"] in {"Petugas 1", "Petugas 2"} for row in result["detail"]))
        for key in ["Waktu kedatangan", "Mulai dilayani", "Selesai dilayani", "Waktu tunggu (menit)"]:
            self.assertIn(key, result["detail"][0])

    def test_same_seed_same_arrival_and_service_demand(self):
        one = run_single_simulation(8, 4.0, 1, seed=123)
        two = run_single_simulation(8, 4.0, 2, seed=123)
        self.assertEqual(
            [r["Waktu kedatangan"] for r in one["detail"]],
            [r["Waktu kedatangan"] for r in two["detail"]],
        )
        self.assertEqual(
            [r["Durasi pelayanan (menit)"] for r in one["detail"]],
            [r["Durasi pelayanan (menit)"] for r in two["detail"]],
        )

    def test_experiment_has_all_staff_counts_until_recommendation(self):
        result = run_staffing_experiment(10, 3.0, 100.0, 100.0, 3, 42, max_staff=5)
        self.assertEqual(result["recommended_staff"], 1)
        self.assertEqual(sorted(result["replications"]["Jumlah petugas"].unique()), [1])
        self.assertEqual(len(result["replications"]), 3)
        self.assertTrue((result["replications"]["Memenuhi target"] == "Ya").all())

    def test_90_percent_threshold(self):
        result = run_staffing_experiment(10, 3.0, 100.0, 100.0, 10, 42, max_staff=5)
        self.assertEqual(result["required_passes"], 9)
        self.assertGreaterEqual(result["summary"].iloc[-1]["Tingkat keberhasilan (%)"], 90.0)


if __name__ == "__main__":
    unittest.main()
