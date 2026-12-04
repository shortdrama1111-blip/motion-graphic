# English VO for the KFC film: ONE continuous Kokoro read of the narrator (prosody flows), split at its own pauses,
# plus the three customer reactions read by a second voice. Free, local (memory: vo-kokoro-free).
# python -I audio/vo/take.py  -> audio/vo/narrator.wav + .json (segments), react-*.wav
import os, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
KD = r"C:\Users\Desjon\Desktop\ig-reel\assets\tts\kokoro"
K = Kokoro(os.path.join(KD, "kokoro-v1.0.onnx"), os.path.join(KD, "voices-v1.0.bin"))
HERE = os.path.dirname(os.path.abspath(__file__))
NARR = ("Some days need a little more flavor... "
        "Your usual... "
        "With extra wings?... "
        "With the KFC app, make it yours, and order ahead... "
        "Pick it up your way... "
        "Find deals worth sharing... "
        "And earn points toward more of your favorites... "
        "So a busy day gets a little tastier... "
        "A little tap. A little happier... "
        "KFC. It's finger lickin' good.")
REACT = {"uhhuh": "Yes, please!", "nice": "Oh, nice!", "good": "That's good."}


def segments(a, sr, gap=0.28):
    env = np.convolve(np.abs(a), np.ones(int(0.02 * sr)) / int(0.02 * sr), mode="same") > 0.008
    segs, i, n = [], 0, len(a)
    while i < n:
        if env[i]:
            j = i
            while j < n:
                k = j
                while k < n and not env[k]: k += 1
                if k - j >= int(gap * sr) or k >= n: break
                while k < n and env[k]: k += 1
                j = k
            segs.append([round(i / sr, 3), round(j / sr, 3)]); i = j
        i += 1
    return segs


a, sr = K.create(NARR, voice="bm_george", speed=0.92, lang="en-us")
sf.write(os.path.join(HERE, "narrator.wav"), a, sr)
segs = segments(a, sr)
json.dump(segs, open(os.path.join(HERE, "narrator.json"), "w"))
print("narrator", round(len(a) / sr, 2), "s", len(segs), segs)
for k, t in REACT.items():
    r, sr2 = K.create(t, voice="af_heart", speed=1.0, lang="en-us")
    sf.write(os.path.join(HERE, f"react-{k}.wav"), r, sr2)
    print(k, round(len(r) / sr2, 2), segments(r, sr2))
