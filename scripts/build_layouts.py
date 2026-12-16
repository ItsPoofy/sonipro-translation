"""Rewrite layout archives: English fixed pane text and larger text buffers.

Each txt1 pane's buffer holds the longest string the game can put there, sized
for Japanese. English needs more characters, so every buffer is raised: small
ones tripled to at least 128 bytes (63 characters), capped at 1024 bytes.

Usage: python -I scripts/build_layouts.py <out romfs dir>
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from project_paths import LOCAL_ROOT  # noqa: E402
ROOT = str(LOCAL_ROOT)
from build_code_ips import MSG_SCALE, to_game  # noqa: E402
from lytlib import clyt_sync_picture_uvs, clyt_add_arrow_pics, clyt_rewrite, clyt_set_panes, clyt_txt1, darc_read, darc_write  # noqa: E402
import choice_layout
import point_layout
from dialogue_font import build_font
from pathlib import Path
from layout_fit import fit_translations
from ui_tl_layout import L  # noqa: E402

ROMFS = os.path.join(ROOT, "game", "romfs")

# English speaker names are wider than the Japanese ones. The name pill (a stretchable window
# frame) grows rightward from its left edge, its text pane grows to match around the new centre,
# and the font fits twelve wide Latin letters in the same frame.
NAME_STYLE = {"w": 122.0, "font_x": 12.5, "char_space": 0.25}
NAME_PILL = {"name": {"w": 130.0}, "nametext_00": {"x": 64.0, **NAME_STYLE}}
OUTFIT_NAMES = {"font_x": 13.5, "char_space": 0.5}
# Tutorial and notice pages: text drawn at MSG_SCALE so English fits under the picture.
MSG_TEXT = {"text_00": {"font_x": 17.0 * MSG_SCALE, "font_y": 19.0 * MSG_SCALE, "char_space": 2.0 * MSG_SCALE}}
STATUS_LABELS = {
    f"s00_text_{index:02d}": {"x": -41.0, "w": 100.0, "font_x": 14.5}
    for index in (0, 2, 4, 8)
}
STATUS_LABELS["s00_text_10"] = {"w": 108.0, "font_x": 14.5, "y": -13.0}

# Center the ink, allowing for the transparent padding in STATUS and PROFILE.
# The name sprite is center-anchored, the second word is left-anchored.
STATUS_TITLE = {
    "title_08": {"x": -44.75},
    "title_09": {"x": 20.25},
    "title_10": {"x": -132.0},
    "title_11": {"x": 132.0},
}
GEOMETRY = {
    **choice_layout.LAYOUTS,
    **point_layout.LAYOUTS,
    ("ui/lyt_status.arc", "mui_status_bg_u.bclyt"): STATUS_TITLE,
    ("ui_menu/layout_status_menu_sonico.arc", "mui_status_bg_u.bclyt"): STATUS_TITLE,
    ("ui_menu/layout_menu_profile.arc", "mui_profile00_u.bclyt"): {
        **{f"left_text_{i:02}": {"w": 79.0, "font_x": 9.6} for i in range(1, 8)},
        **{f"right_text_{i:02}": {"font_x": 14.5} for i in range(1, 8)},
        "title_00": {"x": -43.5},
        "title_01": {"x": 10.5, "y": -48.0, "h": 28.0},
        "title_02": {"x": -117.2},
        "title_03": {"x": 130},
    },
    ("ui/lyt_status.arc", "mui_status00_u.bclyt"): STATUS_LABELS,
    ("ui_menu/layout_status_menu_sonico.arc", "mui_status00_u.bclyt"): STATUS_LABELS,
    ("ui/lyt_dress_up.arc", "mui_dress_up00_d.bclyt"): {
        f"item_text_0{index}": {**OUTFIT_NAMES, "y": 1.5} for index in range(1, 7)
    },
    ("ui/lyt_dress_up.arc", "mui_dress_up01_d.bclyt"): {
        pane: {**OUTFIT_NAMES, "w": 230.0} for pane in ("item_text_u", "item_text_c", "item_text_d", "item_text_d_01")
    },
    ("ui/lyt_dress_up.arc", "mui_dress_up02_d.bclyt"): {
        pane: OUTFIT_NAMES for pane in ("item_text_01", "item_text_02")
    },
    ("ui_menu/layout_msgwindow.arc", "msg_window_d.bclyt"): MSG_TEXT,
    ("ui_menu/layout_msgwindow.arc", "msg_window_u.bclyt"): MSG_TEXT,
    ("ui_menu/layout_talkwindow.arc", "cui_talkwindow00.bclyt"): NAME_PILL,
    ("ui_menu/layout_talkwindow.arc", "cui_talkwindow01.bclyt"): NAME_PILL,
    # Screen-title help line: 192 px fits about 190 px of glyphs; English runs to 220. Widen the pane
    # leftward into the gap before the title cell and squish the font to 82% (capacity ~243 px).
    ("ui_menu/layout_paneltitle.arc", "panel_title_d.bclyt"): {
        "panel_title_00": {"y": -14.5},
        "helptext_00": {"w": 200.0, "font_x": 14.0, "y": 103.5},
    },
    ("ui/lyt_mail.arc", "mui_mail01_d.bclyt"): {
        name: {"x": 0.0, "w": 208.0, "font_x": 14.0, "char_space": 0.5,
               "text_origin": 4, "line_align": 2}
        for name in ("text_02", "text_05", "text_08")
    },
    ("ui/lyt_mail.arc", "mui_mail_jyusin00_u.bclyt"): {
        "mail_title00": {"font_x": 13.0, "char_space": 0.5}
    },
    # Title menu: the Extra Content button sits 1 unit above its row partner (-31 against -32).
    ("ui_menu/panel/layout_panel_04.arc", "cui_freechoice04_d.bclyt"): {"choice_03": {"y": -32.0}},
    ("ui_menu/layout_backlog.arc", "aui_backlog_u.bclyt"): {
        f"nametext_0{i}": NAME_STYLE for i in range(3)
    },
}


# Gravure shoot yaw hint: two hidden arrow panes the code patch shows (see apply_gravure_yaw_arrows). The
# arrows are the cyan < and > buttons of cui_gravure_common (32 px cells at x 64 and 96, y 80), copied from
# the time_00 pane so they use the same texture.
YAW_ARROWS = [
    ("yaw_arrow_l", -176.0, 40.0, 28.0, 28.0, (0.5, 0.625, 0.75, 0.875)),
    ("yaw_arrow_r", 176.0, 40.0, 28.0, 28.0, (0.75, 0.625, 1.0, 0.875)),
    # Tilt hints: the same glyphs turned a quarter clockwise by permuting the corner UVs (< points up, > points down).
    ("tilt_arrow_u", 0.0, 92.0, 28.0, 28.0, (0.5, 0.875, 0.5, 0.625, 0.75, 0.875, 0.75, 0.625)),
    ("tilt_arrow_d", 0.0, -44.0, 28.0, 28.0, (0.75, 0.875, 0.75, 0.625, 1.0, 0.875, 1.0, 0.625)),
]
ARROW_LAYOUTS = {
    ("ui/lyt_gravure.arc", "mui_gravure_u.bclyt"),
    ("ui/lyt_eventcg.arc", "mui_gravure_u.bclyt"),
}


def new_buf(buf):
    return max(buf, min(max(buf * 3, 128), 1024))


def main(out_root):
    build_font(Path(out_root))
    used, n_arcs, n_panes = set(), 0, 0
    for path in sorted(glob.glob(os.path.join(ROMFS, "**", "*.arc"), recursive=True)):
        data = open(path, "rb").read()
        try:
            _, _, entries, files, _, _ = darc_read(data)
        except Exception:
            continue
        replace = {}
        for i, blob in files.items():
            name = entries[i][0]
            key = (os.path.relpath(path, ROMFS).replace(os.sep, "/"), name)
            if key[0] == point_layout.ARCHIVE and name.endswith(".bclan"):
                replace[name] = point_layout.center_animation(name, blob)
                continue
            if not name.endswith(".bclyt"):
                continue
            has_text = any(True for _ in clyt_txt1(blob))
            if not has_text and key not in GEOMETRY and key not in ARROW_LAYOUTS:
                continue

            def fn(pane, buf, text):
                nonlocal n_panes
                n_panes += 1
                if text in L:
                    used.add(text)
                    text = to_game(L[text])
                return max(new_buf(buf), (len(text) + 1) * 2), text

            replace[name] = clyt_rewrite(blob, fn) if has_text else blob
            if key in GEOMETRY:
                replace[name] = clyt_set_panes(replace[name], GEOMETRY.pop(key))
            if has_text:
                replace[name] = fit_translations(blob, replace[name], L)
            if key == ("ui/lyt_dress_up.arc", "mui_dress_up00_d.bclyt"):
                # The stock transition overlay interchanges the leg and foot labels.
                replace[name] = clyt_sync_picture_uvs(replace[name], ("leg_acce", "foot_acce"))
            if key in ARROW_LAYOUTS:
                replace[name] = clyt_add_arrow_pics(replace[name], "time_00", YAW_ARROWS)
        if replace:
            rel = os.path.relpath(path, ROMFS)
            dst = os.path.join(out_root, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "wb").write(darc_write(data, replace))
            n_arcs += 1
    if GEOMETRY:
        raise SystemExit(f"layouts not found for geometry changes: {sorted(GEOMETRY)}")
    unused = set(L) - used
    if unused:
        raise SystemExit(f"layout strings not found: {sorted(unused)[:5]}")
    print(f"{n_arcs} archives, {n_panes} text panes")


if __name__ == "__main__":
    main(sys.argv[1])
