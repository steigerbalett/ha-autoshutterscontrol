"""Path of the sun over one day, and when it is on a window (overview: timeline, compass)."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from datetime import date, datetime, time, timedelta, tzinfo
from typing import Any, NamedTuple

from .shading import in_azimuth

STEP = timedelta(minutes=10)


class SunPoint(NamedTuple):
    """Sun at one moment of the day."""

    when: datetime
    azimuth: float
    elevation: float


def day_path(
    azimuth: Callable[[datetime], float],
    elevation: Callable[[datetime], float],
    day: date,
    tz: tzinfo,
    step: timedelta = STEP,
) -> list[SunPoint]:
    """The sun every ``step`` from local midnight to midnight."""
    start = datetime.combine(day, time(), tzinfo=tz)
    out: list[SunPoint] = []
    moment = start
    while moment.date() == day:
        out.append(SunPoint(moment, round(azimuth(moment), 1), round(elevation(moment), 1)))
        moment += step
    return out


def on_window(cfg: Mapping[str, Any], point: SunPoint) -> bool:
    """The sun is in the azimuth range and between the elevation limits of a window."""
    return (
        point.elevation > 0
        and in_azimuth(point.azimuth, cfg["shading_azimuth_start"], cfg["shading_azimuth_end"])
        and cfg["shading_elevation_min"] <= point.elevation <= cfg["shading_elevation_max"]
    )


def sun_periods(
    cfg: Mapping[str, Any], path: Sequence[SunPoint], step: timedelta = STEP
) -> list[tuple[datetime, datetime]]:
    """When the sun is on the window (possible shading if it is bright enough)."""
    out: list[tuple[datetime, datetime]] = []
    start: datetime | None = None
    for point in path:
        if on_window(cfg, point):
            if start is None:
                start = point.when
        elif start is not None:
            out.append((start, point.when))
            start = None
    if start is not None:
        out.append((start, path[-1].when + step))
    return out
