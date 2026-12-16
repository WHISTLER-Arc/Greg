"""Greg sensor entities. Mood, level, last line, daily tally."""
from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import DeviceInfo

from .const import DOMAIN, MOOD_IMAGES, IMG_STATIC_URL_BASE, VERSION_DISPLAY
from . import SIGNAL_STATE_UPDATED, GregCoordinator


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities):
    coordinator: GregCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            GregMoodSensor(coordinator, entry),
            GregMoodLevelSensor(coordinator, entry),
            GregLastLineSensor(coordinator, entry),
            GregVibrationsTodaySensor(coordinator, entry),
        ]
    )


class _GregBase(SensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, coordinator: GregCoordinator, entry: ConfigEntry) -> None:
        self.coordinator = coordinator
        self._entry = entry

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._entry.entry_id)},
            name="Greg",
            manufacturer="WHISTLER & Arc",
            model="Sentient Coffee Table",
            sw_version=VERSION_DISPLAY,
        )

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, SIGNAL_STATE_UPDATED, self._handle_update
            )
        )

    @callback
    def _handle_update(self) -> None:
        self.async_write_ha_state()


class GregMoodSensor(_GregBase):
    _attr_icon = "mdi:emoticon-sad-outline"

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_mood"
        self._attr_name = "Mood"

    @property
    def native_value(self):
        return self.coordinator.mood

    @property
    def extra_state_attributes(self):
        mood = self.coordinator.mood
        return {
            "image": f"{IMG_STATIC_URL_BASE}/{MOOD_IMAGES.get(mood)}",
            "image_file": MOOD_IMAGES.get(mood),
            "quiet_hours": self.coordinator.is_quiet_now,
            # The gate as a whole, which is quiet hours or a condition that is
            # not met. quiet_hours above still means only the clock, because
            # automations already read it and it should keep meaning that.
            "blocked": self.coordinator.is_blocked,
            "blocked_by": self.coordinator.blocked_by,
            # Why the last line did not come out, if it did not. Blocked is
            # Greg choosing not to speak; this is Greg trying and failing.
            "speech_problem": self.coordinator.speech_problem,
            "enabled": self.coordinator.enabled,
            # The panel reads the running version from here. sw_version lives in
            # DeviceInfo, which the frontend cannot see from an entity state, so
            # without this the panel has no way to know what it is running.
            "sw_version": VERSION_DISPLAY,
            # Greg's panel edits these. A custom panel can read entity states and
            # call services, and has no route to the config entry at all, so the
            # settings have to travel out here to be shown.
            "config": self.coordinator.basic_config,
            "language_options": self.coordinator.language_options,
            # What an empty language setting actually resolves to, so the
            # panel can say which language Follow Home Assistant landed on.
            "language_effective": self.coordinator.language,
            # The owner's own lines, for the panel's editor. Same reason as
            # config above: the panel can read states and call services and has
            # no other way to see what is stored.
            "custom_lines": self.coordinator.custom_lines(),
            "custom_only": self.coordinator.custom_only,
            # How many lines Greg is actually drawing from right now, per pool,
            # so the editor can say "50 built in, 3 of yours" without having to
            # ship all 250 built-in lines out to the browser to count them.
            "pool_sizes": self.coordinator.pool_sizes,
            # What he remembers. Empty when he is not keeping records, so the
            # panel can tell "nothing yet" from "not watching" without a second
            # attribute to carry the switch.
            "memory": self.coordinator.memory_summary,
            "remembers": self.coordinator.remembers,
            # What wear is actually doing right now, next to what was
            # configured. The panel needs both: showing only the drifted
            # numbers would read as the settings having changed by themselves.
            "drifts": self.coordinator.drifts,
            "wear": self.coordinator.wear,
            "effective": self.coordinator.effective_config,
        }


class GregMoodLevelSensor(_GregBase):
    _attr_icon = "mdi:gauge"
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_mood_level"
        self._attr_name = "Mood level"

    @property
    def native_value(self):
        return self.coordinator.mood_level


class GregLastLineSensor(_GregBase):
    _attr_icon = "mdi:comment-quote-outline"

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_last_line"
        self._attr_name = "Last line"

    @property
    def native_value(self):
        # Sensor state values cap at 255 chars; some lines exceed that.
        line = self.coordinator.last_line
        return (line[:252] + "...") if len(line) > 255 else line

    @property
    def extra_state_attributes(self):
        return {"full_line": self.coordinator.last_line}


class GregVibrationsTodaySensor(_GregBase):
    _attr_icon = "mdi:counter"
    _attr_native_unit_of_measurement = "events"

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_vibrations_today"
        self._attr_name = "Disturbances today"

    @property
    def native_value(self):
        return self.coordinator.vibrations_today
