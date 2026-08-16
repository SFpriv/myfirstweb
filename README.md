# Hobbies — a small site

Nine plain HTML pages: a hub, plus one page per hobby. No frameworks, no
dependencies, no analytics, and no requests to any other server. Open
`index.html` in a browser to see it.

## Files

| File | What it is |
| --- | --- |
| `index.html` | The hub — hero, the grid of all eight, and "Currently". |
| `piano.html` … `cars.html` | One page per hobby, in site order. |
| `styles.css` | All the styling. Theme colours are in `:root` at the top. |
| `main.js` | Theme toggle, scroll progress, parallax, arrow-key navigation. |
| `build.py` | Regenerates the nine pages. Optional — see below. |
| `img/` | Photographs. Each has a full-size and an `-800` version. |
| `_headers` | Security + caching headers Cloudflare applies automatically. |
| `robots.txt` | Currently asks search engines **not** to index the site. |

## Getting around

Every hobby page has the full list in the top nav, with the current one lit.
At the bottom there's a **guider**: previous on the left, next on the right,
and "All 8" in the middle. It wraps around, so you can keep going in either
direction forever. The **left and right arrow keys** do the same thing.

## build.py — optional, but it saves pain

Nine pages share a nav, a footer and a guider. Editing that markup nine times
by hand is how pages drift out of sync, so the script generates all of them
from one list at the top of the file:

```bash
python3 build.py
```

It also derives, for every photo: an 800px-wide copy for phones, and a 20px
blurred placeholder inlined into the page so images fade in instead of
popping. It only needs `sips`, which macOS already has.

**You can ignore the script completely** and hand-edit the `.html` files —
just don't re-run it afterwards, or your edits get overwritten.

### Changing the words

Either edit the generated `.html` files directly (look for `EDIT` comments),
or edit the `HOBBIES` list in `build.py` and re-run. Each entry has a
headline, a one-line blurb for the hub card, a longer paragraph, and three
short detail rows.

### Adding or removing a hobby

In `build.py`, add an entry to `HOBBIES` and drop a photo in `img/`. The nav,
the hub grid, the numbering and the guider all update themselves. Removing one
is just deleting its entry — then delete the leftover `.html` file by hand.

### Swapping in your own photos

Put your photo in `img/` using the same name as the one it replaces, delete
the old `-800` version so it gets rebuilt, and re-run the script:

```bash
sips --resampleWidth 1400 -s format jpeg -s formatOptions 80 ~/Desktop/mine.jpg --out "img/piano-keys.jpg"
```

If your photo is a different shape, update that entry's `ratio` in `build.py`
to `width/height` — it's what stops the page jumping around while images load.

## Light and dark

The site follows your system setting, and the moon/sun button in the nav
overrides it. That choice is remembered and applied before the first paint, so
there's no flash of the wrong theme on reload.

## Putting it on Cloudflare

The upload route — no account keys, no command line, no Node needed.

1. Go to **dash.cloudflare.com** and sign in (or create an account).
2. In the sidebar open **Workers & Pages**, then **Create** → **Pages** →
   **Upload assets**. (Cloudflare renames these labels now and then; you want
   the Pages option that uploads files directly rather than connecting to Git.)
3. Give the project a name. **This name becomes the web address**
   — `whatever-you-type.pages.dev` — so pick something that isn't your name.
4. Drag this whole folder onto the upload box and click **Deploy**.
5. It goes live at `https://your-project-name.pages.dev`.

`build.py` does **not** need to run on Cloudflare — it's an authoring tool.
Cloudflare just serves the finished `.html` files.

To update later: change things, re-run the script if you use it, then use
**Create deployment** in Cloudflare to upload the folder again.

### Custom domain (optional)

Add one under the project's **Custom domains** tab. Registering a domain
normally requires real contact details — most registrars offer free WHOIS
privacy, which keeps those out of public records. The free `.pages.dev`
address avoids the question entirely.

## Photographs

From [Unsplash](https://unsplash.com), under the Unsplash Licence: free to
use, no permission or attribution required. They're downloaded into `img/`, so
the site depends on no outside service.

They're placeholders for your own shots. One thing worth knowing before you
upload your own: photos can carry hidden EXIF data, including the GPS
coordinates of where they were taken. On a Mac you can check and strip it in
Preview → **Tools ▸ Show Inspector** → the **ⓘ** tab.
