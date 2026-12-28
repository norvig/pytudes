"""Convert a Strava activities.csv export to lines like Strava's "My Activities" page.

Usage: python3 strava_my_activities.py [activities.csv] > my_activities.tsv

Tab-separated fields, newest activity first:
    type, date, [title](url), moving time, distance, climb, start time, end time

Start and end are 24-hour hh:mm, in Pacific time; end = start + elapsed time.
An end on a later date is marked with the number of days, as in 18:08+3d.
"""

import csv
import sys
from datetime import datetime, timedelta

from strava_transform import (
    COL_DATE, COL_DIST_KM, COL_ELAPSED, COL_ELEV_M, COL_MOVING, COL_NAME, COL_TYPE,
    LOCAL, M_TO_FEET, UTC, _fmt_duration, _num)

COL_ID = 0            # "Activity ID"
COL_DIST_M = 17       # second "Distance" column, in meters (more precise than the km one)
METERS_PER_MILE = 1609.344


def start_time(row):
    """The start of the activity, as a UTC datetime."""
    return datetime.strptime(row[COL_DATE], "%b %d, %Y, %I:%M:%S %p").replace(tzinfo=UTC)


def format_fields(kind, start, end, title, id, moving, meters, climb_m):
    """The eight output fields; start and end are local times, moving is in seconds."""
    days = (end.date() - start.date()).days
    title = " ".join(title.split())  # no stray tabs or newlines
    return [
        kind,
        start.strftime("%a, %-m/%-d/%Y"),
        f"[{title}](https://www.strava.com/activities/{id})",
        _fmt_duration(str(moving)),
        f"{meters / METERS_PER_MILE:.2f} mi",
        f"{round(climb_m * M_TO_FEET):,} ft",
        start.strftime("%H:%M"),
        end.strftime("%H:%M") + (f"+{days}d" if days else ""),
    ]


def format_row(row):
    """Map one raw CSV row to the eight output fields."""
    start, elapsed = start_time(row), _num(row[COL_ELAPSED])
    end = start + timedelta(seconds=elapsed)   # add in UTC, so clock changes are handled
    return format_fields(
        kind=row[COL_TYPE],
        start=start.astimezone(LOCAL),
        end=end.astimezone(LOCAL),
        title=row[COL_NAME],
        id=row[COL_ID],
        moving=_num(row[COL_MOVING]) or elapsed,
        meters=_num(row[COL_DIST_M]) or 1000 * _num(row[COL_DIST_KM]),  # meters can be blank
        climb_m=_num(row[COL_ELEV_M]))


def main(path="activities.csv"):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = [row for row in list(csv.reader(f))[1:] if row]
    for row in sorted(rows, key=start_time, reverse=True):
        print("\t".join(format_row(row)))


if __name__ == "__main__":
    main(*sys.argv[1:])
