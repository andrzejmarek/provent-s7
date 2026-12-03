"""Apply the user's HA schedule only when manual ventilation is available."""

import logging
import re

from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_change
from homeassistant.util import dt as dt_util

_LOGGER = logging.getLogger(__name__)


DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")


def parse_day(value):
    """Return local minutes and gears, rejecting ambiguous transitions."""
    transitions = {}
    if value.strip():
        for item in value.split(","):
            match = re.fullmatch(r"([01]\d|2[0-3]):([0-5]\d)\s*=\s*([1-4])", item.strip())
            if not match:
                raise ValueError(item)
            hour, minute, gear = map(int, match.groups())
            when = hour * 60 + minute
            if when in transitions:
                raise ValueError(item)
            transitions[when] = gear
    return transitions


def weekly_gear(week, now):
    minute = now.weekday() * 1440 + now.hour * 60 + now.minute
    return next((gear for when, gear in reversed(week) if when <= minute), week[-1][1])


def setup_timetable(hass, entry):
    options = entry.options
    schedule = options.get("schedule")
    internal = options.get("internal", False)
    week = sorted((day * 1440 + minute, gear)
                  for day, key in enumerate(DAYS)
                  for minute, gear in parse_day(options.get(key, "")).items()) if internal else []
    if not options.get("enabled") or not (week if internal else schedule):
        return
    coordinator = entry.runtime_data
    applied = None
    task = None

    def target():
        data = coordinator.data or {}
        if (not coordinator.last_update_success or data.get("mode") != "manual"
                or data.get("airing") != 0):
            return None
        if internal:
            return weekly_gear(week, dt_util.now())
        state = hass.states.get(schedule)
        if state is None or state.state not in ("on", "off"):
            return None
        if state.state == "off":
            return options.get("idle_gear", 1)
        gear = state.attributes.get("gear", options.get("active_gear", 2))
        if type(gear) is int and 1 <= gear <= 4:
            return gear
        if isinstance(gear, str) and gear in ("1", "2", "3", "4"):
            return int(gear)
        return None

    async def apply():
        nonlocal applied
        try:
            while (gear := target()) is not None and gear != applied:
                if not await coordinator.apply_scheduled_gear(gear, target):
                    return
                applied = gear
        except HomeAssistantError as exc:
            _LOGGER.warning("Harmonogram PRO-VENT: %s", exc)

    @callback
    def changed(*_):
        nonlocal applied, task
        gear = target()
        if gear is None:
            applied = None
        elif gear != applied and (task is None or task.done()):
            task = entry.async_create_background_task(hass, apply(), "provent_schedule")

    if internal:
        entry.async_on_unload(async_track_time_change(hass, changed, second=0))
    else:
        entry.async_on_unload(async_track_state_change_event(hass, [schedule], changed))
    entry.async_on_unload(coordinator.async_add_listener(changed))
    changed()
