"""Write translations/<dir>/<name>.tsv from stdin lines "<n> <english>" (first space separates)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from project_paths import TRANSLATION_ROOT
name = sys.argv[1]
dst = os.path.join(TRANSLATION_ROOT, name + ".tsv")
os.makedirs(os.path.dirname(dst), exist_ok=True)
rows = {}
if os.path.exists(dst):
    for r in open(dst, encoding="utf-8").read().split("\n"):
        if r.strip():
            n, t = r.split("\t", 1)
            rows[int(n)] = t
for line in sys.stdin.read().split("\n"):
    if line.strip():
        n, t = line.split(" ", 1)
        rows[int(n)] = t
open(dst, "w", encoding="utf-8", newline="\n").write("\n".join(f"{n}\t{rows[n]}" for n in sorted(rows)) + "\n")
print(name, len(rows), "rows")
