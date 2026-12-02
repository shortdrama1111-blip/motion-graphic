import subprocess, sys
import numpy as np

f = sys.argv[1]
w, h = 96, 96
p = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={w}:{h},format=gray",
                    "-f", "rawvideo", "-"], capture_output=True)
a = np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w).astype(np.float32)
d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))
lum = a.mean(axis=(1, 2))
con = a.std(axis=(1, 2))
print("frames", len(a))
for i in range(0, len(d), 15):
    s = d[i:i + 15]
    print(f"{i/30:5.1f}s motion={s.mean():5.2f} peak={s.max():5.2f} luma={lum[i]:5.1f} contrast={con[i]:5.1f} " + "#" * int(min(s.mean() * 4, 60)))
print("near-still seconds:", round((d < 0.3).sum() / 30, 2), "of", round(len(d) / 30, 2))
print("candidate cuts (diff>15):", [round((i + 1) / 30, 2) for i in np.where(d > 15)[0]])
