"""What Greg remembers, and how worn it makes him.

The arithmetic lives in const.py precisely so it can be tested here, on a bare
runner with no Home Assistant. memory.py is the thin half: a Store, a debounce
and the mood clock, none of which can be exercised without a running instance.

The case worth caring about is the one a timer gets wrong. Home Assistant is
off at midnight more often than anyone admits, and a day count driven by a
midnight callback drifts away from the calendar the first time it happens and
never comes back.
"""
import datetime
import importlib.util
import pathlib
import random
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "greg_const", ROOT / "custom_components" / "greg" / "const.py"
)
const = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(const)


def day(text):
    return datetime.date.fromisoformat(text)


def disturb(rec, date, times=1):
    for _ in range(times):
        const.record_disturbance(rec, date.isoformat(), date.weekday())
    return rec


class DateArithmetic(unittest.TestCase):
    """_days_between is the whole basis of the rollover, so it gets its own."""

    def test_matches_the_calendar(self):
        random.seed(11)
        epoch = datetime.date(1970, 1, 1)
        for _ in range(2000):
            a = epoch + datetime.timedelta(days=random.randrange(0, 40000))
            b = epoch + datetime.timedelta(days=random.randrange(0, 40000))
            self.assertEqual(
                (b - a).days, const._days_between(a.isoformat(), b.isoformat())
            )

    def test_spans_a_leap_day(self):
        self.assertEqual(const._days_between("2024-02-28", "2024-03-01"), 2)
        self.assertEqual(const._days_between("2023-02-28", "2023-03-01"), 1)

    def test_rubbish_dates_do_not_raise(self):
        self.assertEqual(const._days_between("", "2026-01-01"), 0)
        self.assertEqual(const._days_between("not a date", "2026-01-01"), 0)
        self.assertEqual(const._days_between("2026-01-01", None), 0)


class Rollover(unittest.TestCase):
    def test_a_fresh_record_has_lived_one_day(self):
        rec = const.empty_memory("2026-08-14")
        self.assertEqual(rec["days_observed"], 1)
        self.assertEqual(rec["disturbances"], 0)

    def test_days_observed_follows_the_calendar_not_the_uptime(self):
        """The point of the whole thing: downtime must not lose days."""
        start = day("2026-08-14")
        rec = const.empty_memory(start.isoformat())
        disturb(rec, start)
        # Home Assistant off for a fortnight, then one tap.
        later = start + datetime.timedelta(days=14)
        disturb(rec, later)
        self.assertEqual(rec["days_observed"], 15)

    def test_today_resets_on_a_new_day(self):
        start = day("2026-08-14")
        rec = const.empty_memory(start.isoformat())
        disturb(rec, start, 5)
        self.assertEqual(rec["today"], 5)
        disturb(rec, start + datetime.timedelta(days=1))
        self.assertEqual(rec["today"], 1)

    def test_longest_silence_counts_empty_days_only(self):
        start = day("2026-08-14")
        rec = const.empty_memory(start.isoformat())
        disturb(rec, start)
        # Consecutive days is a gap of nothing, not of one.
        disturb(rec, start + datetime.timedelta(days=1))
        self.assertEqual(rec["longest_silence_days"], 0)
        # Away Thursday to Sunday, back Monday: four empty days.
        disturb(rec, start + datetime.timedelta(days=6))
        self.assertEqual(rec["longest_silence_days"], 4)
        # A shorter later gap must not overwrite the record.
        disturb(rec, start + datetime.timedelta(days=8))
        self.assertEqual(rec["longest_silence_days"], 4)

    def test_a_clock_going_backwards_does_not_invent_history(self):
        rec = const.empty_memory("2026-08-14")
        disturb(rec, day("2026-08-14"))
        before = rec["days_observed"]
        disturb(rec, day("2026-08-01"))
        self.assertEqual(rec["days_observed"], before)
        self.assertGreaterEqual(rec["longest_silence_days"], 0)


class Tallies(unittest.TestCase):
    def test_busiest_day_is_the_busiest(self):
        start = day("2026-08-14")
        rec = const.empty_memory(start.isoformat())
        disturb(rec, start, 3)
        disturb(rec, start + datetime.timedelta(days=1), 9)
        disturb(rec, start + datetime.timedelta(days=2), 4)
        self.assertEqual(rec["busiest"]["count"], 9)
        self.assertEqual(rec["busiest"]["date"], "2026-08-15")

    def test_weekdays_land_in_the_right_bucket(self):
        monday = day("2026-08-17")
        rec = const.empty_memory(monday.isoformat())
        disturb(rec, monday, 2)
        disturb(rec, monday + datetime.timedelta(days=5), 7)  # Saturday
        self.assertEqual(rec["by_weekday"][0], 2)
        self.assertEqual(rec["by_weekday"][5], 7)
        self.assertEqual(sum(rec["by_weekday"]), rec["disturbances"])

    def test_lines_are_tallied_by_their_own_text(self):
        rec = const.empty_memory("2026-08-14")
        const.record_said(rec, "I felt that.")
        const.record_said(rec, "I felt that.")
        const.record_said(rec, "Oh. Just the one?")
        self.assertEqual(rec["said"]["I felt that."], 2)
        self.assertEqual(rec["said"]["Oh. Just the one?"], 1)

    def test_reordering_a_pool_cannot_move_a_tally(self):
        """Why the text is the key rather than the position.

        Nothing here touches an index, which is the point: there is no index to
        go stale.
        """
        rec = const.empty_memory("2026-08-14")
        pool = ["first", "second", "third"]
        const.record_said(rec, pool[2])
        pool.insert(0, "a new line written later")
        self.assertEqual(rec["said"]["third"], 1)
        self.assertNotIn(pool[0], rec["said"])

    def test_blank_lines_are_not_tallied(self):
        rec = const.empty_memory("2026-08-14")
        const.record_said(rec, "")
        const.record_said(rec, "   ")
        const.record_said(rec, None)
        self.assertEqual(rec["said"], {})

    def test_the_tally_is_capped(self):
        rec = const.empty_memory("2026-08-14")
        for i in range(const.MEMORY_SAID_MAX + 50):
            const.record_said(rec, f"line {i}")
        self.assertEqual(len(rec["said"]), const.MEMORY_SAID_MAX)
        # An already-known line still counts after the cap is reached.
        const.record_said(rec, "line 0")
        self.assertEqual(rec["said"]["line 0"], 2)

    def test_mood_time_only_accepts_real_moods(self):
        rec = const.empty_memory("2026-08-14")
        const.record_mood_time(rec, "annoyed", 90.7)
        const.record_mood_time(rec, "annoyed", 10)
        const.record_mood_time(rec, "smug", 500)
        const.record_mood_time(rec, "annoyed", -5)
        self.assertEqual(rec["mood_seconds"]["annoyed"], 100)
        self.assertNotIn("smug", rec["mood_seconds"])


class Wear(unittest.TestCase):
    def test_a_fresh_greg_is_not_worn(self):
        self.assertEqual(const.compute_wear(0, 1), 0.0)

    def test_wear_needs_both_time_and_traffic(self):
        frantic_fortnight = const.compute_wear(14 * 40, 14)
        quiet_year = const.compute_wear(365, 365)
        self.assertLess(frantic_fortnight, 0.1)
        self.assertLess(quiet_year, 0.2)

    def test_a_busy_year_reaches_the_ceiling(self):
        self.assertEqual(const.compute_wear(365 * 20, 365), 1.0)

    def test_it_never_exceeds_one(self):
        self.assertEqual(const.compute_wear(10_000_000, 4000), 1.0)

    def test_it_rises_with_use_and_never_falls(self):
        last = -1.0
        for days in range(1, 800, 7):
            w = const.compute_wear(days * 20, days)
            self.assertGreaterEqual(w, last)
            last = w

    def test_it_survives_nonsense(self):
        self.assertEqual(const.compute_wear(0, 0), 0.0)
        self.assertEqual(const.compute_wear(None, None), 0.0)
        self.assertEqual(const.compute_wear(-5, 10), 0.0)


class AWholeHistory(unittest.TestCase):
    """Four months of a real-ish household, checked against the calendar."""

    def test_the_figures_agree_with_what_happened(self):
        random.seed(7)
        start, end = day("2026-08-14"), day("2026-12-16")
        away = (day("2026-09-10"), day("2026-09-13"))
        rec = const.empty_memory(start.isoformat())

        expected = 0
        d = start
        while d < end:
            if away[0] <= d <= away[1]:
                n = 0
            else:
                n = random.randint(6, 30 if d.weekday() >= 5 else 20)
            disturb(rec, d, n)
            expected += n
            d += datetime.timedelta(days=1)

        self.assertEqual(rec["disturbances"], expected)
        self.assertEqual(rec["days_observed"], (end - start).days)
        self.assertEqual(sum(rec["by_weekday"]), expected)
        self.assertEqual(rec["longest_silence_days"], 4)
        self.assertEqual(rec["first_seen"], "2026-08-14")
        self.assertTrue(0.0 < const.compute_wear(expected, rec["days_observed"]) < 1.0)


if __name__ == "__main__":
    unittest.main()
