"""English for the strings in romfs/script/flow.tbl (mail subjects and scenario/mission titles).

English is in translations/flow.tsv as "<pool index><TAB><english>"; ASCII ids and keys keep their strings. Every
Japanese string in the pool needs an entry. Builds private work/out/romfs/script/flow.tbl.

  python -I -X utf8 scripts/flowtm.py build
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from project_paths import BUILD_ROOT, LOCAL_ROOT, TRANSLATION_ROOT  # noqa: E402
ROOT = str(LOCAL_ROOT)
import flowtbl as F  # noqa: E402
from fontmetrics import load  # noqa: E402

SRC = os.path.join(ROOT, "game", "romfs", "script", "flow.tbl")
OUT = str(BUILD_ROOT / "romfs/script/flow.tbl")
TSV = str(TRANSLATION_ROOT / "flow.tsv")
_idx = load(os.path.join(ROOT, "game", "romfs", "font", "font.bcfna"))[0]


def to_game(text):
    return text.replace(", ", "，").replace(",", "，")


def build():
    data = open(SRC, "rb").read()
    pool_at, entries = F.read_pool(data)
    strings = entries[0]
    tl = {}
    for row in open(TSV, encoding="utf-8").read().split("\n"):
        if row.strip():
            i, en = row.split("\t", 1)
            tl[int(i)] = en
    japanese = {i for i, raw in enumerate(strings) if not raw.isascii()}
    problems = []
    for i, raw in enumerate(strings):
        if raw.isascii():
            continue
        if i not in tl:
            problems.append(f"{i}: no English for {raw.decode('cp932')}")
            continue
        text = to_game(tl[i])
        missing = sorted({c for c in text if ord(c) not in _idx and c != "[" and c != "]"})
        if missing:
            problems.append(f"{i}: glyphs missing from the font: {missing}")
        strings[i] = text.encode("cp932")
    stray = sorted(set(tl) - japanese)
    if stray:
        problems.append(f"entries for non-Japanese strings: {stray}")
    if problems:
        print("\n".join(problems))
        raise SystemExit(1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "wb").write(data[:pool_at] + F.write_pool([strings]))
    print(f"flow.tbl: {sum(1 for i in tl)} strings in English, {len(data[:pool_at]) + len(F.write_pool([strings]))} bytes")


if __name__ == "__main__":
    build()
