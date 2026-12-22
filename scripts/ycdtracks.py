"""List bone translation tracks of a CodeWalker ycd XML dump: python ycdtracks.py file.xml
Shows per clip animation, per weapon bone, translation channel type and first/last value."""
import sys
import xml.etree.ElementTree as ET


def pjw(n):
    h = 0
    for c in n.upper():
        h = ((h << 4) + ord(c)) & 0xFFFFFFFF
        g = h & 0xF0000000
        if g:
            h ^= g >> 24
        h &= ~g & 0xFFFFFFFF
    return h


NAMES = ("Gun_Root Gun_GripR Gun_Main_Bone Gun_Trigger_Pr Gun_Cock1 Gun_Safety Gun_VFX_Eject Gun_Muzzle "
         "WAPClip WAPSupp WAPFlshLasr WAPGrip WAPCover WAPScop NM_Butt_Marker Gun_GripL "
         "Gun_Hammer WAPScop_2").split()
TAGS = {(0 if n == "Gun_Root" else pjw(n) % 0xFE8F + 0x170): n for n in NAMES}


def main(path):
    root = ET.parse(path).getroot()
    clips = {c.find("AnimationHash").text: c.find("Hash").text for c in root.find("Clips")}
    for a in root.find("Animations"):
        h = a.find("Hash").text
        ids = [(int(b.find("BoneId").get("value")), int(b.find("Track").get("value"))) for b in a.find("BoneIds")]
        data = a.find("Sequences")[0].find("SequenceData")
        print(f"anim {h} clip={clips.get(h)} frames={a.find('FrameCount').get('value')}")
        for (bid, tr), item in zip(ids, data):
            if tr != 0:
                continue
            ch = item.find("Channels")[0]
            typ = ch.find("Type").get("value")
            v = ch.find("Value")
            val = (v.get("x"), v.get("y"), v.get("z")) if v is not None else "(animated)"
            print(f"  {TAGS.get(bid, bid)!s:16} {typ:16} {val}")


if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
    sys.exit(__doc__)
main(sys.argv[1])
