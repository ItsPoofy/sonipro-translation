"""Translation memory for the dialogue scripts (romfs/script/**.txt).

A block is a run of tab-indented lines: one dialogue box, or one choice's text. Each script's
English lives in translations/<dir>/<name>.tsv as "<block number>\\t<english>" lines, where a
literal \\n forces a break. A Japanese block already translated anywhere is filled from that
translation, so repeated lines are translated once.

Usage (from the repository root):
  python -I -X utf8 scripts/scripttm.py show main/01mainN020     blocks still needing English
  python -I -X utf8 scripts/scripttm.py build [dir/name ...]     write private work/out/romfs/script/...
  python -I -X utf8 scripts/scripttm.py status                   progress per folder
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from project_paths import BUILD_ROOT, LOCAL_ROOT, TRANSLATION_ROOT  # noqa: E402
ROOT = str(LOCAL_ROOT)
from sonitext import KEEP, speaker_line, wrap  # noqa: E402

SRC = os.path.join(ROOT, "game", "romfs", "script")
TL = str(TRANSLATION_ROOT)
OUT = str(BUILD_ROOT / "romfs/script")
ORDER = ["main", "sub", "system", "99other"]


def scripts():
    for d in ORDER:
        for path in sorted(glob.glob(os.path.join(SRC, d, "*.txt"))):
            yield d + "/" + os.path.splitext(os.path.basename(path))[0]


def parse(name):
    """Return (lines, blocks). A block is {n, start, count, speaker, ja}."""
    lines = open(os.path.join(SRC, name + ".txt"), "rb").read().decode("cp932").split("\r\n")
    blocks, speaker, i = [], "", 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("￥"):
            speaker = line[1:].split("＠")[0]
        elif line.startswith("・"):
            speaker = "CHOICE " + line[1:]
        if line.startswith("\t"):
            j = i
            while j < len(lines) and lines[j].startswith("\t"):
                j += 1
            # Blank tab lines are layout, not text: they stay outside the block and are copied
            # through, so a tab-only line that separates two boxes is not lost.
            first, last = i, j
            while first < last and not lines[first][1:].strip():
                first += 1
            while last > first and not lines[last - 1][1:].strip():
                last -= 1
            if first < last:
                ja = "\n".join(l[1:] for l in lines[first:last])
                blocks.append({"n": len(blocks) + 1, "start": first, "count": last - first,
                               "speaker": speaker, "ja": ja})
            i = j
            continue
        i += 1
    return lines, blocks


def tsv_path(name):
    return os.path.join(TL, name + ".tsv")


def load_en(name):
    path = tsv_path(name)
    if not os.path.exists(path):
        return {}
    en = {}
    # split("\n"), not splitlines(): splitlines also breaks on characters inside the text.
    for row in open(path, encoding="utf-8").read().split("\n"):
        if not row.strip() or row.startswith("#"):
            continue
        n, text = row.split("\t", 1)
        en[int(n)] = text.replace("\\n", "\n")
    return en


def memory():
    """Japanese block -> English, from every translated script."""
    tm = {}
    for name in scripts():
        en = load_en(name)
        if not en:
            continue
        _, blocks = parse(name)
        for b in blocks:
            if b["n"] in en:
                tm.setdefault(b["ja"], en[b["n"]])
    return tm


def english_for(name, tm):
    """Return (blocks, {n: english}) using the script's own table, then the memory."""
    _, blocks = parse(name)
    own = load_en(name)
    return blocks, {b["n"]: own.get(b["n"], tm.get(b["ja"])) for b in blocks}


def show(name):
    tm = memory()
    blocks, en = english_for(name, tm)
    todo = [b for b in blocks if en[b["n"]] is None]
    print(f"# {name}: {len(blocks)} blocks, {len(blocks) - len(todo)} done, {len(todo)} to do")
    for b in blocks:
        ja = b["ja"].replace("\n", "／")
        if en[b["n"]] is None:
            print(f"{b['n']}|{b['speaker']}|{ja}")
        else:
            print(f"{b['n']}=|{b['speaker']}|{en[b['n']]}")


def build(name, tm):
    lines, blocks = parse(name)
    _, en = english_for(name, tm)
    by_start = {b["start"]: b for b in blocks}
    out, i, missing, errors = [], 0, 0, []
    while i < len(lines):
        if i in by_start:
            b = by_start[i]
            text = en[b["n"]]
            if text is None:
                missing += 1
                out += lines[i:i + b["count"]]
            elif text == b["ja"] and text.startswith("__"):
                # A script command that sits in a tab-indented block: copied through untouched.
                out += lines[i:i + b["count"]]
            else:
                try:
                    wrapped = wrap(text)
                except ValueError as e:
                    errors.append(f"{name} block {b['n']}: {e}")
                    wrapped = []
                bad = [c for l in wrapped for c in l if ord(c) > 0x7F and c not in KEEP]
                if bad:
                    errors.append(f"{name} block {b['n']}: characters {bad!r}")
                out += ["\t" + l for l in wrapped]
            i += b["count"]
            continue
        line = lines[i]
        out.append(speaker_line(line) if line.startswith("￥") else line)
        i += 1
    if errors:
        raise ValueError("\n".join(errors))
    dst = os.path.join(OUT, name + ".txt")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "wb").write("\r\n".join(out).encode("cp932"))
    return len(blocks), missing


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "show":
        show(sys.argv[2])
    elif cmd == "build":
        tm = memory()
        names = sys.argv[2:] or [n for n in scripts() if os.path.exists(tsv_path(n))]
        for name in names:
            total, missing = build(name, tm)
            print(f"{name}: {total - missing}/{total}" + ("" if not missing else f" ({missing} left in Japanese)"))
    elif cmd == "status":
        tm = memory()
        per = {}
        for name in scripts():
            blocks, en = english_for(name, tm)
            d = name.split("/")[0]
            done = sum(1 for b in blocks if en[b["n"]] is not None)
            t, dn, files = per.get(d, (0, 0, 0))
            per[d] = (t + len(blocks), dn + done, files + (done == len(blocks)))
        for d, (t, dn, files) in per.items():
            print(f"{d}: {dn}/{t} blocks, {files} complete files")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
