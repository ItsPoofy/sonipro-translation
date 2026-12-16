"""Build job requests and corresponding challenge hints."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_paths import BUILD_ROOT, GAME_ROOT, TRANSLATION_ROOT
from sonitext import _wrap_chunk, to_game


def build():
    source = GAME_ROOT / "romfs/challenge"
    output = BUILD_ROOT / "romfs/challenge"
    output.mkdir(parents=True, exist_ok=True)
    rows = (TRANSLATION_ROOT / "challenge.tsv").read_text(encoding="utf8").splitlines()
    translations = dict(row.split("\t", 1) for row in rows)
    files = {path.stem.removeprefix("99challengeS"): path for path in source.glob("*.txt")}
    if files.keys() != translations.keys() or len(rows) != len(files):
        raise ValueError("Challenge translations must match the retail files exactly")
    for key, path in files.items():
        lines = _wrap_chunk(to_game(translations[key]), width=268)
        if len(lines) > 7:
            raise ValueError(f"{key} exceeds the seven-line challenge pane")
        header = path.read_bytes().split(b"\r\n", 1)[0]
        body = "\r\n".join(lines).encode("cp932")
        (output / path.name).write_bytes(header + b"\r\n\r\n" + body + b"\r\n\r\n")


if __name__ == "__main__":
    build()
