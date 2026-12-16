"""Replace baked Japanese in UI textures with supersampled English.

Usage: python -I scripts/build_textures.py <out romfs dir> [preview dir]

Run after build_layouts.py: archives already written under <out romfs dir> are updated in place;
the rest are read from the game romfs. Every copy of a texture is replaced (identical textures
are shared between archives), matched by the hash of the original file.
"""
from functools import partial
import glob
import hashlib
import io
import os
import re
import sys

import numpy as np
from scipy import ndimage

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from project_paths import LOCAL_ROOT  # noqa: E402
ROOT = str(LOCAL_ROOT)
import bclim  # noqa: E402
import labelfont  # noqa: E402
import grav_labels  # noqa: E402
import menu_labels  # noqa: E402
import story_labels  # noqa: E402

LABEL_ARCS = ['ui/lyt_gravure.arc', 'ui/lyt_eventcg.arc', 'ui_menu/layout_calender_week.arc']
import ui_tl_tex as T  # noqa: E402
from lytlib import darc_read, darc_write  # noqa: E402

ROMFS = os.path.join(ROOT, "game", "romfs")


def game_blob(arc, name):
    data = open(os.path.join(ROMFS, arc), "rb").read()
    _, _, entries, files, _, _ = darc_read(data)
    for i, blob in files.items():
        if entries[i][0] == name:
            return blob
    raise KeyError((arc, name))


def clear_cell(img, box):
    img.paste(Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (255, 255, 255, 0)), box[:2])


def build_atlas(blob, labels, problems):
    img, fmt, w, h = bclim.decode(blob)
    cw, ch = T.CELL
    cols = w // cw
    rows = 10
    for k, text in enumerate(labels):
        if text is None:
            continue
        col, row = divmod(k, rows)
        box = (col * cw, row * ch, col * cw + cw, row * ch + ch)
        clear_cell(img, box)
        cell = labelfont.render(text, cw, ch)
        if labelfont.overflowed(cell):
            problems.append(("atlas", text))
        img.alpha_composite(cell, box[:2])
    assert cols >= 3
    return img


BTN_BG = (5, 161, 178, 204)
BTN_TEXT = (0, 70, 80)
BAND = (21, 39, 105, 57)


def png_id(img):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return hashlib.md5(buf.getvalue()).hexdigest()[:4]


def build_button(img, text, problems):
    """Standard panel button: blank the label band, draw `text` centred in dark teal."""
    band = Image.new("RGBA", (BAND[2] - BAND[0], BAND[3] - BAND[1]), BTN_BG)
    img.paste(band, BAND[:2])
    cell = labelfont.render(text, band.width, band.height, cap=9.6, base=12.5, x0=0, align="center",
                            max_w=80, fill=BTN_TEXT, min_scale=0.8, min_squeeze=0.72)
    img.alpha_composite(cell, BAND[:2])
    return img


def text_mask(img):
    a = np.asarray(img).astype(int)
    m = (a[:, :, 0] > 120) & (a[:, :, 3] > 90)
    m[:, :20] = False
    m[:, 108:] = False
    m[:14] = False
    m[46:] = False
    return ndimage.binary_dilation(m, iterations=2)


def inpaint(img, mask):
    a = np.asarray(img).astype(float)
    idx = ndimage.distance_transform_edt(mask, return_distances=False, return_indices=True)
    filled = a[idx[0], idx[1]]
    for c in range(4):
        blur = ndimage.gaussian_filter(filled[:, :, c], 1.5)
        filled[:, :, c] = np.where(mask, blur, a[:, :, c])
    return Image.fromarray(np.clip(filled, 0, 255).astype(np.uint8), "RGBA")


def build_big(img, other, text):
    """NORMAL / HARD: erase the white label (using the sibling's pixels where it is clean)."""
    m = text_mask(img)
    mo = text_mask(other)
    a = np.asarray(img).copy()
    b = np.asarray(other)
    take = m & ~mo
    a[take] = b[take]
    img = Image.fromarray(a, "RGBA")
    img = inpaint(img, m & mo)
    cell = labelfont.render(text, 88, 22, cap=12.5, base=17, x0=0, align="center", max_w=84,
                            fill=(255, 255, 255), min_scale=0.8, min_squeeze=0.75)
    img.alpha_composite(cell, (19, 20))
    return img


def build_buttons(new_by_hash, problems, preview):
    """Every cui_storychoice_wNN variant in every archive."""
    found = {}
    for path in sorted(glob.glob(os.path.join(ROMFS, "ui_menu", "**", "*.arc"), recursive=True)):
        rel = os.path.relpath(path, ROMFS).replace(os.sep, "/")
        _, _, entries, files, _, _ = darc_read(open(path, "rb").read())
        for i, blob in files.items():
            m = re.fullmatch(r"cui_storychoice_w(\d\d)\.bclim", entries[i][0])
            if m:
                found.setdefault(hashlib.md5(blob).hexdigest(), (int(m.group(1)), blob))
    imgs = {}
    for h, (slot, blob) in found.items():
        img = bclim.decode(blob)[0]
        imgs[h] = (slot, blob, img, "w%02d_%s" % (slot, png_id(img)))
    by_slot = {}
    for h, (slot, blob, img, vid) in imgs.items():
        by_slot.setdefault(slot, []).append(h)
    done = 0
    for h, (slot, blob, img, vid) in imgs.items():
        if vid in T.BUTTON_ENGLISH or slot not in list(T.BUTTON) + list(T.BUTTON_BIG):
            continue
        if slot in T.BUTTON_BIG:
            sib = [x for x in by_slot[39 if slot == 40 else 40]][0]
            out = build_big(img.copy(), imgs[sib][2], T.BUTTON_BIG[slot])
        else:
            out = build_button(img.copy(), T.BUTTON_VARIANT.get(vid, T.BUTTON[slot]), problems)
        new_by_hash[h] = bclim.encode(blob, out)
        done += 1
        if preview:
            os.makedirs(preview, exist_ok=True)
            out.save(os.path.join(preview, "btn_" + vid + ".png"))
    print(len(imgs), "button variants,", done, "rebuilt")


def build_regions(blob, regions, problems):
    img = bclim.decode(blob)[0]
    for x0, y0, x1, y1, text in regions:
        clear_cell(img, (x0, y0, x1, y1))
        cell = labelfont.render(text, x1 - x0, y1 - y0)
        if labelfont.overflowed(cell):
            problems.append(("region", text))
        img.alpha_composite(cell, (x0, y0))
    return img


def draw_pixel_text(text, w, h, font_file, ss=8):
    from PIL import ImageDraw, ImageFont
    font = ImageFont.truetype(os.path.join(ROOT, "work", "fonts", font_file), 40 * ss)
    canvas = Image.new("L", (len(text) * 60 * ss, 80 * ss), 0)
    ImageDraw.Draw(canvas).text((10 * ss, 10 * ss), text, font=font, fill=255)
    ys, xs = np.nonzero(np.asarray(canvas))
    glyphs = canvas.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    return glyphs.resize((w * ss, h * ss), Image.BILINEAR).reduce(ss)


def build_respell(blob, items):
    img = bclim.decode(blob)[0]
    for ex0, ey0, ex1, ey1, fill, x0, y0, x1, y1, ink, text, font_file in items:
        img.paste(Image.new("RGBA", (ex1 - ex0, ey1 - ey0), fill + (255,)), (ex0, ey0))
        layer = Image.new("RGBA", (x1 - x0, y1 - y0), ink + (255,))
        layer.putalpha(draw_pixel_text(text, x1 - x0, y1 - y0, font_file))
        img.alpha_composite(layer, (x0, y0))
    return img


def main(out_root, preview=None):
    problems = []
    new_by_hash = {}
    names_by_hash = {}
    for (arc, name), labels in T.ATLAS.items():
        blob = game_blob(arc, name)
        img = build_atlas(blob, labels, problems)
        new_by_hash[hashlib.md5(blob).hexdigest()] = bclim.encode(blob, img)
        names_by_hash[hashlib.md5(blob).hexdigest()] = name
        if preview:
            os.makedirs(preview, exist_ok=True)
            img.save(os.path.join(preview, name[:-6] + ".png"))
    for (arc, name), regions in T.REGION.items():
        blob = game_blob(arc, name)
        img = build_regions(blob, regions, problems)
        new_by_hash[hashlib.md5(blob).hexdigest()] = bclim.encode(blob, img)
        if preview:
            os.makedirs(preview, exist_ok=True)
            img.save(os.path.join(preview, name[:-6] + ".png"))
    for (arc, name), items in T.RESPELL.items():
        blob = game_blob(arc, name)
        img = build_respell(blob, items)
        new_by_hash[hashlib.md5(blob).hexdigest()] = bclim.encode(blob, img)
        if preview:
            os.makedirs(preview, exist_ok=True)
            img.save(os.path.join(preview, name[:-6] + ".png"))
    menus = {
        **story_labels.BUILDERS,
        ("ui/lyt_status.arc", "challenge00.bclim"): menu_labels.status,
        ("ui/lyt_dress_up.arc", "dress_up00.bclim"): menu_labels.wardrobe,
        ("ui/lyt_gravure_set.arc", "cui_gravure_bgname.bclim"): menu_labels.locations,
        ("ui/lyt_gravure_set.arc", "cui_gravure_bgname1.bclim"): menu_labels.locations,
    }
    for page in range(len(menu_labels.SONGS)):
        menus["ui/layout_songselect.arc", f"free_songlist{page:02d}.bclim"] = partial(menu_labels.songs, page=page)
    for (arc, name), builder in menus.items():
        blob = game_blob(arc, name)
        img = bclim.decode(blob)[0]
        builder(img)
        new_by_hash[hashlib.md5(blob).hexdigest()] = bclim.encode(blob, img)
    for arc in LABEL_ARCS:
        for name, builder in grav_labels.BUILDERS.items():
            try:
                blob = game_blob(arc, name)
            except KeyError:
                continue
            img = bclim.decode(blob)[0]
            builder(img)
            new_by_hash[hashlib.md5(blob).hexdigest()] = bclim.encode(blob, img)
            if preview and arc == LABEL_ARCS[0]:
                os.makedirs(preview, exist_ok=True)
                img.save(os.path.join(preview, name[:-6] + ".png"))
    build_buttons(new_by_hash, problems, preview)
    n = 0
    for path in sorted(glob.glob(os.path.join(ROMFS, "**", "*.arc"), recursive=True)):
        rel = os.path.relpath(path, ROMFS)
        dst = os.path.join(out_root, rel)
        src = dst if os.path.exists(dst) else path
        data = open(src, "rb").read()
        try:
            _, _, entries, files, _, _ = darc_read(data)
        except Exception:
            continue
        replace = {}
        for i, blob in files.items():
            name = entries[i][0]
            if not name.endswith(".bclim"):
                continue
            orig = game_blob(rel.replace(os.sep, "/"), name) if src == dst else blob
            h = hashlib.md5(orig).hexdigest()
            if h in new_by_hash:
                replace[name] = new_by_hash[h]
                n += 1
        if replace:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "wb").write(darc_write(data, replace))
    for p in problems:
        print("OVERFLOW", p)
    print(f"{len(new_by_hash)} textures, {n} replaced copies")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
