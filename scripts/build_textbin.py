"""Write English romfs/textbin/*text.bin item tables.

Layout: 16-byte header, then 128-byte records with the name at +8 (32 bytes)
and the description at +40 (88 bytes), both NUL-terminated Shift-JIS.

Usage: python -I scripts/build_textbin.py <out romfs dir> <report.txt>
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from project_paths import LOCAL_ROOT  # noqa: E402
ROOT = str(LOCAL_ROOT)
from build_code_ips import to_game  # noqa: E402
from sonitext import _alt, _idx, _widths  # noqa: E402
from ui_tl_items import DESC, name  # noqa: E402

HEADER = 16
RECORD = 128
NAME = (8, 32)
DESC_FIELD = (40, 88)

# lyt_dress_up mui_dress_up01_d item_text_01: 259 px wide, 1 px character
# spacing, 2 lines.
DESC_PX = 259
DESC_SPACING = 1
DESC_LINES = 2


def desc_px(text):
    return sum(_widths[_idx.get(ord(c), _alt)][2] + DESC_SPACING for c in text)


def wrap_desc(text):
    lines, line = [], ""
    for word in text.split(" "):
        cand = word if not line else (line + word if line.endswith("，") else line + " " + word)
        if line and desc_px(cand) > DESC_PX:
            lines.append(line)
            line = word
        else:
            line = cand
    lines.append(line)
    return "\n".join(lines)


def field(rec, spec):
    off, size = spec
    return rec[off:off + size].split(b"\x00", 1)[0].decode("cp932")


def put(rec, spec, text):
    off, size = spec
    b = text.encode("cp932")
    if len(b) >= size:
        raise ValueError(f"{len(b)} bytes > {size - 1}: {text!r}")
    rec[off:off + size] = b.ljust(size, b"\x00")


def main(out_root, report_path):
    report = []
    os.makedirs(os.path.join(out_root, "textbin"), exist_ok=True)
    for path in sorted(glob.glob(os.path.join(ROOT, "game", "romfs", "textbin", "*text.bin"))):
        data = bytearray(open(path, "rb").read())
        for off in range(HEADER, len(data), RECORD):
            rec = data[off:off + RECORD]
            ja_name, ja_desc = field(rec, NAME), field(rec, DESC_FIELD)
            if ja_name:
                put(rec, NAME, to_game(name(ja_name)))
            if ja_desc:
                en = wrap_desc(to_game(DESC[ja_desc]))
                if en.count("\n") >= DESC_LINES:
                    report.append(f"LINES {en!r}")
                put(rec, DESC_FIELD, en)
            data[off:off + RECORD] = rec
        open(os.path.join(out_root, "textbin", os.path.basename(path)), "wb").write(data)
    open(report_path, "w", encoding="utf-8").write("\n".join(report) + "\n")
    print(f"textbin done, {len(report)} notes")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
