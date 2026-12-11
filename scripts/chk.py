"""Build the given scripts and print every overflow in all of them: python -I -X utf8 scripts/chk.py sub/a sub/b ..."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scripttm as s
tm = s.memory()
for n in sys.argv[1:]:
    try:
        total, missing = s.build(n, tm)
        print(f"{n}: {total - missing}/{total}")
    except ValueError as e:
        print(e)
