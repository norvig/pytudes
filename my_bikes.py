"""Write my_bikes.html: photos of my bikes, most recent first, with the years and miles for each.
Also write my_bikes.jpg: a strip of small photos of the bikes I ride now, for Bike-Stats.ipynb.

Run `python3 my_bikes.py` to bring the years and miles up to date (it takes a minute or two). The rides
come from Strava, by way of miles_by_bike.py. The page is a single file, with the photos inside it.
Run `python3 my_bikes.py --no-fetch` to remake the page without asking Strava, when there are no new rides
(say, after editing a description). It uses the miles saved by the last full run, in my_bikes_miles.tsv.
To add a bike, put its photo in the bike_photos folder and add a line to PHOTOS.
To say something about a bike, put the text in DESCRIPTIONS; it goes under the name, years, and miles.
"""

import argparse
import base64
from datetime import date
from html import escape
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps

import miles_by_bike

HERE = Path(__file__).resolve().parent
PAGE_FILE = HERE / "my_bikes.html"
STRIP_FILE = HERE / "my_bikes.jpg"
MILES_FILE = HERE / "my_bikes_miles.tsv"  # the miles for each bike and year, from the last fetch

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

# {row of the miles table: text to show under the bike's name, years, and miles}
# Type between the triple quotes. About 130 characters fills two lines on a wide screen. The text can
# run over several lines here; the page wraps it to fit. A bike with no text just shows its caption.
DESCRIPTIONS = {
    "Beaux Jaxson": """Bought for an Oregon Outback bikepacking trip that got cancelled, but a great bike for off-road, replacing most of my MTB needs. Jason at Bearclaw was a pleasure to work with.""",

    "Creo": """I wanted an e-bike to keep up with the younger, stronger riders in the Google group. This has been everything I wanted.""",

    "Trek Fuel": """After several failed efforts with heavier MTBs, I like this one better. But I can still use a gravel bike on most of my off-road rides.""",

    "Platypus": """I wanted a commuter/shopping bike that I would love, that has a history, and that wouldn't be a thief's first target when parked. This has been great, plus I got a chance to search <a href="https://www.google.com/search?q=purple+bike+accessories">[purple bike accessories]</a> and buy them all, and I got to meet Grant Petersen at his shop.""",

    "Allied": """I really liked my Thesis gravel bike, but didn't like swapping wheels all the time, so I got a dedicated all-road bike. Christian did an awesome job of building it and fitting it to me.""",

    "Moots": """I enjoyed the old used Ti Seven I was riding, so I had Kat Kim spec this bike for me, my first with electronic shifting.""",

    "Thesis": """I didn't like heavy MTBs, but also felt the 27mm tires on my Moots couldn't handle off-road trails. The Thesis was the perfect solution. Replaced by the combination of Creo and Beaux Jaxson; donated to Live in Peace Bike Shop.""",

    "GBike": """As the Google campus expanded, I spent more and more time riding between campus buildings.""",

    "Giant": """I wanted to try an e-MTB, but this one was too heavy for me, so I quickly gave it up.""",

    "Priority Ace": """When I got a job at Stanford, all my bikes were too nice to park outside, so I decided to try my first single-speed, and first Gates drive. Eventually replaced it with the Platypus, so that I could ride hills more easily. Donated to Live in Peace Bike Shop.""",

    "Helix Folding": """This was a Kickstarter project that I intended as a graduation present for Bella in 2016, but it wasn't delivered until 2020. I rode it for a few months until Bella was ready to take it.""",

    "Salsa Fargo": """My first try at an off-road bike; it wasn't exactly what I needed, and the mechanical brakes were never quite right. Sold it to a Googler who was interested in a titanium ride.""",

    "Seven": """A ten-year-old Ti Seven ID8, and a great bike for me. When I decided to get a Moots built especially for me, I sold it back to the previous owner. His father had given it to him, and he had just had a baby boy, so I hope it will soon be in its third generation in the family.""",

    "Cervelo": """My first "serious" bike, a mere 15 pounds, an old Danish CSC team bike off of Craigslist. But the bottom bracket creaked, and I felt it was trying to tell me "A real racer would weigh 30 kilos less than you".""",
}

# The bikes I no longer ride; all the others go under "Riding now". Add a bike here when it is retired.
PAST_BIKES = {"Thesis", "GBike", "Giant", "Priority Ace", "Helix Folding", "Salsa Fargo", "Seven", "Cervelo"}

ESTIMATED = {"GBike"}  # some of the miles are estimates

# This page shows these two bikes separately, not together as "Offroad" under "Other"
miles_by_bike.BIKES["Other"].update({"Giant": ["Giant e-MTB"], "Salsa Fargo": ["Salsa Fargo"], "Offroad": ["MTB"]})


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
    years = f"{first}–now" if bike not in PAST_BIKES and first < this_year else f"{first}–{last}" if first < last else f"{first}"
    note = " (some estimated)" if bike in ESTIMATED else ""
    text = DESCRIPTIONS.get(bike, "").strip()
    description = f'\n<p class="about">{text}</p>' if text else ""
    return (f'<figure><img alt="{escape(alt)}" src="data:image/jpeg;base64,{data}">\n'
            f'<figcaption><b>{escape(name)}</b><span>{years}</span><span>{miles:,.0f} miles{note}</span></figcaption>{description}</figure>')


def fetch_miles():
    """Get the miles table from Strava, and save it, with today's date on the first line, for --no-fetch."""
    table, today = miles_by_bike.miles_table(miles_by_bike.read_rides()), date.today()
    MILES_FILE.write_text(f"# {today}\n" + table.to_csv(sep="\t"), encoding="utf-8")
    return table, today


def saved_miles():
    """The miles table from the last fetch, and the date of that fetch."""
    if not MILES_FILE.exists():
        raise SystemExit(f"There is no {MILES_FILE.name} yet; run my_bikes.py once without --no-fetch")
    with open(MILES_FILE, encoding="utf-8") as file:
        day = date.fromisoformat(file.readline().strip("# \n"))
        return pd.read_csv(file, sep="\t", index_col=0), day


def write_page(table, day, path=PAGE_FILE):
    """Write the page; `day` is when the miles came from Strava."""
    this_year = int(max(table.columns))
    groups = {"Riding now": [], "Past bikes": []}
    for last, first, bike, miles in bike_years(table):
        groups["Past bikes" if bike in PAST_BIKES else "Riding now"].append(figure(last, first, bike, miles, this_year))
    body = "\n".join(f"<h2>{title}</h2>\n<section>\n" + "\n".join(figures) + "\n</section>" for title, figures in groups.items())
    path.write_text(PAGE.replace("DATE", f"{day:%B} {day.day}, {day.year}").replace("<!--BIKES-->", body), encoding="utf-8")
    print(f"{path.name}: {sum(map(len, groups.values()))} bikes, miles as of {day}")


def write_strip(path=STRIP_FILE, size=(320, 240), gap=8, caption=52):
    """Write a picture with a small photo of each bike I ride now, side by side, with its name below.
    They are in the same order as in miles_by_bike.png."""
    bikes = [bike for rows in miles_by_bike.BIKES.values() for bike in rows
             if bike in PHOTOS and bike not in PAST_BIKES and (HERE / "bike_photos" / PHOTOS[bike][0]).exists()]
    width, height = size
    strip = Image.new("RGB", (len(bikes) * (width + gap) - gap, height + caption), "white")
    draw = ImageDraw.Draw(strip)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 34)
    except OSError:  # not on a Mac
        font = ImageFont.load_default(34)
    for i, bike in enumerate(bikes):
        left = i * (width + gap)
        with Image.open(HERE / "bike_photos" / PHOTOS[bike][0]) as image:
            strip.paste(ImageOps.fit(image.convert("RGB"), size, Image.Resampling.LANCZOS), (left, 0))
        draw.text((left + width / 2, height + caption / 2), bike, font=font, fill="#1b1b1b", anchor="mm")
    strip.save(path, quality=85)
    print(f"{path.name}: {', '.join(bikes)}")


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
  section { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 420px), 1fr)); gap: 28px 24px; align-items: start; }
  figure { margin: 0; }
  img { display: block; width: 100%; height: auto; border-radius: 4px; }
  figcaption { display: flex; flex-wrap: wrap; gap: 0 14px; padding-top: 8px; font-variant-numeric: tabular-nums; }
  figcaption b { flex: 1 1 auto; }
  figcaption span { color: var(--quiet); }
  .about { margin-top: 2px; font-size: 16px; color: var(--ink); }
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
    parser = argparse.ArgumentParser(description="Write my_bikes.html, a page of photos of my bikes")
    parser.add_argument("--no-fetch", action="store_true", help="use the miles from the last run; don't ask Strava")
    table, day = saved_miles() if parser.parse_args().no_fetch else fetch_miles()
    write_page(table, day)
    write_strip()
