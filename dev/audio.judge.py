"""Judges wav files made by dev/audio.check.mjs: loudness (K-weighted), peaks, clipping, clicks, harshness, spectrum picture. python3 dev/audio.judge.py <dir>"""
import sys, glob, os, wave, numpy as np
from PIL import Image, ImageDraw
d = sys.argv[1]; F = sorted(glob.glob(f'{d}/*.wav')); rows = []
def spec(x, n=4096, hop=1024): w = np.hanning(n); k = (len(x) - n) // hop; return np.abs(np.fft.rfft(np.stack([x[i * hop:i * hop + n] * w for i in range(k)]), axis=1)) ** 2 / (n * n * .094)
def kweight(f): hs = 1 + (10 ** (4 / 10) - 1) / (1 + (1500 / np.maximum(f, 1)) ** 4); return hs / (1 + (38 / np.maximum(f, 1)) ** 4)
print(f"{'scene':14s} LUFS  peak  crest  clip  clicks  loudest-quietest s   share % <120 120-500 500-2k 2-5k >5k")
for p in F:
    w = wave.open(p); sr = w.getframerate(); a = np.frombuffer(w.readframes(-1), np.int16).reshape(-1, 2).astype(np.float32) / 32768; m = a.mean(1); S = spec(m); f = np.fft.rfftfreq(4096, 1 / sr); P = S * kweight(f)
    e = P.sum(1) * 2; L = -0.691 + 10 * np.log10(e.mean() + 1e-12); pk = np.abs(a).max(); clip = int((np.abs(a) > .985).sum())
    # a click is one sample whose second difference stands far above the local level of second differences
    dd = np.abs(np.diff(m, 2)); b = 441; q = dd[: len(dd) // b * b].reshape(-1, b); med = np.median(q, 1); sm = np.convolve(np.pad(med, 3, 'edge'), np.ones(7) / 7, 'valid'); hits = (q.max(1) > 26 * np.maximum(sm, 2e-5)) & (q.max(1) > .02); sec = [10 * np.log10(e[int(i * sr / 1024):int((i + 1) * sr / 1024)].mean() + 1e-12) for i in range(int(len(m) / sr) - 1)]
    A = S.mean(0); T = A[f > 30].sum(); sh = [100 * A[(f >= lo) & (f < hi)].sum() / T for lo, hi in ((30, 120), (120, 500), (500, 2000), (2000, 5000), (5000, 20000))]
    print(f"{os.path.basename(p)[:-4]:14s} {L:5.1f} {20*np.log10(pk+1e-9):5.1f} {20*np.log10(pk/np.sqrt((m**2).mean()+1e-12)):5.1f} {clip:5d} {int(hits.sum()):5d}   {max(sec):5.1f} {min(sec):5.1f}          " + ' '.join(f'{x:5.1f}' for x in sh)); rows.append((os.path.basename(p), 10 * np.log10(S + 1e-12), f))
W, H = 620, 150; im = Image.new('RGB', (W * 2, (H + 14) * ((len(rows) + 1) // 2))); dr = ImageDraw.Draw(im); fy = 40 * (14000 / 40) ** (1 - np.arange(H) / H)
for i, (n, D, f) in enumerate(rows): c = np.clip((D[np.linspace(0, len(D) - 1, W).astype(int)][:, np.searchsorted(f, fy)].T + 95) / 70, 0, 1); rgb = np.stack([np.clip(c * 1.7, 0, 1), np.clip(c * 1.7 - .6, 0, 1), np.clip(.5 - abs(c - .35) * 1.6, 0, 1)], 2); x, y = (i % 2) * W, (i // 2) * (H + 14); im.paste(Image.fromarray((rgb * 255).astype(np.uint8)), (x, y + 14)); dr.text((x + 4, y + 1), n, fill='white')
im.save(f'{d}/spectra.png')
