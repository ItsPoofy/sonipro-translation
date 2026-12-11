"""Export every script with the Japanese and the current English interleaved.

Usage (from the repository root): python -I -X utf8 scripts/export_bilingual.py <out dir>

Writes <out dir>/all_bilingual.txt (every script in one file), <out dir>/bilingual/<dir>/<name>.txt
(one file per script) and <out dir>/all_english.txt. Block numbers match translations/*.tsv.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scripttm  # noqa: E402


def block_text(script, block, english):
    ja = block["ja"].split("\n")
    ja_text = ja[0] + "".join("\n     " + line for line in ja[1:])
    en = "(untranslated)" if english is None else english.replace("\n", " / ")
    return f"[{block['n']}] {block['speaker']}\nJA: {ja_text}\nEN: {en}\n"


def main(out_dir):
    tm = scripttm.memory()
    all_bi, all_en, missing = [], [], 0
    for name in scripttm.scripts():
        blocks, en = scripttm.english_for(name, tm)
        body = [block_text(name, b, en[b["n"]]) for b in blocks]
        missing += sum(1 for b in blocks if en[b["n"]] is None)
        path = os.path.join(out_dir, "bilingual", name + ".txt")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(body))
        all_bi.append(f"===== {name} =====\n" + "\n".join(body))
        all_en.append(f"===== {name} =====\n" + "\n".join(
            f"[{b['n']}] " + ("(untranslated)" if en[b["n"]] is None else en[b["n"]].replace("\n", " / "))
            for b in blocks) + "\n")
    with open(os.path.join(out_dir, "all_bilingual.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(all_bi))
    with open(os.path.join(out_dir, "all_english.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(all_en))
    print(f"{len(all_bi)} scripts, {missing} untranslated blocks")


if __name__ == "__main__":
    main(sys.argv[1])
