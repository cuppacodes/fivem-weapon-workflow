"""joaat.py <string>...  -> GTA / Jenkins one-at-a-time hash (lower-cased) as CodeWalker prints it: hash_XXXXXXXX (8 hex digits, upper)."""
import sys


def joaat(s: str) -> int:
    h = 0
    for c in s.lower().encode():
        h = (h + c) & 0xFFFFFFFF
        h = (h + (h << 10)) & 0xFFFFFFFF
        h ^= h >> 6
    h = (h + (h << 3)) & 0xFFFFFFFF
    h ^= h >> 11
    h = (h + (h << 15)) & 0xFFFFFFFF
    return h


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    for a in sys.argv[1:]:
        print(a, "hash_%08X" % joaat(a), joaat(a))
