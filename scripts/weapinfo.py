"""Summarise a CodeWalker drawable XML (weapdump ydr output, or a Sollumz / CodeWalker export): LODs, geometries,
triangles, shaders and their textures, bones with parents, collision, bounds. Use it to read a vanilla weapon, then
to check your own build against it.

    python -I weapinfo.py <file.ydr.xml> [--bones] [--params]

Plain text out. --bones lists every bone (tag, parent, translation, rotation); --params prints shader parameters.
"""
import sys
import xml.etree.ElementTree as ET

LODS = ["DrawableModelsHigh", "DrawableModelsMedium", "DrawableModelsLow", "DrawableModelsVeryLow", "DrawableModelsX"]


def f(e, tag, attr="value"):
    c = e.find(tag)
    return None if c is None else c.get(attr)


def summarise(path, bones=False, params=False):
    root = ET.parse(path).getroot()
    print(f"== {path}")
    print("name", root.findtext("Name"), "| flags H/M/L/VL", [f(root, t) for t in ("FlagsHigh", "FlagsMed", "FlagsLow", "FlagsVlow")],
          "| lodDist", [f(root, t) for t in ("LodDistHigh", "LodDistMed", "LodDistLow", "LodDistVlow")])
    bb0, bb1 = root.find("BoundingBoxMin"), root.find("BoundingBoxMax")
    if bb0 is not None:
        lo = [float(bb0.get(a)) for a in "xyz"]; hi = [float(bb1.get(a)) for a in "xyz"]
        print("bbox min", [round(v, 3) for v in lo], "max", [round(v, 3) for v in hi], "size", [round(h - l, 3) for l, h in zip(lo, hi)])
    shaders = []
    for i, s in enumerate(root.findall("ShaderGroup/Shaders/Item")):
        tex = {}
        for p in s.findall("Parameters/Item"):
            if p.get("type") == "Texture":
                tex[p.get("name")] = p.findtext("Name")
        shaders.append(s.findtext("Name"))
        print(f"shader {i}: {s.findtext('Name')} bucket {f(s, 'RenderBucket')}  tex {tex}")
        if params:
            for p in s.findall("Parameters/Item"):
                if p.get("type") == "Vector":
                    print("    ", p.get("name"), [p.get(a) for a in "xyzw"])
    sk = root.findall("Skeleton/Bones/Item")
    print("bones", len(sk), [b.findtext("Name") for b in sk])
    if bones:
        for b in sk:
            t, r = b.find("Translation"), b.find("Rotation")
            print("  ", f(b, "Index"), b.findtext("Name"), "tag", f(b, "Tag"), "parent", f(b, "ParentIndex"),
                  "t", [round(float(t.get(a)), 4) for a in "xyz"], "q", [round(float(r.get(a)), 4) for a in "xyzw"], "|", b.findtext("Flags"))
    for lod in LODS:
        models = root.findall(f"{lod}/Item")
        if not models:
            continue
        tot = 0; lines = []
        for mi, m in enumerate(models):
            for g in m.findall("Geometries/Item"):
                si = int(f(g, "ShaderIndex"))
                lay = [c.tag for c in g.find("VertexBuffer/Layout")]
                data = (g.findtext("VertexBuffer/Data") or "").strip()
                nv = len(data.splitlines()) if data else 0
                idx = (g.findtext("IndexBuffer/Data") or "").split()
                nt = len(idx) // 3; tot += nt
                lines.append(f"   model {mi} skin {f(m, 'HasSkin')} bone {f(m, 'BoneIndex')} | shader {si} {shaders[si] if si < len(shaders) else '?'} | {nv} verts {nt} tris | boneIDs {(g.findtext('BoneIDs') or '').strip()[:40]}")
        print(f"{lod}: {len(models)} model(s), {tot} tris")
        print("\n".join(lines))
    b = root.find("Bounds")
    if b is not None:
        kids = b.findall("Children/Item")
        kinds = {}
        for k in kids:
            kinds[k.get("type")] = kinds.get(k.get("type"), 0) + 1
        print("collision", b.get("type"), "children", kinds)
    print("lights", len(root.findall("Lights/Item")))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        sys.exit(__doc__)
    for p in a:
        summarise(p, "--bones" in sys.argv, "--params" in sys.argv)
