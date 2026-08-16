#!/usr/bin/env python3
"""Generates the site's HTML pages from the HOBBIES list below.

Why this exists: nine pages share a nav, a footer and a guider. Editing that
markup nine times by hand is how pages drift out of sync. Change it once here
and re-run.

    python3 build.py

It also derives, for every photo in img/:
  - an 800px-wide copy for phones (skipped if already present)
  - a 20px blurred placeholder, inlined as base64 so images fade in
    instead of popping

Needs macOS `sips`, which is already installed. No other dependencies.

You can ignore this script entirely and hand-edit the generated .html files —
just don't re-run it afterwards, or your edits get overwritten.
"""

import base64
import html
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent
IMG = ROOT / "img"

# ─────────────────────────────────────────────────────────────────────
#  EDIT HERE. Order below is the order of the site.
#    slug     — the page filename, e.g. piano.html
#    photo    — file in img/ without the .jpg
#    ratio    — "width/height" of that photo, keeps the layout from jumping
#    extras   — supporting photos shown further down the page
# ─────────────────────────────────────────────────────────────────────

HOBBIES = [
    dict(
        slug="piano", name="Piano", tag="Music",
        photo="piano-keys", ratio="1400/880",
        alt="Close-up of piano keys in high-contrast black and white",
        title="Keys,<br>most evenings.",
        blurb="One bar at a time.",
        lede="Learning a piece one bar at a time, hands apart, slower than feels "
             "reasonable — until one day they aren't. Then it is just playing.",
        meta=[("Practice", "most evenings"), ("Method", "hands apart, slowly"),
              ("Tempo", "eventually")],
        extras=[],
    ),
    dict(
        slug="math", name="Math", tag="Numbers",
        photo="math-blackboard", ratio="1400/788",
        alt="A blackboard densely covered in handwritten equations",
        title="Math,<br>for the fun of it.",
        blurb="Problems that won't budge.",
        lede="There is a particular quiet that comes from a problem that will not "
             "budge, and a particular noise when it finally does. Worth the hours "
             "in between.",
        meta=[("Favourite bit", "the click"), ("Tools", "pencil and paper"),
              ("Eraser", "heavily used")],
        extras=[],
    ),
    dict(
        slug="science", name="Science", tag="How things work",
        photo="science-petri", ratio="1400/933",
        alt="A petri dish of colonies photographed against black",
        title="Why<br>things work.",
        blurb="Reading past the summary.",
        lede="Half curiosity, half stubbornness. Reading past the summary until the "
             "mechanism actually makes sense, then explaining it to somebody who "
             "did not ask.",
        meta=[("Approach", "read the method"), ("Attention span", "narrow, infinite"),
              ("Questions", "more than answers")],
        extras=[],
    ),
    dict(
        slug="words", name="Words", tag="Reading & writing",
        photo="words-notebook", ratio="1400/933",
        alt="An open blank notebook with a pen and pencils on a wooden desk",
        title="Words,<br>both ways.",
        blurb="More started than finished.",
        lede="Reading far more than gets finished, writing far less than gets "
             "started. The notebook fills up anyway.",
        meta=[("Reading", "several at once"), ("Writing", "when it insists"),
              ("Finished", "occasionally")],
        extras=[],
    ),
    dict(
        slug="frames", name="Frames", tag="Art & photography",
        photo="frames-camera", ratio="1400/2100",
        alt="An old folding camera photographed in low light",
        title="Frames<br>worth keeping.",
        blurb="Mostly light and accidents.",
        lede="A camera roll that is mostly light, colour and happy accidents — plus "
             "a sketchbook that never quite fills up.",
        meta=[("Subject", "light, mostly"), ("Keeper rate", "low, honestly"),
              ("Sketchbook", "page nine")],
        extras=[("g-film", "1400/2022", "A film camera beside prints and negatives")],
    ),
    dict(
        slug="play", name="Play", tag="Games & building",
        photo="play-controller", ratio="1400/933",
        alt="Macro photograph of a game controller thumbstick",
        title="Play it.<br>Then build it.",
        blurb="Then taking it apart.",
        lede="Half the fun is the game. The other half is wondering how it works, "
             "opening an editor, and finding out the hard way.",
        meta=[("Mode", "co-op, mostly"), ("Also", "small side projects"),
              ("Rule", "ship something")],
        extras=[("g-pad", "1400/788", "A black game controller resting in dim light")],
    ),
    dict(
        slug="outside", name="Outside", tag="Sport & outdoors",
        photo="outside-ridges", ratio="1400/1050",
        alt="Layered blue mountain ridges rising above low cloud",
        title="Outside,<br>most days.",
        blurb="The good kind of tired.",
        lede="Early starts, long routes, and the good kind of tired. No screens, no "
             "notifications — just whatever the weather decides to do.",
        meta=[("Start", "before it is warm"), ("Terrain", "trails and hills"),
              ("Weather", "not consulted")],
        extras=[("hero-ridge", "2200/1467", "Mountain ridges fading into layers of mist at sunrise"),
                ("g-pines", "1400/933", "Pine trees along a misty mountain path"),
                ("g-meadow", "1400/933", "A hillside meadow under drifting fog")],
    ),
    dict(
        slug="cars", name="Cars", tag="Cars & motorsport",
        photo="cars-headlight", ratio="1400/2099",
        alt="Close-up of a vintage car headlight against a black background",
        title="Engines,<br>and the noise.",
        blurb="Old shapes, loud Sundays.",
        lede="Old shapes, new tech, and a race weekend that reliably ruins a Sunday "
             "lie-in. Some of it is driving; a lot of it is just looking.",
        meta=[("Era", "the older the better"), ("Sunday", "race day"),
              ("Garage", "aspirational")],
        extras=[],
    ),
]

# The hub hero sits directly behind the glass nav, so it needs texture and
# colour at the top of frame — over flat dark sky the material has nothing
# to refract and the bar just reads as a dark strip.
# Heroes whose top-of-frame is bright, where the nav should flip to a light
# pane with dark text instead of a dark scrim with white text.
BRIGHT_TOP = {"piano", "words", "__home__"}

HOME_PHOTO = "g-peak"
HOME_RATIO = "1400/787"
HOME_ALT = "A mountain peak wrapped in cloud at dusk"


# ── image derivatives ────────────────────────────────────────────────

def sips(*args):
    subprocess.run(["sips", *args], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def ensure_800(stem):
    src, out = IMG / f"{stem}.jpg", IMG / f"{stem}-800.jpg"
    if src.exists() and not out.exists():
        sips("--resampleWidth", "800", "-s", "format", "jpeg",
             "-s", "formatOptions", "78", str(src), "--out", str(out))
        print(f"  made {out.name}")


def lqip(stem, cache={}):
    """20px-wide blurred stand-in, base64'd for inlining."""
    if stem in cache:
        return cache[stem]
    src = IMG / f"{stem}.jpg"
    if not src.exists():
        cache[stem] = ""
        return ""
    with tempfile.TemporaryDirectory() as td:
        tiny = Path(td) / "t.jpg"
        sips("--resampleWidth", "20", "-s", "format", "jpeg",
             "-s", "formatOptions", "45", str(src), "--out", str(tiny))
        cache[stem] = "data:image/jpeg;base64," + base64.b64encode(tiny.read_bytes()).decode()
    return cache[stem]


# ── markup helpers ───────────────────────────────────────────────────

def shot(stem, ratio, alt, sizes, *, hero=False, parallax="0.55", eager=False):
    w, h = ratio.split("/")
    cls = "shot shot--hero" if hero else "shot"
    style = f'--lqip:url(\'{lqip(stem)}\')' + ("" if hero else f";--ar:{ratio}")
    loading = "" if eager else ' loading="lazy"'
    prio = ' fetchpriority="high"' if eager else ""
    return f'''<figure class="{cls}" style="{style}">
      <div class="shot__par" data-par="{parallax}">
        <img src="img/{stem}.jpg"
             srcset="img/{stem}-800.jpg 800w, img/{stem}.jpg {w}w"
             sizes="{sizes}" width="{w}" height="{h}"
             alt="{html.escape(alt)}"{loading}{prio} decoding="async">
      </div>
    </figure>'''


def nav(active):
    links = "\n".join(
        f'      <a href="{h["slug"]}.html"'
        + (' aria-current="page"' if h["slug"] == active else "")
        + f'><span>{i:02d}</span> {h["name"]}</a>'
        for i, h in enumerate(HOBBIES, 1))
    return f'''<header class="nav">
  <div class="nav__inner">
    <a class="nav__mark" href="index.html" aria-label="All hobbies">
      <svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true">
        <circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.6"/>
        <circle cx="12" cy="12" r="2.2" fill="currentColor"/>
      </svg>
    </a>
    <nav class="nav__links" aria-label="Hobbies">
{links}
    </nav>
    <button class="toggle" id="theme-toggle" type="button" aria-label="Switch colour theme" aria-pressed="false">
      <svg class="toggle__sun" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
        <circle cx="12" cy="12" r="4.4" fill="currentColor"/>
        <g stroke="currentColor" stroke-width="1.7" stroke-linecap="round">
          <path d="M12 2.4v2.4M12 19.2v2.4M2.4 12h2.4M19.2 12h2.4M5.2 5.2l1.7 1.7M17.1 17.1l1.7 1.7M18.8 5.2l-1.7 1.7M6.9 17.1l-1.7 1.7"/>
        </g>
      </svg>
      <svg class="toggle__moon" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true">
        <path fill="currentColor" d="M20.7 14.6A8.8 8.8 0 0 1 9.4 3.3a8.8 8.8 0 1 0 11.3 11.3Z"/>
      </svg>
    </button>
  </div>
</header>'''


def head(title, desc, preload=None, body_class=""):
    pre = ""
    if preload:
        stem, ratio = preload
        w = ratio.split("/")[0]
        pre = (f'\n<link rel="preload" as="image" href="img/{stem}.jpg"\n'
               f'      imagesrcset="img/{stem}-800.jpg 800w, img/{stem}.jpg {w}w"\n'
               f'      imagesizes="100vw" fetchpriority="high">')
    body_open = f'<body class="{body_class}">' if body_class else "<body>"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0a0a0b" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='9' fill='%230a0a0b'/%3E%3Ccircle cx='16' cy='16' r='7' fill='none' stroke='%23fff' stroke-width='2'/%3E%3C/svg%3E">{pre}
<link rel="stylesheet" href="styles.css">
<script>
  /* Applied before first paint so the chosen theme never flashes. */
  try {{
    var t = localStorage.getItem('theme');
    if (t) document.documentElement.setAttribute('data-theme', t);
  }} catch (e) {{}}
</script>
</head>
{body_open}

<a class="skip-link" href="#main">Skip to content</a>
<div class="progress" aria-hidden="true"><span id="progress-bar"></span></div>

<!-- Displacement map for true refraction. main.js only switches this on in
     Chromium; everywhere else the plain blur is used and this sits unread.
     R encodes horizontal displacement (0=left, 128=none, 255=right); G is
     held flat at 128 so nothing shifts vertically. -->
<svg width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute">
  <filter id="glass-lens" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feImage preserveAspectRatio="none" result="map"
      href="data:image/svg+xml;utf8,&lt;svg xmlns='http://www.w3.org/2000/svg' width='120' height='48'&gt;&lt;defs&gt;&lt;linearGradient id='l' x1='0' y1='0' x2='1' y2='0'&gt;&lt;stop offset='0' stop-color='rgb(0,128,128)'/&gt;&lt;stop offset='0.5' stop-color='rgb(128,128,128)'/&gt;&lt;stop offset='1' stop-color='rgb(255,128,128)'/&gt;&lt;/linearGradient&gt;&lt;/defs&gt;&lt;rect width='120' height='48' fill='url(%23l)'/&gt;&lt;/svg&gt;"/>
    <feDisplacementMap in="SourceGraphic" in2="map" scale="18"
                       xChannelSelector="R" yChannelSelector="G"/>
  </filter>
</svg>
'''


FOOT = '''
<footer class="foot">
  <p>Made for fun. Hosted on the open web.</p>
  <p><span id="year">2026</span> &middot; Photographs via Unsplash</p>
</footer>

<script src="main.js" defer></script>
</body>
</html>
'''


# ── page builders ────────────────────────────────────────────────────

def build_hobby(i, h):
    prev = HOBBIES[i - 1]
    nxt = HOBBIES[(i + 1) % len(HOBBIES)]
    n, total = i + 1, len(HOBBIES)

    meta = "\n".join(f"          <li><span>{k}</span><span>{v}</span></li>"
                     for k, v in h["meta"])

    extras = ""
    if h["extras"]:
        tiles = "\n".join(
            f'      <figure class="shot plate" style="--lqip:url(\'{lqip(s)}\');--ar:{r}">\n'
            f'        <img src="img/{s}.jpg" srcset="img/{s}-800.jpg 800w, img/{s}.jpg {r.split("/")[0]}w"\n'
            f'             sizes="(max-width:700px) 92vw, 44vw" width="{r.split("/")[0]}" height="{r.split("/")[1]}"\n'
            f'             alt="{html.escape(a)}" loading="lazy" decoding="async">\n'
            f'      </figure>' for s, r, a in h["extras"])
        extras = f'''
  <section class="plates">
    <div class="plates__grid">
{tiles}
    </div>
  </section>
'''

    return (
        head(f'{h["name"]} — Hobbies', h["lede"][:150],
             preload=(h["photo"], h["ratio"]), body_class="has-dock")
        + nav(h["slug"]) + f'''
<main id="main">

  <section class="phero" data-tone="{'bright' if h['slug'] in BRIGHT_TOP else 'dark'}">
    {shot(h["photo"], h["ratio"], h["alt"], "100vw", hero=True, parallax="1", eager=True)}
    <div class="hero__veil" aria-hidden="true"></div>
    <div class="phero__copy">
      <p class="micro reveal">{n:02d} / {total:02d} &mdash; {h["tag"]}</p>
      <h1 class="reveal">{h["title"]}</h1>
    </div>
  </section>

  <section class="read">
    <div class="read__inner">
      <!-- EDIT: this is the {h["name"]} page. Change the words freely. -->
      <p class="lede reveal">{h["lede"]}</p>
      <ul class="meta reveal">
{meta}
      </ul>
    </div>
  </section>
{extras}
  <nav class="guider" aria-label="Move between hobbies">
    <a class="guider__step" href="{prev["slug"]}.html" rel="prev" data-guide="prev"
       aria-label="Previous: {prev["name"]}">
      <span class="guider__arrow" aria-hidden="true">&larr;</span>
      <span class="guider__name">{prev["name"]}</span>
    </a>
    <a class="guider__all" href="index.html">All {total}</a>
    <a class="guider__step guider__step--next" href="{nxt["slug"]}.html" rel="next" data-guide="next"
       aria-label="Next: {nxt["name"]}">
      <span class="guider__name">{nxt["name"]}</span>
      <span class="guider__arrow" aria-hidden="true">&rarr;</span>
    </a>
  </nav>

</main>
''' + FOOT)


def build_home():
    cards = "\n".join(f'''        <li class="reveal">
          <a class="card" href="{h["slug"]}.html">
            <figure class="shot card__shot" style="--lqip:url('{lqip(h["photo"])}');--ar:{h["ratio"]}">
              <img src="img/{h["photo"]}-800.jpg" width="800"
                   height="{round(800 * int(h["ratio"].split("/")[1]) / int(h["ratio"].split("/")[0]))}"
                   alt="{html.escape(h["alt"])}" loading="lazy" decoding="async">
            </figure>
            <span class="card__no">{i:02d}</span>
            <h2 class="card__name">{h["name"]}</h2>
            <p class="card__blurb">{h["blurb"]}</p>
          </a>
        </li>''' for i, h in enumerate(HOBBIES, 1))

    return (
        head("Hobbies", "Eight things worth making time for.",
             preload=(HOME_PHOTO, HOME_RATIO))
        + nav(None) + f'''
<main id="main">

  <section class="hero" id="top" data-tone="{'bright' if '__home__' in BRIGHT_TOP else 'dark'}">
    {shot(HOME_PHOTO, HOME_RATIO, HOME_ALT, "100vw", hero=True, parallax="1", eager=True)}
    <div class="hero__veil" aria-hidden="true"></div>
    <div class="hero__copy">
      <p class="micro reveal">Hobbies &mdash; a running list</p>
      <h1 class="reveal">Things worth<br>the time.</h1>
      <p class="hero__sub reveal">Eight ways to spend the hours that aren't spoken for.</p>
    </div>
    <div class="hero__foot">
      <span class="micro">Scroll</span>
      <span class="hero__rule" aria-hidden="true"></span>
    </div>
  </section>

  <section class="statement">
    <p class="reveal">
      No CV, no contact form, no pitch. Just the things that
      <em>reliably</em> eat a weekend &mdash; one page each.
    </p>
  </section>

  <section class="hub" id="all">
    <p class="micro reveal">All {len(HOBBIES)}</p>
    <ul class="cards">
{cards}
    </ul>
  </section>

  <section class="now" id="currently">
    <p class="micro reveal">Currently</p>
    <!-- EDIT: three lines, change them whenever -->
    <ol class="now__list">
      <li class="reveal"><span class="now__no">01</span><span class="now__what">Learning a new piece</span><span class="now__note">Slowly. Then all at once, hopefully.</span></li>
      <li class="reveal"><span class="now__no">02</span><span class="now__what">Chasing a personal best</span><span class="now__note">The clock has been rude about it.</span></li>
      <li class="reveal"><span class="now__no">03</span><span class="now__what">Filling a sketchbook</span><span class="now__note">Nine pages down, plenty to go.</span></li>
    </ol>
  </section>

</main>
''' + FOOT)


def main():
    if not shutil.which("sips"):
        raise SystemExit("This script needs macOS `sips`.")

    for h in HOBBIES:
        ensure_800(h["photo"])
        for s, _, _ in h["extras"]:
            ensure_800(s)
    ensure_800(HOME_PHOTO)

    (ROOT / "index.html").write_text(build_home())
    print("wrote index.html")
    for i, h in enumerate(HOBBIES):
        (ROOT / f'{h["slug"]}.html').write_text(build_hobby(i, h))
        print(f'wrote {h["slug"]}.html')
    print(f"\n{len(HOBBIES) + 1} pages generated.")


if __name__ == "__main__":
    main()
