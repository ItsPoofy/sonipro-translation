"""Expand SoniPro's installed-DLC registry and catalogue to 64 items."""
import struct
from pathlib import Path

import keystone


BASE = 0x100000
CAVE = 0x30A600
CAPACITY = 64


def assemble(source, address):
    assembler = keystone.Ks(keystone.KS_ARCH_ARM, keystone.KS_MODE_ARM)
    encoded, _ = assembler.asm(source, address)
    return bytes(encoded)


def replace_word(code, address, expected, replacement):
    offset = address - BASE
    actual = struct.unpack_from("<I", code, offset)[0]
    if actual != expected:
        raise ValueError(f"DLC patch at {address:#x}: expected {expected:#x}, found {actual:#x}")
    struct.pack_into("<I", code, offset, replacement)


def apply(code, report):
    source = Path(__file__).with_suffix(".s").read_text(encoding="utf-8")
    offset = CAVE - BASE
    # Keystone does not export symbols. A branch table resolves labels to addresses.
    exports = ["reset_records", "write_record", "get_record", "store_staging_record",
               "store_content_index", "read_staging_record", "catalogue_output", "catalogue_record",
               "equipped_item_metadata", "outfit_list_metadata"]
    table = "\n".join(f"b {name}" for name in exports)
    combined = assemble(table + "\n" + source, CAVE)
    if CAVE + len(combined) > 0x30AC00 or any(code[offset:offset + len(combined)]):
        raise ValueError("Expanded DLC code cave is unavailable")
    code[offset:offset + len(combined)] = combined
    targets = {name: CAVE + index * 4 for index, name in enumerate(exports)}

    def hook(address, name, original, link=False):
        instruction = assemble(f"{'bl' if link else 'b'} {targets[name]:#x}", address)
        replace_word(code, address, original, struct.unpack("<I", instruction)[0])

    hook(0x156060, "reset_records", 0xEB036C84, True)
    hook(0x1563F0, "reset_records", 0xEB036BA0, True)
    hook(0x16F318, "write_record", 0xE3510000)
    hook(0x21E2B8, "get_record", 0xE3510000)
    hook(0x15648C, "store_staging_record", 0xE0860200)
    hook(0x1564B4, "store_content_index", 0xE0861201)
    hook(0x15655C, "read_staging_record", 0xE0860200)
    hook(0x14E260, "equipped_item_metadata", 0xE0862200)
    hook(0x14F814, "outfit_list_metadata", 0xE0860200)
    hook(0x221B18, "catalogue_output", 0xE2882A03)
    hook(0x221BD0, "catalogue_record", 0xE2819A03, True)

    patches = [
        (0x16F308, 0xE3510010, 0xE3510040),
        (0x16F30C, 0xC3A01010, 0xC3A01040),
        (0x2219BC, 0xE3A02010, 0xE3A02040),
        (0x221A80, 0xE3560010, 0xE3560040),
        (0x221CA8, 0x3408, 0xD008),
        (0x221974, 0xE24DD03C, 0xE24DD09C),
        (0x221B74, 0xE28DD03C, 0xE28DD09C),
        (0x221C48, 0xE28DD03C, 0xE28DD09C),
        (0x17FBF8, 0xE3510010, 0xE3510040),
        (0x17FC00, 0xA3A02010, 0xA3A02040),
    ]
    for address, expected, replacement in patches:
        replace_word(code, address, expected, replacement)
    for address in (0x221A40, 0x221B50, 0x221B8C, 0x221C68, 0x221C8C):
        original = struct.unpack_from("<I", code, address - BASE)[0]
        if original & 0xFF not in (0x30, 0x34):
            raise ValueError(f"Unexpected DLC stack offset at {address:#x}")
        replace_word(code, address, original, original + 0x60)
    report.append(f"DLC capacity: {CAPACITY} items, relocated registry/staging/catalogue metadata; {len(combined)} hook bytes")
