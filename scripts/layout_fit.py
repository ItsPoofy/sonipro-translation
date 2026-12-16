"""Fit translated static lines after applying layout-specific geometry."""
import struct

from lytlib import clyt_txt1
from sonitext import _alt, _idx, _widths


def fit_translations(original, layout, translations):
    result = bytearray(layout)
    for source, target in zip(clyt_txt1(original), clyt_txt1(layout), strict=True):
        offset, name, _, text = target
        if source[1] != name:
            raise ValueError(f"Changed pane order at {name}")
        if source[3] not in translations or not text:
            continue
        width = struct.unpack_from("<f", layout, offset + 68)[0]
        font_x, font_y, spacing = struct.unpack_from("<fff", layout, offset + 100)
        if width <= 0 or font_x <= 0:
            continue
        lines = [
            (sum(_widths[_idx.get(ord(ch), _alt)][2] for ch in line) / 17, len(line))
            for line in text.splitlines() if line
        ]
        available = width * 0.96
        if all(units * font_x + count * spacing <= available for units, count in lines):
            continue
        if spacing > 0:
            spacing = max(0, min((available - units * font_x) / count for units, count in lines))
        for units, count in lines:
            if units > 0:
                font_x = min(font_x, (available - count * spacing) / units)
        struct.pack_into("<fff", result, offset + 100, font_x, font_y, spacing)
    return bytes(result)
