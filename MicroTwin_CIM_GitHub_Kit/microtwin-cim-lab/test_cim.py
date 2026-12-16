import unittest
import numpy as np

from cim import HEIGHTS, SEEDS, adc, aggregate, calibrate, partials, relative_error, sweep, workload


class ModelTests(unittest.TestCase):
    def test_small_hand_calculation(self):
        x = np.array([[2., -1., 1.]])
        w = np.array([[1., 0.], [0., 2.], [1., 2.]])
        z = partials(x, w, 2)
        np.testing.assert_array_equal(z, [[[2., -2.]], [[1., 2.]]])
        np.testing.assert_array_equal(adc(z, 3, 3).sum(axis=0), [[3., 0.]])

    def test_ideal_reassembly(self):
        d = workload(4, 0)
        np.testing.assert_allclose(d["written"], d["w"], atol=1e-14)
        for height in (*HEIGHTS, 103):
            z = partials(d["test"], d["written"], height)
            self.assertLess(relative_error(z.sum(axis=0), d["test"] @ d["w"]), 1e-10)

    def test_programmed_array(self):
        clean = workload(12, 0)
        noisy = workload(12, 0.05)
        for k in ["cal", "w", "test"]:
            np.testing.assert_array_equal(clean[k], noisy[k])
        self.assertFalse(np.shares_memory(noisy["cal"], noisy["test"]))
        self.assertFalse(np.array_equal(noisy["cal"], noisy["test"][:128]))
        for k in ["gp", "gn"]:
            self.assertTrue(np.all((0 <= noisy[k]) & (noisy[k] <= 1)))
        np.testing.assert_array_equal(workload(12, 0.05)["written"], noisy["written"])

    def test_adc_saturates_and_rounds(self):
        z = np.array([-9., -1.6, -1.1, 0., 0.8, 2.1, 10.])
        np.testing.assert_array_equal(adc(z, 3, 3), [-3, -2, -1, 0, 1, 2, 3])
        np.testing.assert_array_equal(adc(z, 5, 2), -adc(-z, 5, 2))
        self.assertEqual(np.unique(adc(np.linspace(-9, 9, 1000), 4, 2)).size, 15)

    def test_calibration_only(self):
        d = workload(33, 0.02)
        bound = calibrate(d["cal"], d["written"], 128)
        d["test"] *= 100
        self.assertEqual(bound, calibrate(d["cal"], d["written"], 128))

    def test_matched_policies_and_read_counts(self):
        rows = list(sweep(11, 0.02))
        self.assertEqual(len(rows), 18)
        base = rows[0]["bound"]
        for r in rows:
            self.assertEqual(r["reads_per_output"], 256 // r["rows"])
            if r["policy"] == "reuse64" or r["rows"] == 64:
                self.assertEqual(r["bound"], base)
        for a, b in zip(rows[:3], rows[3:6]):
            self.assertEqual(a["error_pct"], b["error_pct"])

    def test_independent_per_vector_path(self):
        d = workload(11, 0.02)
        m = (d["gp"] - d["gn"]) / 0.8
        cal = np.vstack([v[:128] @ m[:128] for v in d["cal"]] +
                        [v[128:] @ m[128:] for v in d["cal"]])
        limit = np.quantile(abs(cal), 0.999)
        out = np.zeros((len(d["test"]), 64))
        for i, v in enumerate(d["test"]):
            for j in [0, 128]:
                step = limit / 31
                out[i] += np.clip(np.rint((v[j:j+128] @ m[j:j+128]) / step), -31, 31) * step
        ref = d["test"] @ d["w"]
        err = 100 * np.sqrt(np.sum((ref - out)**2)/np.sum(ref**2))
        row = next(r for r in sweep(11, .02)
                   if (r["rows"], r["bits"], r["policy"]) == (128, 6, "retune"))
        self.assertAlmostEqual(row["error_pct"], err, places=9)

    def test_summary_counts(self):
        runs = [r for s in SEEDS for r in sweep(s, .02)]
        stats = list(aggregate(runs))
        self.assertEqual(len(stats), 18)
        self.assertTrue(all(x["n_seeds"] == len(SEEDS) for x in stats))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            adc(np.array([1]), 1, 1)
        with self.assertRaises(ValueError):
            relative_error(np.ones(2), np.zeros(2))


if __name__ == "__main__":
    unittest.main()
