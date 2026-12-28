#!/usr/bin/env python3
"""Make explorer_tiles.gif: my explorer tiles, month by month, on a map.
Also put them in bike_player.html, which has controls to stop, step, and reverse.

    python3 explorer_tiles.py [output.gif]

Gets the ride maps from Strava (about 25 requests), using the authorization set up by
strava_fetch.py, and the background map from the U.S. Geological Survey (public domain).
Needs Pillow and NumPy (included in Anaconda; otherwise: pip install pillow numpy).

Strava's ride maps are slightly simplified, so the totals can differ a little from
StatsHunters, which traces them its own way, and uses the full GPS track for rides
where you ask it to "update activity precision". Hikes and walks count too.
"""

import io
import math
import sys
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont

from bike_player import update_player
from strava_fetch import fetch_activities, get_access_token

# What to show
NORTHWEST, SOUTHEAST = (38.70, -123.15), (36.50, -121.02)  # latitude, longitude
CITIES = {
    "Healdsburg": (38.610, -122.869), "Santa Rosa": (38.440, -122.714), "Petaluma": (38.232, -122.637),
    "Napa": (38.297, -122.286), "Davis": (38.545, -121.741), "Sacramento": (38.582, -121.494),
    "Fairfield": (38.249, -122.040), "Pt Reyes": (38.069, -122.807), "San Rafael": (37.974, -122.531),
    "San Francisco": (37.775, -122.435), "Oakland": (37.804, -122.271), "Concord": (37.978, -122.031),
    "Stockton": (37.958, -121.291), "Livermore": (37.682, -121.768), "Tracy": (37.740, -121.426),
    "Half Moon Bay": (37.464, -122.429), "Palo Alto": (37.442, -122.143), "Fremont": (37.549, -121.989),
    "San Jose": (37.338, -121.886), "Patterson": (37.472, -121.130), "Pescadero": (37.255, -122.383),
    "Santa Cruz": (36.974, -122.031), "Gilroy": (37.006, -121.568), "Hollister": (36.852, -121.402),
    "Monterey": (36.600, -121.895), "Salinas": (36.678, -121.656)}
MONTH_MS, LAST_MS = 250, 5000  # milliseconds to show each month, and the last one
NEW, CLUSTER, OTHER = "#e0301e", "#e9c076", "#ebe9a9"  # tile colors
BORDER = {NEW: "#8f1408", CLUSTER: "#b87a1c", OTHER: "#c2b424"}  # and the outline of each tile
INK, GRAY = "#111111", "#444444"

ZOOM = 14      # explorer tiles are the map tiles at this zoom level
MAP_ZOOM = 9   # the background map uses bigger tiles, 256 pixels wide
MAP_URL = "https://basemap.nationalmap.gov/arcgis/rest/services/USGSHydroCached/MapServer/tile"
PER_MAP = 2 ** (ZOOM - MAP_ZOOM)  # explorer tiles across one map tile
SIZE = 256 // PER_MAP             # pixels across one explorer tile
HEADER = 64                       # pixels above the map
TILE_METERS = 40_075_017 / 2 ** ZOOM * math.cos(math.radians(NORTHWEST[0]))  # width of a tile (roughly)


# Tiles

def tile_position(lat, lon):
    """The (x, y) position in units of explorer tiles; the integer parts name the tile."""
    lat = math.radians(lat)
    return ((lon + 180) / 360 * 2 ** ZOOM,
            (1 - math.asinh(math.tan(lat)) / math.pi) / 2 * 2 ** ZOOM)


def decode_polyline(line):
    """Decode Google's encoded polyline format into a list of (lat, lon) points."""
    points, i, position = [], 0, [0, 0]
    while i < len(line):
        for axis in (0, 1):
            shift = value = 0
            while True:
                bits = ord(line[i]) - 63
                i += 1
                value |= (bits & 31) << shift
                shift += 5
                if bits < 32:
                    break
            position[axis] += ~(value >> 1) if value & 1 else value >> 1
        points.append((position[0] / 1e5, position[1] / 1e5))
    return points


def tiles_crossed(line, meters=math.inf):
    """The set of tiles on a route, checking 50 points per tile along each straight part.
    Skip any straight part that is much longer than the whole activity's distance in `meters`:
    it is a jump, from pausing the recording in one place and resuming in another."""
    route = [tile_position(*point) for point in decode_polyline(line)]
    tiles = set()
    for (x1, y1), (x2, y2) in zip(route, route[1:]):
        if math.hypot(x2 - x1, y2 - y1) * TILE_METERS > meters + 1000:
            continue
        n = int(max(abs(x2 - x1), abs(y2 - y1)) * 50) + 1
        tiles |= {(int(x1 + (x2 - x1) * i / n), int(y1 + (y2 - y1) * i / n)) for i in range(n + 1)}
    return tiles


def neighbors(tile):
    x, y = tile
    return {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)}


def max_cluster(tiles):
    """The largest connected set of tiles that each have all four neighbors visited."""
    inside, best = {t for t in tiles if neighbors(t) <= tiles}, set()
    while inside:
        frontier = [inside.pop()]
        cluster = set(frontier)
        while frontier:
            new = neighbors(frontier.pop()) & inside
            inside -= new
            cluster |= new
            frontier += new
        best = max(best, cluster, key=len)
    return best


def max_square(tiles):
    """The size of the largest square of visited tiles, and its bottom right tile."""
    size = {}
    for x, y in sorted(tiles):
        size[x, y] = 1 + min(size.get(t, 0) for t in [(x - 1, y), (x, y - 1), (x - 1, y - 1)])
    corner = max(size, key=lambda t: (size[t], t))
    return size[corner], corner


def tiles_by_month(activities):
    """A dict of {'2026-12': tiles visited that month}, in order, for outdoor activities."""
    months = {}
    for a in sorted(activities, key=lambda a: a["start_date_local"]):
        line = (a.get("map") or {}).get("summary_polyline")
        if line and a["sport_type"] != "VirtualRide":
            months.setdefault(a["start_date_local"][:7], set()).update(tiles_crossed(line, a["distance"]))
    return months


# Drawing

(LEFT, TOP), (RIGHT, BOTTOM) = [map(int, tile_position(*p)) for p in (NORTHWEST, SOUTHEAST)]
WIDTH, HEIGHT = (RIGHT - LEFT + 1) * SIZE, (BOTTOM - TOP + 1) * SIZE


def in_view(tile):
    return LEFT <= tile[0] <= RIGHT and TOP <= tile[1] <= BOTTOM


def pixels(x, y):
    """Where a tile position goes on the map."""
    return (x - LEFT) * SIZE, (y - TOP) * SIZE


def font(size, bold=False):
    try:
        return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size, index=int(bold))
    except OSError:  # not on a Mac
        return ImageFont.load_default(size)


def fixed_font(size):
    """A font whose characters are all the same width, so that changing numbers stay put."""
    try:
        return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", size, index=1)  # bold
    except OSError:  # not on a Mac
        return font(size)


def background():
    """The coast, bays, and rivers, in light gray."""
    image = Image.new("RGBA", (WIDTH, HEIGHT), "white")
    for x in range(LEFT // PER_MAP, RIGHT // PER_MAP + 1):
        for y in range(TOP // PER_MAP, BOTTOM // PER_MAP + 1):
            request = Request(f"{MAP_URL}/{MAP_ZOOM}/{y}/{x}", headers={"User-Agent": "explorer-tiles"})
            with urlopen(request, timeout=60) as response:
                tile = Image.open(io.BytesIO(response.read())).convert("RGBA")
            image.paste(tile, pixels(x * PER_MAP, y * PER_MAP), tile)
    return image.convert("L").point(lambda v: max(150, int(251 - (255 - v) * 1.1))).convert("RGBA")


def city_names():
    """A transparent layer with the city names, to go on top of the tiles."""
    layer = Image.new("RGBA", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(layer)
    for name, place in CITIES.items():
        x, y = pixels(*tile_position(*place))
        width = draw.textlength(name, font=font(15, True))
        left = x + 7 if x + 12 + width < WIDTH else x - 7 - width
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=INK, outline="white")
        draw.text((left, y - 9), name, font=font(15, True), fill=INK, stroke_width=2, stroke_fill="white")
    credit = "Map: U.S. Geological Survey"
    draw.text((WIDTH - draw.textlength(credit, font=font(11)) - 5, HEIGHT - 16), credit, font=font(11), fill=GRAY)
    return layer


def draw_frame(month, tiles, new, base, names):
    """One picture, of all the tiles so far, with the `new` ones in their own color."""
    cluster = max_cluster(tiles)
    n, (right, bottom) = max_square(tiles)
    layer = Image.new("RGBA", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(layer)
    kinds = [(OTHER, tiles - cluster - new), (CLUSTER, cluster - new), (NEW, new)]
    for color, group in kinds:
        for tile in filter(in_view, group):
            x, y = pixels(*tile)  # neighbors share a border, so that it is one pixel wide
            draw.rectangle((x, y, x + SIZE, y + SIZE), outline=BORDER[color],
                           fill=color + ("ff" if color == NEW else "b8"))  # let the map show through
    (x1, y1), (x2, y2) = pixels(right - n + 1, bottom - n + 1), pixels(right + 1, bottom + 1)
    draw.rectangle((x1 - 1, y1 - 1, x2 - 1, y2 - 1), outline=INK, width=2)

    frame = Image.new("RGB", (WIDTH, HEIGHT + HEADER), "white")
    frame.paste(Image.alpha_composite(Image.alpha_composite(base, layer), names).convert("RGB"), (0, HEADER))
    draw = ImageDraw.Draw(frame)
    year, number = month.split("-")
    name = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(number) - 1]
    draw.text((10, 14), f"{year} {name}", font=fixed_font(30), fill=INK)
    x = 185
    legend = [("total tiles", f"{len(tiles):5,}", OTHER, BORDER[OTHER]), ("max cluster", f"{len(cluster):5,}", CLUSTER, BORDER[CLUSTER]),
              ("max square", f"{n:2}x{n}", "white", INK), ("new this month", f"{len(new):3}", NEW, BORDER[NEW])]
    for label, value, color, outline in legend if new else legend[:3]:
        draw.text((x, 9), value, font=fixed_font(18), fill=INK)
        draw.rectangle((x, 40, x + 11, 51), fill=color, outline=outline)
        draw.text((x + 17, 37), label, font=font(14), fill=GRAY)
        x += 148
    return frame


def make_gif(activities, path="explorer_tiles.gif"):
    """Write an animation with a frame for each month that has new tiles in view."""
    base, names = background(), city_names()
    tiles, frames, labels = set(), [], []
    for month, visited in tiles_by_month(activities).items():
        new = visited - tiles
        tiles |= new
        if any(map(in_view, new)):
            frames.append(draw_frame(month, tiles, new, base, names))
            labels.append(month)
    frames.append(draw_frame(month, tiles, set(), base, names))

    update_player("tiles", frames, labels + ["All so far"], MONTH_MS)

    # Use the same colors in every frame, so that the background doesn't flicker
    sample = Image.new("RGB", (2 * WIDTH, HEIGHT + HEADER))
    sample.paste(frames[len(frames) // 2], (0, 0))
    sample.paste(frames[-2], (WIDTH, 0))
    palette = sample.quantize(96)
    first, *rest = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    first.save(path, save_all=True, append_images=rest, loop=0,
               duration=[MONTH_MS] * len(rest) + [LAST_MS])
    n, _ = max_square(tiles)
    print(f"{path}: {len(frames)} frames; {len(tiles):,} tiles, "
          f"max cluster {len(max_cluster(tiles)):,}, max square {n}x{n}")


if __name__ == "__main__":
    make_gif(fetch_activities(get_access_token()), *sys.argv[1:2])
