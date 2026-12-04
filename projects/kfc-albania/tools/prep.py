# Prep for the KFC film: product cut-outs (K1-K8) and the blank-card corners in P04.
# python -I tools/prep.py  (run from projects/kfc-albania)
import os, json, shutil
import numpy as np, cv2

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = r"C:\Users\Desjon\Desktop\ig-personal\media\posts\kfc-albania\plates"
ASSETS = os.path.join(HERE, "hf", "assets")
os.makedirs(os.path.join(ASSETS, "products"), exist_ok=True)
os.makedirs(os.path.join(ASSETS, "plates"), exist_ok=True)


def cutout(name):
    img = cv2.imread(os.path.join(SRC, name + ".jpg"))
    h, w = img.shape[:2]
    small = cv2.resize(img, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    sh, sw = small.shape[:2]
    # init: pixels far from the white background are probable foreground
    diff = 255 - small.min(axis=2).astype(np.int16)  # how "non-white" a pixel is
    sat = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)[..., 1]
    mask = np.full((sh, sw), cv2.GC_PR_BGD, np.uint8)
    mask[(diff > 40) | (sat > 60)] = cv2.GC_PR_FGD
    mask[:8, :] = mask[-8:, :] = cv2.GC_BGD
    mask[:, :8] = mask[:, -8:] = cv2.GC_BGD
    bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(small, mask, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
    fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    # keep the largest blobs (product + its pieces), fill holes (white stripes inside the pack)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(fg)
    keep = np.zeros_like(fg)
    if n > 1:
        big = stats[1:, cv2.CC_STAT_AREA].max()
        for i in range(1, n):
            if stats[i, cv2.CC_STAT_AREA] > 0.02 * big:
                keep[lab == i] = 255
    cnts, _ = cv2.findContours(keep, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    filled = np.zeros_like(keep)
    cv2.drawContours(filled, cnts, -1, 255, -1)
    # drop the soft grey contact shadow: keep only what lies inside the hull of the coloured parts
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    col = (((hsv[..., 1] > 70) & (hsv[..., 2] > 60)) & (filled > 0)).astype(np.uint8) * 255
    col = cv2.morphologyEx(col, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    pts = cv2.findNonZero(col)
    if pts is not None and name != "K7":  # K7 (clear cup) is barely coloured: keep the grabcut mask
        hull = np.zeros_like(filled)
        cv2.fillConvexPoly(hull, cv2.convexHull(pts), 255)
        hull = cv2.dilate(hull, np.ones((7, 7), np.uint8))
        # the shadow only lies on the floor: cut outside the hull only in the bottom 30 % of the product
        ys = np.where(filled.any(axis=1))[0]
        top, bot = ys.min(), ys.max()
        floor = np.zeros_like(filled)
        floor[int(bot - 0.30 * (bot - top)):, :] = 255
        filled = cv2.bitwise_and(filled, cv2.bitwise_or(hull, cv2.bitwise_not(floor)))
        filled = cv2.morphologyEx(filled, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n2, lab2, st2, _ = cv2.connectedComponentsWithStats(filled)
        if n2 > 1:
            big2 = st2[1:, cv2.CC_STAT_AREA].max()
            filled = np.isin(lab2, [i for i in range(1, n2) if st2[i, cv2.CC_STAT_AREA] > 0.05 * big2]).astype(np.uint8) * 255
    a = cv2.resize(filled, (w, h), interpolation=cv2.INTER_LINEAR)
    a = cv2.GaussianBlur(a, (5, 5), 0)
    a = cv2.erode(a, np.ones((3, 3), np.uint8))
    ys, xs = np.where(a > 8)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    pad = 12
    y0, x0 = max(0, y0 - pad), max(0, x0 - pad)
    y1, x1 = min(h, y1 + pad), min(w, x1 + pad)
    rgba = np.dstack([img, a])[y0:y1, x0:x1]
    s = 900 / max(rgba.shape[:2])
    rgba = cv2.resize(rgba, (round(rgba.shape[1] * s), round(rgba.shape[0] * s)), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(ASSETS, "products", name + ".png"), rgba)
    return rgba.shape[1], rgba.shape[0]


def card_corners():
    img = cv2.imread(os.path.join(SRC, "P04.jpg"))
    h, w = img.shape[:2]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 2] > 200) & (hsv[..., 1] < 40)).astype(np.uint8) * 255
    roi = np.zeros_like(m)
    roi[int(h * 0.40):int(h * 0.70), int(w * 0.45):int(w * 0.80)] = 255  # card sits right of centre, mid frame
    m = cv2.morphologyEx(m & roi, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    c = max(cnts, key=cv2.contourArea)
    quad = cv2.approxPolyDP(c, 0.02 * cv2.arcLength(c, True), True).reshape(-1, 2)
    if len(quad) != 4:
        quad = cv2.boxPoints(cv2.minAreaRect(c))
    q = np.array(quad, float)
    # order: top-left, top-right, bottom-right, bottom-left
    s, d = q.sum(1), np.diff(q, axis=1).ravel()
    ordered = [q[np.argmin(s)], q[np.argmin(d)], q[np.argmax(s)], q[np.argmax(d)]]
    dbg = img.copy()
    cv2.polylines(dbg, [np.int32(ordered)], True, (0, 255, 0), 4)
    cv2.imwrite(os.path.join(HERE, "snaps", "P04_card.jpg"), cv2.resize(dbg, (w // 3, h // 3)))
    # thumb matte: inside the (slightly grown) card quad, everything that is not the white card is the hand
    quadm = np.zeros((h, w), np.uint8)
    cen = np.mean(ordered, axis=0)
    grown = [cen + (p - cen) * 0.97 for p in ordered]
    cv2.fillConvexPoly(quadm, np.int32(grown), 255)
    card_px = ((hsv[..., 2] > 170) & (hsv[..., 1] < 45))
    hand = ((~card_px) & (quadm > 0)).astype(np.uint8) * 255
    hand = cv2.morphologyEx(hand, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(hand)
    hand = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 1500]).astype(np.uint8) * 255
    hand = cv2.GaussianBlur(cv2.dilate(hand, np.ones((3, 3), np.uint8)), (5, 5), 0)
    ys, xs = np.where(hand > 8)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    cv2.imwrite(os.path.join(ASSETS, "plates", "P04_thumb.png"), np.dstack([img, hand])[y0:y1, x0:x1])
    return {"w": w, "h": h, "quad": [[round(x, 1), round(y, 1)] for x, y in ordered],
            "thumb": [int(x0), int(y0), int(x1 - x0), int(y1 - y0)]}


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "snaps"), exist_ok=True)
    for p in ["P01", "P02", "P03", "P04", "P05", "P06", "P07a", "P07b", "P08"]:
        shutil.copy(os.path.join(SRC, p + ".jpg"), os.path.join(ASSETS, "plates", p + ".jpg"))
    sizes = {k: cutout(k) for k in ["K1", "K2", "K3", "K4", "K5", "K6", "K7", "K8"]}
    card = card_corners()
    json.dump({"products": sizes, "p04_card": card}, open(os.path.join(HERE, "prep.json"), "w"), indent=1)
    print(json.dumps({"products": sizes, "p04_card": card}))
