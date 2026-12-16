"""Build the translation into the private workspace."""
import argparse
import subprocess
import sys
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from project_paths import BUILD_ROOT, CACHE_ROOT  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    BUILD_ROOT.mkdir(parents=True, exist_ok=True)
    romfs = BUILD_ROOT / "romfs"
    steps = [
        ["codestrings.py"],
        ["scripttm.py", "build"],
        ["build_challenges.py"],
        ["mailtm.py", "build"],
        ["flowtm.py", "build"],
        ["build_code_ips.py", BUILD_ROOT / "code.ips", CACHE_ROOT / "code_patch_report.txt", "--expand-dlc"],
        ["build_layouts.py", romfs],
        ["build_textbin.py", romfs, CACHE_ROOT / "textbin_report.txt"],
        ["build_textures.py", romfs],
    ]
