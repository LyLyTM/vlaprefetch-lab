import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vlaprefetch_lab import (
    LATENCY_FAST,
    LATENCY_SLOW,
    deadline_flip_census,
    lookahead_accuracy,
    lookahead_to_hide,
    makespan,
    max_lookahead_above,
    mcnemar_chi2_bounds,
    on_time_gain,
    rounding_inversion,
    transfer_penalties,
    transfer_sign_test,
    wilson_interval,
)


class TestOnTimeGain(unittest.TestCase):
    def test_points(self):
        self.assertEqual(on_time_gain()["points"], Fraction(34, 5))

    def test_ratio(self):
        self.assertEqual(on_time_gain()["ratio"], Fraction(97, 29))

    def test_odds_ratio(self):
        self.assertEqual(on_time_gain()["odds_ratio"],
                         Fraction(97 * 971, 903 * 29))

    def test_headroom_closed(self):
        self.assertEqual(on_time_gain()["headroom_closed"], Fraction(68, 971))

    def test_still_late(self):
        self.assertEqual(on_time_gain()["still_late"], Fraction(903, 1000))

    def test_episodes_per_extra(self):
        self.assertEqual(on_time_gain()["episodes_per_extra_on_time"],
                         Fraction(250, 17))


class TestRoundingInversion(unittest.TestCase):
    def test_smallest_denominator(self):
        compatible = rounding_inversion(500)
        self.assertEqual(compatible[0], (103, [3], [10]))

    def test_count_up_to_500(self):
        self.assertEqual(len(rounding_inversion(500)), 41)

    def test_no_small_denominator(self):
        self.assertEqual(rounding_inversion(102), [])


class TestMakespan(unittest.TestCase):
    def test_wait_serial(self):
        self.assertEqual(makespan(5, LATENCY_SLOW, Fraction(5), False),
                         Fraction(113))

    def test_pipeline_slow_planner_exec_bound(self):
        # e=20 > L=17.6: only the first latency is exposed.
        self.assertEqual(makespan(5, LATENCY_SLOW, Fraction(20), True),
                         LATENCY_SLOW + 100)

    def test_pipeline_slow_planner_latency_bound(self):
        # e=1 << L: planner is the bottleneck, makespan = 5L + e.
        self.assertEqual(makespan(5, LATENCY_SLOW, Fraction(1), True),
                         5 * LATENCY_SLOW + 1)

    def test_pipeline_fast_planner(self):
        self.assertEqual(makespan(5, LATENCY_FAST, Fraction(5), True),
                         LATENCY_FAST + 25)

    def test_prefetch_never_worse(self):
        for latency in (LATENCY_FAST, LATENCY_SLOW):
            for ei in range(1, 41):
                e = Fraction(ei, 2)
                self.assertLessEqual(makespan(5, latency, e, True),
                                     makespan(5, latency, e, False))


class TestDeadlineCensus(unittest.TestCase):
    def test_slow_planner_census(self):
        census = deadline_flip_census(LATENCY_SLOW)
        self.assertEqual(census, {"flips": 330, "both": 500,
                                  "neither": 730, "total": 1560})

    def test_fast_planner_census(self):
        census = deadline_flip_census(LATENCY_FAST)
        self.assertEqual(census, {"flips": 39, "both": 1160,
                                  "neither": 361, "total": 1560})

    def test_slow_flips_more_than_fast(self):
        slow = deadline_flip_census(LATENCY_SLOW)["flips"]
        fast = deadline_flip_census(LATENCY_FAST)["flips"]
        self.assertGreater(slow, 8 * fast)


class TestLookahead(unittest.TestCase):
    def test_hide_slow_latency(self):
        self.assertEqual(lookahead_to_hide(LATENCY_SLOW, Fraction(1)), 18)
        self.assertEqual(lookahead_to_hide(LATENCY_SLOW, Fraction(2)), 9)
        self.assertEqual(lookahead_to_hide(LATENCY_SLOW, Fraction(5)), 4)
        self.assertEqual(lookahead_to_hide(LATENCY_SLOW, Fraction(10)), 2)

    def test_hide_fast_latency(self):
        self.assertEqual(lookahead_to_hide(LATENCY_FAST, Fraction(2)), 1)
        self.assertEqual(lookahead_to_hide(LATENCY_FAST, Fraction(1)), 2)

    def test_accuracy_decay(self):
        self.assertEqual(lookahead_accuracy(Fraction(9, 10), 6),
                         Fraction(531441, 1000000))

    def test_max_lookahead_above_half(self):
        self.assertEqual(max_lookahead_above(Fraction(9, 10)), 6)
        self.assertEqual(max_lookahead_above(Fraction(19, 20)), 13)
        self.assertEqual(max_lookahead_above(Fraction(4, 5)), 3)


class TestTransfers(unittest.TestCase):
    def test_sign_test_tail(self):
        self.assertEqual(transfer_sign_test(), Fraction(247, 65536))

    def test_wilson_15_of_18(self):
        lo, hi = wilson_interval(15, 18)
        self.assertAlmostEqual(lo, 0.6078, places=3)
        self.assertAlmostEqual(hi, 0.9416, places=3)

    def test_penalties(self):
        penalties = transfer_penalties()
        self.assertEqual(penalties["latency_over_deadline"], Fraction(19, 6))
        self.assertEqual(penalties["latency_minus_deadline"], 26)
        self.assertEqual(penalties["deadline_over_selector_edge"], Fraction(2))
        self.assertEqual(penalties["behind_share"], Fraction(5, 6))


class TestMcNemarBounds(unittest.TestCase):
    def test_bounds_n1000(self):
        lo, hi = mcnemar_chi2_bounds(1000)
        self.assertEqual(hi, Fraction(68))
        self.assertAlmostEqual(float(lo), 36.698, places=3)

    def test_bounds_scale_with_n(self):
        lo100, hi100 = mcnemar_chi2_bounds(100)
        self.assertEqual(hi100, Fraction(34, 5))
        self.assertLess(float(lo100), 3.841)  # not significant at n=100


if __name__ == "__main__":
    unittest.main()
