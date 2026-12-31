"""Write bike_player.html: a page to play, stop, step through, and reverse my bike animations.

explorer_tiles.py, wandrer_achievements.py, and total_climbing.py call `update_player` each time they
run. The page is a single file, with the pictures inside it, so it can be opened directly or put on any
site. Link to one animation with bike_player.html#tiles, #achievements, or #climbing.
"""

import base64
import io
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image

PLAYER = Path(__file__).resolve().parent / "bike_player.html"
TITLES = {"tiles": "Explorer tiles", "achievements": "Wandrer achievements", "climbing": "Total climbing"}
NOTEBOOK = "https://github.com/norvig/pytudes/blob/main/ipynb/Bike-Stats.ipynb"  # the page links back to it
PHOTOS = {"climbing": ("climbs_to_space.jpg", "Extra! Extra! Man climbs to space",  # file, text to click to reveal it,
                       "Parody front page of The Onion: Man Climbs to Space")}      # and description
KEY_EVERY = 12  # one complete picture in this many; the rest have only the changes since the last one


def encode(image, lossy=False):
    """An image as the text of a WebP file."""
    file = io.BytesIO()
    image.save(file, "WEBP", lossless=not lossy, quality=60)
    return base64.b64encode(file.getvalue()).decode("ascii")


def changes(before, after):
    """The `after` picture, but transparent wherever it is the same as `before`."""
    a, b = np.array(before.convert("RGB")), np.array(after.convert("RGB"))
    changed = (a != b).any(axis=2)
    return Image.fromarray(np.dstack([b * changed[..., None], changed * np.uint8(255)]).astype("uint8"), "RGBA")


def photo_tags():
    """The HTML for the PHOTOS, which are in the same folder as the page. Each is hidden until clicked."""
    return "\n".join(
        f'  <details class="photo" id="photo-{name}" hidden><summary>{text}</summary>'
        f'<img alt="{alt}" src="data:image/jpeg;base64,'
        f'{base64.b64encode((PLAYER.parent / file).read_bytes()).decode("ascii")}"></details>'
        for name, (file, text, alt) in PHOTOS.items())


def update_player(name, frames, labels, frame_ms, path=PLAYER, lossy=False):
    """Put one animation into the page, leaving the others as they were. `frame_ms` is one number, or
    a list with one for each frame. Use `lossy` if most of the picture changes in every frame: then
    each picture is complete, but slightly less sharp."""
    assert name in TITLES and len(frames) == len(labels)
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    data = dict(re.findall(r'<script type="application/json" id="data-(\w+)">(.*?)</script>', old))
    every = 1 if lossy else KEY_EVERY
    pictures = [encode(f.convert("RGB") if i % every == 0 else changes(frames[i - 1], f), lossy)
                for i, f in enumerate(frames)]
    data[name] = json.dumps({"title": TITLES[name], "width": frames[0].width, "height": frames[0].height,
                             "ms": frame_ms, "every": every, "labels": labels, "pictures": pictures})
    blocks = "\n".join(f'<script type="application/json" id="data-{n}">{data[n]}</script>'
                       for n in TITLES if n in data)
    path.write_text(PAGE.replace("NOTEBOOK", NOTEBOOK).replace("<!--PHOTOS-->", photo_tags())
                    .replace("<!--DATA-->", blocks), encoding="utf-8")
    print(f"{path.name}: updated {TITLES[name].lower()}, {len(frames)} pictures")


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bike animations</title>
<style>
  :root { color-scheme: light dark; --page: #f3f3f1; --ink: #1b1b1b; --quiet: #5c5c5c; --panel: #fff; --line: #bbb; --on: #b3261e; }
  @media (prefers-color-scheme: dark) {
    :root { --page: #1d1e20; --ink: #eee; --quiet: #aaa; --panel: #2b2d30; --line: #595c60; --on: #ff8a80; } }
  * { box-sizing: border-box; }
  body { margin: 0; padding: 10px; background: var(--page); color: var(--ink);
         font: 16px/1.4 -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; }
  main { max-width: 900px; margin: auto; }
  .row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; justify-content: center; margin: 8px 0; }
  button, select { font: inherit; color: var(--ink); background: var(--panel); border: 1px solid var(--line);
                   border-radius: 6px; min-height: 40px; padding: 4px 12px; cursor: pointer; }
  button svg { display: block; width: 20px; height: 20px; fill: currentColor; }
  button[aria-pressed=true] { border-color: var(--on); color: var(--on); box-shadow: inset 0 0 0 1px var(--on); }
  :focus-visible { outline: 3px solid #3b82f6; outline-offset: 2px; }
  #slider { flex: 1 1 200px; min-width: 0; height: 32px; accent-color: var(--on); }
  #label { min-width: 9.5em; text-align: right; font-variant-numeric: tabular-nums; }
  canvas { display: block; margin: auto; max-width: 100%; max-height: calc(100vh - 215px); min-height: 300px;
           object-fit: contain; background: #fff; border: 1px solid var(--line); }
  .photo { margin: 24px 0; text-align: center; }
  .photo summary { cursor: pointer; text-decoration: underline; }
  .photo img { display: block; margin: 12px auto; max-width: 100%; height: auto; border: 1px solid var(--line); }
  a { color: inherit; margin-right: 8px; }
  p { color: var(--quiet); font-size: 14px; text-align: center; margin: 8px 0; }
</style>
</head>
<body>
<main>
  <div class="row" id="choices" role="group" aria-label="Animation"><a href="NOTEBOOK">← Bike Stats notebook</a></div>
  <canvas id="picture" role="img"></canvas>
  <div class="row">
    <input type="range" id="slider" min="0" value="0" aria-label="Month">
    <output id="label" for="slider"></output>
  </div>
  <div class="row">
    <button id="first" title="First picture (Home)" aria-label="First picture"><svg viewBox="0 0 20 20"><path d="M3 3h3v14H3zM17 3v14L7 10z"/></svg></button>
    <button id="reverse" title="Play in reverse (R)" aria-label="Play in reverse" aria-pressed="false"><svg viewBox="0 0 20 20"><path d="M16 3v14L4 10z"/></svg></button>
    <button id="back" title="Back one step (left arrow)" aria-label="Back one step"><svg viewBox="0 0 20 20"><path d="M12 3v14L3 10zM14 3h3v14h-3z"/></svg></button>
    <button id="stop" title="Stop (space)" aria-label="Stop"><svg viewBox="0 0 20 20"><path d="M4 4h12v12H4z"/></svg></button>
    <button id="next" title="Forward one step (right arrow)" aria-label="Forward one step"><svg viewBox="0 0 20 20"><path d="M8 3v14l9-7zM3 3h3v14H3z"/></svg></button>
    <button id="play" title="Play (space)" aria-label="Play" aria-pressed="false"><svg viewBox="0 0 20 20"><path d="M4 3v14l12-7z"/></svg></button>
    <button id="last" title="Last picture (End)" aria-label="Last picture"><svg viewBox="0 0 20 20"><path d="M14 3h3v14h-3zM3 3v14l10-7z"/></svg></button>
    <label>Speed <select id="speed"><option value=".25">¼×</option><option value=".5">½×</option>
      <option value="1" selected>1×</option><option value="2">2×</option><option value="4">4×</option></select></label>
  </div>
  <p>Space plays or stops. Left and right arrows go one step. R plays in reverse. Home and End jump to the ends.</p>
<!--PHOTOS-->
  <noscript><p>This player needs JavaScript.</p></noscript>
</main>
<!--DATA-->
<script>
"use strict";
const $ = id => document.getElementById(id);
const canvas = $("picture"), pen = canvas.getContext("2d");
const shows = {};       // each animation: its data, its pictures (once loaded), and the month it is on
let show = null;        // the one on screen
let direction = 0;      // 1 playing, -1 in reverse, 0 stopped
let timer = 0;

for (const block of document.querySelectorAll('script[id^="data-"]')) {
  const name = block.id.slice(5), data = JSON.parse(block.textContent);
  shows[name] = {name, ...data, at: 0, loaded: null};
  const button = document.createElement("button");
  button.textContent = data.title;
  button.id = "choose-" + name;
  button.onclick = () => { history.replaceState(null, "", "#" + name); choose(name); };
  $("choices").append(button);
}

function load(s) {
  s.loaded ??= Promise.all(s.pictures.map(async text => {
    const image = new Image();
    image.src = "data:image/webp;base64," + text;
    await image.decode();
    return image;
  })).then(images => { s.images = images; });
  return s.loaded;
}

async function choose(name) {
  const s = shows[name];
  stop();
  show = s;
  for (const n in shows) $("choose-" + n).setAttribute("aria-pressed", n === name);
  for (const photo of document.querySelectorAll(".photo")) photo.hidden = photo.id !== "photo-" + name;
  $("label").textContent = "Loading…";
  try { await load(s); } catch { $("label").textContent = "Could not load"; return; }
  if (show !== s) return;            // another one was chosen while this one loaded
  canvas.width = s.width; canvas.height = s.height;
  s.drawn = -1;
  $("slider").max = s.images.length - 1;
  go(s.at);
  run(1);                            // play from the start, or from where this one was left
}

function go(i) {                     // show picture i, starting from the nearest complete one if need be
  if (!show?.images) return;
  i = Math.max(0, Math.min(show.images.length - 1, i));
  const key = i - i % show.every;
  const from = show.drawn >= key && show.drawn <= i ? show.drawn + 1 : key;
  for (let k = from; k <= i; k++) pen.drawImage(show.images[k], 0, 0);
  show.at = show.drawn = i;
  $("slider").value = i;
  $("slider").setAttribute("aria-valuetext", show.labels[i]);
  $("label").textContent = show.labels[i];
  canvas.setAttribute("aria-label", show.title + ", " + show.labels[i]);
}

function run(way) {
  if (!show?.images) return;
  stop();
  const end = show.images.length - 1;
  if (way > 0 && show.at === end) go(0);
  if (way < 0 && show.at === 0) go(end);
  direction = way;
  mark();
  wait();
}
function wait() { timer = setTimeout(tick, (show.ms[show.at] ?? show.ms) / $("speed").value); }
function tick() {
  go(show.at + direction);
  if (show.at === 0 || show.at === show.images.length - 1) stop(); else wait();
}
function stop() { clearTimeout(timer); direction = 0; mark(); }
function mark() {
  $("play").setAttribute("aria-pressed", direction > 0);
  $("reverse").setAttribute("aria-pressed", direction < 0);
}
function step(n) { stop(); go(show.at + n); }

const actions = {first: () => step(-Infinity), back: () => step(-1), next: () => step(1), last: () => step(Infinity),
                 stop, play: () => run(1), reverse: () => run(-1)};
for (const id in actions) $(id).onclick = actions[id];
$("slider").oninput = () => { stop(); go(+$("slider").value); };
$("speed").onchange = () => { if (direction) { clearTimeout(timer); wait(); } };
addEventListener("keydown", e => {
  if (e.metaKey || e.ctrlKey || e.altKey || e.target.id === "speed") return;
  if (e.key === " " && ["BUTTON", "SUMMARY"].includes(e.target.tagName)) return;  // space presses it
  const action = {" ": () => direction ? stop() : run(1), ArrowLeft: actions.back, ArrowRight: actions.next,
                  Home: actions.first, End: actions.last, r: actions.reverse, R: actions.reverse}[e.key];
  if (action) { e.preventDefault(); action(); }
});

const fromLink = () => { const n = location.hash.slice(1); return Object.hasOwn(shows, n) ? n : Object.keys(shows)[0]; };
addEventListener("hashchange", () => choose(fromLink()));
choose(fromLink());
</script>
</body>
</html>
"""
