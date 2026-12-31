"""Write my_bikes.html: photos of my bikes, most recent first, with the years and miles for each.

Run `python3 my_bikes.py` to bring the years and miles up to date (it takes a minute or two). The rides
come from Strava, by way of miles_by_bike.py. The page is a single file, with the photos inside it.
To add a bike, put its photo in the bike_photos folder and add a line to PHOTOS.
"""

import base64
from datetime import date
from html import escape
from pathlib import Path

import miles_by_bike

HERE = Path(__file__).resolve().parent
PAGE_FILE = HERE / "my_bikes.html"

# {row of the miles table: (photo, name for the caption, description of the photo)}
PHOTOS = {
    "Beaux Jaxson": ("beaux.jpg", "Bearclaw Beaux Jaxson", "Titanium gravel bike with a tan frame bag, beside San Francisco Bay"),
    "Creo": ("creo.jpg", "Specialized Creo", "Pale gray electric gravel bike leaning on a boulder"),
    "Trek Fuel": ("trek.jpg", "Trek Fuel", "Black full-suspension mountain bike beside a wooden box on a forest trail"),
    "Platypus": ("platypus.jpg", "Rivendell Platypus", "Purple step-through bike in front of a mural of orange flowers"),
    "Allied": ("allied.jpg", "Allied Echo", "Dark green road bike against a yellow and white wall"),
    "Moots": ("moots.jpg", "Moots Vamoots", "Titanium road bike in front of a wall of green plants"),
    "Thesis": ("thesis.jpg", "Thesis OB1", "Black gravel bike against a stone wall"),
    "GBike": ("gbike.jpg", "Google Bike", "Two people with red, yellow, green, and blue Google bikes"),
    "Giant": ("giant.jpg", "Giant Trance E-Mountain Bike", "Dark red electric mountain bike on cobblestones"),
    "Priority Ace": ("priority.jpg", "Priority Ace", "Black single-speed bike in front of an ivy wall"),
    "Helix Folding": ("helix.jpg", "Helix Folding Bike", "Folding bike, partly unfolded, beside the bay"),
    "Salsa Fargo": ("fargo.jpg", "Salsa Fargo", "Titanium bike with drop bars, locked to a rack shaped like a cyclist with a coffee-cup head"),
    "Seven": ("seven.jpg", "Seven", "Two riders in Tour de Cure jerseys; the Seven has yellow handlebar tape"),
    "Cervelo": ("cervelo.jpg", "Cervélo", "Black and white road bike against a white sheet")}

ESTIMATED = {"GBike"}  # some of the miles are estimates

# This page shows each of these mountain bikes separately, not together as "Other MTBs"
miles_by_bike.BIKES["MTB"] = {"Trek Fuel": ["Trek Fuel MTB"], "Giant": ["Giant e-MTB"],
                              "Salsa Fargo": ["Salsa Fargo"], "Other MTBs": ["MTB"]}


def bike_years(table):
    """A list of (last year, first year, bike, miles) for each bike with a photo, most recent first."""
    bikes = []
    for bike, (photo, *_) in PHOTOS.items():
        if (HERE / "bike_photos" / photo).exists():
            miles = table.loc[bike]
            years = [int(year) for year in table.columns if miles[year] >= .5]
            bikes.append((years[-1], years[0], bike, miles.sum()))
        else:
            print(f"Left out {bike}: there is no bike_photos/{photo}")
    return sorted(bikes, reverse=True)


def figure(last, first, bike, miles, this_year):
    """The HTML for one photo and its caption."""
    photo, name, alt = PHOTOS[bike]
    data = base64.b64encode((HERE / "bike_photos" / photo).read_bytes()).decode("ascii")
    years = f"{first}–now" if last == this_year and first < last else f"{first}–{last}" if first < last else f"{first}"
    note = " (some estimated)" if bike in ESTIMATED else ""
    return (f'<figure><img alt="{escape(alt)}" src="data:image/jpeg;base64,{data}">\n'
            f'<figcaption><b>{escape(name)}</b><span>{years}</span><span>{miles:,.0f} miles{note}</span></figcaption></figure>')


def write_page(table, path=PAGE_FILE):
    this_year = int(max(table.columns))
    groups = {"Riding now": [], "Past bikes": []}
    for last, *rest in bike_years(table):
        groups["Riding now" if last == this_year else "Past bikes"].append(figure(last, *rest, this_year))
    body = "\n".join(f"<h2>{title}</h2>\n<section>\n" + "\n".join(figures) + "\n</section>" for title, figures in groups.items())
    today = date.today()
    path.write_text(PAGE.replace("<!--BIKES-->", body).replace("DATE", f"{today:%B} {today.day}, {today.year}"), encoding="utf-8")
    print(f"{path.name}: {sum(map(len, groups.values()))} bikes")


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>My Bikes</title>
<style>
  :root { color-scheme: light dark; --page: #f3f3f1; --ink: #1b1b1b; --quiet: #5c5c5c; --line: #bbb; }
  @media (prefers-color-scheme: dark) { :root { --page: #1d1e20; --ink: #eee; --quiet: #aaa; --line: #595c60; } }
  * { box-sizing: border-box; }
  body { margin: 0; padding: 20px 16px 40px; background: var(--page); color: var(--ink);
         font: 17px/1.45 -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; }
  main { max-width: 1100px; margin: auto; }
  h1 { font-size: 34px; margin: 0 0 4px; }
  h2 { font-size: 22px; margin: 36px 0 14px; padding-top: 12px; border-top: 1px solid var(--line); }
  p { margin: 0; color: var(--quiet); }
  a { color: inherit; }
  .note { margin-top: 36px; padding-top: 12px; border-top: 1px solid var(--line); }
  section { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 420px), 1fr)); gap: 28px 24px; align-items: end; }
  figure { margin: 0; }
  img { display: block; width: 100%; height: auto; border-radius: 4px; }
  figcaption { display: flex; flex-wrap: wrap; gap: 0 14px; padding-top: 8px; font-variant-numeric: tabular-nums; }
  figcaption b { flex: 1 1 auto; }
  figcaption span { color: var(--quiet); }
</style>
</head>
<body>
<main>
<h1>My Bikes</h1>
<p>Most recent first. Miles are from my Strava rides since 2012, as of DATE.
See also my <a href="https://github.com/norvig/pytudes/blob/main/ipynb/Bike-Stats.ipynb">bike stats notebook</a>
and <a href="bike_player.html">bike animations</a>.</p>
<!--BIKES-->
<p class="note">The Fargo, Seven, and Cervélo were used for additional miles before I started regularly recording rides.</p>
</main>
</body>
</html>
"""


if __name__ == "__main__":
    write_page(miles_by_bike.miles_table(miles_by_bike.read_rides()))
