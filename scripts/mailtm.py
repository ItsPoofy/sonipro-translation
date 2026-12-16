"""English for the mail bodies and reply choices (romfs/mail/*.txt).

A block is a run of consecutive body lines (one paragraph of a mail) or one tab-indented reply choice.
English lives in translations/mail.tsv as "<mail>\\t<block number>\\t<english>"; a literal \\n forces a line break.
A Japanese block already translated in any mail fills every identical block.

  python -I -X utf8 scripts/mailtm.py show [mail ...]    blocks with their English (or what is still missing)
  python -I -X utf8 scripts/mailtm.py build              write private work/out/romfs/mail/*.txt
  python -I -X utf8 scripts/mailtm.py status

The body text box is 194 px wide and drawn at the font's native 17 px with 1 px of spacing, so every glyph advances
its character width plus 1 px; lines are wrapped explicitly with a margin so the engine never re-wraps them.
The engine also cuts every body line after LINE_CHARS characters (12 in the retail game, raised by
apply_mail_line_width in build_code_ips.py) into a 64-byte buffer, so a wrapped line must stay within both.
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from project_paths import BUILD_ROOT, LOCAL_ROOT, TRANSLATION_ROOT  # noqa: E402
ROOT = str(LOCAL_ROOT)
from fontmetrics import load  # noqa: E402

import choice_layout

SRC = os.path.join(ROOT, "game", "romfs", "mail")
OUT = str(BUILD_ROOT / "romfs/mail")
TSV = str(TRANSLATION_ROOT / "mail.tsv")
FONT = os.path.join(ROOT, "game", "romfs", "font", "font.bcfna")

SCALE = 1.0
SPACING = 1.0
CHOICE_SCALE = choice_layout.FONT_X / 17
CHOICE_SPACING = choice_layout.SPACING
BODY_PX = 180.0
CHOICE_PX = choice_layout.WIDTH - 8
LINE_CHARS = 48                      # MAIL_LINE_CHARS in build_code_ips.py
LINE_BYTES = 63
EMOJI_PX = 18.0                      # [笑顔・大] style tokens draw one emoji glyph
TOKEN = re.compile(r"\[[^\]]+\]")
_idx, _w, _alt, _ = load(FONT)


def adv(ch, scale, spacing):
    if ord(ch) not in _idx:
        raise ValueError(f"glyph missing from the mail font: {ch!r}")
    return _w[_idx[ord(ch)]][2] * scale + spacing


def width(text, scale=SCALE, spacing=SPACING):
    total = 0.0
    for part in re.split(r"(\[[^\]]+\])", text):
        total += EMOJI_PX * scale if TOKEN.fullmatch(part) else sum(adv(c, scale, spacing) for c in part)
    return total


def to_game(text):
    return text.replace(",", "，")


def join(words):
    out = ""
    for w in words:
        out += ("" if not out or out.endswith("，") else " ") + w
    return out


def wrap_line(chunk, limit, scale, spacing):
    words = chunk.split(" ")
    if any(width(w, scale, spacing) > limit for w in words):
        raise ValueError(f"word wider than a line: {chunk!r}")
    lines = [[]]
    for w in words:
        if lines[-1] and width(join(lines[-1] + [w]), scale, spacing) > limit:
            lines.append([])
        lines[-1].append(w)
    while (len(lines) > 1 and len(lines[-1]) == 1 and len(lines[-2]) > 1 and width(join(lines[-1]), scale, spacing) < 70
           and width(join(lines[-2][-1:] + lines[-1]), scale, spacing) <= limit):
        lines[-1].insert(0, lines[-2].pop())
    return [join(l) for l in lines]


def wrap(text, limit, scale=SCALE, spacing=SPACING):
    out = []
    for chunk in to_game(text).split("\n"):
        out += wrap_line(chunk, limit, scale, spacing)
    return out


def parse(name):
    lines = open(os.path.join(SRC, name + ".txt"), "rb").read().decode("cp932").split("\r\n")
    blocks, i = [], 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("\t") and l.strip():
            blocks.append({"n": len(blocks) + 1, "start": i, "count": 1, "kind": "choice", "ja": l[1:]})
            i += 1
        elif l.strip() and not l.startswith(("//", "＠", "・", "［", "\t")):
            j = i
            while j < len(lines) and lines[j].strip() and not lines[j].startswith(("//", "＠", "・", "［", "\t")):
                j += 1
            blocks.append({"n": len(blocks) + 1, "start": i, "count": j - i, "kind": "body",
                           "ja": "\n".join(lines[i:j])})
            i = j
        else:
            i += 1
    return lines, blocks


def names():
    return [os.path.basename(p)[:-4] for p in sorted(glob.glob(os.path.join(SRC, "*.txt")))]


def load_tl():
    tl = {}
    if os.path.exists(TSV):
        for row in open(TSV, encoding="utf-8").read().split("\n"):
            if row.strip() and not row.startswith("#"):
                name, n, text = row.split("\t", 2)
                tl[(name, int(n))] = text.replace("\\n", "\n")
    return tl


def english(tl):
    memory = {}
    for name in names():
        _, blocks = parse(name)
        for b in blocks:
            if (name, b["n"]) in tl:
                memory.setdefault(b["ja"], tl[(name, b["n"])])
    return memory


def show(which):
    tl = load_tl()
    mem = english(tl)
    for name in which or names():
        _, blocks = parse(name)
        print("===", name)
        for b in blocks:
            en = tl.get((name, b["n"])) or mem.get(b["ja"])
            ja = b["ja"].replace("\n", "／")
            print(f"{b['n']}{'=' if en else '|'}{'C ' if b['kind'] == 'choice' else ''}{en if en else ja}")


def build():
    tl = load_tl()
    mem = english(tl)
    errors, done, left = [], 0, 0
    os.makedirs(OUT, exist_ok=True)
    for name in names():
        lines, blocks = parse(name)
        by_start = {b["start"]: b for b in blocks}
        out, i = [], 0
        while i < len(lines):
            b = by_start.get(i)
            if b is None:
                out.append(lines[i])
                i += 1
                continue
            en = tl.get((name, b["n"])) or mem.get(b["ja"])
            if en is None:
                left += 1
                out += lines[i:i + b["count"]]
            else:
                choice = b["kind"] == "choice"
                try:
                    wrapped = (wrap(en, CHOICE_PX, CHOICE_SCALE, CHOICE_SPACING) if choice
                               else wrap(en, BODY_PX))
                except ValueError as e:
                    errors.append(f"{name} block {b['n']}: {e}")
                    wrapped = []
                for l in wrapped if not choice else []:
                    chars = len(TOKEN.sub("_", l))
                    if chars > LINE_CHARS or len(l.encode("cp932")) > LINE_BYTES:
                        errors.append(f"{name} block {b['n']}: line over {LINE_CHARS} chars / {LINE_BYTES} bytes: {l!r}")
                if b["kind"] == "choice" and len(wrapped) != 1:
                    errors.append(f"{name} block {b['n']}: choice wraps to {len(wrapped)} lines: {en!r}")
                out += [("\t" if b["kind"] == "choice" else "") + l for l in wrapped]
                done += 1
            i += b["count"]
        open(os.path.join(OUT, name + ".txt"), "wb").write("\r\n".join(out).encode("cp932"))
    print(f"{done} blocks in English, {left} left in Japanese")
    if errors:
        print("\n".join(errors))
        raise SystemExit(1)


DATA_TITLES = {"お疲れ様です！": "Thanks for Your Hard Work!", "お返事ありがとう": "Thanks for Your Reply",
               "実は聞きたいことが": "Something I Wanted to Ask"}


def build_data():
    """mail_data.bin: 3 records of 9 words (the id, script and title string offsets are words 2-4), then the strings."""
    import struct
    d = open(os.path.join(SRC, "mail_data.bin"), "rb").read()
    n = struct.unpack_from("<I", d, 0)[0]
    words = list(struct.unpack_from("<%dI" % (1 + 9 * n), d, 0))
    strings = []
    for k in range(n):
        for w in (2, 3, 4):
            off = words[1 + 9 * k + w]
            text = d[off:d.index(b"\0", off)].decode("cp932")
            strings.append(to_game(DATA_TITLES.get(text, text)).encode("cp932"))
    pos = 4 + 36 * n
    for i, text in enumerate(strings):
        words[1 + 9 * (i // 3) + 2 + i % 3] = pos
        pos += len(text) + 1
    out = struct.pack("<%dI" % len(words), *words)
    for text in strings:
        out += text + b"\0"
    tail = d[d.rindex(b"\0") + 1:]
    open(os.path.join(OUT, "mail_data.bin"), "wb").write(out + tail)


def status():
    tl = load_tl()
    mem = english(tl)
    total = done = 0
    for name in names():
        _, blocks = parse(name)
        total += len(blocks)
        done += sum(1 for b in blocks if tl.get((name, b["n"])) or mem.get(b["ja"]))
    print(f"{done}/{total} blocks")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    {"show": lambda: show(sys.argv[2:]), "build": lambda: (build(), build_data()), "status": status}[cmd]()
