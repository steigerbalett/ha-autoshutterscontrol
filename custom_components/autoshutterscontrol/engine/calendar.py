"""Calendar events as morning and evening windows."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import date, datetime, time, timedelta, tzinfo
from typing import Any


def _parse(value: Any, tz: tzinfo) -> datetime | None:
    if isinstance(value, datetime):
        dt = value
    else:
        try:
            dt = datetime.fromisoformat(str(value))
        except ValueError:
            return None
    if dt.tzinfo is None:
        # All-day events come as dates: not usable as a window
        return None
    return dt.astimezone(tz)


def calendar_windows(
    events: Iterable[Mapping[str, Any]],
    open_title: str,
    close_title: str,
    tz: tzinfo,
) -> dict[date, dict[str, tuple[time, time]]]:
    """Map days to {"up": (start, end), "down": (start, end)}.

    An event whose summary contains ``open_title`` (case-insensitive) is the
    window for the morning drive, ``close_title`` for the evening drive. The
    first matching event of a day wins; all-day events are ignored.
    """
    out: dict[date, dict[str, tuple[time, time]]] = {}
    for event in events:
        summary = str(event.get("summary", "")).lower()
        if open_title and open_title.lower() in summary:
            direction = "up"
        elif close_title and close_title.lower() in summary:
            direction = "down"
        else:
            continue
        start = _parse(event.get("start"), tz)
        end = _parse(event.get("end"), tz)
        if start is None or end is None:
            continue
        if end.date() != start.date():
            end = datetime.combine(start.date(), time(23, 59, 59), tzinfo=tz)
        out.setdefault(start.date(), {}).setdefault(
            direction, (start.time().replace(tzinfo=None), end.time().replace(tzinfo=None))
        )
    return out


def _day_or_time(value: Any, tz: tzinfo) -> date | datetime | None:
    if isinstance(value, datetime):
        return value.astimezone(tz) if value.tzinfo else value.replace(tzinfo=tz)
    if isinstance(value, date):
        return value
    text = str(value or "")
    try:
        if len(text) == 10:
            return date.fromisoformat(text)
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    return parsed.astimezone(tz) if parsed.tzinfo else parsed.replace(tzinfo=tz)


# A timed event this long counts as holiday (e.g. 08.12. 00:00 to 09.12. 00:00)
_HOLIDAY_MIN = timedelta(hours=20)


def holiday_days(events: Iterable[Mapping[str, Any]], title: str, tz: tzinfo) -> set[date]:
    """Days covered by holiday events: all-day and multi-day events.

    ``title``: only events whose summary contains it (case-insensitive); empty =
    every event. Short appointments never count.
    """
    days: set[date] = set()
    for event in events:
        if title and title.lower() not in str(event.get("summary", "")).lower():
            continue
        start = _day_or_time(event.get("start"), tz)
        end = _day_or_time(event.get("end"), tz)
        if start is None or end is None:
            continue
        if isinstance(start, datetime) or isinstance(end, datetime):
            if not (isinstance(start, datetime) and isinstance(end, datetime)):
                continue
            if end - start < _HOLIDAY_MIN:
                continue
            first = start.date()
            # Ends at midnight: that day is not part of it
            last = end.date() - timedelta(days=1) if end.time() == time(0) else end.date()
        else:
            # All-day: the end date is exclusive
            first, last = start, end - timedelta(days=1)
        day = first
        while day <= last:
            days.add(day)
            day += timedelta(days=1)
    return days
