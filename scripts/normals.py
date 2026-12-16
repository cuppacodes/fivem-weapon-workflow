"""Tangent-space normal maps: small relief from a height field, plus rounded edges taken from the real geometry.

Worked in GL form (green = up the image) and flipped to DirectX (green = down) only when encoded: that is what GTA reads
(Sollumz inverts green to preview its textures). `python tools/normals.py` runs the self-check.
"""
import numpy as np
from scipy.spatial import cKDTree

FLAT = np.array((0.0, 0.0, 1.0), np.float32)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def from_height(h, density):
    """(size, size) metres -> (size, size, 3) normals. u runs along the columns, v up the rows."""
    dy, dx = np.gradient(h, 1.0 / density)
    return unit(np.stack([-dx, dy, np.ones_like(h)], -1))


def rounded(pos, nrm, tan, bit, points, faces, radius):
    """(N, 3) texels -> (N, 3) normals that roll over every sharp edge within `radius` metres, the way a high-poly
    bake would. points (M, 3) lie along the edges; faces (M, 2, 3) are the normals of the two faces each edge joins."""
    out = np.tile(FLAT, (len(pos), 1))
    if not len(points) or not len(pos):
        return out
    d, i = cKDTree(points).query(pos, distance_upper_bound=radius, workers=-1)
    near = np.flatnonzero(np.isfinite(d))
    if not len(near):
        return out
    f, n = faces[i[near]], nrm[near]
    mid = f.sum(1)
    # only texels of the two faces that meet there, and no knife edges (their half-way normal points nowhere)
    on = (np.einsum("nij,nj->ni", f, n).max(1) > 0.8) & (np.linalg.norm(mid, axis=1) > 0.5)
    near, n, mid = near[on], n[on], unit(mid[on])
    k = (1.0 - d[near] / radius)[:, None]
    target = unit(n * (1 - k) + mid * k)
    t = unit(tan[near] - n * np.sum(tan[near] * n, 1, keepdims=True))
    b = bit[near] - n * np.sum(bit[near] * n, 1, keepdims=True)
    b = unit(b - t * np.sum(b * t, 1, keepdims=True))
    out[near] = np.stack([np.sum(target * t, 1), np.sum(target * b, 1), np.sum(target * n, 1)], 1)
    return out


def combine(a, b):
    """Two tangent-space normals, slopes added."""
    za, zb = np.maximum(a[..., 2:], 0.3), np.maximum(b[..., 2:], 0.3)
    return unit(np.concatenate([a[..., :2] / za + b[..., :2] / zb, np.ones_like(za)], -1))


def encode(n):
    """(..., 3) GL normals -> uint8 RGB with green pointing down, as the game reads it."""
    return ((n * (1.0, -1.0, 1.0) * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)


if __name__ == "__main__":
    # a ridge running across the image: its upper flank leans up, which the game's map stores as green below the middle
    h = np.zeros((9, 9), np.float32)
    h[4] = 0.0005
    n = from_height(h, 2000.0)
    assert n[3, 4, 1] > 0.3 and n[5, 4, 1] < -0.3, "from_height: wrong way up"
    assert encode(n)[3, 4, 1] < 128 < encode(n)[5, 4, 1], "encode: green must point down"
    # a 90 degree edge along x between a face up (+z) and a face to the front (+y): texels of the top face, u = x, v = -y
    pts = np.array([(x, 0.0, 0.0) for x in np.linspace(0, 0.01, 201)])
    faces = np.tile(np.array([(0, 0, 1), (0, 1, 0)], float), (201, 1, 1))
    pos = np.array([(0.005, -0.00001, 0.0), (0.005, -0.003, 0.0), (0.005, -0.0002, 0.0)])
    nrm = np.tile((0.0, 0.0, 1.0), (3, 1))
    r = rounded(pos, nrm, np.tile((1.0, 0, 0), (3, 1)), np.tile((0, -1.0, 0), (3, 1)), pts, faces, 0.0012)
    # v runs to -y, so leaning towards the front face (+y) is a lean down the map: half of 90 degrees at the edge
    assert -0.72 < r[0, 1] < -0.65 and abs(r[0, 0]) < 0.01, r[0]
    assert np.allclose(r[1], FLAT) and r[0, 1] + 0.02 < r[2, 1] < -0.3, "rounded: falls off with distance"
    # a texel facing somewhere else near the same edge is left alone
    assert np.allclose(rounded(pos[:1], np.array([(1.0, 0, 0)]), nrm[:1] * 0 + (0, 1.0, 0), nrm[:1], pts, faces, 0.0012), FLAT)
    assert np.allclose(combine(FLAT[None], r[:1]), r[:1], atol=1e-5)
    print("ok")
