"""List Shift-JIS strings in code.bin that something in the binary points to."""
import re, struct, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_paths import CACHE_ROOT, GAME_ROOT

exh = (GAME_ROOT / 'exheader.bin').read_bytes()
text_addr, text_pages, text_size = struct.unpack_from('<III', exh, 0x10)
ro_addr, ro_pages, ro_size = struct.unpack_from('<III', exh, 0x20)
data_addr, data_pages, data_size = struct.unpack_from('<III', exh, 0x30)
code = (GAME_ROOT / 'exefs/code.bin').read_bytes()
ro_off = text_pages*0x1000; data_off = ro_off + ro_pages*0x1000
def off2va(o):
    if o < ro_off: return text_addr + o
    if o < data_off: return ro_addr + o - ro_off
    return data_addr + o - data_off
ptrs = {}
for o in range(0, len(code)-3, 4):
    v = struct.unpack_from('<I', code, o)[0]
    ptrs.setdefault(v, []).append(o)
JP = re.compile('[぀-ヿ一-鿿！-～]')
out = []
# candidate strings: NUL-terminated runs that decode as cp932
for m in re.finditer(rb'(?<=\x00)[^\x00]{2,}\x00', code[ro_off:]):
    raw = m.group()[:-1]
    try: s = raw.decode('cp932')
    except UnicodeDecodeError: continue
    if not JP.search(s) or any(ord(c) < 0x20 and c not in '\n' for c in s): continue
    o = ro_off + m.start(); va = off2va(o)
    if va not in ptrs: continue
    # slot = bytes up to the next non-zero byte (in-place budget incl. NUL padding)
    end = o + len(raw)
    while end < len(code) and code[end] == 0: end += 1
    out.append({'off': o, 'va': va, 'refs': len(ptrs[va]), 'cap': end - o - 1, 'ja': s})
# Strings that follow a non-NUL byte (a flag or a trailing fragment) are missed by the NUL-anchored
# scan above. Add pointer targets that fall outside every entry found so far (tail pointers fall inside).
span = set()
for e in out:
    span.update(range(e['off'], e['off'] + len(e['ja'].encode('cp932')) + 1))
for va in sorted(ptrs):
    o = ro_off + va - ro_addr if va >= ro_addr else -1
    if o < ro_off or o >= data_off or o in span: continue
    end = code.find(b'\x00', o)
    raw = code[o:end]
    try: s = raw.decode('cp932')
    except UnicodeDecodeError: continue
    if len(raw) < 8 or not JP.search(s) or any(ord(c) < 0x20 and c not in '\n' for c in s): continue
    if len(re.findall('[ぁ-んァ-ヶー]', s)) < len(s) // 3: continue
    e2 = end
    while e2 < len(code) and code[e2] == 0: e2 += 1
    out.append({'off': o, 'va': va, 'refs': len(ptrs[va]), 'cap': e2 - o - 1, 'ja': s})
out.sort(key=lambda e: e['off'])
print(f"text {text_addr:#x}+{text_size:#x} ro {ro_addr:#x}+{ro_size:#x} data {data_addr:#x}+{data_size:#x}", file=sys.stderr)
print(len(out), "referenced JP strings", file=sys.stderr)
CACHE_ROOT.mkdir(parents=True, exist_ok=True)
json.dump(out, open(CACHE_ROOT / 'code_strings.json','w',encoding='utf-8'), ensure_ascii=False, indent=0)
