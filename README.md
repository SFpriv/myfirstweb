# Hobbies — a one-page site

Plain HTML, CSS and a little JavaScript. No build step, no frameworks, no
dependencies, no tracking. Open `index.html` in a browser to see it.

## Files

| File | What it is |
| --- | --- |
| `index.html` | All the content. Look for `<!-- EDIT: ... -->` comments. |
| `styles.css` | All the styling. Colours live in `:root` at the top. |
| `main.js` | Scroll-in animations and the footer year. |
| `_headers` | Security + caching headers Cloudflare applies automatically. |
| `robots.txt` | Currently asks search engines **not** to index the site. |

## Putting it on Cloudflare

The upload route — no account keys, no command line, no Node needed.

1. Go to **dash.cloudflare.com** and sign in (or create an account).
2. In the sidebar open **Workers & Pages**, then **Create** → **Pages** →
   **Upload assets**. (Cloudflare tweaks these labels now and then; you're
   looking for the Pages option that uploads files directly rather than
   connecting to Git.)
3. Give the project a name. **This name becomes the web address**
   — `whatever-you-type.pages.dev` — so pick something that isn't your name.
4. Drag this whole folder onto the upload box and click **Deploy**.
5. It goes live at `https://your-project-name.pages.dev`.

To update it later: change the files, then open the project in Cloudflare and
use **Create deployment** to upload the folder again.

### Custom domain (optional)

If you buy a domain, add it under the project's **Custom domains** tab.
Registering a domain normally requires real contact details — most registrars
offer free WHOIS privacy, which keeps those details off public records. The
free `.pages.dev` address avoids the question entirely.

## Making it yours

**Text** — open `index.html` and search for `EDIT`. Each hobby section has a
headline, a paragraph, and a row of small tags you can rewrite.

**Colours** — `styles.css`, the `:root` block at the top. `--accent` is the
blue used for buttons, links and section labels.

**Real photos** in the gallery — drop image files next to `index.html`, then
replace a coloured tile like this:

```html
<!-- before -->
<figure class="tile g2"></figure>

<!-- after -->
<figure class="tile"><img src="skatepark.jpg" alt="A skatepark at sunset"></figure>
```

...and add this once to `styles.css`:

```css
.tile img { width: 100%; height: 100%; object-fit: cover; display: block; }
```

Photos can carry hidden EXIF data — including GPS coordinates of where they
were taken. Worth stripping before uploading: on a Mac, open the image in
Preview → **Tools ▸ Show Inspector** → the **ⓘ** tab, and remove location info
if it's there.
