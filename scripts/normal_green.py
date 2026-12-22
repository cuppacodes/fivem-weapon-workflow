"""Which way does green point in a normal map? A real bump map is a height field, so its slopes must not curl:
with the right sign for green, d(slope_x)/d(row) and d(slope_y)/d(col) cancel. python normal_green.py map.dds ..."""
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
    sys.exit(__doc__)
for path in sys.argv[1:]:
    a = np.asarray(Image.open(path).convert("RGB"), np.float32) / 127.5 - 1.0
    x, y = a[..., 0], a[..., 1]
    z = np.sqrt(np.clip(1 - x * x - y * y, 0.05, 1))
    p, q = gaussian_filter(-x / z, 1.0), gaussian_filter(-y / z, 1.0)       # slopes if green means "up the image"
    pr = np.gradient(p, axis=0)
    qc = np.gradient(q, axis=1)
    m = (np.abs(pr) + np.abs(qc)) > 0.02                                      # only where there is relief
    up = np.mean(np.abs(-pr[m] - qc[m]))                                      # curl with green up (OpenGL)
    down = np.mean(np.abs(-pr[m] + qc[m]))                                    # curl with green down (DirectX)
    print("%-48s green %s  (curl up %.4f, down %.4f, ratio %.2f, %d px)" % (
        path.replace("\\", "/").split("/")[-1], "DOWN" if down < up else "UP", up, down, max(up, down) / min(up, down), m.sum()))
