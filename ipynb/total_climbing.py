"""Make an animation of my total climbing, as a ride up into space past some landmarks.

    python3 total_climbing.py

It reads my_rides.tsv, and writes total_climbing.gif and the climbing part of bike_player.html.
The road is my actual running total, and everything on the left is at its true height. The view 
zooms out as I climb. My first rides are shown in small steps, then there is a frame for each month. 
To change the landmarks, edit LANDMARKS (and MOUNTAINS, for the ones that have a picture).
"""

import datetime as dt
import sys
from collections import Counter
from functools import partial
from multiprocessing import Pool
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as effects
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.patches import Circle, Polygon, Rectangle
from PIL import Image

from bike_player import update_player

HERE = Path(__file__).resolve().parent
MILE = 5280
EVEREST = 29032

LANDMARKS = {  # height in feet; the heights of satellites are approximate, because orbits vary
    "Mt. Tamalpais": 2571, "Mt. Hamilton": 4265, "Half Dome": 8839, "Mt. Whitney": 14505,
    "Kilimanjaro": 19341, "Mt. Everest": EVEREST, "Jet airliner": 35000,
    "Eustace's balloon jump": 135889, "Edge of space": 62 * MILE, "Space Station": 250 * MILE,
    "Hubble Telescope": 310 * MILE, "NOAA Weather satellites": 512 * MILE,
    "Qianfan Thousand Sails": 650 * MILE, "Inner Van Allen Belt": 900 * MILE}

MOUNTAINS = {  # where to draw it, and its color; tallest (farthest back) first
    "Mt. Everest": (760, "#5d6f8c"), "Kilimanjaro": (610, "#66799a"), "Mt. Whitney": (470, "#6f84a6"),
    "Half Dome": (380, "#5b7a6a"), "Mt. Hamilton": (930, "#4d7358"), "Mt. Tamalpais": (300, "#44704e")}
SNOW_ABOVE = 14000
MOUNTAIN = [(-1, 0), (-.62, .36), (-.45, .42), (-.2, .8), (0, 1), (.16, .83), (.4, .5), (.6, .38), (1, 0)]
SNOW = [(-.2, .8), (0, 1), (.16, .83), (.08, .78), (.02, .84), (-.07, .75), (-.12, .81)]

SKY = {0: "#8ec9f0", 5: "#5fa8e0", 12: "#2f6fb8", 25: "#143a75", 45: "#0a1c40", 70: "#050b1c", 5000: "#03060f"}  # by miles up
# Real stars: right ascension in hours, declination in degrees, and magnitude (lower is brighter)
NORTHERN_STARS = [
    (11.062, 61.75, 1.8), (11.031, 56.38, 2.4), (11.897, 53.69, 2.4), (12.257, 57.03, 3.3),   # Big Dipper: bowl
    (12.900, 55.96, 1.8), (13.399, 54.93, 2.2), (13.792, 49.31, 1.9),                         # Big Dipper: handle
    (2.530, 89.26, 2.0),                                                                      # North Star
    (0.153, 59.15, 2.3), (0.675, 56.54, 2.2), (0.945, 60.72, 2.2), (1.430, 60.24, 2.7), (1.907, 63.67, 3.4)]  # Cassiopeia
ORION = [
    (5.919, 7.41, 0.5), (5.419, 6.35, 1.6), (5.533, -0.30, 2.2), (5.604, -1.20, 1.7), (5.679, -1.94, 1.8),    # shoulders, belt
    (5.796, -9.67, 2.1), (5.242, -8.20, 0.1), (5.585, 9.93, 3.4)]                                             # feet, head

GOLD, ORANGE, ROAD, OUTLINE, GRASS, PALE, YELLOW = "#ffd34d", "#f47230", "#3a4150", "#1b2533", "#2f5d3a", "#d5e2f2", "#E4FD03"

WIDTH, HEIGHT = 1000, 900      # of the drawing
SIZE = (720, 648)              # of the finished pictures
GROUND = 46                    # height of the grass
MIN_YEARS = 2.9                # width of the x axis at first, so I am halfway across in June 2013
SMALL_STEPS_UNTIL = dt.date(2013, 8, 1)
COLORS = 120                   # in each picture of the GIF; more makes a smoother sky, but a bigger file
STEP_MS, MONTH_MS, LANDMARK_MS, LAST_MS = 170, 120, 1300, 5000


def read_rides(path=HERE / "my_rides.tsv"):
    """Two arrays: the date of each day that I rode, as a number like 2012.5, and my total feet climbed so far."""
    feet = Counter()
    with open(path, encoding="utf-8") as lines:
        for line in lines:
            _, date, _, _, _, climb, *_ = line.split("\t")
            feet[dt.datetime.strptime(date.split()[-1], "%m/%d/%Y").date()] += int(climb.replace(",", "").split()[0])
    days = sorted(feet)
    return np.array([year_number(d) for d in days]), np.cumsum([feet[d] for d in days])


def year_number(date):
    return date.year + (date.timetuple().tm_yday - 1) / 366


def month_name(t):
    year = int(t)
    return (dt.date(year, 1, 1) + dt.timedelta(days=min(round((t - year) * 366), 364))).strftime("%b %Y")


def plan_frames(times, totals):
    """A list of (time, feet) for the frames, and how many milliseconds to show each one."""
    frames = [(times[0], feet) for feet in range(0, 1001, 125)]
    early = times < year_number(SMALL_STEPS_UNTIL)
    for t1, feet1 in zip(times[early], totals[early]):
        t0, feet0 = frames[-1]
        if t1 > t0: # Stay level until the next ride, with a frame for each month
            steps = int((t1 - t0) * 12)
            frames += [(t0 + (t1 - t0) * k / (steps + 1), feet0) for k in range(1, steps + 1)]
        steps = max(1, int(np.ceil(np.log(feet1 / feet0) / .075)))
        frames += [(t1, feet0 + (feet1 - feet0) * k / steps) for k in range(1, steps + 1)] # Then climb
    small_steps = len(frames)
    year, month = SMALL_STEPS_UNTIL.year, SMALL_STEPS_UNTIL.month
    while frames[-1][0] < times[-1]:
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
        t = min(year_number(dt.date(year, month, 1) - dt.timedelta(days=1)), times[-1])
        frames.append((t, totals[np.searchsorted(times, t, side="right") - 1]))
    before = [-1] + [feet for _, feet in frames]
    ms = [LANDMARK_MS if any(a < h <= b for h in LANDMARKS.values()) else STEP_MS if i < small_steps else MONTH_MS
          for i, (a, b) in enumerate(zip(before, before[1:]))]
    return frames, ms[:-1] + [LAST_MS]


def draw_cyclist(ax, x, y, size=42, angle=14):
    """Draw a cyclist with the back wheel near (x, y), tilted uphill."""
    a = np.radians(angle)
    turn = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    def place(*points): return np.array(points) @ turn * size + [x, y]
    edge = [effects.Stroke(linewidth=5, foreground=OUTLINE), effects.Normal()]
    for wheel in place((-.55, .38), (.55, .38)):
        ax.add_patch(Circle(wheel, .36 * size, fill=False, ec="white", lw=2.2, zorder=8.9, path_effects=edge))
    for bar in ([(-.55, .38), (-.2, .95), (.38, .95), (0, .38), (-.55, .38)], [(-.2, .95), (0, .38)],
                [(.55, .38), (.38, .95), (.36, 1.12), (.5, 1.12)]):
        ax.plot(*place(*bar).T, color="white", lw=2.4, solid_capstyle="round", zorder=9, path_effects=edge)
    for limb in ([(-.22, 1.05), (.18, 1.62)], [(.18, 1.58), (.28, 1.25), (.46, 1.14)], [(-.22, 1.05), (.12, .78), (0, .32)]):
        ax.plot(*place(*limb).T, color=YELLOW, lw=4, solid_capstyle="round", solid_joinstyle="round", zorder=9.5)
    ax.add_patch(Circle(place((.34, 1.86))[0], .17 * size, fc=YELLOW, ec="none", zorder=9))


def constellations():
    """The (x, y, magnitude) of each real star in the picture. The northern ones are in their true places
    around the North Star; Orion, which is really far to the south, is moved to the lower right."""
    for hours, degrees, magnitude in NORTHERN_STARS:
        angle, distance = np.radians(27 - 15 * hours), 6.6 * (90 - degrees)
        yield 585 + distance * np.cos(angle), 727 + distance * np.sin(angle), magnitude
    for hours, degrees, magnitude in ORION:
        yield 850 - 9.5 * 15 * (hours - 5.6), 300 + 9.5 * degrees, magnitude # East is on the left, looking up


def draw_sky(ax, miles):
    """Blue at the bottom, black at the top, with stars where it is dark. `miles` is the altitude of each row."""
    colors = np.array([to_rgb(c) for c in SKY.values()])
    rows = np.stack([np.interp(miles, list(SKY), colors[:, i]) for i in range(3)], axis=-1)
    ax.imshow(rows[:, None, :], extent=(0, WIDTH, 0, HEIGHT), origin="lower", aspect="auto", zorder=0)
    def darkness(y): return np.clip((np.interp(y, np.arange(HEIGHT), miles) - 35) / 60, 0, 1)
    random = np.random.default_rng(3)
    x, y = random.uniform(0, WIDTH, 420), random.uniform(GROUND, HEIGHT, 420)
    sizes, bright = random.uniform(.5, 4, 420), random.uniform(.2, .7, 420)
    ax.scatter(x, y, s=sizes, c=[(1, 1, 1, a) for a in darkness(y) * bright], lw=0, zorder=1)
    x, y, magnitude = np.array(list(constellations())).T
    ax.scatter(x, y, s=42 - 8 * magnitude, c=[(1, 1, 1, a) for a in darkness(y)], lw=0, zorder=1.1)


def draw_mountains(ax, top):
    """Mountains at their true heights, fading in and out at the edges of the view."""
    scale = (HEIGHT - GROUND - 40) / top
    for i, (name, (x, color)) in enumerate(MOUNTAINS.items()):
        height = LANDMARKS[name] * scale
        part = LANDMARKS[name] / top
        fade = np.clip((2.5 - part) / 1.3, 0, 1) * np.clip((part - .035) / .02, 0, 1)
        def outline(shape): return [(x + a * max(height * .62, 60), GROUND + b * height) for a, b in shape]
        if fade > 0:
            ax.add_patch(Polygon(outline(MOUNTAIN), fc=color, ec="none", alpha=fade, zorder=2 + i * .05))
            if LANDMARKS[name] > SNOW_ABOVE:
                ax.add_patch(Polygon(outline(SNOW), fc="white", ec="none", alpha=fade, zorder=2.01 + i * .05))
    if top > 60 * EVEREST: # Keep Everest as a tiny white bump
        x = MOUNTAINS["Mt. Everest"][0]
        ax.add_patch(Polygon([(x - 7, GROUND), (x, GROUND + EVEREST * scale), (x + 7, GROUND)], fc="#cfd8e6", zorder=3))


def draw_landmarks(ax, times, totals, feet, before, top, Y):
    """A line and a name for each landmark, highlighted if I just passed it; skipping some if they are crowded."""
    used = []
    for name, height in sorted(LANDMARKS.items(), key=lambda item: (item[0] != "Mt. Everest", -item[1])):
        y = float(Y(height))
        too_low = height / top < .035 and name != "Mt. Everest"
        if height > top or too_low or y > HEIGHT - 172 or any(abs(y - other) < 38 for other in used):
            continue
        used.append(y)
        done, new = height <= feet, before < height <= feet
        passed = "passed " + month_name(times[np.argmax(totals >= height)]) if done else "still to come"
        color, alpha = GOLD if new else "white", 1 if done else .6
        ax.plot([20, WIDTH - 20], [y, y], color=color, alpha=.9 if new else .28 if done else .15,
                lw=2 if new else 1, ls=(0, (4, 4)), zorder=5)
        if y - GROUND < 30: # No room for two lines of text
            ax.text(24, y + 5, f"{name} · {passed}", color=color, size=10.5, weight="bold", zorder=8, alpha=alpha)
        else:
            how_high = f"{height:,} ft" if height < 100_000 else f"{height / MILE:.0f} miles"
            ax.text(24, y + 5, name, color=color, size=13, weight="bold", zorder=8, alpha=alpha)
            ax.text(24, y - 6, f"{how_high} · {passed}", color=PALE, size=10.5, va="top", zorder=8, alpha=alpha)


def draw_frame(times, totals, frame):
    """The picture for a `frame` of (time, feet, feet in the previous frame)."""
    now, feet, before = frame
    top = max(feet * 1.27, 5200)
    def Y(height): return GROUND + np.asarray(height) / top * (HEIGHT - GROUND - 40)
    years = max(now - times[0], MIN_YEARS) # The width of the x axis; it stretches once I get to the right side
    def X(time): return 275 + (np.asarray(time) - times[0]) / years * (WIDTH - 390)
    fig = plt.figure(figsize=(WIDTH / 100, HEIGHT / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    altitude = (np.arange(HEIGHT) - GROUND) / (HEIGHT - GROUND - 40) * top
    draw_sky(ax, np.clip(altitude / MILE, 0, None))
    draw_mountains(ax, top)
    ax.add_patch(Rectangle((0, 0), WIDTH, GROUND, fc=GRASS, zorder=4))
    draw_landmarks(ax, times, totals, feet, before, top, Y)

    # The road: level until the day of each ride, then up
    past = (times < now - 1e-9) & (totals <= feet)
    x = X(np.repeat([*times[past], now], 2))
    y = Y([0, *np.repeat(totals[past], 2), feet])
    ax.plot(x, y, color=ROAD, lw=11, solid_capstyle="round", zorder=6)
    ax.plot(x, y, color=GOLD, lw=1.6, ls=(0, (6, 5)), zorder=6.1)
    draw_cyclist(ax, x[-1] + 22, y[-1] + 5)
    for year in range(int(times[0]), int(times[0] + years) + 1): # Each label is at January 1, or my first ride
        ax.text(X(max(year, times[0])), GROUND / 2, str(year) if years < 8 else f"'{year % 100}", 
                color="white", size=11, ha="center", va="center", zorder=7)

    # The counters
    everests = int(feet // EVEREST)
    for down, text, size, color, weight in [
            (46, month_name(now), 20, "white", "bold"), (80, f"{feet:,.0f} ft", 20, "white", "normal"),
            (106, f"{feet / MILE:,.1f} miles up", 14, PALE, "normal"),
            (130, f"{everests} Everest{'' if everests == 1 else 's'}", 14, PALE, "normal")]:
        ax.text(24, HEIGHT - down, text, color=color, size=size, weight=weight, family="DejaVu Sans Mono", zorder=10)
    ax.set(xlim=(0, WIDTH), ylim=(0, HEIGHT))
    fig.canvas.draw()
    picture = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB").resize(SIZE, Image.LANCZOS)
    plt.close(fig)
    return picture


def limit_colors(picture):
    """Use few colors, as a GIF must, but always include the ones that matter in small areas."""
    keep = [round(255 * v) for c in (YELLOW, GOLD, "white", ROAD, OUTLINE, GRASS, "#e3bf4d", "#c8a94a", "#a18d4e", "#746b4f") for v in to_rgb(c)]
    palette = Image.new("P", (1, 1))
    palette.putpalette((keep + picture.quantize(COLORS).getpalette()[:3 * COLORS] + keep[:3] * 256)[:768])
    return picture.quantize(palette=palette, dither=Image.Dither.NONE)


def make_gif(path="total_climbing.gif"):
    """Write the animation, and update the player page."""
    times, totals = read_rides()
    frames, ms = plan_frames(times, totals)
    before = [-1] + [feet for _, feet in frames]
    with Pool(4) as pool:
        pictures = pool.map(partial(draw_frame, times, totals), [(t, f, b) for (t, f), b in zip(frames, before)], chunksize=8)
    update_player("climbing", pictures, [month_name(t) for t, _ in frames], ms[:-1] + [MONTH_MS], lossy=True)
    first, *rest = map(limit_colors, pictures)
    first.save(path, save_all=True, append_images=rest, duration=ms, loop=0)
    print(f"{path}: {len(frames)} frames; {totals[-1]:,} feet, {totals[-1] / MILE:.1f} miles, {totals[-1] / EVEREST:.1f} Everests")


if __name__ == "__main__":
    make_gif(*sys.argv[1:2])
