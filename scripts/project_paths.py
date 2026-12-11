"""Locate translation sources and build inputs."""
import os
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
root = os.environ.get("SONIPRO_LOCAL_ROOT")
if not root:
    settings = REPOSITORY_ROOT / ".sonipro-root"
    if settings.is_file():
        root = settings.read_text(encoding="utf-8").strip()
if not root:
    raise SystemExit("Set SONIPRO_LOCAL_ROOT to the folder containing game and work.")

LOCAL_ROOT = Path(root).expanduser().resolve()
GAME_ROOT = LOCAL_ROOT / "game"
CACHE_ROOT = LOCAL_ROOT / "work"
BUILD_ROOT = CACHE_ROOT / "out"
TRANSLATION_ROOT = REPOSITORY_ROOT / "translations"
FONT_ROOT = Path(os.environ.get("SONIPRO_FONT_DIR", CACHE_ROOT / "fonts")).expanduser().resolve()
