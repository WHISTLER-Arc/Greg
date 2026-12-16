"""What Greg keeps between restarts.

Greg stored nothing until now. `vibrations_today` was an integer in memory,
wiped at local midnight and again on every restart, so a character built around
having fifty thousand times more processing power than necessary could not
recall yesterday.

This is the thin Home Assistant half: a Store, a debounce, and the mood clock.
All the arithmetic lives in const.py, next to the rest of Greg's pure logic, so
the tests can load it on a bare runner with no Home Assistant installed.

Nothing here records *when* a single disturbance happened. The file holds
counters, a handful of dates, seconds per mood and a tally per line. A
timestamped log of movement in somebody's living room is a different kind of
thing from a joke about furniture, and Greg has no business keeping one.
"""
from __future__ import annotations

import logging
import time

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    DOMAIN,
    MEMORY_VERSION,
    compute_wear,
    empty_memory,
    record_disturbance,
    record_mood_time,
    record_said,
    roll_day,
)

_LOGGER = logging.getLogger(__name__)

# Disturbances arrive in bursts, and a write per tap would hammer the disk of
# every Home Assistant running from an SD card. The record is rebuilt from the
# previous save plus whatever happened since, so the worst a crash inside the
# window costs is a minute of tallies.
SAVE_DELAY = 60


async def async_remove_memory(hass: HomeAssistant, entry_id: str) -> None:
    """Delete one Greg's remembered record.

    Home Assistant cascades entities and devices off a removed config entry but
    knows nothing about a Store an integration opened for itself, so without
    this the file outlives him. The uninstall wizard promises he removes
    everything his own config entry owns, and this file is owned by it.
    """
    try:
        await Store(hass, MEMORY_VERSION, f"{DOMAIN}.memory_{entry_id}").async_remove()
    except Exception:  # noqa: BLE001 - removal must never block an uninstall
        _LOGGER.exception("Greg could not remove what he remembered")


class GregMemory:
    """Greg's long memory, loaded once and saved lazily."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        self.hass = hass
        self._store = Store(hass, MEMORY_VERSION, f"{DOMAIN}.memory_{entry_id}")
        self._record: dict = empty_memory()
        self._loaded = False
        # Monotonic, so a clock correction cannot credit him with eleven hours
        # of being annoyed.
        self._mood_since: float | None = None
        self._mood: str | None = None

    # ---- lifecycle -------------------------------------------------------

    async def async_load(self) -> None:
        """Read the file, or start a fresh one. Never raises."""
        today = self._today()
        try:
            stored = await self._store.async_load()
        except Exception:  # noqa: BLE001 - a bad file must not stop Greg loading
            _LOGGER.exception("Greg could not read what he remembered. Starting over")
            stored = None

        if isinstance(stored, dict) and stored.get("version") == MEMORY_VERSION:
            self._record = {**empty_memory(today), **stored}
        else:
            if stored is not None:
                _LOGGER.warning(
                    "Greg's memory file was not one he recognises. Starting over"
                )
            self._record = empty_memory(today)

        # Catch up on any days that passed while Home Assistant was off, so the
        # day count and the quiet stretches match the calendar rather than the
        # uptime.
        roll_day(self._record, today, self._weekday())
        self._loaded = True

    async def async_save(self) -> None:
        """Write now. Used on unload, where a delayed save would be lost."""
        if not self._loaded:
            return
        self._close_mood_span()
        try:
            await self._store.async_save(self._record)
        except Exception:  # noqa: BLE001
            _LOGGER.exception("Greg could not write down what he remembered")

    async def async_clear(self) -> None:
        """Forget everything, and remove the file.

        Switching records off deletes rather than hides. Offering to stop
        keeping something while quietly keeping it would be the kind of thing
        Greg would have a line about.
        """
        self._record = empty_memory(self._today())
        self._mood_since = None
        self._mood = None
        try:
            await self._store.async_remove()
        except Exception:  # noqa: BLE001
            _LOGGER.exception("Greg could not forget cleanly")

    # ---- recording -------------------------------------------------------

    def note_disturbance(self) -> None:
        if not self._loaded:
            return
        record_disturbance(self._record, self._today(), self._weekday())
        self._schedule_save()

    def note_line(self, line: str) -> None:
        if not self._loaded:
            return
        record_said(self._record, line)
        self._schedule_save()

    def note_mood(self, mood: str) -> None:
        """Close the span he was in and open a new one."""
        if not self._loaded:
            return
        if mood == self._mood:
            return
        self._close_mood_span()
        self._mood = mood
        self._mood_since = time.monotonic()
        self._schedule_save()

    def _close_mood_span(self) -> None:
        if self._mood is None or self._mood_since is None:
            return
        record_mood_time(self._record, self._mood, time.monotonic() - self._mood_since)
        self._mood_since = time.monotonic()

    # ---- reading ---------------------------------------------------------

    @property
    def wear(self) -> float:
        """How worn he is. An override wins, so the feature can be tried."""
        override = self._record.get("wear_override")
        if override is not None:
            try:
                return max(0.0, min(1.0, round(float(override), 2)))
            except (TypeError, ValueError):
                pass
        return self.earned_wear

    @property
    def earned_wear(self) -> float:
        """What his own history comes to, whatever any override says."""
        return compute_wear(
            self._record.get("disturbances", 0), self._record.get("days_observed", 0)
        )

    @property
    def wear_is_overridden(self) -> bool:
        return self._record.get("wear_override") is not None

    def set_wear_override(self, value) -> None:
        """Set a pretend wear, or clear it by passing nothing.

        Written to the record rather than held in memory, so it survives a
        restart. Somebody who sets this and forgets would otherwise find Greg
        quietly back to normal and have no idea why.
        """
        if not self._loaded:
            return
        if value is None:
            self._record.pop("wear_override", None)
        else:
            self._record["wear_override"] = max(0.0, min(1.0, float(value)))
        self._schedule_save()

    @property
    def today(self) -> int:
        """Disturbances so far today, counted by date rather than by timer.

        The midnight callback that used to own this is missed whenever Home
        Assistant is off at midnight. This reads the date instead.
        """
        if not self._loaded:
            return 0
        if self._record.get("last_day") != self._today():
            return 0
        return int(self._record.get("today") or 0)

    @property
    def most_said(self) -> tuple[str, int] | None:
        said = self._record.get("said") or {}
        if not said:
            return None
        line = max(said, key=said.get)
        return line, said[line]

    def summary(self) -> dict:
        """What the panel and the sensors are allowed to see.

        The per-line tally is deliberately left out and reduced to its top
        entry. It is the largest thing in the file and no entity attribute
        should carry hundreds of rows.
        """
        if not self._loaded:
            return {}
        rec = self._record
        most = self.most_said
        return {
            "first_seen": rec.get("first_seen") or None,
            "days_observed": int(rec.get("days_observed") or 0),
            "disturbances": int(rec.get("disturbances") or 0),
            "busiest": rec.get("busiest") or None,
            "by_weekday": list(rec.get("by_weekday") or [0] * 7),
            "longest_silence_days": int(rec.get("longest_silence_days") or 0),
            "mood_seconds": dict(rec.get("mood_seconds") or {}),
            "most_said": {"line": most[0], "count": most[1]} if most else None,
            "lines_tallied": len(rec.get("said") or {}),
            "wear": self.wear,
            "earned_wear": self.earned_wear,
            "wear_overridden": self.wear_is_overridden,
        }

    # ---- plumbing --------------------------------------------------------

    def _schedule_save(self) -> None:
        self._store.async_delay_save(self._snapshot, SAVE_DELAY)

    def _snapshot(self) -> dict:
        # Called by the Store when the delay expires, so the mood clock is
        # settled here rather than left to accumulate across a whole evening.
        self._close_mood_span()
        return self._record

    def _today(self) -> str:
        return dt_util.now().date().isoformat()

    def _weekday(self) -> int:
        return dt_util.now().weekday()
