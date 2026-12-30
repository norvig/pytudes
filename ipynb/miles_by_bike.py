"""Draw miles_by_bike.png: a table of my miles on each bike, by year.

Run `python3 miles_by_bike.py` to bring it up to date. It reads the bike for each ride from Strava,
using the access that strava_fetch.py set up; it changes nothing there. Needs pandas and matplotlib.
"""

import json
from pathlib import Path
from urllib.request import Request, urlopen

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from strava_fetch import API_URL, RIDE_TYPES, fetch_activities, get_access_token, sport

PICTURE = Path(__file__).resolve().parent / "miles_by_bike.png"

# The rows of the table: {category: {row: names of the bikes on Strava}}. Any other bike, or none, goes in "Outdoor".
BIKES = {
    "Road": {"Cervelo": ["Cervelo"], "Seven": ["Seven Ti"], "Moots": ["Moots Vamoots CR Di2"], "Allied": ["Allied Echo"]},
    "Gravel": {"Thesis": ["Thesis OB1"], "Creo": ["Creo"], "Beaux Jaxson": ["Beaux Jaxson"]},
    "MTB": {"Trek Fuel": ["Trek Fuel MTB"], "Other MTBs": ["MTB", "Giant e-MTB", "Salsa Fargo"]},
    "Commute": {"GBike": ["GBike"], "Priority Ace": ["Priority Ace Singlespeed"],
                "Helix Folding": ["Helix Folding Bike"], "Platypus": ["Platypus"]},
    "Other": {"Indoor": ["Indoor Bike"], "Outdoor": ["Fuji S-18"]}}

# Rows with a mark after the name, and the footnote for each mark
MARKS = {"*": ["Cervelo", "Seven", "Thesis", "Priority Ace", "Helix Folding"], "°": ["GBike"]}
FOOTNOTE = "* Retired     ° Includes estimated miles"

# Rides with these words in the title go in these rows, whatever bike Strava has for them
INDOOR = "exercise bike|stationary bike|indoor bike"
CAMPUS = "(?:bike|biking) around (?:google )?campus"

# Rides that have no bike on Strava, but I know which it was: {id of the ride: row}
KNOWN = {59366131: "Moots"}  # Woodside Loop and Baylands, June 2, 2013


def gbike_minimum(month):
    """I didn't record all my rides on Google bikes; assume at least this many miles in a month like '2012-01'."""
    return 15 if "2012" <= month < "2020" else 5 if "2020" <= month < "2026" else 0


def read_rides():
    """A table of the month, miles, and bike (that is, the row of the picture) of every ride."""
    token = get_access_token()
    rides = [a for a in fetch_activities(token) if sport(a) in RIDE_TYPES]
    row = {name: row for rows in BIKES.values() for row, names in rows.items() for name in names}
    bikes = {None: "Outdoor"}
    for id in {a.get("gear_id") for a in rides} - {None}:
        with urlopen(Request(f"{API_URL}/gear/{id}", headers={"Authorization": f"Bearer {token}"}), timeout=60) as reply:
            name = json.load(reply)["name"]
        bikes[id] = row.get(name, "Outdoor")
        if name not in row:
            print(f"New bike, counted in Outdoor: {name}")
    data = pd.DataFrame({"month": a["start_date_local"][:7], "miles": a["distance"] / 1609.344,
                         "bike": KNOWN.get(a["id"], bikes[a.get("gear_id")]), "title": a["name"]} for a in rides)
    data.loc[data.title.str.contains(CAMPUS, case=False), "bike"] = "GBike"
    data.loc[data.title.str.contains(INDOOR, case=False), "bike"] = "Indoor"
    return data


def miles_table(rides):
    """Miles for each bike (row) and year (column), with the estimates for GBike added."""
    months = pd.period_range(rides.month.min()[:4] + "-01", rides.month.max(), freq="M").astype(str)
    gbike = rides[rides.bike == "GBike"].groupby("month").miles.sum().reindex(months, fill_value=0)
    missing = [max(0, gbike_minimum(month) - miles) for month, miles in gbike.items()]
    rides = pd.concat([rides, pd.DataFrame({"month": months, "miles": missing, "bike": "GBike"})])
    return rides.pivot_table(index="bike", columns=rides.month.str[:4], values="miles", aggfunc="sum", fill_value=0)


def draw(table, path=PICTURE):
    fig, ax = plt.subplots(figsize=(14, 7))
    shade = matplotlib.colors.PowerNorm(.5, 0, 7500)
    right, y = len(table.columns) + .8, 0 # The right edge, where the totals line up
    for category, rows in BIKES.items():
        ax.text(-3.7, y, category, ha="left", va="center", fontsize=13.5, weight="bold")
        for bike in rows:
            for x, miles in enumerate(table.loc[bike]):
                if miles >= .5:
                    ax.add_patch(plt.Rectangle((x - .48, y - .47), .96, .94, color=plt.cm.Blues(shade(miles)), lw=0))
                    ax.text(x, y, f"{miles:,.0f}", ha="center", va="center", fontsize=11.5,
                            color="white" if miles > 2200 else "#222")
            ax.text(right, y, f"{table.loc[bike].sum():,.0f}", ha="right", va="center", fontsize=11.5, weight="bold")
            ax.text(-.7, y, bike + "".join(mark for mark in MARKS if bike in MARKS[mark]), ha="right", va="center", fontsize=12.5)
            y += 1
        y += .3
        if category != "Other":
            ax.plot([-3.7, right], [y - .65] * 2, color="#bbb", lw=1)
    for x, year in enumerate(table.columns):
        ax.text(x, -.85, year, ha="center", va="center", fontsize=12)
    ax.text(right, -.85, "Total", ha="right", va="center", fontsize=12)
    ax.text(-3.7, y + .05, FOOTNOTE, fontsize=10.5, color="#555", va="center")
    ax.set_xlim(-3.8, right + .1)
    ax.set_ylim(y + .4, -1.3)
    ax.axis("off")
    ax.set_title("Miles on each bike, by year", fontsize=16, loc="left")
    fig.savefig(path, dpi=110, bbox_inches="tight", facecolor="white")


if __name__ == "__main__":
    rides = read_rides()
    draw(miles_table(rides))
    print(f"{PICTURE.name}: {len(rides):,d} rides, {rides.miles.sum():,.0f} recorded miles")
