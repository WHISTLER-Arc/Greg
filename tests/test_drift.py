"""What wear does to Greg's dials.

Nobody writes a second set of worn-down lines. Wear moves the numbers he
already has, so the same pools produce a quicker, less polite animal. These are
the pure functions from const.py, which is why they run here with no Home
Assistant.

Two properties matter more than any single figure. At zero wear nothing may
move at all, or an install that has just updated would behave differently for
no reason anybody could point at. And the ladder has to stay climbable at every
wear in between, because a crossed pair makes him skip a mood silently.
"""
import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "greg_const", ROOT / "custom_components" / "greg" / "const.py"
)
const = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(const)

DEFAULTS = (
    const.DEFAULT_SOFT_THRESHOLD,
    const.DEFAULT_MEDIUM_THRESHOLD,
    const.DEFAULT_CHAOS_THRESHOLD,
)
HUNDREDTHS = [n / 100 for n in range(101)]


class FreshGregIsUntouched(unittest.TestCase):
    """Zero wear must be exactly the configured value, not merely close."""

    def test_thresholds(self):
        for ladder in [DEFAULTS, (1, 5, 12), (2, 4, 9), (1, 2, 3)]:
            self.assertEqual(
                const.drift_thresholds(*ladder, 0.0),
                const.normalise_thresholds(*ladder),
            )

    def test_opener_chance(self):
        self.assertEqual(const.drift_chance(const.OPENER_CHANCE, 0.0), const.OPENER_CHANCE)

    def test_timings(self):
        for key, value in (
            (const.CONF_EXISTENTIAL_INTERVAL, 42),
            (const.CONF_SILENCE_TIMEOUT, 20),
            (const.CONF_RESET_DELAY, 8),
        ):
            self.assertEqual(const.drift_timing(key, value, 0.0), value)


class TheCeiling(unittest.TestCase):
    """The figures signed off on: 1/2/4, 15%, 29m, 14s."""

    def test_default_ladder_lands_on_one_two_four(self):
        self.assertEqual(const.drift_thresholds(*DEFAULTS, 1.0), (1, 2, 4))

    def test_opener_chance_halves(self):
        self.assertAlmostEqual(const.drift_chance(const.OPENER_CHANCE, 1.0), 0.15)

    def test_timings(self):
        self.assertEqual(const.drift_timing(const.CONF_EXISTENTIAL_INTERVAL, 42, 1.0), 29)
        self.assertEqual(const.drift_timing(const.CONF_SILENCE_TIMEOUT, 20, 1.0), 14)


class ItRespectsYourNumbers(unittest.TestCase):
    def test_a_wide_ladder_drifts_proportionally(self):
        """Somebody who set chaos to 12 gets 8, not whatever the default gives."""
        self.assertEqual(const.drift_thresholds(1, 5, 12, 1.0), (1, 3, 8))

    def test_an_already_tight_ladder_stays_climbable(self):
        soft, medium, chaos = const.drift_thresholds(1, 2, 3, 1.0)
        self.assertLess(soft, medium)
        self.assertLess(medium, chaos)

    def test_soft_never_drops_below_one(self):
        for wear in HUNDREDTHS:
            for ladder in [DEFAULTS, (1, 2, 3), (1, 5, 12), (3, 6, 9)]:
                self.assertGreaterEqual(const.drift_thresholds(*ladder, wear)[0], 1)


class NothingBreaksInBetween(unittest.TestCase):
    def test_the_ladder_stays_strictly_ordered_at_every_wear(self):
        for wear in HUNDREDTHS:
            for ladder in [DEFAULTS, (1, 2, 3), (1, 5, 12), (2, 4, 9), (3, 6, 9)]:
                soft, medium, chaos = const.drift_thresholds(*ladder, wear)
                self.assertLess(soft, medium, f"{ladder} at {wear}")
                self.assertLess(medium, chaos, f"{ladder} at {wear}")

    def test_nothing_ever_rises_with_wear(self):
        last = const.drift_thresholds(*DEFAULTS, 0.0)
        for wear in HUNDREDTHS:
            now = const.drift_thresholds(*DEFAULTS, wear)
            for a, b in zip(now, last):
                self.assertLessEqual(a, b)
            last = now

    def test_timings_stay_inside_their_limits(self):
        for key, (low, high, _) in const.TIMING_LIMITS.items():
            for wear in HUNDREDTHS:
                for value in (low, high, (low + high) // 2):
                    got = const.drift_timing(key, value, wear)
                    self.assertGreaterEqual(got, low)
                    self.assertLessEqual(got, high)

    def test_opener_chance_stays_a_probability(self):
        for wear in HUNDREDTHS:
            got = const.drift_chance(const.OPENER_CHANCE, wear)
            self.assertGreaterEqual(got, 0.0)
            self.assertLessEqual(got, 1.0)


class JunkReadsAsFresh(unittest.TestCase):
    """Wear arrives from a stored file and from a service any automation can call."""

    def test_bad_wear_values_change_nothing(self):
        for bad in (None, "", "lots", float("nan"), [], {}):
            try:
                got = const.drift_thresholds(*DEFAULTS, bad)
            except (TypeError, ValueError):
                self.fail(f"drift_thresholds raised on {bad!r}")
            self.assertEqual(got, const.normalise_thresholds(*DEFAULTS))

    def test_wear_outside_zero_to_one_is_clamped(self):
        self.assertEqual(
            const.drift_thresholds(*DEFAULTS, 5.0), const.drift_thresholds(*DEFAULTS, 1.0)
        )
        self.assertEqual(
            const.drift_thresholds(*DEFAULTS, -3.0), const.drift_thresholds(*DEFAULTS, 0.0)
        )


class WhatItActuallyFeelsLike(unittest.TestCase):
    """The claim in the mockup, checked rather than asserted."""

    def test_the_fourth_tap_changes_mood(self):
        fresh = const.drift_thresholds(*DEFAULTS, 0.0)
        worn = const.drift_thresholds(*DEFAULTS, 1.0)

        def band(taps, ladder):
            soft, medium, chaos = ladder
            if taps >= chaos:
                return "chaos"
            if taps >= medium:
                return "medium"
            return "soft" if taps >= soft else "none"

        self.assertEqual(band(4, fresh), "medium")
        self.assertEqual(band(4, worn), "chaos")
        # And he still has somewhere to go on the first tap either way.
        self.assertEqual(band(1, fresh), "soft")
        self.assertEqual(band(1, worn), "soft")


if __name__ == "__main__":
    unittest.main()
