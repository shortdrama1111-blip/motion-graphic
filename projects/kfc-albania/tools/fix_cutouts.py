# Second pass on cut-outs with leftover grey floor shadow (K2, K3, K6, K7).
# A pixel is shadow if it is grey (low saturation), mid-bright and lies in the lower part of the product.
# python -I tools/fix_cutouts.py  (run from projects/kfc-albania)
import os, numpy as np, cv2
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(HERE, "hf", "assets", "products")
CFG = {"K2": 0.25, "K3": 0.45, "K6": 0.30, "K7": 0.30}
for name, frac in CFG.items():
    src = os.path.join(P, name + ".png")
    bak = os.path.join(HERE, "tools", "_orig_" + name + ".png")
    if not os.path.exists(bak):
        os.replace(src, bak)
    im = cv2.imread(bak, cv2.IMREAD_UNCHANGED)
    bgr, a = im[..., :3], im[..., 3].astype(np.float32)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    s, v = hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    h = a.shape[0]
    ys = np.where((a > 128).any(axis=1))[0]
    y0 = int(ys.max() - frac * (ys.max() - ys.min()))
    grey = (s < 38) & (v < 238)
    if name == "K7":  # clear cup: the cup itself is grey-ish too; keep only the slaw (cream/green, brighter) and the cup body above the floor
        grey = (s < 38) & (v < 225)
    floor = np.zeros_like(grey); floor[y0:] = True
    cut = (grey & floor).astype(np.uint8) * 255
    cut = cv2.morphologyEx(cut, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = ((a > 128) & (cut == 0)).astype(np.uint8) * 255
    # also trim thin wisps: open, keep largest component(s)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        big = st[1:, cv2.CC_STAT_AREA].max()
        m = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 0.08 * big]).astype(np.uint8) * 255
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    f = np.zeros_like(m); cv2.drawContours(f, cnts, -1, 255, -1)
    f = cv2.GaussianBlur(f, (5, 5), 0)
    out = np.dstack([bgr, np.minimum(f, im[..., 3])])
    cv2.imwrite(src, out)
# preview on red
tiles = []
for k in ["K1", "K2", "K3", "K4", "K5", "K6", "K7", "K8"]:
    im = cv2.imread(os.path.join(P, k + ".png"), cv2.IMREAD_UNCHANGED)
    c = np.zeros((300, 300, 3), np.uint8); c[:] = (43, 0, 245)
    s = 280 / max(im.shape[:2]); im = cv2.resize(im, (int(im.shape[1] * s), int(im.shape[0] * s)))
    hh, ww = im.shape[:2]; oy, ox = (300 - hh) // 2, (300 - ww) // 2
    al = im[..., 3:4] / 255.0
    c[oy:oy + hh, ox:ox + ww] = (im[..., :3] * al + c[oy:oy + hh, ox:ox + ww] * (1 - al)).astype(np.uint8)
    tiles.append(c)
cv2.imwrite(os.path.join(HERE, "snaps", "cutouts2.jpg"), np.vstack([np.hstack(tiles[:4]), np.hstack(tiles[4:])]))
