"""Fetch your rides from the Strava API, as lines like the "My Activities" page.

Usage: python3 strava_fetch.py [--full] [--all] [output.tsv]    (default: my_rides.tsv)

If the output file exists, this fetches only recent rides and merges them into it. It
replaces the last 30 days in the file, to pick up rides that were edited or deleted. Use
--full to fetch everything again, after changing an older ride or adding one with an old date.

Tab-separated fields, newest first:
    type, date, [title](url), moving time, distance, climb, start time, end time

Start and end are hh:mm (24-hour) in the local time of the ride; end = start +
elapsed time. An end on a later date is marked with the number of days: a recording
from 15:18 until 18:08 three days later ends at 18:08+3d. Both are blank if you hid
the start time on Strava. --all fetches everything, including hikes, walks, etc.

From a notebook, call try_update_rides(), which never asks for input.

One-time setup (Strava requires a subscription to create an API app):
  1. Go to https://www.strava.com/settings/api and create an app, with
     "Authorization Callback Domain" set to: localhost
  2. Run this script. It asks for the Client ID and Client Secret shown there,
     then opens your browser so you can click "Authorize".
The secret and tokens are saved in ~/.config/strava_fetch.json, readable only by you.
"""

import argparse
import getpass
import json
import os
import re
import secrets
import sys
import time
import webbrowser
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from strava_my_activities import format_fields

# Strava says the API is moving to https://api-v3.strava.com, available from 1/4/2027.
API_URL = "https://www.strava.com/api/v3"
OAUTH_URL = "https://www.strava.com/oauth"
CONFIG = Path.home() / ".config" / "strava_fetch.json"
PORT = 8721           # for the browser to report back to this script
SCOPE = "activity:read_all"  # includes "Only You" activities
PER_PAGE = 200        # the most Strava allows
REFRESH = timedelta(days=30)  # how much of an existing file to fetch again

RIDE_TYPES = {"Ride", "EBikeRide", "VirtualRide", "MountainBikeRide", "GravelRide",
              "EMountainBikeRide", "Velomobile", "Handcycle"}


# ---------------------------------------------------------------- authorization

def save_config(config):
    """Save credentials in a file that only the user can read."""
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    temp = CONFIG.with_suffix(".tmp")
    temp.unlink(missing_ok=True)
    with open(os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
        json.dump(config, f, indent=2)
    temp.replace(CONFIG)


def request_token(config, **params):
    """Get tokens from Strava and save them in config."""
    data = urlencode({"client_id": config["client_id"],
                      "client_secret": config["client_secret"], **params}).encode()
    with urlopen(Request(f"{OAUTH_URL}/token", data=data), timeout=60) as response:
        reply = json.load(response)
    for key in ("access_token", "refresh_token", "expires_at"):
        config[key] = reply[key]
    save_config(config)


def authorize(config):
    """Have the user approve access in the browser, then get the first tokens."""
    state, reply = secrets.token_urlsafe(16), {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            query = {k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()}
            ok = query.get("state") == state
            if ok:
                reply.update(query)
            self.send_response(200 if ok else 400)
            self.end_headers()
            self.wfile.write(b"Done. You can close this tab." if ok else b"Unexpected request.")

        def log_message(self, *args):
            pass

    with HTTPServer(("127.0.0.1", PORT), Handler) as server:
        url = f"{OAUTH_URL}/authorize?" + urlencode({
            "client_id": config["client_id"], "response_type": "code", "scope": SCOPE,
            "redirect_uri": f"http://127.0.0.1:{PORT}/callback",
            "approval_prompt": "force", "state": state})
        print(f"Opening your browser to authorize. If it doesn't open, visit:\n{url}")
        webbrowser.open(url)
        while not reply:
            server.handle_request()
    if "code" not in reply:
        sys.exit(f"Strava did not authorize access: {reply.get('error', 'unknown error')}")
    if SCOPE not in re.split(r"[ ,]", reply.get("scope", "")):
        sys.exit("Please run again, and leave the box for private activities checked.")
    request_token(config, code=reply["code"], grant_type="authorization_code")


class NotAuthorized(Exception):
    """The user has to authorize access to Strava."""


def get_access_token(interactive=True):
    """Return a valid access token, asking the user for whatever is missing.
    If not interactive, raise NotAuthorized instead of asking."""
    config = json.loads(CONFIG.read_text()) if CONFIG.exists() else {}
    if "refresh_token" not in config and not interactive:
        raise NotAuthorized
    if "client_secret" not in config:
        print("From https://www.strava.com/settings/api :")
        config["client_id"] = input("  Client ID: ").strip()
        config["client_secret"] = getpass.getpass("  Client Secret (not shown): ").strip()
    if "refresh_token" not in config:
        authorize(config)
    elif config["expires_at"] < time.time() + 600:
        try:
            request_token(config, grant_type="refresh_token",
                          refresh_token=config["refresh_token"])
        except HTTPError as e:
            if e.code not in (400, 401):
                raise
            if not interactive:
                raise NotAuthorized from e
            authorize(config)      # access was revoked, or the token is stale
    return config["access_token"]


# ------------------------------------------------------------------- activities

def fetch_activities(token, after=None):
    """Return activities as dicts, newest first; if given, only those after a datetime."""
    params = {"after": int(after.timestamp())} if after else {}
    activities, page = {}, 1       # keyed by id, in case pages shift while fetching
    while True:
        url = f"{API_URL}/athlete/activities?" + urlencode({"page": page, "per_page": PER_PAGE, **params})
        request = Request(url, headers={"Authorization": f"Bearer {token}"})
        with urlopen(request, timeout=60) as response:
            batch = json.load(response)
        if not batch:              # a short page isn't necessarily the last one
            break
        activities.update((a["id"], a) for a in batch)
        if len(activities) > PER_PAGE:
            print(f"  {len(activities)} activities...", file=sys.stderr)
        page += 1
    return sorted(activities.values(), key=lambda a: a["start_date"], reverse=True)


def sport(activity):
    return activity.get("sport_type") or activity["type"]


def sport_name(kind):
    """'EBikeRide' -> 'E-Bike Ride'; 'GravelRide' -> 'Gravel Ride'."""
    kind = re.sub(r"^E(?=[A-Z])", "E-", kind)
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", kind)


def format_activity(a):
    """Map one activity from the API to the eight output fields."""
    # start_date_local is local clock time, although it is written with a "Z"
    start = datetime.strptime(a["start_date_local"], "%Y-%m-%dT%H:%M:%SZ")
    end = start + timedelta(seconds=a["elapsed_time"])
    try:                           # allow for a clock change during the activity
        zone = ZoneInfo(a["timezone"].split()[-1])     # "(GMT-08:00) America/Los_Angeles"
        utc = start.replace(tzinfo=zone).astimezone(timezone.utc)
        end = (utc + timedelta(seconds=a["elapsed_time"])).astimezone(zone)
    except (KeyError, ValueError, AttributeError, IndexError):
        pass                       # missing or unknown time zone
    fields = format_fields(
        kind=sport_name(sport(a)), start=start, end=end, title=a["name"], id=a["id"],
        moving=a["moving_time"],
        meters=a.get("distance") or 0, climb_m=a.get("total_elevation_gain") or 0)
    if a["start_date_local"].endswith("T00:00:01Z"):   # how Strava marks a hidden start
        fields[-2:] = ["", ""]
    return fields


def fetch_rows(token, include_all=False, after=None):
    """Fetch activities and format each one as a line of the file."""
    return ["\t".join(format_activity(a)) + "\n" for a in fetch_activities(token, after)
            if include_all or sport(a) in RIDE_TYPES]


def row_date(row):
    return datetime.strptime(row.split("\t")[1], "%a, %m/%d/%Y")


def row_id(row):
    return re.search(r"/activities/(\d+)\)$", row.split("\t")[2])[1]


def update_rides(path="my_rides.tsv", full=False, include_all=False, interactive=True):
    """Bring the file up to date, and return a message saying what changed."""
    path = Path(path)
    old = path.read_text(encoding="utf-8").splitlines(keepends=True) if path.exists() else []
    token = get_access_token(interactive)
    if full or include_all or not old:
        new = fetch_rows(token, include_all)
    else:
        cutoff = max(map(row_date, old)) - REFRESH
        # Dates in the file are local, so ask for an extra day to allow for any time zone
        after = cutoff.replace(tzinfo=timezone.utc) - timedelta(days=1)
        new = ([row for row in fetch_rows(token, after=after) if row_date(row) >= cutoff]
               + [row for row in old if row_date(row) < cutoff])
    before, now = ({row_id(row): row for row in rows} for rows in (old, new))
    added, removed = now.keys() - before.keys(), before.keys() - now.keys()
    changed = [i for i in now.keys() & before.keys() if now[i] != before[i]]
    if new != old:
        temp = path.with_name(path.name + ".tmp")
        temp.write_text("".join(new), encoding="utf-8")
        temp.replace(path)             # all at once, so a failure can't damage the file
    return (f"{path}: {len(new):,d} activities ({len(added)} new, {len(changed)} changed, "
            f"{len(removed)} removed)")


def try_update_rides(path="my_rides.tsv"):
    """For use in a notebook: update the file if possible; otherwise say why and leave it."""
    try:
        print(update_rides(path, interactive=False))
    except NotAuthorized:
        print(f"{path} was not updated: run `python3 strava_fetch.py` in a terminal to authorize.")
    except OSError as e:               # no network, rate limit, etc.
        print(f"{path} was not updated: {e}")


def main():
    parser = argparse.ArgumentParser(description="Fetch your rides from Strava.")
    parser.add_argument("output", nargs="?", default="my_rides.tsv")
    parser.add_argument("--full", action="store_true", help="fetch everything, not just recent rides")
    parser.add_argument("--all", action="store_true", help="fetch everything, including non-rides")
    args = parser.parse_args()
    try:
        print(update_rides(args.output, args.full, args.all))
    except HTTPError as e:
        if e.code == 429:
            sys.exit("Strava's rate limit was reached; try again in 15 minutes "
                     "(or tomorrow, if you hit the daily limit).")
        sys.exit(f"Strava returned an error: {e.code} {e.reason}\n{e.read().decode()[:500]}\n"
                 f"To redo the setup, delete {CONFIG}")


if __name__ == "__main__":
    main()
