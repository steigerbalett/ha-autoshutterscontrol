"""The arbiter: every function reports a wish, the arbiter picks one drive.

Priorities follow section 5 of the concept (lower wins): blocks of priority 0
(automatic, pause, extra condition, availability), force (1), rain with an
open window (2), wind and rain (3), frost (4), self defense (5), party and
advent (6), lock-out (7), manual override (8), external trigger (9), window
(10), TV privacy, residents and temperature limits (11), shading and glare (12),
privacy (13) and schedule (14). A lock (action or select) ranks with self defense.
In the quiet hours only priorities up to 5 drive (and ventilation, if allowed).
The emergency input (smoke alarm, 0) wins over everything, also over the blocks of
priority 0; panic (0) closes every cover right after it, but not at an open door with
lock-out protection.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from typing import Any

from .settings import (
    KIND_CLOSE,
    KIND_OPEN,
    KIND_SHADING,
    KIND_TRIGGER,
    KIND_VENTILATE,
    LOCK_CLOSED,
    LOCK_OPEN,
    MODE_OFF,
    RAIN_LOCKOUT_LIMITED,
    WIND_CLOSED,
    WIND_NEAREST,
    WIND_OPEN,
)

# Priorities (lower wins)
PRIO_EMERGENCY = 0
PRIO_PANIC = 0
PRIO_FORCE = 1
PRIO_RAIN_WINDOW = 2
PRIO_WIND_RAIN = 3
PRIO_FROST = 4
PRIO_SELF_DEFENSE = 5
PRIO_LOCK = 5
PRIO_PARTY = 6
PRIO_LOCKOUT = 7
PRIO_OVERRIDE = 8
PRIO_TRIGGER = 9
PRIO_WINDOW = 10
PRIO_TV = 11
PRIO_RESIDENTS = 11
PRIO_TEMP_LIMIT = 11
PRIO_SHADING = 12
PRIO_PRIVACY = 13
PRIO_SCHEDULE = 14

# Triggers (why the arbiter is asked)
TRIGGER_SCHEDULE_UP = "schedule_up"
TRIGGER_SCHEDULE_DOWN = "schedule_down"
TRIGGER_APPLY_TARGET = "apply_target"
TRIGGER_OVERRIDE_END = "override_end"
TRIGGER_RESUME = "resume"
TRIGGER_WINDOW = "window"
TRIGGER_WINDOW_CLOSED = "window_closed"
TRIGGER_PRIVACY = "privacy"
TRIGGER_RESIDENTS = "residents"
TRIGGER_SHADING = "shading"
TRIGGER_SHADING_END = "shading_end"
TRIGGER_PROTECTION = "protection"
TRIGGER_FORCE = "force"
TRIGGER_EXTERNAL = "external"
TRIGGER_RELEASE = "release"
TRIGGER_RECOVERY = "recovery"
TRIGGER_PROFILE = "profile"
TRIGGER_LOCK = "lock"
TRIGGER_EMERGENCY = "emergency"
TRIGGER_PANIC = "panic"
TRIGGER_NIGHT = "night"
TRIGGER_SOLAR_GAIN = "solar_gain"
TRIGGER_SOLAR_GAIN_END = "solar_gain_end"
TRIGGER_TV = "tv"
TRIGGER_WAKE = "wake"
TRIGGER_PRESENCE = "presence"
SCHEDULE_TRIGGERS = frozenset({TRIGGER_SCHEDULE_UP, TRIGGER_SCHEDULE_DOWN, TRIGGER_RECOVERY})
# Drives that are not held back shortly before the scheduled drives
BEFORE_DRIVE_FREE = SCHEDULE_TRIGGERS | {TRIGGER_PRIVACY, TRIGGER_APPLY_TARGET, TRIGGER_NIGHT}

# Reasons of a wish (stored as keys, translated only for display)
REASON_DAY_OPEN = "day_open"
REASON_NIGHT_CLOSE = "night_close"
REASON_SERVICE = "service"
REASON_MANUAL = "manual"
REASON_VENTILATE = "ventilate"
REASON_COMFORT = "comfort"
REASON_PRIVACY_UP = "privacy_up"
REASON_PRIVACY_DOWN = "privacy_down"
REASON_WINDOW_RETURN = "window_return"
REASON_RAIN_RETURN = "rain_return"
REASON_SLEEP = "sleep"
REASON_SELF_DEFENSE = "self_defense"
REASON_SHADING = "shading"
REASON_HEAT = "heat"
REASON_HOT_DAY = "hot_day"
REASON_FORCE = "force"
REASON_RAIN = "rain"
REASON_RAIN_WINDOW = "rain_window"
REASON_WIND = "wind"
REASON_TRIGGER = "trigger"
REASON_WIGGLE = "wiggle"
REASON_GLARE = "glare"
REASON_LOCK = "lock"
REASON_TEMP_HIGH = "temp_high"
REASON_TEMP_LOW = "temp_low"
REASON_EMERGENCY = "emergency"
REASON_PANIC = "panic"
REASON_NIGHT = "night"
REASON_ADVENT = "advent"
REASON_AWNING_OUT = "awning_out"
REASON_AWNING_IN = "awning_in"
REASON_SOLAR_GAIN = "solar_gain"
REASON_TV = "tv"
REASON_WAKE = "wake"
REASON_HAIL = "hail"
REASON_PRESENCE = "presence"
# Drives that are undone when their cause ends
TEMPORARY_REASONS = frozenset(
    {
        REASON_FORCE,
        REASON_RAIN,
        REASON_RAIN_WINDOW,
        REASON_WIND,
        REASON_TRIGGER,
        REASON_WIGGLE,
        REASON_LOCK,
        REASON_EMERGENCY,
        REASON_PANIC,
        REASON_TV,
        REASON_HAIL,
    }
)

# Why nothing was driven
BLOCK_AUTOMATIC_OFF = "automatic_off"
BLOCK_PAUSED = "paused"
BLOCK_UNAVAILABLE = "unavailable"
BLOCK_MOVING = "moving"
BLOCK_NO_WISH = "no_wish"
BLOCK_OVERRIDE = "manual_override"
BLOCK_DONE_BY_MANUAL = "done_by_manual"
BLOCK_DIRECTION = "direction"
BLOCK_AT_TARGET = "at_target"
BLOCK_LOCKOUT = "lockout"
BLOCK_NOT_SHADED = "not_shaded"
BLOCK_FROST = "frost"
BLOCK_PARTY = "party"
BLOCK_ADVENT = "advent"
BLOCK_CONDITION = "condition"
BLOCK_QUIET = "quiet"
BLOCK_GUEST = "guest"
BLOCK_LOCK = "locked"
BLOCK_SUMMER = "summer"
BLOCK_BEFORE_DRIVE = "before_drive"
# Blocks that mean "deliberately not driven" (logbook)
LOGGED_BLOCKS = frozenset(
    {
        BLOCK_AUTOMATIC_OFF,
        BLOCK_PAUSED,
        BLOCK_UNAVAILABLE,
        BLOCK_OVERRIDE,
        BLOCK_DONE_BY_MANUAL,
        BLOCK_DIRECTION,
        BLOCK_LOCKOUT,
        BLOCK_NOT_SHADED,
        BLOCK_FROST,
        BLOCK_PARTY,
        BLOCK_ADVENT,
        BLOCK_CONDITION,
        BLOCK_QUIET,
        BLOCK_GUEST,
        BLOCK_LOCK,
        BLOCK_SUMMER,
        BLOCK_BEFORE_DRIVE,
    }
)
BLOCKS = (
    BLOCK_AUTOMATIC_OFF,
    BLOCK_PAUSED,
    BLOCK_UNAVAILABLE,
    BLOCK_MOVING,
    BLOCK_NO_WISH,
    BLOCK_OVERRIDE,
    BLOCK_DONE_BY_MANUAL,
    BLOCK_DIRECTION,
    BLOCK_AT_TARGET,
    BLOCK_LOCKOUT,
    BLOCK_NOT_SHADED,
    BLOCK_FROST,
    BLOCK_PARTY,
    BLOCK_ADVENT,
    BLOCK_CONDITION,
    BLOCK_QUIET,
    BLOCK_GUEST,
    BLOCK_LOCK,
    BLOCK_SUMMER,
    BLOCK_BEFORE_DRIVE,
)


@dataclass(frozen=True)
class Wish:
    """What one function would like the cover to do."""

    priority: int
    source: str
    kind: str
    position: int
    reason: str
    bypass_rules: bool = False


@dataclass(frozen=True)
class Situation:
    """State of the cover and the switches at decision time."""

    trigger: str
    automatic: bool = True
    paused: bool = False
    available: bool = True
    moving: bool = False
    current_position: float | None = None
    override_active: bool = False
    lockout: bool = False
    lockout_hard: bool = False
    done_today: frozenset[str] = field(default_factory=frozenset)
    frost_block: bool = False
    frost_soft: bool = False
    party: bool = False
    advent: bool = False
    condition_all: bool = True
    # Drive kinds whose extra condition is false
    blocked_kinds: frozenset[str] = field(default_factory=frozenset)
    # The last drive was temporary (force, rain, wind, trigger, wiggle): going back
    # to the target is not limited by the direction rules
    after_temporary: bool = False
    # Quiet hours: only protections (and ventilation, if allowed) drive
    quiet: bool = False
    # Guest present with "only manual drives": only protections drive
    guest_manual: bool = False
    # Lock "hold": only protections drive
    lock_hold: bool = False
    # Position the last shading drive went to (shading following the sun)
    shading_from: float | None = None
    # Summer: the evening drive does not close
    summer: bool = False
    # The cover is an awning (shading extends it)
    awning: bool = False
    # Shortly before the morning opening / evening closing (ASC_BlockingTime_before…)
    before_up: bool = False
    before_down: bool = False
    # TV privacy ended and it kept the cover down: the cover may go back up
    tv_return: bool = False


@dataclass(frozen=True)
class Decision:
    """Result of the arbiter."""

    trigger: str
    drive: bool
    kind: str | None = None
    position: int | None = None
    reason: str | None = None
    source: str | None = None
    blocked_by: str | None = None

    def as_dict(self) -> dict[str, Any]:
        """Return a dict for diagnostics and events."""
        return {
            "trigger": self.trigger,
            "drive": self.drive,
            "kind": self.kind,
            "position": self.position,
            "reason": self.reason,
            "source": self.source,
            "blocked_by": self.blocked_by,
        }


def schedule_wish(
    cfg: Mapping[str, Any],
    is_day: bool,
    *,
    morning_enabled: bool = True,
    evening_enabled: bool = True,
    night_stage: bool = False,
) -> Wish | None:
    """Wish of the schedule: open by day, closed by night (later the night position)."""
    if is_day:
        if not morning_enabled:
            return None
        return Wish(PRIO_SCHEDULE, "schedule", KIND_OPEN, cfg["pos_open"], REASON_DAY_OPEN)
    if not evening_enabled:
        return None
    if night_stage and cfg["pos_night"] is not None:
        return Wish(PRIO_SCHEDULE, "schedule", KIND_CLOSE, cfg["pos_night"], REASON_NIGHT)
    return Wish(PRIO_SCHEDULE, "schedule", KIND_CLOSE, cfg["pos_closed"], REASON_NIGHT_CLOSE)


def emergency_wish(cfg: Mapping[str, Any], active: bool, awning: bool = False) -> Wish | None:
    """Emergency input (smoke detector): escape route, before everything else."""
    if not active:
        return None
    position = 0 if awning else cfg["pos_emergency"]
    kind = KIND_CLOSE if awning or position < 50 else KIND_OPEN
    return Wish(PRIO_EMERGENCY, "emergency", kind, position, REASON_EMERGENCY, bypass_rules=True)


def panic_wish(cfg: Mapping[str, Any], active: bool, awning: bool = False) -> Wish | None:
    """Panic: every cover closes (awnings go in), also with the automatic off.

    Not a bypass of every rule: an open door with lock-out protection stays open,
    so nobody is shut out.
    """
    if not active:
        return None
    position = 0 if awning else cfg["pos_closed"]
    return Wish(PRIO_PANIC, "panic", KIND_CLOSE, position, REASON_PANIC)


def awning_wishes(
    cfg: Mapping[str, Any],
    *,
    is_day: bool,
    shaded: bool = False,
    heat: bool = False,
    glare: bool = False,
    force: str | None = None,
    wind: bool = False,
    rain: bool = False,
    frost: bool = False,
    emergency: bool = False,
    lock: str | None = None,
    trigger_pos: int | None = None,
    panic: bool = False,
    hail: bool = False,
) -> list[Wish]:
    """Awning: out while shading, in otherwise, by night and in wind, rain, hail or frost."""
    out: list[Wish | None] = [
        emergency_wish(cfg, emergency, awning=True),
        panic_wish(cfg, panic, awning=True),
        force_wish(cfg, force),
    ]
    for active, reason in (
        (hail, REASON_HAIL),
        (wind, REASON_WIND),
        (rain, REASON_RAIN),
        (frost, REASON_AWNING_IN),
    ):
        if active:
            out.append(Wish(PRIO_WIND_RAIN, reason, KIND_CLOSE, 0, reason))
    out += [lock_wish(cfg, lock), trigger_wish(trigger_pos)]
    if is_day and (shaded or heat or glare):
        reason = REASON_GLARE if glare and not (shaded or heat) else REASON_AWNING_OUT
        out.append(Wish(PRIO_SHADING, "shading", KIND_SHADING, cfg["pos_awning"], reason))
    out.append(Wish(PRIO_SCHEDULE, "schedule", KIND_CLOSE, 0, REASON_AWNING_IN))
    return [w for w in out if w is not None]


def privacy_wish(
    cfg: Mapping[str, Any],
    phase: str | None,
    *,
    morning_enabled: bool = True,
    evening_enabled: bool = True,
) -> Wish | None:
    """Privacy before the morning drive (partly open) or before the evening drive."""
    if phase == REASON_PRIVACY_UP and morning_enabled:
        position = cfg["pos_privacy_up"]
        if position is None:
            position = cfg["pos_privacy"]
        return Wish(PRIO_PRIVACY, "privacy", KIND_OPEN, position, REASON_PRIVACY_UP)
    if phase == REASON_PRIVACY_DOWN and evening_enabled:
        return Wish(PRIO_PRIVACY, "privacy", KIND_CLOSE, cfg["pos_privacy"], REASON_PRIVACY_DOWN)
    return None


def window_wish(
    window: tuple[int, str] | None,
    base: Wish | None,
    current: float | None,
    trigger: str,
) -> Wish | None:
    """Ventilation/comfort for an open or tilted window.

    Wanted when the target of the lower priorities is below the ventilation
    position, or when the window was just opened and the cover is below it.
    """
    if window is None:
        return None
    position, reason = window
    below_target = base is not None and base.position < position
    below_now = trigger == TRIGGER_WINDOW and current is not None and current < position
    if not (below_target or below_now):
        return None
    return Wish(PRIO_WINDOW, "window", KIND_VENTILATE, position, reason)


def sleep_position(cfg: Mapping[str, Any]) -> int:
    """Position while residents sleep (sleep position, else closed)."""
    position = cfg["pos_sleep"]
    return cfg["pos_closed"] if position is None else position


def tv_position(cfg: Mapping[str, Any]) -> int:
    """Position while the TV is on in the dark (TV position, else privacy position)."""
    position = cfg["pos_tv"]
    return cfg["pos_privacy"] if position is None else position


def tv_wish(cfg: Mapping[str, Any], active: bool, base: Wish | None) -> Wish | None:
    """TV privacy: down to the TV position, nobody outside sees the screen.

    Only when the other functions want the cover further open: a closing drive
    (evening, residents asleep ...) goes further down as usual. It never opens.
    """
    if not active:
        return None
    position = tv_position(cfg)
    if base is not None and base.position <= position:
        return None
    return Wish(PRIO_TV, "tv", KIND_CLOSE, position, REASON_TV)


def residents_wish(cfg: Mapping[str, Any], sleeping: bool) -> Wish | None:
    """Residents asleep: close (to the sleep position)."""
    if not sleeping or not cfg["sleep_close"]:
        return None
    return Wish(PRIO_RESIDENTS, "residents", KIND_CLOSE, sleep_position(cfg), REASON_SLEEP)


def self_defense_wish(cfg: Mapping[str, Any], active: bool) -> Wish | None:
    """Nobody at home: close."""
    if not active:
        return None
    return Wish(
        PRIO_SELF_DEFENSE, "self_defense", KIND_CLOSE, cfg["pos_closed"], REASON_SELF_DEFENSE
    )


def shading_position(cfg: Mapping[str, Any], alternative: bool) -> int:
    """Shading position, the alternative one while its entity is on."""
    if alternative and cfg["pos_shading_alt"] is not None:
        return cfg["pos_shading_alt"]
    return cfg["pos_shading"]


def shading_wish(
    cfg: Mapping[str, Any],
    shaded: bool,
    heat: bool = False,
    alternative: bool = False,
    hot_day: bool = False,
    glare: bool = False,
    depth: int | None = None,
    group: int | None = None,
) -> Wish | None:
    """Shading (sun conditions met, heat protection, a hot day ahead) or glare protection.

    ``depth`` is the position that keeps the sun within the allowed depth of the
    room; it never goes below the fixed position. With shading and glare at
    once the lower position wins. ``shading_min_open`` keeps a gap against heat
    build-up behind the shutter. ``group`` is the lowest shading position of
    the covers of the same group; the cover goes there too.
    """
    options: list[tuple[int, str]] = []
    if shaded or heat or hot_day:
        if shaded:
            reason = REASON_SHADING
        elif heat:
            reason = REASON_HEAT
        else:
            reason = REASON_HOT_DAY
        options.append((shading_position(cfg, alternative), reason))
    if glare:
        options.append((cfg["pos_glare"], REASON_GLARE))
    if not options:
        return None
    position, reason = min(options, key=lambda o: o[0])
    if depth is not None:
        position = max(position, depth)
    if cfg["shading_min_open"] is not None:
        position = max(position, cfg["shading_min_open"])
    if group is not None:
        position = min(position, group)
    return Wish(PRIO_SHADING, "shading", KIND_SHADING, position, reason)


def solar_gain_wish(cfg: Mapping[str, Any], active: bool) -> Wish | None:
    """Winter sun on the window: open, the sun warms the room."""
    if not active:
        return None
    return Wish(PRIO_SHADING, "solar_gain", KIND_OPEN, cfg["pos_open"], REASON_SOLAR_GAIN)


_FORCE = {
    "close": (KIND_CLOSE, "pos_closed"),
    "open": (KIND_OPEN, "pos_open"),
    "ventilate": (KIND_VENTILATE, "pos_ventilate"),
    "shading": (KIND_SHADING, "pos_shading"),
}


def force_wish(cfg: Mapping[str, Any], force: str | None) -> Wish | None:
    """Force entity on: drive without any further check."""
    if force not in _FORCE:
        return None
    kind, key = _FORCE[force]
    return Wish(PRIO_FORCE, "force", kind, cfg[key], REASON_FORCE, bypass_rules=True)


def rain_window_wish(
    cfg: Mapping[str, Any],
    active: bool,
    lockout: bool,
    half: bool = False,
    wanted: float | None = None,
) -> Wish | None:
    """Rain with an open window: close (water protection).

    ``half`` (tilted window, setting "50 %"): only half the way to the water
    protection position, enough to cover the upper, wider open part. The water
    protection never opens a cover further than the functions below want
    (``wanted``). With lock-out protection active, the lock-out wins (no drive),
    or the cover goes down at most to the minimum position, so nobody is locked out.
    """
    if not active:
        return None
    position = cfg["pos_rain_window"]
    if half:
        position = round(100 - (100 - position) / 2)
    if wanted is not None:
        position = min(position, round(wanted))
    if lockout:
        if cfg["rain_window_lockout"] != RAIN_LOCKOUT_LIMITED:
            return None
        position = max(position, cfg["rain_window_lockout_min"])
    return Wish(PRIO_RAIN_WINDOW, "rain_window", KIND_CLOSE, position, REASON_RAIN_WINDOW)


def wind_position(cfg: Mapping[str, Any], wanted: int | None) -> int:
    """Wind position: fixed, or only fully open / fully closed (nearest to ``wanted``)."""
    mode = cfg["wind_mode"]
    if mode == WIND_OPEN:
        return 100
    if mode == WIND_CLOSED:
        return 0
    if mode == WIND_NEAREST:
        return 100 if wanted is not None and wanted >= 50 else 0
    return cfg["pos_wind"]


def weather_wishes(
    cfg: Mapping[str, Any], wind: bool, rain: bool, wanted: int | None = None
) -> list[Wish]:
    """Wind and rain protection position (``wanted``: what the other functions want)."""
    out = []
    if wind:
        position = wind_position(cfg, wanted)
        kind = (
            KIND_OPEN
            if position >= 50 and cfg["wind_mode"] in (WIND_OPEN, WIND_NEAREST)
            else KIND_CLOSE
        )
        out.append(Wish(PRIO_WIND_RAIN, "wind", kind, position, REASON_WIND))
    if rain:
        # A closing drive of the other functions (evening, TV ...) still goes further down
        position = cfg["pos_rain"]
        if wanted is not None:
            position = min(position, round(wanted))
        out.append(Wish(PRIO_WIND_RAIN, "rain", KIND_CLOSE, position, REASON_RAIN))
    return out


def hail_wish(cfg: Mapping[str, Any], hail: bool) -> Wish | None:
    """Hail warning: close (the panes and the slats are safer with the cover down)."""
    if not hail:
        return None
    position = cfg["pos_hail"] if cfg["pos_hail"] is not None else cfg["pos_closed"]
    return Wish(PRIO_WIND_RAIN, "hail", KIND_CLOSE, position, REASON_HAIL)


def wake_wish(cfg: Mapping[str, Any], level: float | None, base: Wish | None) -> Wish | None:
    """Wake-up light: open in steps before the alarm (``level`` 0..1 of the way).

    Only opens: a cover that the other functions want further open stays there.
    """
    if not level:
        return None
    target = cfg["pos_wake"] if cfg["pos_wake"] is not None else cfg["pos_open"]
    start = base.position if base is not None else cfg["pos_closed"]
    if start >= target:
        return None
    position = round(start + (target - start) * min(1.0, level))
    if position <= start:
        return None
    return Wish(PRIO_RESIDENTS, "wake", KIND_OPEN, position, REASON_WAKE)


def lock_wish(cfg: Mapping[str, Any], lock: str | None) -> Wish | None:
    """Lock open or closed (hold is a block, not a wish)."""
    if lock == LOCK_OPEN:
        return Wish(PRIO_LOCK, "lock", KIND_OPEN, 100, REASON_LOCK)
    if lock == LOCK_CLOSED:
        return Wish(PRIO_LOCK, "lock", KIND_CLOSE, 0, REASON_LOCK)
    return None


def temp_limit_wish(cfg: Mapping[str, Any], limit: str | None) -> Wish | None:
    """Outdoor temperature above or below its limit: close."""
    if limit == "high":
        reason = REASON_TEMP_HIGH
    elif limit == "low":
        reason = REASON_TEMP_LOW
    else:
        return None
    return Wish(PRIO_TEMP_LIMIT, "temperature", KIND_CLOSE, cfg["pos_closed"], reason)


def trigger_wish(position: int | None) -> Wish | None:
    """External trigger active: its position."""
    if position is None:
        return None
    return Wish(PRIO_TRIGGER, "trigger", KIND_TRIGGER, position, REASON_TRIGGER)


def build_wishes(
    cfg: Mapping[str, Any],
    *,
    trigger: str,
    is_day: bool,
    privacy_phase: str | None = None,
    window: tuple[int, str] | None = None,
    current: float | None = None,
    morning_enabled: bool = True,
    evening_enabled: bool = True,
    sleeping: bool = False,
    self_defense: bool = False,
    shaded: bool = False,
    heat: bool = False,
    shading_alt: bool = False,
    hot_day: bool = False,
    force: str | None = None,
    rain_window: bool = False,
    rain_window_half: bool = False,
    wind: bool = False,
    rain: bool = False,
    lockout: bool = False,
    tv: bool = False,
    trigger_pos: int | None = None,
    glare: bool = False,
    depth: int | None = None,
    lock: str | None = None,
    temp_limit: str | None = None,
    emergency: bool = False,
    panic: bool = False,
    night_stage: bool = False,
    group: int | None = None,
    solar_gain: bool = False,
    hail: bool = False,
    wake: float | None = None,
    presence: int | None = None,
) -> list[Wish]:
    """All wishes, from the emergency input down to the schedule.

    ``morning_enabled``/``evening_enabled`` include the presence modes. A mode
    "not by ASC" switches the drive off; after shading by day the cover still
    goes back up (only the end of the shading opens it then).
    """
    if cfg["up_mode"] == MODE_OFF:
        morning_enabled = morning_enabled and trigger == TRIGGER_SHADING_END
    if cfg["down_mode"] == MODE_OFF:
        evening_enabled = False
    defense = self_defense_wish(cfg, self_defense)
    sched = schedule_wish(
        cfg,
        is_day,
        morning_enabled=morning_enabled and not (sleeping and not cfg["sleep_allow_open"]),
        evening_enabled=evening_enabled,
        night_stage=night_stage,
    )
    priv = privacy_wish(
        cfg, privacy_phase, morning_enabled=morning_enabled, evening_enabled=evening_enabled
    )
    res = residents_wish(cfg, sleeping)
    temp = temp_limit_wish(cfg, temp_limit)
    shade = None
    if is_day and (not sleeping or cfg["sleep_allow_shading"]):
        shade = shading_wish(cfg, shaded, heat, shading_alt, hot_day, glare, depth, group)
    gain = None
    if is_day and shade is None and priv is None:
        gain = solar_gain_wish(cfg, solar_gain)
        if gain is not None and temp is not None and temp.reason == REASON_TEMP_LOW:
            # The sun warms more than the closed cover keeps warm
            temp = None
    base = res or temp or shade or gain or priv or sched
    # Presence simulation on holiday: only instead of the plain "open by day"
    sim = None
    if presence is not None and base is sched and sched is not None and sched.kind == KIND_OPEN:
        kind = KIND_CLOSE if presence < sched.position else KIND_OPEN
        sim = Wish(PRIO_PRIVACY, "presence", kind, presence, REASON_PRESENCE)
        base = sim
    # The phone alarm wakes with light, also while the residents still sleep
    woken = wake_wish(cfg, wake, base)
    if woken is not None:
        base = woken
    tvw = tv_wish(cfg, tv, base)
    if tvw is not None:
        base = tvw
    win = None
    if not sleeping or cfg["sleep_allow_ventilate"]:
        win = window_wish(window, base, current, trigger)
    locked = lock_wish(cfg, lock)
    trig = trigger_wish(trigger_pos)
    # What the functions below the protections want (for the wind position "nearest")
    wanted = next((w.position for w in (locked, defense, trig, win, base) if w is not None), None)
    top = [
        emergency_wish(cfg, emergency),
        panic_wish(cfg, panic),
        force_wish(cfg, force),
        rain_window_wish(cfg, rain_window, lockout, rain_window_half, wanted),
        hail_wish(cfg, hail),
        *weather_wishes(cfg, wind, rain, wanted),
        locked,
        defense,
        trig,
    ]
    return [
        w
        for w in (*top, win, tvw, woken, res, temp, shade, gain, priv, sim, sched)
        if w is not None
    ]


def _blocked(situation: Situation, wish: Wish | None, block: str) -> Decision:
    return Decision(
        trigger=situation.trigger,
        drive=False,
        kind=wish.kind if wish else None,
        position=wish.position if wish else None,
        reason=wish.reason if wish else None,
        source=wish.source if wish else None,
        blocked_by=block,
    )


def decide(cfg: Mapping[str, Any], situation: Situation, wishes: Iterable[Wish | None]) -> Decision:
    """Pick the drive for a situation.

    The target (kind, position, reason) is reported even when nothing is
    driven, so the cover always knows its target state.
    """
    candidates = sorted((w for w in wishes if w is not None), key=lambda w: w.priority)
    wish = candidates[0] if candidates else None
    if (
        wish is not None
        and situation.frost_soft
        and not wish.bypass_rules
        and wish.priority > PRIO_FROST
        and wish.kind == KIND_CLOSE
        and cfg["pos_frost"] is not None
        and wish.position < cfg["pos_frost"]
    ):
        # Soft frost protection: do not close completely
        wish = replace(wish, position=cfg["pos_frost"])

    # Priority 0: nothing moves, the target is still tracked (force functions do)
    forced = wish is not None and wish.priority <= PRIO_FORCE
    if not situation.automatic and not forced:
        return _blocked(situation, wish, BLOCK_AUTOMATIC_OFF)
    if situation.paused and not forced:
        return _blocked(situation, wish, BLOCK_PAUSED)
    if not situation.available:
        return _blocked(situation, wish, BLOCK_UNAVAILABLE)
    if situation.moving:
        return _blocked(situation, wish, BLOCK_MOVING)
    if wish is None:
        return _blocked(situation, None, BLOCK_NO_WISH)
    # Force and the protections ignore extra conditions and direction limits
    protective = wish.priority <= PRIO_SELF_DEFENSE
    if (
        not wish.bypass_rules
        and not protective
        and (not situation.condition_all or wish.kind in situation.blocked_kinds)
    ):
        return _blocked(situation, wish, BLOCK_CONDITION)

    if situation.trigger == TRIGGER_WINDOW and wish.source not in ("window", "rain_window"):
        # Opening a window only ever starts a ventilation drive
        return _blocked(situation, wish, BLOCK_NO_WISH)
    if situation.trigger == TRIGGER_SHADING and wish.source != "shading":
        # The start of shading only ever starts a shading drive
        return _blocked(situation, wish, BLOCK_NO_WISH)
    if situation.trigger == TRIGGER_SOLAR_GAIN and wish.source != "solar_gain":
        # Winter sun only ever opens
        return _blocked(situation, wish, BLOCK_NO_WISH)
    if (
        situation.quiet
        and not wish.bypass_rules
        and not protective
        and not (wish.source == "window" and cfg["quiet_window"])
        # The alarm clock was set on purpose
        and wish.source != "wake"
    ):
        return _blocked(situation, wish, BLOCK_QUIET)
    if situation.guest_manual and not wish.bypass_rules and not protective:
        return _blocked(situation, wish, BLOCK_GUEST)
    if situation.lock_hold and not wish.bypass_rules and wish.priority > PRIO_LOCK:
        return _blocked(situation, wish, BLOCK_LOCK)

    if not wish.bypass_rules:
        if situation.frost_block and wish.priority > PRIO_FROST:
            return _blocked(situation, wish, BLOCK_FROST)
        if situation.party and wish.priority > PRIO_PARTY:
            return _blocked(situation, wish, BLOCK_PARTY)
        if situation.advent and wish.kind == KIND_CLOSE and wish.priority > PRIO_PARTY:
            if cfg["pos_advent"] is None:
                return _blocked(situation, wish, BLOCK_ADVENT)
            if wish.position < cfg["pos_advent"]:
                # Advent: close only down to the advent position (lights in the window)
                wish = replace(wish, position=cfg["pos_advent"], reason=REASON_ADVENT)
        if situation.summer and wish.kind == KIND_CLOSE and wish.source in ("schedule", "privacy"):
            return _blocked(situation, wish, BLOCK_SUMMER)
        if (
            situation.override_active
            and wish.priority > PRIO_OVERRIDE
            # A manual drive also wins over the temperature limits
            and (wish.kind in cfg["override_blocks"] or wish.source == "temperature")
        ):
            return _blocked(situation, wish, BLOCK_OVERRIDE)
        if (
            situation.trigger in SCHEDULE_TRIGGERS
            and wish.source == "schedule"
            and wish.kind in situation.done_today
        ):
            return _blocked(situation, wish, BLOCK_DONE_BY_MANUAL)

    current = situation.current_position
    tol = cfg["tolerance"]
    if (
        current is not None
        and not wish.bypass_rules
        and not protective
        and situation.trigger not in BEFORE_DRIVE_FREE
        and (
            (situation.before_up and wish.position < current - tol)
            or (situation.before_down and wish.position > current + tol)
        )
    ):
        # The scheduled drive in the other direction comes soon: wait for it
        return _blocked(situation, wish, BLOCK_BEFORE_DRIVE)
    if situation.trigger == TRIGGER_SHADING_END and not wish.bypass_rules:
        if not cfg["shading_end_open"] and not situation.awning:
            return _blocked(situation, wish, BLOCK_NO_WISH)
        shading_positions = [
            p
            for p in (
                cfg["pos_shading"],
                cfg["pos_shading_alt"],
                cfg["pos_glare"],
                cfg["pos_awning"] if situation.awning else None,
                situation.shading_from,
            )
            if p is not None
        ]
        if current is not None and not any(abs(current - p) <= tol for p in shading_positions):
            # Moved away from the shading position (by hand, window ...): leave it
            return _blocked(situation, wish, BLOCK_NOT_SHADED)
    if (
        situation.lockout
        and not wish.bypass_rules
        and wish.source != "rain_window"
        and (situation.lockout_hard or wish.priority > PRIO_LOCKOUT or wish.source == "panic")
    ):
        if (current is None and wish.kind == KIND_CLOSE) or (
            current is not None and wish.position < current - tol
        ):
            return _blocked(situation, wish, BLOCK_LOCKOUT)
    if current is not None:
        if abs(current - wish.position) <= tol:
            return _blocked(situation, wish, BLOCK_AT_TARGET)
        if wish.source == "tv" and current < wish.position:
            # TV privacy only closes: further down (by hand ...) stays
            return _blocked(situation, wish, BLOCK_DIRECTION)
        if (
            situation.trigger == TRIGGER_TV
            and not wish.bypass_rules
            and not protective
            and not situation.tv_return
            and current < wish.position
        ):
            # Neither the start nor the end of TV privacy opens a cover that it did not close
            return _blocked(situation, wish, BLOCK_DIRECTION)
        if (
            not wish.bypass_rules
            and not protective
            and not situation.after_temporary
            # A profile switch moves to the new target in any direction
            and situation.trigger != TRIGGER_PROFILE
        ):
            if (
                wish.kind == KIND_VENTILATE
                and situation.trigger == TRIGGER_WINDOW
                and cfg["ventilate_only_up"]
                and current > wish.position
            ):
                return _blocked(situation, wish, BLOCK_DIRECTION)
            if wish.kind == KIND_OPEN and cfg["open_never_down"] and current > wish.position:
                return _blocked(situation, wish, BLOCK_DIRECTION)
            if wish.kind == KIND_CLOSE and cfg["close_never_up"] and current < wish.position:
                return _blocked(situation, wish, BLOCK_DIRECTION)
            if (
                wish.kind == KIND_SHADING
                and not situation.awning
                and cfg["shading_only_down"]
                and current < wish.position
                # The morning opening (or catching it up) goes to the shading position
                and situation.trigger not in (TRIGGER_SCHEDULE_UP, TRIGGER_RECOVERY)
                # Shading follows the sun upwards from where it put the cover
                and not (
                    situation.shading_from is not None
                    and abs(current - situation.shading_from) <= tol
                )
            ):
                return _blocked(situation, wish, BLOCK_DIRECTION)

    return Decision(
        trigger=situation.trigger,
        drive=True,
        kind=wish.kind,
        position=wish.position,
        reason=wish.reason,
        source=wish.source,
    )
