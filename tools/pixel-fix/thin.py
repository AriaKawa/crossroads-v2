"""Thin the soft dark "sticker" border of AI sprites to a crisp line.

Only touches the dark band between the transparent outside and the coloured
inside; dark details deeper in the sprite are kept."""
import numpy as np, cv2
from PIL import Image

def thin(im, keep=2.0, band=10.0, dark=45, cut=120):
    a = np.asarray(im.convert("RGBA")).copy()
    op = a[..., 3] >= cut
    lum = a[..., :3].astype(int) @ np.array([30, 59, 11]) / 100
    dk = op & (lum < dark)
    interior = op & ~dk
    d_out = cv2.distanceTransform(np.pad(op, 1).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1]
    d_in = cv2.distanceTransform((~interior).astype(np.uint8), cv2.DIST_L2, 5)
    drop = dk & (d_in > keep) & (d_out + d_in <= band)
    op2 = op & ~drop
    # tidy: lone pixels sticking out
    k = np.ones((3, 3), np.uint8)
    nb = cv2.filter2D(op2.astype(np.uint8), -1, k, borderType=cv2.BORDER_CONSTANT)
    op2 &= nb >= 3
    out = a.copy()
    out[..., 3] = op2 * 255
    # the new rim takes the ink colour of the band it came from
    m = np.pad(op2, 1)
    rim = op2 & ~(m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:])
    ink = np.median(a[dk & (d_out <= 3)][:, :3], 0) if (dk & (d_out <= 3)).any() else np.array([40, 20, 20])
    rimdark = rim & dk
    out[rimdark, :3] = (out[rimdark, :3] * .5 + ink * .5).astype(np.uint8)
    out[~op2] = 0
    return Image.fromarray(out, "RGBA")
