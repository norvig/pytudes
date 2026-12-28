#!/usr/bin/env python3
"""Make wandrer_achievements.gif: my Wandrer.earth achievements, month by month, on a map.
Also put them in bike_player.html, which has controls to stop, step, and reverse.

    python3 wandrer_achievements.py [output.gif]

Wandrer adds lines like "Completed 25% of Oakland" to my ride descriptions on Strava. This
looks for them in the rides since the last run, adds them to wandrer_achievements.tsv, and
redraws the map. It uses the authorization set up by strava_fetch.py, and one Strava request
per ride (at most 90 in one run; if there are more, run it again 15 minutes later).

wandrer_areas.json has the outlines of the areas. They come from OpenStreetMap
((c) OpenStreetMap contributors), the U.S. Census Bureau, and the cities of San Francisco
and San Jose, so they can differ slightly from Wandrer's. An area with no outline is kept in
the .tsv file, but not drawn. The background map is from the U.S. Geological Survey.
Needs Pillow, NumPy, and SciPy (all included in Anaconda).
"""

import io
import json
import math
import re
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from bike_player import update_player
from explorer_tiles import CITIES, GRAY, INK, MAP_URL, decode_polyline, fixed_font, font
from strava_fetch import API_URL, fetch_activities, get_access_token

FOLDER = Path(__file__).resolve().parent
ACHIEVEMENTS = FOLDER / "wandrer_achievements.tsv"
AREAS = FOLDER / "wandrer_areas.json"

NORTHWEST, SOUTHEAST = (38.08, -122.72), (36.96, -121.50)     # latitude, longitude
WATER = [(37.62, -122.27), (37.40, -122.60), (37.85, -122.37)]  # places in the bay and ocean
COLORS = {25: "#b9a0f0", 50: "#e88be0", 75: "#ff5c9a", 90: "#ffab66", 99: "#ffd600"}
BORDER, NEW_BORDER = "#6b5b73", "#d01010"
MONTH_MS, LAST_MS = 450, 5000  # milliseconds to show each month, and the last one
MAP_ZOOM = 10
HEADER = 92                    # pixels above the map
MAX_REQUESTS = 90              # Strava allows 100 in 15 minutes
RECHECK = timedelta(days=3)    # look again at recent rides, in case Wandrer was slow


# Finding achievements

def parse_achievements(description):
    """The (area, percent) pairs in a ride description. "Completed Woodside" means 99%."""
    found = re.findall(r"🏘\s*Completed (?:(\d+)% of )?(.+?)\s*$", description or "", re.MULTILINE)
    return [(area, int(percent or 99)) for percent, area in found]


def read_achievements():
    """Return the date checked through, and a dict of {(area, percent): date}."""
    first, _, *lines = ACHIEVEMENTS.read_text(encoding="utf-8").splitlines()
    rows = [line.split("\t") for line in lines]
    return date.fromisoformat(first.split()[-1]), {(area, int(percent)): day for day, area, percent in rows}


def write_achievements(checked, achievements):
    rows = sorted((day, area, percent) for (area, percent), day in achievements.items())
    lines = [f"# Strava descriptions checked through {checked}", "date\tarea\tpercent"]
    lines += [f"{day}\t{area}\t{percent}" for day, area, percent in rows]
    ACHIEVEMENTS.write_text("\n".join(lines) + "\n", encoding="utf-8")


def simple_name(name):
    """Ignore capitals, punctuation, and a note in parentheses: 'Alameda (San Jose)' -> 'alameda'."""
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r" \(.*\)$", "", name).lower().replace("'", "")).strip()


def nearest_area(name, route, areas):
    """Several places can have the same name; return the one closest to the ride."""
    def distance(area):
        corners = [point for ring in areas[area] for point in ring]
        return min(math.hypot(lat - y, (lon - x) * 0.79) for lat, lon in route for y, x in corners)
    same = [area for area in areas if simple_name(area) == simple_name(name)]
    if name in same and len(same) == 1 or not same or not route:
        return name
    best = min(same, key=distance)
    return best if distance(best) < 0.03 else name  # 0.03 degrees is about 2 miles


def update_achievements(areas):
    """Add the achievements from rides since the last time, and return all of them."""
    checked, achievements = read_achievements()
    token = get_access_token()
    start = datetime.combine(checked - RECHECK, datetime.min.time())
    rides = fetch_activities(token, after=start)[::-1]  # oldest first
    count = len(achievements)
    for ride in rides[:MAX_REQUESTS]:
        request = Request(f"{API_URL}/activities/{ride['id']}", headers={"Authorization": f"Bearer {token}"})
        with urlopen(request, timeout=60) as response:
            description = json.load(response).get("description")
        route = decode_polyline((ride.get("map") or {}).get("summary_polyline") or "")[::3]
        for name, percent in parse_achievements(description):
            key = nearest_area(name, route, areas), percent
            day = ride["start_date_local"][:10]
            achievements[key] = min(day, achievements.get(key, day))  # Wandrer can repeat one
    if len(rides) > MAX_REQUESTS:
        checked = date.fromisoformat(rides[MAX_REQUESTS - 1]["start_date_local"][:10])
        print(f"There are {len(rides) - MAX_REQUESTS} more rides to check: run this again in 15 minutes.")
    else:
        checked = date.today()
    write_achievements(checked, achievements)
    print(f"{min(len(rides), MAX_REQUESTS)} rides checked, {len(achievements) - count} new achievements")
    return checked, achievements


# Drawing

def world_pixels(lat, lon):
    size = 256 * 2 ** MAP_ZOOM
    return ((lon + 180) / 360 * size,
            (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * size)


(LEFT, TOP), (RIGHT, BOTTOM) = [map(int, world_pixels(*p)) for p in (NORTHWEST, SOUTHEAST)]
WIDTH, HEIGHT = RIGHT - LEFT, BOTTOM - TOP


def pixels(lat, lon):
    """Where a place goes on the map."""
    x, y = world_pixels(lat, lon)
    return x - LEFT, y - TOP


def rgb(color):
    return np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)])


def background():
    """The map in light gray, and a True/False array of which pixels are ocean or bay."""
    image = Image.new("RGBA", (WIDTH, HEIGHT), "white")
    for x in range(LEFT // 256, RIGHT // 256 + 1):
        for y in range(TOP // 256, BOTTOM // 256 + 1):
            request = Request(f"{MAP_URL}/{MAP_ZOOM}/{y}/{x}", headers={"User-Agent": "wandrer-achievements"})
            with urlopen(request, timeout=60) as response:
                tile = Image.open(io.BytesIO(response.read())).convert("RGBA")
            image.paste(tile, (x * 256 - LEFT, y * 256 - TOP), tile)
    gray = image.convert("L")
    light = gray.point(lambda v: max(150, int(251 - (255 - v) * 1.1))).convert("RGB")
    return np.array(light, dtype=float), find_water(np.array(gray, dtype=int))


def find_water(gray):
    """Everything the same gray as the WATER places, and connected to them."""
    places = [(int(y), int(x)) for x, y in (pixels(*p) for p in WATER)]
    regions, _ = ndimage.label(abs(gray - gray[places[0]]) <= 6)
    water = np.isin(regions, [regions[p] for p in places])
    # Fill in the lettering, which is all dark; an island has some white in it
    holes, n = ndimage.label(~water)
    lightest = ndimage.maximum(gray, holes, range(n + 1))
    return water | np.isin(holes, [i for i in range(1, n + 1) if lightest[i] < 250])


def city_names():
    """A transparent layer with the city names, to go on top of the areas."""
    layer = Image.new("RGBA", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(layer)
    for name, place in CITIES.items():
        x, y = pixels(*place)
        if 0 < x < WIDTH and 0 < y < HEIGHT - 10:
            width = draw.textlength(name, font=font(14, True))
            left = x + 7 if x + 12 + width < WIDTH else x - 7 - width
            draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=INK, outline="white")
            draw.text((left, y - 9), name, font=font(14, True), fill=INK, stroke_width=2, stroke_fill="white")
    credit = "Map: USGS, © OpenStreetMap contributors"
    draw.text((WIDTH - draw.textlength(credit, font=font(11)) - 5, HEIGHT - 16), credit, font=font(11), fill=GRAY)
    return layer


class Area:
    """The pixels of one area that are on land (`inside`), and its `edge`, within a `box` on the map."""
    def __init__(self, rings, water):
        inside = np.zeros((HEIGHT, WIDTH), bool)
        for ring in rings:  # each ring switches between inside and outside, so that holes work
            picture = Image.new("1", (WIDTH, HEIGHT))
            ImageDraw.Draw(picture).polygon([pixels(*point) for point in ring], fill=1)
            inside ^= np.array(picture)
        inside &= ~water
        self.size = inside.sum()
        if self.size:
            ys, xs = np.where(inside)
            self.box = (slice(max(0, ys.min() - 3), ys.max() + 4), slice(max(0, xs.min() - 3), xs.max() + 4))
            self.inside = inside[self.box]
            self.edge = self.inside & ~ndimage.binary_erosion(self.inside)


def achievements_by_month(achievements, areas):
    """A dict of {'2026-12': {area: percent}}, in order, for each time an area reaches a new high."""
    months, best = {}, {}
    for (area, percent), day in sorted(achievements.items(), key=lambda item: (item[1], item[0])):
        if area in areas and percent > best.get(area, 0):
            best[area] = percent
            months.setdefault(day[:7], {})[area] = percent
    return months


def draw_frame(month, levels, new, areas, base, names):
    """One picture, of the percent `levels` so far, with the `new` ones outlined in red."""
    picture = base.copy()
    for area in sorted(levels, key=lambda a: -areas[a].size):  # small areas go on top
        shape, part = areas[area], picture[areas[area].box]
        part[shape.inside] = 0.15 * base[shape.box][shape.inside] + 0.85 * rgb(COLORS[levels[area]])
        part[shape.edge] = rgb(BORDER)
    for area in new:
        picture[areas[area].box][ndimage.binary_dilation(areas[area].edge)] = rgb(NEW_BORDER)
    picture = Image.fromarray(picture.astype("uint8")).convert("RGBA")

    frame = Image.new("RGB", (WIDTH, HEIGHT + HEADER), "#fcfcfc")
    frame.paste(Image.alpha_composite(picture, names).convert("RGB"), (0, HEADER))
    draw = ImageDraw.Draw(frame)
    year, number = month.split("-")
    name = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(number) - 1]
    draw.text((10, 14), f"{year} {name}", font=fixed_font(30), fill=INK)
    counts = Counter(levels.values())
    for i, (percent, color) in enumerate(COLORS.items()):
        x = 185 + 85 * i
        draw.text((x, 9), f"{counts[percent]:3}", font=fixed_font(18), fill=INK)
        draw.rectangle((x, 39, x + 13, 52), fill=color, outline=BORDER)
        draw.text((x + 19, 37), f"{percent}%", font=font(14), fill=GRAY)
    if new:
        text = "New: " + ", ".join(f"{a} {p}%" for a, p in sorted(new.items(), key=lambda item: -item[1]))
        while draw.textlength(text, font=font(14)) > WIDTH - 20:
            text = text[:-6].rstrip(" ,") + "…"
        draw.text((10, 66), text, font=font(14), fill="#b01010")
    return frame


def make_gif(checked, achievements, outlines, path="wandrer_achievements.gif"):
    """Write an animation with a frame for each month that has new achievements on the map."""
    base, water = background()
    names = city_names()
    reached = {area for area, _ in achievements}
    areas = {area: Area(outlines[area], water) for area in reached & outlines.keys()}
    areas = {area: shape for area, shape in areas.items() if shape.size}
    levels, frames = {}, []
    months = achievements_by_month(achievements, areas)
    for month, new in months.items():
        levels.update(new)
        frames.append(draw_frame(month, levels, new, areas, base, names))
    frames.append(draw_frame(str(checked)[:7], levels, {}, areas, base, names))

    update_player("achievements", frames, [*months, "All so far"], MONTH_MS)

    # Use the same colors in every frame, so that the background doesn't flicker
    sample = Image.new("RGB", (2 * WIDTH, HEIGHT + HEADER))
    sample.paste(frames[len(frames) // 2], (0, 0))
    sample.paste(frames[-2], (WIDTH, 0))
    palette = sample.quantize(128)
    first, *rest = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    first.save(path, save_all=True, append_images=rest, loop=0,
               duration=[MONTH_MS] * len(rest) + [LAST_MS])
    print(f"{path}: {len(frames)} frames; {len(levels)} areas on the map, {len(reached)} in all")


if __name__ == "__main__":
    outlines = json.loads(AREAS.read_text(encoding="utf-8"))
    make_gif(*update_achievements(outlines), outlines, *sys.argv[1:2])
