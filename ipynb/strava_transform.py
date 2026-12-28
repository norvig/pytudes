"""Transform a Strava activities.csv export into compact one-line summaries.

Output fields, in order:
    type, date, title, total time, miles, climb, start time, elapsed time

Example line (tab-separated):
    Ride    Mon, 6/1/2026    Evening Ride    48:47    9.33 mi    107 ft    6:06 PM    49:18
"""

import csv
from datetime import datetime
from zoneinfo import ZoneInfo

# Strava's "Activity Date" is recorded in UTC; convert to local wall-clock time
# so the start time matches the activity (e.g. a "Morning Ride" reads as morning).
UTC = ZoneInfo("UTC")
LOCAL = ZoneInfo("America/Los_Angeles")

# Column indexes in the Strava export (header has several duplicate names, so we
# address by position rather than by name).
COL_DATE = 1          # "Activity Date", e.g. 'Jun 5, 2013, 4:17:54 PM' (UTC)
COL_NAME = 2          # "Activity Name", e.g. 'Evening Ride'
COL_TYPE = 3          # "Activity Type", e.g. 'Ride'
COL_ELAPSED = 5       # "Elapsed Time" in seconds (int)
COL_DIST_KM = 6       # "Distance" in kilometers
COL_MOVING = 16       # "Moving Time" in seconds (float)
COL_ELEV_M = 20       # "Elevation Gain" in meters

KM_TO_MILES = 0.621371
M_TO_FEET = 3.28084


def _num(value):
    """Parse a numeric field, treating blanks as 0."""
    return float(value) if value.strip() else 0.0


def _fmt_duration(seconds):
    """Seconds -> 'M:SS' (or 'H:MM:SS' when an hour or more)."""
    seconds = round(_num(seconds))
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def transform_row(row):
    """Map one raw CSV row (list of strings) to the eight output fields."""
    dt = datetime.strptime(row[COL_DATE], "%b %d, %Y, %I:%M:%S %p")
    dt = dt.replace(tzinfo=UTC).astimezone(LOCAL)

    miles = _num(row[COL_DIST_KM]) * KM_TO_MILES
    feet = round(_num(row[COL_ELEV_M]) * M_TO_FEET)

    return [
        row[COL_TYPE],                          # type
        dt.strftime("%a, %-m/%-d/%Y"),          # date,  'Mon, 6/1/2026'
        row[COL_NAME],                          # title
        _fmt_duration(row[COL_MOVING]),         # total (moving) time
        f"{miles:.2f} mi",                      # miles
        f"{feet} ft",                           # climb
        dt.strftime("%-I:%M %p"),               # start time, '6:06 PM'
        _fmt_duration(row[COL_ELAPSED]),        # elapsed time
    ]


def transform(path="activities.csv"):
    """Yield a transformed list of fields for each activity in the CSV."""
    with open(path, newline="") as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        for row in reader:
            if row:
                yield transform_row(row)


def transform_to_lines(path="activities.csv", sep="\t"):
    """Yield each activity as a single separator-joined string."""
    for fields in transform(path):
        yield sep.join(fields)


if __name__ == "__main__":
    for line in transform_to_lines():
        print(line)
