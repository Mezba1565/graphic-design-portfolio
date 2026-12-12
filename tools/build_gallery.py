#!/usr/bin/env python3
"""Build the gallery data from the images folder.

    python tools/build_gallery.py                    # scan images/ and update data/
    python tools/build_gallery.py --dry-run          # show what would change, write nothing
    python tools/build_gallery.py --include-samples  # keep the sample placeholders as well
    python tools/build_gallery.py --no-samples       # never show the sample placeholders

How it works
------------
* Every image directly inside ``images/<category>/`` becomes one gallery item. The folder
  name is the category (``images/posters/`` -> ``posters``). Folders whose names start with
  ``_`` or ``.`` are skipped (``images/_samples`` holds the placeholders).
* Titles come from file names: ``02-lumen-coffee-logo.png`` -> "Lumen Coffee Logo". A
  leading number such as ``02-`` only sets the order and is not shown.
* Text you add in ``data/gallery.json`` (title, description, tools, client, year, featured,
  alt, thumb) is kept the next time you run the script, also when you move a file to
  another category folder. Items whose files were deleted are removed.
* The sample placeholders appear only while there is no real work, unless you pass
  ``--include-samples`` or ``--no-samples``.
* The script writes ``data/gallery.json`` (the file you edit) and ``data/gallery.js``
  (what the page loads, so it also works when you open index.html straight from disk).

Standard library only: no pip install needed.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "images"
SAMPLES = IMAGES / "_samples"
DATA = ROOT / "data"
GALLERY_JSON = DATA / "gallery.json"
GALLERY_JS = DATA / "gallery.js"

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".avif"}
SOURCE_EXTS = {".psd", ".ai", ".indd", ".fig", ".xd", ".sketch", ".pdf", ".eps", ".tif", ".tiff", ".heic", ".cdr"}
LARGE_FILE_BYTES = 3 * 1024 * 1024

# Order of keys in gallery.json, so the file stays easy to read and edit.
KEY_ORDER = ["file", "category", "title", "description", "alt", "client", "year", "tools",
             "featured", "thumb", "width", "height", "sample"]
# Fields the script owns. Everything else in gallery.json is yours and is kept.
GENERATED = {"file", "category", "width", "height", "sample"}


# ------------------------------------------------------------------ image size --
def image_size(path: Path) -> tuple[int, int] | None:
    """Return (width, height) as the browser will display the image, or None."""
    try:
        with path.open("rb") as fh:
            head = fh.read(512 * 1024)
    except OSError:
        return None
    ext = path.suffix.lower()
    try:
        if ext == ".png":
            return _png(head)
        if ext == ".gif":
            return _gif(head)
        if ext in (".jpg", ".jpeg"):
            return _jpeg(head)
        if ext == ".webp":
            return _webp(head)
        if ext == ".svg":
            return _svg(head)
        if ext == ".avif":
            return _avif(head)
    except (struct.error, IndexError, ValueError):
        return None
    return None


def _png(b: bytes):
    if b[:8] == b"\x89PNG\r\n\x1a\n" and b[12:16] == b"IHDR":
        return struct.unpack(">II", b[16:24])
    return None


def _gif(b: bytes):
    if b[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", b[6:10])
    return None


def _jpeg(b: bytes):
    if b[:2] != b"\xff\xd8":
        return None
    i, orientation, size = 2, 1, None
    while i + 4 <= len(b):
        if b[i] != 0xFF:
            i += 1
            continue
        marker = b[i + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7 or marker == 0xFF:
            i += 1 if marker == 0xFF else 2
            continue
        length = struct.unpack(">H", b[i + 2:i + 4])[0]
        segment = b[i + 4:i + 2 + length]
        if marker == 0xE1 and segment[:6] == b"Exif\x00\x00":
            orientation = _exif_orientation(segment[6:]) or 1
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", segment[1:5])
            size = (width, height)
            break
        i += 2 + length
    if size and orientation in (5, 6, 7, 8):  # rotated 90 degrees: browsers swap the sides
        size = (size[1], size[0])
    return size


def _exif_orientation(tiff: bytes):
    endian = {b"II": "<", b"MM": ">"}.get(tiff[:2])
    if not endian:
        return None
    offset = struct.unpack(endian + "I", tiff[4:8])[0]
    count = struct.unpack(endian + "H", tiff[offset:offset + 2])[0]
    for n in range(count):
        entry = tiff[offset + 2 + 12 * n: offset + 14 + 12 * n]
        if len(entry) < 12:
            break
        tag, = struct.unpack(endian + "H", entry[:2])
        if tag == 0x0112:
            return struct.unpack(endian + "H", entry[8:10])[0]
    return None


def _webp(b: bytes):
    if b[:4] != b"RIFF" or b[8:12] != b"WEBP":
        return None
    chunk = b[12:16]
    if chunk == b"VP8 ":
        w, h = struct.unpack("<HH", b[26:30])
        return w & 0x3FFF, h & 0x3FFF
    if chunk == b"VP8L":
        bits = struct.unpack("<I", b[21:25])[0]
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if chunk == b"VP8X":
        w = int.from_bytes(b[24:27], "little") + 1
        h = int.from_bytes(b[27:30], "little") + 1
        return w, h
    return None


def _svg(b: bytes):
    text = b.decode("utf-8", errors="ignore")
    tag = re.search(r"<svg\b[^>]*>", text, re.S)
    if not tag:
        return None
    attrs = dict(re.findall(r'([\w:-]+)\s*=\s*["\']([^"\']*)["\']', tag.group(0)))

    def number(value):
        m = re.fullmatch(r"\s*([\d.]+)\s*(px)?\s*", value or "")
        return float(m.group(1)) if m else None

    w, h = number(attrs.get("width")), number(attrs.get("height"))
    if w and h:
        return round(w), round(h)
    box = [float(v) for v in re.split(r"[\s,]+", attrs.get("viewBox", "").strip()) if v]
    if len(box) == 4 and box[2] > 0 and box[3] > 0:
        return round(box[2]), round(box[3])
    return None


def _avif(b: bytes):
    i = b.find(b"ispe")
    if i == -1:
        return None
    return struct.unpack(">II", b[i + 8:i + 16])


# ---------------------------------------------------------------- items --
def title_from_name(stem: str) -> str:
    stem = re.sub(r"^\d+[\s._-]+", "", stem)          # "02-poster" -> "poster"
    words = re.split(r"[\s_-]+", stem.strip())
    return " ".join(w[:1].upper() + w[1:] for w in words if w) or "Untitled"


def sort_key(path: Path):
    """Natural sort, so 2-poster comes before 10-poster."""
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", path.name)]


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def ordered(item: dict) -> dict:
    keys = [k for k in KEY_ORDER if k in item] + sorted(k for k in item if k not in KEY_ORDER)
    return {k: item[k] for k in keys}


def scan_real_images(warnings: list[str]) -> list[tuple[str, Path]]:
    found = []
    if not IMAGES.is_dir():
        return found
    for folder in sorted(p for p in IMAGES.iterdir() if p.is_dir()):
        if folder.name.startswith(("_", ".")):
            continue
        for f in sorted((p for p in folder.iterdir() if p.is_file()), key=sort_key):
            ext = f.suffix.lower()
            if f.name.startswith("."):
                continue
            if ext in IMAGE_EXTS:
                found.append((folder.name, f))
                if f.stat().st_size > LARGE_FILE_BYTES:
                    mb = f.stat().st_size / 1024 / 1024
                    warnings.append(f"{rel(f)} is {mb:.1f} MB: export a smaller copy (about 2000 px wide, "
                                    "JPG/WebP quality 80) so the page loads fast.")
            elif ext in SOURCE_EXTS:
                warnings.append(f"{rel(f)} skipped: browsers cannot show {ext} files. Export a JPG, PNG or WebP.")
        for sub in (p for p in folder.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))
                    and p.name.lower() != "thumbs"):  # thumbs/ holds optional grid thumbnails
            warnings.append(f"{rel(sub)}/ ignored: put images directly in {rel(folder)}/ (one level).")
    loose = [p for p in IMAGES.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS]
    for f in loose:
        warnings.append(f"{rel(f)} ignored: move it into a category folder such as images/posters/.")
    return found


def sample_items() -> list[dict]:
    meta = {}
    meta_file = SAMPLES / "samples.json"
    if meta_file.is_file():
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
    items = []
    for f in sorted(SAMPLES.glob("*"), key=sort_key) if SAMPLES.is_dir() else []:
        if f.suffix.lower() not in IMAGE_EXTS or "--" not in f.stem:
            continue
        category, slug = f.stem.split("--", 1)
        item = {"file": rel(f), "category": category, "title": title_from_name(slug)}
        item.update(meta.get(f.name, {}))
        size = image_size(f)
        if size:
            item["width"], item["height"] = size
        item["sample"] = True
        items.append(ordered(item))
    return items


def load_existing() -> list[dict]:
    if not GALLERY_JSON.is_file():
        return []
    try:
        data = json.loads(GALLERY_JSON.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        sys.exit(f"data/gallery.json is not valid JSON (line {exc.lineno}, column {exc.colno}): {exc.msg}.\n"
                 "Fix it (a missing comma or an extra one at the end of a list is the usual cause) and run again.")
    if not isinstance(data, list):
        sys.exit("data/gallery.json must contain a list: [ {...}, {...} ].")
    return [d for d in data if isinstance(d, dict) and d.get("file") and not d.get("sample")]


def build(args) -> tuple[list[dict], dict]:
    warnings: list[str] = []
    real = scan_real_images(warnings)
    existing = load_existing()
    by_file = {d["file"]: d for d in existing}
    by_name: dict[str, list[dict]] = {}
    for d in existing:
        by_name.setdefault(Path(d["file"]).name, []).append(d)

    kept, added, moved = [], [], []
    used = set()
    for category, path in real:
        file = rel(path)
        old = by_file.get(file)
        if old is None:  # moved to another category folder? keep its text
            candidates = [d for d in by_name.get(path.name, []) if d["file"] not in used
                          and not (ROOT / d["file"]).exists()]
            old = candidates[0] if candidates else None
            if old:
                moved.append(f"{old['file']} -> {file}")
        if old is not None:
            used.add(old["file"])
            item = {k: v for k, v in old.items() if k not in GENERATED}
        else:
            item = {"title": title_from_name(path.stem), "description": "", "client": "", "year": "",
                    "tools": [], "featured": False}
            added.append(file)
        item["file"], item["category"] = file, category
        size = image_size(path)
        if size:
            item["width"], item["height"] = size
        else:
            warnings.append(f"{file}: could not read the image size (the page still works).")
        kept.append((old is None, item))

    # Existing items keep their position in gallery.json; new ones go after them.
    position = {d["file"]: i for i, d in enumerate(existing)}
    kept.sort(key=lambda pair: (pair[0], position.get(pair[1]["file"], 0)))
    items = [ordered(item) for _, item in kept]
    removed = [d["file"] for d in existing if d["file"] not in used]

    if args.include_samples or (not real and not args.no_samples):
        items += sample_items()

    report = {"real": len(real), "categories": sorted({c for c, _ in real}), "added": added,
              "removed": removed, "moved": moved, "samples": sum(1 for i in items if i.get("sample")),
              "warnings": warnings}
    return items, report


def write(items: list[dict]) -> None:
    DATA.mkdir(exist_ok=True)
    payload = json.dumps(items, indent=2, ensure_ascii=False)
    GALLERY_JSON.write_text(payload + "\n", encoding="utf-8")
    GALLERY_JS.write_text(
        "// Generated by tools/build_gallery.py from data/gallery.json. Do not edit this file:\n"
        "// edit data/gallery.json (or add images) and run the script again.\n"
        "window.GALLERY = " + payload.replace("</", "<\\/") + ";\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build data/gallery.json and data/gallery.js from images/<category>/.")
    parser.add_argument("--dry-run", action="store_true", help="show what would change, write nothing")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--include-samples", action="store_true", help="show the sample placeholders as well")
    group.add_argument("--no-samples", action="store_true", help="never show the sample placeholders")
    args = parser.parse_args()

    items, r = build(args)
    cats = ", ".join(r["categories"]) or "none"
    print(f"Found {r['real']} image(s) in {len(r['categories'])} categor{'y' if len(r['categories']) == 1 else 'ies'} ({cats}).")
    for f in r["added"]:
        print(f"  + {f}")
    for f in r["moved"]:
        print(f"  > {f}")
    for f in r["removed"]:
        print(f"  - {f} (file no longer exists)")
    if r["samples"]:
        why = "--include-samples" if args.include_samples else "no real work yet"
        print(f"Showing {r['samples']} sample placeholder(s) ({why}).")
    for w in r["warnings"]:
        print(f"  ! {w}")

    if args.dry_run:
        print("Dry run: nothing written.")
        return
    write(items)
    print(f"Wrote {rel(GALLERY_JSON)} and {rel(GALLERY_JS)} ({len(items)} item(s)).")
    if r["added"]:
        print("Next: open data/gallery.json, add a description, tools and year to the new items, "
              "then run this script again.")


if __name__ == "__main__":
    main()
