"""BC1 (DXT1) and BC3 (DXT5) compression in numpy. Pillow's own encoder takes the block's bounding box and is off by up
to 39 levels on fine grey detail; this fits each block's endpoints along its main colour axis and refines them.

encode(rgba uint8 (H, W, 4), "DXT1" | "DXT5") -> bytes of one mip level.   `python bc.py` runs the self-check.
"""
import numpy as np


def _blocks(img):
    """(H, W, C) -> (blocks, 16, C), edges repeated up to a multiple of 4."""
    h, w, c = img.shape
    img = np.pad(img, ((0, -h % 4), (0, -w % 4), (0, 0)), mode="edge")
    h, w = img.shape[:2]
    return img.reshape(h // 4, 4, w // 4, 4, c).swapaxes(1, 2).reshape(-1, 16, c)


def _pick(x, ends):
    """Nearest of the four colours a block's two endpoints make: index per texel, in BC1 order."""
    a, b = ends[:, 0:1], ends[:, 1:2]
    pal = np.concatenate([a, b, (2 * a + b) / 3, (a + 2 * b) / 3], 1)
    return ((x[:, :, None] - pal[:, None]) ** 2).sum(-1).argmin(-1)


def _colour(x):
    """(blocks, 16, 3) float 0..255 -> (blocks, 8) bytes."""
    mean = x.mean(1, keepdims=True)
    d = x - mean
    cov = np.einsum("nij,nik->njk", d, d)
    axis = np.ones((len(x), 3))
    for _ in range(8):
        axis = np.einsum("njk,nk->nj", cov, axis)
        axis /= np.maximum(np.linalg.norm(axis, axis=1, keepdims=True), 1e-12)
    t = np.einsum("nij,nj->ni", d, axis)
    ends = mean + np.stack([t.max(1), t.min(1)], 1)[:, :, None] * axis[:, None]
    for _ in range(3):          # least squares: the endpoints that best explain the chosen indices
        w = np.array([1.0, 0.0, 2 / 3, 1 / 3])[_pick(x, ends)]
        u = 1 - w
        aa, ab, bb = (w * w).sum(1), (w * u).sum(1), (u * u).sum(1)
        ax, bx = np.einsum("ni,nij->nj", w, x), np.einsum("ni,nij->nj", u, x)
        det = aa * bb - ab * ab
        ok = det > 1e-6          # all texels on one index: keep what we have
        ends[ok, 0] = (bb[ok, None] * ax[ok] - ab[ok, None] * bx[ok]) / det[ok, None]
        ends[ok, 1] = (aa[ok, None] * bx[ok] - ab[ok, None] * ax[ok]) / det[ok, None]
    scale = np.array([31, 63, 31]) / 255.0
    q = np.clip(np.rint(ends * scale), 0, (31, 63, 31)).astype(np.int64)
    packed = (q[..., 0] << 11) | (q[..., 1] << 5) | q[..., 2]
    swap = packed[:, 0] < packed[:, 1]          # c0 > c1 means four colours in DXT1
    packed[swap], q[swap] = packed[swap, ::-1], q[swap, ::-1]
    full = np.stack([(q[..., 0] << 3) | (q[..., 0] >> 2), (q[..., 1] << 2) | (q[..., 1] >> 4),
                     (q[..., 2] << 3) | (q[..., 2] >> 2)], -1).astype(np.float64)
    idx = _pick(x, full)
    idx[packed[:, 0] == packed[:, 1]] = 0       # equal endpoints switch DXT1 to three colours + black
    out = np.zeros((len(x), 8), np.uint8)
    out[:, 0:4] = np.stack([packed[:, 0] & 255, packed[:, 0] >> 8, packed[:, 1] & 255, packed[:, 1] >> 8], 1)
    bits = (idx << (2 * np.arange(16))).sum(1)
    out[:, 4:8] = (bits[:, None] >> (8 * np.arange(4))) & 255
    return out


def _alpha(a):
    """(blocks, 16) 0..255 -> (blocks, 8) bytes: the eight-value mode between the block's extremes."""
    a = a.astype(np.float64)
    hi, lo = a.max(1), a.min(1)
    k = np.array([7, 0, 6, 5, 4, 3, 2, 1]) / 7.0       # share of a0 in each index
    pal = k[None] * hi[:, None] + (1 - k[None]) * lo[:, None]
    idx = np.abs(a[:, :, None] - pal[:, None]).argmin(-1)
    idx[hi == lo] = 0
    out = np.zeros((len(a), 8), np.uint8)
    out[:, 0], out[:, 1] = hi, lo
    bits = (idx << (3 * np.arange(16))).sum(1)
    out[:, 2:8] = (bits[:, None] >> (8 * np.arange(6))) & 255
    return out


def encode(img, fmt):
    b = _blocks(img)
    colour = _colour(b[..., :3].astype(np.float64))
    if fmt == "DXT1":
        return colour.tobytes()
    assert fmt == "DXT5", fmt
    return np.concatenate([_alpha(b[..., 3]), colour], 1).tobytes()


if __name__ == "__main__":
    import io
    import struct

    from PIL import Image

    def decode(img, fmt):
        buf = io.BytesIO()
        Image.fromarray(img, "RGBA").save(buf, "DDS", pixel_format=fmt)        # Pillow writes the header for us
        data = buf.getvalue()[:128] + encode(img, fmt)
        assert len(data) == len(buf.getvalue()), "block count"
        return np.asarray(Image.open(io.BytesIO(data)).convert("RGBA"), int), buf.getvalue()

    rng = np.random.default_rng(1)
    grey = np.clip(128 + 40 * rng.standard_normal((64, 64)), 0, 255).astype(np.uint8)
    img = np.stack([grey, grey, grey, np.where(rng.random((64, 64)) < 0.3, 76, 20).astype(np.uint8)], -1)
    for fmt in ("DXT1", "DXT5"):
        got, pil = decode(img, fmt)
        theirs = np.asarray(Image.open(io.BytesIO(pil)).convert("RGBA"), int)
        ours, pils = np.abs(got[..., :3] - img[..., :3]).mean(), np.abs(theirs[..., :3] - img[..., :3]).mean()
        assert ours <= pils, (fmt, ours, pils)
        if fmt == "DXT5":
            assert (got[..., 3] == img[..., 3]).all(), "two alpha values in a block must come back exactly"
        print("ok: %s mean error %.2f (Pillow %.2f)" % (fmt, ours, pils))
    flat = np.full((8, 8, 4), 200, np.uint8)
    assert np.abs(decode(flat, "DXT1")[0][..., :3] - 200).max() <= 4, "flat block"
