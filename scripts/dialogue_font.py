"""Move the dialogue tilde to the dash centerline in the game's Huffman-coded A8 font."""
import struct

import numpy as np

import bclim
import fontmetrics
from project_paths import GAME_ROOT


def huffman_codes(tree):
    codes = {}

    def visit(index, prefix):
        node = tree[index]
        children = (index & ~1) + 2 * ((node & 63) + 1)
        for bit in (0, 1):
            child = children + bit
            code = prefix + str(bit)
            if node & (128 >> bit):
                codes[tree[child]] = code
            else:
                visit(child, code)

    visit(1, "")
    return codes


def unpack(sheet):
    assert sheet[:4] == bytes.fromhex("28004000")
    end = 4 + (sheet[4] + 1) * 2
    codes = huffman_codes(sheet[4:end])
    symbols = {code: value for value, code in codes.items()}
    pixels = bytearray()
    prefix = ""
    for word, in struct.iter_unpack("<I", sheet[end:]):
        for bit in f"{word:032b}":
            prefix += bit
            if prefix in symbols:
                pixels.append(symbols[prefix])
                prefix = ""
                if len(pixels) == 128 * 128:
                    return sheet[:end], codes, pixels
    raise ValueError("Truncated glyph sheet")


def read_sheet(data, number):
    offset = 768 + 4 * number + sum(struct.unpack_from(f"<{number}I", data, 60))
    size = struct.unpack_from("<I", data, offset)[0]
    header, codes, pixels = unpack(data[offset + 4:offset + 4 + size])
    order = bclim.untile(None, 128, 128, 8)
    return offset, size, header, codes, np.frombuffer(pixels, dtype=np.uint8)[order]


def cell(index):
    row, column = divmod(index % 49, 7)
    return np.s_[row * 18 + 1:row * 18 + 18, column * 18 + 1:column * 18 + 18]


def center_y(glyph):
    rows = glyph.sum(axis=1)
    return np.average(np.arange(len(rows)), weights=rows)


def build_font(romfs):
    source = GAME_ROOT / "romfs/font/font.bcfna"
    data = bytearray(source.read_bytes())
    indices = fontmetrics.load(source)[0]
    dash, tilde = indices[ord("-")], indices[ord("~")]
    dash_sheet = read_sheet(data, dash // 49)[-1]
    offset, size, header, codes, sheet = read_sheet(data, tilde // 49)
    glyph = sheet[cell(tilde)]
    # Favor the upper row when the wave straddles the dash center.
    shift = int(center_y(dash_sheet[cell(dash)]) - center_y(glyph))
    shifted = np.roll(glyph, shift, axis=0)
    if shifted[:shift].any():
        raise ValueError("Tilde would cross the glyph boundary")
    glyph[:] = shifted

    # Pixel order changes, but symbol frequencies and encoded size stay identical.
    stream = np.empty(sheet.size, dtype=np.uint8)
    stream[bclim.untile(None, 128, 128, 8)] = sheet
    bits = "".join(codes[value] for value in stream)
    bits += "0" * (-len(bits) % 32)
    words = [int(bits[i:i + 32], 2) for i in range(0, len(bits), 32)]
    packed = header + struct.pack(f"<{len(words)}I", *words)
    if len(packed) != size or unpack(packed)[2] != stream.tobytes():
        raise ValueError("Dialogue glyph sheet did not round-trip")
    data[offset + 4:offset + 4 + size] = packed
    target = romfs / "font" / source.name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
