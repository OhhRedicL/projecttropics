# Project Tropics Roleplay — Website

A modern, futuristic static website for **Project Tropics Roleplay**, a Los Angeles FiveM community.
No build step is needed: it is plain HTML, CSS and JavaScript and can be hosted anywhere (GitHub Pages, Netlify, Cloudflare Pages, etc.).

## Pages

| Page | File |
| --- | --- |
| Home | `index.html` |
| Departments (LAPD, LASD, CHP, LA Communications, Civilian Operations, DOT) | `departments.html` |
| Applications (tabbed, one tab per department + staff) | `applications.html` |
| Rosters (links to each department's FiveRoster page) | `rosters.html` |
| Penal Code (searchable, printable; opened from Resources) | `penal-code.html` |
| Community Rules (searchable) | `rules.html` |
| Resources (connect guide, documents, 10-codes, FAQ) | `resources.html` |
| Photo Gallery (filterable with lightbox) | `gallery.html` |

The header (with the glowing Discord button) and footer are shared across every page and live in `assets/js/main.js`.

## Quick setup

1. **Links**: open `assets/js/config.js` and set:
   - `discordInvite`: your Discord invite (used by every Discord button)
   - `connectCommand` / `fivemJoinUrl`: your cfx.re join code
   - `cfxCode`: just the code from your cfx.re link. When set, the home page shows live server status and player count
   - `applications`: links to each department's application form
   - `applicationsOpen`: set a department to `false` to mark it **Closed**
2. **Gallery**: see [Adding gallery photos](#adding-gallery-photos) below.
3. **Resource documents**: in `resources.html`, replace the `href="#"` on the document cards with links to your Penal Code, SOPs, etc.
4. **Content**: review the department divisions, requirements and rules, and edit them to match your community.

## Preview locally

Open `index.html` in a browser, or run:

```bash
python3 -m http.server 8000
```

Then visit http://localhost:8000.

## Brand colors

`#F6B057` · `#FCBD3D` · `#000000` · `#DE5FB9`. They are defined as CSS variables at the top of `assets/css/style.css`.

## Updating the penal code

The Penal Code page is built from the CAD charges export.

1. Export the charges CSV from the CAD and save it over `assets/data/penal-code.csv`.
2. From the repository root, run (use the export date):

```bash
python3 tools/build_penal_code.py assets/data/penal-code.csv "December 7, 2026"
```

This rewrites `assets/js/penal-code-data.js`. Chapter names are set at the top of `tools/build_penal_code.py`.

## Adding gallery photos

1. Save the screenshot from Discord (PNG, JPG or WebP).
2. Optional: rename the file to its caption, for example `Sunset Patrol on Vespucci.png`.
   Files named like `image.png` or `Screenshot_2026...png` show without a caption.
3. On github.com, open `assets/img/gallery/` and pick a category folder:
   `patrol`, `pursuits`, `civilian`, `events` or `scenery`.
4. Click **Add file → Upload files**, drag the screenshot in, and click **Commit changes**.

A GitHub Action (`.github/workflows/gallery.yml`) then converts it to a fast-loading WebP with a
thumbnail, removes the large original, and adds it to the gallery (newest first, and the 4 newest
appear on the home page). It is live about a minute later.

- **Change a caption or add a description:** edit `title` / `desc` in
  `assets/img/gallery/gallery.json`, or ask Claude.
- **Remove a photo:** delete its `.webp` file in the category folder; the gallery updates itself.
- **Run it locally:** `pip install Pillow` then `python3 tools/build_gallery.py`.
- If the Action cannot commit, set **Settings → Actions → General → Workflow permissions** to
  **Read and write permissions**.
