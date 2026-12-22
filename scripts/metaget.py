"""metaget.py <glob> <needle> [chars_before] [chars_after]  -> print the text around the first match of needle in the first file matching glob."""
import glob, re, sys

if len(sys.argv) < 3:
    sys.exit(__doc__)

g, needle = sys.argv[1], sys.argv[2]
b = int(sys.argv[3]) if len(sys.argv) > 3 else 80
a = int(sys.argv[4]) if len(sys.argv) > 4 else 3500
f = sorted(glob.glob(g))[-1] if "*" in g else g
t = open(f, encoding="utf-8").read()
i = t.find(needle)
print("file", f, "index", i, "of", len(t))
if i >= 0:
    s = t[max(0, i - b): i + a]
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n", s)
    print(s)
