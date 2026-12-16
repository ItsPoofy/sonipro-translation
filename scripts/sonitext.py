"""Pixel-accurate line wrapping for SoniPro's dialogue box (font/font.bcfna).

On screen each glyph advances by its CWDH char width plus 2 px of spacing.
The original script was laid out for 22 full-width characters per line
(22 * (12 + 2) = 308 px) and at most 3 lines per box.

The font has no ASCII comma. Real commas become U+FF0C, whose glyph ends in
its own gap. A missing glyph draws the 4 px blank fallback, the same width as
a space, and the engine trims real spaces next to a highlight tag but not that
blank. So an ASCII ',' is written wherever a space touches a tag.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontmetrics import load  # noqa: E402
from project_paths import GAME_ROOT  # noqa: E402

FONT = GAME_ROOT / "romfs/font/font.bcfna"
LINE_PX = 308
MAX_LINES = 3
SPACING = 2
TAGS = ("＜３＞", "＜２＞", "＜１＞")  # highlight markers; the engine draws nothing for them
TAG_SPACE = ","
WIDOW_PX = 100

_idx, _widths, _alt, _ = load(FONT)


def glyph_px(ch):
    if ch == TAG_SPACE:
        return _widths[_alt][2] + SPACING
    if ord(ch) not in _idx:
        raise ValueError(f"glyph missing from dialogue font: {ch!r}")
    return _widths[_idx[ord(ch)]][2] + SPACING


# rule.csv's （課題N） is a runtime token the engine replaces with the task's genre name
# (Wild / Gorgeous / Pop). It stays in the English as written and is measured as "Gorgeous".
TASK_TOKEN = re.compile("（課題[１２３]）")
TASK_TOKEN_WIDTH_TEXT = "Gorgeous"


def line_px(text):
    for tag in TAGS:
        text = text.replace(tag, "")
    # Allow for a full twelve-letter player name after substitution.
    text = text.replace("○○○○○○", "W" * 12)
    text = TASK_TOKEN.sub(TASK_TOKEN_WIDTH_TEXT, text)
    return sum(glyph_px(c) for c in text)


def to_game(text):
    return text.replace(",", "，")


def _tag_spaces(line):
    # Runs after wrapping, so the substituted blank never glues two words into one.
    for tag in TAGS:
        line = line.replace(" " + tag, TAG_SPACE + tag).replace(tag + " ", tag + TAG_SPACE)
    return line


def _join(words):
    # A full-width comma already ends in a gap, so no space follows it.
    out = ""
    for w in words:
        out += ("" if not out or out.endswith("，") else " ") + w
    return out


def _wrap_chunk(chunk, width=LINE_PX):
    """Fill each line greedily; if the last line is a short widow, pull words down from the line above."""
    words = chunk.split(" ")
    if any(line_px(w) > width for w in words):
        raise ValueError(f"word wider than a line: {chunk!r}")
    lines = [[]]
    for w in words:
        if lines[-1] and line_px(_join(lines[-1] + [w])) > width:
            lines.append([])
        lines[-1].append(w)
    while (len(lines) > 1 and len(lines[-1]) == 1 and len(lines[-2]) > 1
           and line_px(_join(lines[-1])) < WIDOW_PX
           and line_px(_join(lines[-2][-1:] + lines[-1])) <= width):
        lines[-1].insert(0, lines[-2].pop())
    return [_join(l) for l in lines]


def wrap(paragraph):
    """Explicit '\\n' forces a break."""
    lines = []
    for chunk in to_game(paragraph).split("\n"):
        lines += [_tag_spaces(l) for l in _wrap_chunk(chunk)]
    if len(lines) > MAX_LINES:
        raise ValueError(f"{len(lines)} lines (max {MAX_LINES}): {paragraph!r}")
    return lines


# Name-box text for speakers. The script's "￥key＠display" form shows display instead of key;
# a display of all ？ shows "???".
SPEAKERS = {
    "ミューズ": "Muse",
    "そに子": "Sonico",
    "天城　桜": "Sakura Amagi",
    "マネージャー": "Manager",
    "上条　胡桃": "Kurumi Kamijo",
    "小祭　響": "Hibiki Komatsuri",
    "宮　美也子": "Miyako Miya",
    "富士見　鈴": "Suzu Fujimi",
    "綿抜　フウリ": "Fuuri Watanuki",
    "星影ベルスタ": "Bellsta Hoshikage",
    "ジョージ": "George",
    "レグルス": "Regulus",
    "メイ": "Mei",
    "イベントＰ": "Event Producer",
    "司会": "Host",
    "ニュース番組": "News Program",
    "子猫": "Kitten",
    "そに子・響": "Sonico & Hibiki",
    "クライアント女１": "Client",
    "クライアント女２": "Client",
    "クライアント女３": "Client",
    "クライアント男１": "Client",
    "クライアント男２": "Client",
    "クライアント男３": "Client",
}
DISPLAYS = {
    "店員": "Clerk",
}
# Non-ASCII the English lines may keep: highlight tags, the player-name placeholder,
# Sonico's tilde and note, and the full-width comma.
KEEP = set("～♪＜＞１２３○，（）課題")


def speaker_line(line):
    name, at, display = line[1:].partition("＠")
    if at:
        if display and set(display) == {"？"}:
            return "￥" + name + "＠???"
        if display in DISPLAYS:
            return "￥" + name + "＠" + DISPLAYS[display]
        return line
    if name in SPEAKERS:
        return line + "＠" + SPEAKERS[name]
    return line
