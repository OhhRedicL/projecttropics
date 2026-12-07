#!/usr/bin/env python3
"""Process gallery uploads and rebuild the gallery list.

Staff upload screenshots into assets/img/gallery/<category>/ on GitHub.
This script (run by .github/workflows/gallery.yml, or locally) then:

  1. Converts every new upload (png, jpg, jpeg, webp) into an optimized WebP
     (max 1920px wide) plus a thumbnail (max 640px wide), and deletes the
     original so the repository stays small.
  2. Records each photo in assets/img/gallery/gallery.json. Edit "title" or
     "desc" there to change a caption. Delete a photo's .webp files to remove it.
  3. Writes assets/js/gallery-data.js, which the website reads (newest first).

Usage (from the repository root):
    python3 tools/build_gallery.py
"""
import datetime
import json
import os
import re
import sys

from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GALLERY = os.path.join(ROOT, "assets", "img", "gallery")
MANIFEST = os.path.join(GALLERY, "gallery.json")
OUT_JS = os.path.join(ROOT, "assets", "js", "gallery-data.js")
CATEGORIES = ["patrol", "pursuits", "civilian", "events", "scenery"]
FULL_WIDTH = 1920
THUMB_WIDTH = 640
UPLOAD_EXT = (".png", ".jpg", ".jpeg", ".webp")
# Filenames like "image.png", "unknown.png" or "Screenshot_2026-12-07_201512.png" carry no caption.
GENERIC = re.compile(r"^(image|unknown|img|untitled|screenshot|capture|fivem|photo|pic)?[\s_\-]*[\d\s_\-().]*$", re.I)


def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, "/")


def slugify(text):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "photo"


ACRONYMS = {"ptrp", "lspd", "lapd", "lasd", "bcso", "chp", "sast", "sac", "dot", "civ", "ems", "safr", "swat", "ert", "k9", "la", "pd", "rp", "suv"}
SMALL_WORDS = {"a", "an", "and", "at", "by", "for", "in", "of", "on", "or", "the", "to", "with"}


def title_from(stem):
    """Turn a filename into a caption: 'PTRP_lspd_bikes' -> 'LSPD Bikes', 'chp park2' -> 'CHP Park #2'."""
    if GENERIC.match(stem):
        return ""
    words = re.sub(r"[_\-]+", " ", stem).split()
    if words and words[0].lower() == "ptrp" and len(words) > 1:
        words = words[1:]
    if words:
        m = re.fullmatch(r"([A-Za-z]+?)(\d+)", words[-1])
        if m and m.group(1).lower() not in ACRONYMS:
            words[-1:] = [m.group(1), "#" + m.group(2)]
        elif words[-1].isdigit():
            words[-1] = "#" + words[-1]
    out = []
    for i, w in enumerate(words):
        lw = w.lower()
        if lw in ACRONYMS:
            out.append(w.upper())
        elif i and lw in SMALL_WORDS:
            out.append(lw)
        elif w[:1].islower():
            out.append(w[:1].upper() + w[1:])
        else:
            out.append(w)
    return " ".join(out)


def save_webp(img, path, width, quality):
    if img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    img.save(path, "WEBP", quality=quality, method=6)
    return img.size


def load_manifest():
    if os.path.exists(MANIFEST):
        with open(MANIFEST, encoding="utf-8") as f:
            return json.load(f)
    return []


def main():
    entries = load_manifest()
    known = {e["src"] for e in entries}
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
    added = 0

    for cat in CATEGORIES:
        folder = os.path.join(GALLERY, cat)
        os.makedirs(folder, exist_ok=True)
        for name in sorted(os.listdir(folder)):
            path = os.path.join(folder, name)
            stem, ext = os.path.splitext(name)
            if ext.lower() not in UPLOAD_EXT or stem.endswith(".thumb") or rel(path) in known:
                continue
            # New upload: make the full-size WebP and thumbnail, then drop the original.
            base = slugify(stem)
            n = 2
            while os.path.exists(os.path.join(folder, base + ".webp")) and rel(os.path.join(folder, base + ".webp")) != rel(path):
                base = "%s-%d" % (slugify(stem), n)
                n += 1
            full_path = os.path.join(folder, base + ".webp")
            thumb_path = os.path.join(folder, base + ".thumb.webp")
            with Image.open(path) as im:
                im = ImageOps.exif_transpose(im)
                if im.mode not in ("RGB", "RGBA"):
                    im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
                w, h = save_webp(im.copy(), full_path, FULL_WIDTH, 82)
                save_webp(im.copy(), thumb_path, THUMB_WIDTH, 78)
            if os.path.abspath(path) != os.path.abspath(full_path):
                os.remove(path)
            entries.append({
                "src": rel(full_path),
                "thumb": rel(thumb_path),
                "category": cat,
                "title": title_from(stem),
                "desc": "",
                "added": now,
                "width": w,
                "height": h,
            })
            known.add(rel(full_path))
            added += 1
            print("Added", rel(full_path))

    # Drop entries whose photo was deleted.
    kept = [e for e in entries if os.path.exists(os.path.join(ROOT, e["src"]))]
    removed = len(entries) - len(kept)
    for e in entries:
        if e not in kept and os.path.exists(os.path.join(ROOT, e.get("thumb", ""))):
            os.remove(os.path.join(ROOT, e["thumb"]))
    kept.sort(key=lambda e: (e.get("added", ""), e["src"]), reverse=True)

    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(kept, f, indent=2, ensure_ascii=False)
        f.write("\n")

    site = [{k: e.get(k, "") for k in ("src", "thumb", "category", "title", "desc", "width", "height")} for e in kept]
    with open(OUT_JS, "w", encoding="utf-8") as f:
        f.write("/* Generated by tools/build_gallery.py from assets/img/gallery/gallery.json. Do not edit by hand.\n"
                "   To add photos, upload them into assets/img/gallery/<category>/ on GitHub. */\n")
        f.write("window.PT_GALLERY = %s;\n" % json.dumps(site, indent=1, ensure_ascii=False))

    print("Gallery: %d photo(s), %d added, %d removed" % (len(kept), added, removed))


if __name__ == "__main__":
    sys.exit(main())
