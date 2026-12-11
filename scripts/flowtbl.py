"""Reader and writer for script/flow.tbl.

Layout (class 1, 16-bit headers; see FUN_0020499c/FUN_00204720/FUN_00205f50/FUN_00205e70 in code.bin):
  u16 flags (&3 = width class, &4 = string pool present), u16 table count N
  N x (u16 rows, u16 end column)       cumulative end column per table
  one (u16 type|pool<<3, u16 cumulative bits) descriptor per column
  bit-packed rows of every table, padded to 4 bytes
  pool: one u32 per entry (top 2 bits: element width, low 30: entry offset from the pool start; the first
  entry's offset is 4 x the entry count), each entry = count, count cumulative end offsets, then the string bytes.
"""
import struct


def parse(data):
    flags, n = struct.unpack_from("<HH", data, 0)
    if flags & 3 != 1:
        raise ValueError(f"unsupported width class {flags & 3}")
    tables = [struct.unpack_from("<HH", data, 4 + 4 * k) for k in range(n)]
    ncols = tables[-1][1]
    cols = [struct.unpack_from("<HH", data, 4 + 4 * n + 4 * c) for c in range(ncols)]
    d = 4 + 4 * n + 4 * ncols
    size = 0
    prev = 0
    for rows, end in tables:
        size += rows * (cols[end - 1][1] >> 3)
    return flags, tables, cols, d, size


def pool_start(data):
    flags, tables, cols, d, size = parse(data)
    return (d - 4 + size + 3 & ~3) + 4


def read_pool(data):
    p = pool_start(data)
    head = struct.unpack_from("<I", data, p)[0]
    count = (head & 0x3FFFFFFF) // 4
    entries = []
    for i in range(count):
        v = struct.unpack_from("<I", data, p + 4 * i)[0]
        cls, off = v >> 30, v & 0x3FFFFFFF
        fmt, sz = (("B", 1), ("H", 2), ("I", 4))[cls]
        n = struct.unpack_from("<" + fmt, data, p + off)[0]
        ends = struct.unpack_from("<%d%s" % (n, fmt), data, p + off + sz)
        raw0 = p + off + sz * (n + 1)
        strs, s = [], 0
        for e in ends:
            strs.append(data[raw0 + s:raw0 + e])
            s = e
        entries.append(strs)
    return p, entries


def write_pool(entries):
    count = len(entries)
    blobs = []
    for strs in entries:
        ends, t = [], 0
        for s in strs:
            t += len(s)
            ends.append(t)
        cls = 0 if max(ends + [len(ends)], default=0) < 256 else 1 if max(ends + [len(ends)]) < 65536 else 2
        fmt, sz = (("B", 1), ("H", 2), ("I", 4))[cls]
        body = struct.pack("<" + fmt, len(strs)) + struct.pack("<%d%s" % (len(ends), fmt), *ends) + b"".join(strs)
        blobs.append((cls, body))
    out = bytearray(4 * count)
    offs = []
    pos = 4 * count
    for cls, body in blobs:
        pad = (-pos) & 3
        out += b"\0" * pad
        pos += pad
        offs.append((cls << 30) | pos)
        out += body
        pos += len(body)
    for i, v in enumerate(offs):
        struct.pack_into("<I", out, 4 * i, v)
    return bytes(out)
