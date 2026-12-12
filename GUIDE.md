# Guide: how the graphic design portfolio was built, and how to use it offline

This guide has two parts. **Part 1** explains how the project was made: the tools, the structure, the
main steps and the design choices. **Part 2** is a step-by-step guide to setting it up, adding your own
work and viewing it on a computer with no internet connection.

> **Course:** this is a personal portfolio project and is not tied to a specific DIU course.
>
> This project was rebuilt in 2026 with AI assistance.

Contents

- [Part 1: How it was built](#part-1-how-it-was-built)
  - [Tools](#tools)
  - [Structure](#structure)
  - [Main steps](#main-steps)
  - [Design choices](#design-choices)
- [Part 2: Install, run and use it offline](#part-2-install-run-and-use-it-offline)
  - [Step 1: Get the project](#step-1-get-the-project)
  - [Step 2: Open it](#step-2-open-it)
  - [Step 3: Install Python (for the gallery builder)](#step-3-install-python-for-the-gallery-builder)
  - [Step 4: Add your profile](#step-4-add-your-profile)
  - [Step 5: Add your design images](#step-5-add-your-design-images)
  - [Step 6: Build the gallery](#step-6-build-the-gallery)
  - [Step 7: Describe each project](#step-7-describe-each-project)
  - [Step 8: Check the result](#step-8-check-the-result)
  - [Step 9: Keep a backup](#step-9-keep-a-backup)
  - [Troubleshooting](#troubleshooting)

---

## Part 1: How it was built

### Tools

| Tool | Used for |
| --- | --- |
| **HTML5** | The page structure: header, introduction, gallery, about, contact and the lightbox dialog. |
| **CSS3** (no framework) | Layout, the light and dark themes, the masonry grid, the lightbox and the phone/tablet layouts. |
| **JavaScript** (no framework, no build step) | Reads the profile and gallery data, draws the cards, filters, search, the lightbox and the theme button. |
| **Python 3** (standard library only) | `tools/build_gallery.py`: scans the image folders and writes the gallery data. |
| **SVG** | The 8 sample placeholder designs, made for this scaffold with fictional brands. |
| **Headless Chrome** | Checking the layout, filters, search and lightbox automatically during development. |
| **Git and GitHub** | Version control and hosting of the source code. |

### Structure

```
graphic-design-portfolio/
├── index.html              # page structure; also sets the theme before the page draws
├── css/style.css           # all styles
├── js/app.js               # all behaviour: profile, filters, search, grid, lightbox, theme
├── data/
│   ├── profile.js          # your name, about text, skills, tools, links, accent colour  ← you edit
│   ├── gallery.json        # one entry per image: title, description, tools…  ← you edit
│   └── gallery.js          # generated copy of gallery.json that the page loads
├── images/
│   ├── branding/ posters/ social-media/ illustration/ ui-ux/ print/   ← your images go here
│   └── _samples/           # 8 sample placeholders (hidden once you add your own work)
├── tools/build_gallery.py  # the gallery builder
└── docs/                   # screenshots for the README
```

The page has three kinds of files: the **page itself** (`index.html`, `css/`, `js/`), which you rarely
need to change; **your content** (`data/profile.js`, `data/gallery.json`, `images/`); and the
**builder** that connects the two.

### Main steps

1. **Page layout.** `index.html` was written with semantic sections (header, main, sections, footer)
   and an empty gallery container. A "Skip to work" link helps keyboard users.
2. **Styles.** `css/style.css` uses CSS variables for colours, so the light and dark themes and your
   accent colour change in one place. The gallery is a CSS multi-column layout that keeps each image's
   real shape: tall posters stay tall, wide banners stay wide. It shows 3 columns on desktop, 2 on a
   tablet and 1 on a phone.
3. **Data format.** Your details live in `data/profile.js` and the list of works in
   `data/gallery.json`. The page reads `data/gallery.js` (a copy of the JSON wrapped as
   `window.GALLERY = [...]`), because browsers do not let a page opened from disk load a `.json` file.
4. **Behaviour.** `js/app.js` fills in the profile, builds one card per work, creates a filter button
   for each category (with counts), searches titles, descriptions, tools, client and year, and opens
   the lightbox. The lightbox works with the mouse, the keyboard (← → Esc) and swipes on a phone, and
   keeps keyboard focus inside the dialog while it is open.
5. **The gallery builder.** `tools/build_gallery.py` scans `images/<category>/`, reads each image's
   width and height straight from the file header (PNG, JPEG including phone-photo rotation, WebP,
   GIF, SVG and AVIF), and merges the result with what you already wrote in `gallery.json`. Your text
   is kept, entries for deleted images are removed, and the samples are hidden once real work exists.
6. **Sample content.** Eight SVG placeholders in `images/_samples/` show how the site looks before you
   add anything. They are marked "SAMPLE".
7. **Testing.** The builder was tested with 21 edge-case checks, for example unusual file names,
   renamed folders and deleted images. The page was checked in headless Chrome on desktop and phone
   sizes: the cards, filters, search, the lightbox, a file name with spaces and `#`, and the empty state.

### Design choices

| Choice | Why |
| --- | --- |
| **No framework, no npm, no build step** | The site opens with a double-click, works offline, and will still work in ten years. There is nothing to install or update. |
| **Data in a `.js` file** as well as JSON | Browsers block `fetch()` of local files, so a `.js` file is what lets the site run from disk. JSON stays as the easy file to edit. |
| **Image sizes stored in the data** | The page reserves the right space for each card before the image loads, so the layout does not jump. |
| **Folder name = category, file name = title** | Adding work is just copying files. A leading number such as `02-` sets the order and is removed from the title. |
| **Text inserted with `textContent`, never `innerHTML`** | Text in your data can never break the page or run as code. |
| **Theme follows the system, with a toggle** | The site matches the visitor's light or dark setting. The toggle remembers the choice in the browser. |
| **Accessibility** | Alt text, a skip link, visible focus, a keyboard-friendly lightbox, and less animation for visitors who ask for reduced motion. |
| **Lazy-loaded images** | Only images near the screen load, so a big portfolio still opens quickly. |

---

## Part 2: Install, run and use it offline

The portfolio needs only a web browser. Python is needed only for the gallery builder. Nothing is
loaded from the internet: no fonts, scripts or images from other sites.

### Step 1: Get the project

Choose one:

- **With Git:** `git clone https://github.com/Mezba1565/graphic-design-portfolio.git`
- **Without Git:** on the GitHub page click **Code → Download ZIP**, then unzip it.
- **No internet on the target computer:** do either of the above on a computer that is online, then
  copy the folder over with a USB stick.

### Step 2: Open it

Double-click **`index.html`**. It opens in your default browser straight from the disk, even with Wi-Fi
off. Until you add your own work, it shows the 8 sample placeholders.

### Step 3: Install Python (for the gallery builder)

1. Install **Python 3** from [python.org](https://www.python.org/downloads/). For a computer with no
   internet, download the installer on another computer and copy it over.
2. On Windows, tick **"Add python.exe to PATH"** in the installer.
3. Nothing else to install: the builder uses only Python's standard library.

### Step 4: Add your profile

Open `data/profile.js` in a text editor (Notepad, VS Code…) and change the values:

- `name`, `title`, `location`, `tagline`: shown at the top of the page.
- `accent`: the main colour of buttons and links, for example `"#ff5a36"`.
- `about`, `skills`, `tools`, `education`: the About section.
- `email`, `contactText`, `links`: the contact section. Leave a link as `""` to hide it.
- `categoryLabels`, `categoryOrder`: how category folders are named and ordered in the filter bar.

Save the file and reload the page in the browser (F5).

> Your email address becomes public if you push the project to a public repository. Use an address
> you are happy to share, or leave `email` empty.

### Step 5: Add your design images

1. Export your work as **JPG, PNG, WebP, GIF, SVG or AVIF**. PSD, AI, Figma and PDF files must be
   exported first.
2. For a fast site, make the long side about **2000 px**, and save JPG or WebP at about **quality 80**.
3. Copy each image into a category folder under `images/`, for example `images/posters/`. You can
   create new folders, such as `images/packaging/`.
4. Name files after the project. `02-music-fest.webp` becomes the title "Music Fest", and the number
   `02-` only sets the order.

### Step 6: Build the gallery

1. Open a terminal (PowerShell on Windows) in the project folder.
2. Run:

   ```bash
   python tools/build_gallery.py
   ```

3. It reports how many images it found and writes `data/gallery.json` and `data/gallery.js`. The
   samples disappear automatically once real work exists.

Useful options:

| Command | What it does |
| --- | --- |
| `python tools/build_gallery.py --dry-run` | Shows what would change, writes nothing. |
| `python tools/build_gallery.py --include-samples` | Keeps the samples next to your work. |
| `python tools/build_gallery.py --no-samples` | Never shows the samples. |

### Step 7: Describe each project

Open `data/gallery.json`. Each image has an entry. Fill in the empty fields:

| Field | Shown where |
| --- | --- |
| `title` | On the card and in the lightbox |
| `description` | In the lightbox (also searched) |
| `alt` | Read aloud by screen readers. Describe what the image shows. |
| `client`, `year`, `tools` | In the lightbox (also searched) |
| `featured` | `true` puts the work first, with a "Featured" badge |

Do not change `file`, `category`, `width` or `height`: the builder fills those in. Then run
`python tools/build_gallery.py` again. **Your text is kept every time** you run it, even after you
rename a folder or move an image to another category.

### Step 8: Check the result

1. Reload `index.html` in the browser (F5).
2. Try the filter buttons and the search box.
3. Click a card to open the lightbox. Use ← → to move between works and Esc to close.
4. Use the theme button in the header to check both the light and the dark theme.
5. Make the browser window narrow to see the phone layout.

Optional: to view it the way a web host would serve it, run `python -m http.server 8000` in the project
folder and open `http://127.0.0.1:8000`. That address is your own computer.

### Step 9: Keep a backup

If you use Git, save your work to GitHub whenever you add new pieces:

```bash
git add -A
git commit -m "Add new poster work"
git push
```

The portfolio does not need to be online. If you later want a public website, the README explains how to
switch on GitHub Pages yourself. It is **not** switched on for this repository.

### Troubleshooting

| Problem | What to do |
| --- | --- |
| A new image does not appear | Run `python tools/build_gallery.py` again, then reload the page. |
| An image shows as broken | The file was moved or renamed after the last build. Run the builder again. |
| The builder warns about a large file | Export it smaller (about 2000 px on the long side, quality 80). |
| The builder skips a file | Its format is not supported. Export it as JPG, PNG, WebP, GIF, SVG or AVIF. |
| The builder says an image or folder is *ignored* | Images must sit one level down, in a category folder such as `images/posters/`, not directly in `images/` and not in a deeper sub-folder. |
| The builder stops with *gallery.json is not valid JSON* | A comma or quote is missing. The message gives the line and column. Fix it and run again. Nothing is overwritten while the file is invalid. |
| `python` is not recognised | Install Python with "Add python.exe to PATH" ticked, then open a new terminal. |
| The page looks unstyled | Keep `css/`, `js/` and `data/` next to `index.html`. Do not move `index.html` out of the folder. |
