# Graphic Design Portfolio

A clean, fast portfolio website for a graphic designer: a filterable gallery with search, a full-screen
lightbox, an about section and contact links. It is a **scaffold**: drop your own design images into a
folder, run one command, and the gallery builds itself.

No frameworks, no build step and no npm. It is plain HTML, CSS and JavaScript, plus one small Python script.
It runs **fully offline**: double-click `index.html` and it opens in your browser straight from disk. It loads
no fonts, scripts or images from the internet. You can also put it online later if you want to (see below).

![Portfolio home page with the sample gallery](docs/screenshot.png)

| Lightbox with project details | |
|---|---|
| ![Lightbox](docs/screenshot-lightbox.png) | Click any card to open it full screen. Use ← / → (or swipe on a phone) to move between projects and Esc to close. |

> **Course:** this is a personal portfolio project and is not tied to a specific DIU course.
>
> This project was rebuilt in 2026 with AI assistance.

**Full guide: [GUIDE.md](GUIDE.md)**. It explains how the project was built (tools, structure, main steps, design choices) and gives a step-by-step guide to setting it up, adding your work and using it offline.

The 8 images that ship with the repo are **sample placeholders** (marked "SAMPLE"). They were made for
this scaffold, and the brands in them are fictional. They disappear automatically as soon as you add your own work.

---

## Features

- **Masonry gallery** that keeps each image's real shape (posters stay tall, banners stay wide).
- **Category filters** with counts, plus **search** across titles, descriptions, tools, client and year.
- **Lightbox** with title, category, description, client, year and tools. It supports the keyboard and swipe, and keeps focus inside the dialog.
- **Featured** projects are shown first, with a badge.
- **Light and dark theme**: it follows the visitor's system setting, and a toggle button remembers their choice.
- **Responsive**: 3 columns on desktop, 2 on tablet and 1 on phone.
- **One-file profile**: your name, about text, skills, tools, accent colour and social links all live in `data/profile.js`.
- **Accessible and safe**: semantic HTML, alt text, a skip link and reduced-motion support. All text is inserted with `textContent`, never `innerHTML`.
- **Gallery builder** (`tools/build_gallery.py`) that reads image sizes, keeps the text you wrote and tidies up deleted files.

## Quick start: add your work in 3 steps

You need [Python 3](https://www.python.org/downloads/) (any recent version, nothing to `pip install`).

**1. Put your images in a category folder**

```
images/
├── branding/        lumen-logo.png, nodi-brand-board.jpg
├── posters/         01-design-week.jpg, 02-music-fest.webp
├── social-media/
├── illustration/
├── ui-ux/
└── print/
```

- The folder name is the category. Create any new folder you like, for example `images/packaging/`.
- The file name becomes the title: `02-music-fest.webp` becomes "Music Fest". A leading number such as `02-` only sets the order.
- Supported formats: JPG, PNG, WebP, GIF, SVG and AVIF. Export source files (PSD, AI, Figma, PDF) to one of these first.
- Keep files small for a fast site: about **2000 px on the long side**, JPG or WebP at **quality 80**. The script warns about files over 3 MB.

**2. Build the gallery**

```bash
python tools/build_gallery.py
```

This writes `data/gallery.json`, the file you edit, and `data/gallery.js`, the file the page loads. The sample
placeholders are removed automatically once real work exists.

**3. Describe your projects (optional, but recommended)**

Open `data/gallery.json` and fill in the empty fields:

```json
{
  "file": "images/posters/01-design-week.jpg",
  "category": "posters",
  "title": "Design Week 2026",
  "description": "Event poster for a three-day design festival. Swiss grid, one bold colour.",
  "alt": "Poster with a large red circle and the words Design Week 2026",
  "client": "DIU Design Club",
  "year": "2026",
  "tools": ["Adobe Illustrator", "Photoshop"],
  "featured": true
}
```

Then run `python tools/build_gallery.py` again. The text you write is **kept every time you run the script**.
It is kept even when you rename a category folder or move a file to another category. Items whose image you deleted are removed.

| Field | What it does |
|---|---|
| `title` | Card and lightbox title. |
| `description` | Shown in the lightbox, and searched. |
| `alt` | Alt text for screen readers (defaults to the title). Describe what the image shows. |
| `client`, `year`, `tools` | Shown in the lightbox, and searched. |
| `featured` | `true` puts the project first, with a "Featured" badge. |
| `thumb` | Optional smaller image for the grid, for example `images/posters/thumbs/poster.jpg`. The full `file` still opens in the lightbox. |
| `file`, `category`, `width`, `height` | Filled in by the script. Don't edit these. |

The order of items in `gallery.json` is the order on the page (featured items come first). Move whole `{ ... }`
blocks to reorder.

Useful options:

```bash
python tools/build_gallery.py --dry-run          # show what would change, write nothing
python tools/build_gallery.py --include-samples  # keep the samples next to your work
python tools/build_gallery.py --no-samples       # never show the samples
```

## Make it yours: `data/profile.js`

Everything about you is in one file:

```js
window.PROFILE = {
  name: "Your Name",
  title: "Graphic Designer",
  location: "Dhaka, Bangladesh",
  tagline: "Brand identities, posters and social media designs with a clear idea behind every pixel.",
  accent: "#ff5a36",                 // main colour of buttons, links and highlights
  about: ["First paragraph…", "Second paragraph…"],
  skills: ["Brand identity", "Poster design", ...],
  tools: ["Adobe Illustrator", "Figma", ...],
  education: "B.Sc. in …, Daffodil International University",
  email: "your.email@example.com",   // leave "" to hide the button
  contactText: "Have a project in mind…",
  links: { behance: "", dribbble: "", instagram: "", linkedin: "", github: "https://github.com/Mezba1565" },
  categoryLabels: { "ui-ux": "UI / UX", ... },   // display names for category folders
  categoryOrder: ["branding", "posters", ...]     // order of the filter buttons
};
```

Empty links are hidden. You can add other keys such as `facebook`, `youtube`, `x` or `website` to `links`.

> Your email address will be public on the website and in this repository once you push it. Use an
> address you are happy to share, or leave `email` empty and rely on LinkedIn or Behance.

## Run it (offline)

- **Simplest:** double-click `index.html`. It works straight from disk (`file://`), with Wi-Fi off.
- **Local web server** (optional, closest to a hosted site):

  ```bash
  python -m http.server 8000
  ```

  Then open <http://127.0.0.1:8000>.

## Optional: publish it free on GitHub Pages

The portfolio does not need hosting. GitHub Pages is **not** switched on for this repository. If you
later want a public website, you can turn it on yourself:

1. Push the repository to GitHub.
2. On GitHub, go to **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**, then `main` and `/ (root)`, and click **Save**.
4. After a minute the site is live at `https://<your-username>.github.io/graphic-design-portfolio/`.

Keep the empty `.nojekyll` file: without it GitHub Pages skips folders that start with `_`, and the
sample images in `images/_samples/` would not load.

Every time you add work, run `python tools/build_gallery.py`. If Pages is on, commit and push and the site
updates by itself.

## Project structure

```
graphic-design-portfolio/
├── index.html              Page structure (header, hero, gallery, about, contact, lightbox)
├── css/style.css           All styles: light/dark theme, masonry grid, lightbox, responsive rules
├── js/app.js               Renders profile + gallery, filters, search, lightbox, theme toggle
├── data/
│   ├── profile.js          ← edit: your name, about, skills, links, accent colour
│   ├── gallery.json        ← edit: titles, descriptions, tools, featured (made by the script)
│   └── gallery.js          generated from gallery.json, do not edit
├── images/
│   ├── branding/ posters/ social-media/ illustration/ ui-ux/ print/   ← your work goes here
│   └── _samples/           sample placeholders + samples.json (hidden once you add work)
├── tools/build_gallery.py  scans images/, reads sizes, merges your text, writes data/
└── docs/                   README screenshots
```

### How it works

- `build_gallery.py` reads each image's width and height from the file header: PNG, JPEG (including the
  phone-photo EXIF rotation), WebP, GIF, SVG and AVIF. It uses only the Python standard library.
  The page reserves the right space for each card before the image loads, so the layout does not jump.
- The gallery data is written to a `.js` file (`window.GALLERY = [...]`), not only JSON. Browsers block
  `fetch()` of local files, so this is what lets the site work when opened by double-click.
- The grid is CSS multi-column layout (`columns: 3 300px`). Images are lazy-loaded.

## Develop it further

Ideas, roughly from easy to harder:

- **Thumbnails:** export smaller copies into `images/<category>/thumbs/` and set `thumb` for each item,
  or extend the script to make them automatically with [Pillow](https://pypi.org/project/Pillow/).
- **Case-study pages:** give big projects a page of their own with process sketches, mockups and results.
  Add a `link` field and open it from the lightbox.
- **Multiple images per project:** turn `file` into a list and add a small carousel in the lightbox.
- **Contact form:** connect a form service such as Formspree, which needs no server.
- **Deep links:** put the open project in the URL (`#poster-design-week`) so you can share one piece directly.
- **Analytics:** add a privacy-friendly counter such as GoatCounter to see which work gets viewed.
- **Bangla / English toggle:** keep both texts in `profile.js` and switch with a button.
- **Custom domain:** point your own domain at GitHub Pages under **Settings → Pages → Custom domain**.

## License

The **code** is released under the [MIT License](LICENSE). The **artwork you add** stays yours: it is not
covered by the MIT License (see the note in `LICENSE`). The sample placeholders in `images/_samples/` may be
reused freely.
