"""Deterministic renderer: Playwright steps renderFrame(t) and pipes JPEGs to ffmpeg.

python render.py 169 renders/video-169.mp4            # full film
python render.py 916 out.mp4 --from 3 --to 6         # a stretch
python render.py 169 stills --times 0.2,2.8,5.0      # PNG stills into stills/
python render.py 169 cues                             # write cues.json for the mixer
"""
import argparse, base64, json, pathlib, subprocess, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).parent
FPS = 30


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('fmt', choices=['169', '916'])
    ap.add_argument('out')
    ap.add_argument('--from', dest='t0', type=float, default=0.0)
    ap.add_argument('--to', dest='t1', type=float, default=15.0)
    ap.add_argument('--times', default='')
    ap.add_argument('--scale', type=float, default=1.0)
    a = ap.parse_args()
    w, h = (1920, 1080) if a.fmt == '169' else (1080, 1920)
    url = (ROOT / 'web' / 'index.html').resolve().as_uri() + f'?f={a.fmt}&static=1'
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--allow-file-access-from-files'])
        page = b.new_page(viewport={'width': w, 'height': h})
        page.on('console', lambda m: print('[page]', m.text) if m.type == 'error' else None)
        page.on('pageerror', lambda e: print('[pageerror]', e))
        page.goto(url)
        page.evaluate('window.ready')
        grab = "t => { renderFrame(t); return document.getElementById('c').toDataURL('image/jpeg', 0.95).split(',')[1]; }"
        if a.out == 'cues':
            (ROOT / 'cues.json').write_text(json.dumps(page.evaluate('cues()'), indent=1))
            print('wrote cues.json'); return
        if a.times:
            d = ROOT / 'stills'; d.mkdir(exist_ok=True)
            for t in [float(x) for x in a.times.split(',')]:
                (d / f'{a.fmt}_{t:05.2f}.jpg').write_bytes(base64.b64decode(page.evaluate(grab, t)))
            print('stills ->', d); return
        n0, n1 = round(a.t0 * FPS), round(a.t1 * FPS)
        vf = [] if a.scale == 1 else ['-vf', f'scale=iw*{a.scale}:-2']
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-',
                               *vf, '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out],
                              stdin=subprocess.PIPE)
        for i in range(n0, n1):
            ff.stdin.write(base64.b64decode(page.evaluate(grab, i / FPS)))
            if i % 30 == 0: print(f'{i / FPS:.1f}s', end=' ', flush=True)
        ff.stdin.close(); ff.wait(); print('\ndone', a.out)
        b.close()


if __name__ == '__main__':
    main()
