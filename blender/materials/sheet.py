"""python3 blender/materials/sheet.py out.png name...   judge sets: 3x3 repeats under raking light, a standing person's view, a sphere, 1:1 close-up."""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw
D = os.environ.get('TEXDST') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'textures'); C = 400
nrm = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
lin = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def mips(a):
    o = [a]
    while o[-1].shape[0] > 4: x = o[-1]; o.append((x[::2, ::2] + x[1::2, ::2] + x[::2, 1::2] + x[1::2, 1::2]) / 4)
    return o
def tex(m, u, v, lod):
    lo = np.clip(lod, 0, len(m) - 1.001); i = lo.astype(int); out = np.zeros((*u.shape, 3), np.float32)
    for l in np.unique(i):
        for k, w in ((l, 1 - (lo - l)), (l + 1, lo - l)):
            t = m[k]; n = t.shape[0]; s = i == l; x = u[s] * n - .5; y = v[s] * n - .5; x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = (x - x0)[:, None]; fy = (y - y0)[:, None]
            c = (t[y0 % n, x0 % n] * (1 - fx) + t[y0 % n, (x0 + 1) % n] * fx) * (1 - fy) + (t[(y0 + 1) % n, x0 % n] * (1 - fx) + t[(y0 + 1) % n, (x0 + 1) % n] * fx) * fy; out[s] += c * w[s][:, None]
    return out
def env(d, r):
    y = d[..., 1:2]; s = np.clip(.5 + y / (.12 + r[..., None] * 1.3), 0, 1); return (1 - s) * np.array([.17, .14, .10]) + s * ((1 - np.clip(y, 0, 1)) * np.array([.84, .85, .86]) + np.clip(y, 0, 1) * np.array([.42, .52, .68]))
def shade(M, uv, lod, T, B, N, Vw, L, sun=3.2, amb=.75):
    """B points up the image (OpenGL green)."""
    a = lin(tex(M['a'], *uv, lod)); n = tex(M['n'], *uv, lod) * 2 - 1; n[..., :2] *= M['k']; o = tex(M['orm'], *uv, lod); n = nrm(n[..., :1] * T + n[..., 1:2] * B + n[..., 2:] * N); r = np.clip(o[..., 1], .05, 1); m = o[..., 2:]; dot = lambda p, q: np.clip((p * q).sum(-1), 0, 1)
    f0 = .04 * (1 - m) + a * m; H = nrm(L + Vw); nl = dot(n, L); nv = dot(n, Vw) + 1e-3; nh = dot(n, H); al = r ** 4; Dg = al / (np.pi * (nh * nh * (al - 1) + 1) ** 2 + 1e-7); k = (r + 1) ** 2 / 8; G = 1 / ((nl * (1 - k) + k) * (nv * (1 - k) + k) * 4); Fr = f0 + (1 - f0) * (1 - dot(H, Vw))[..., None] ** 5
    c = (a * (1 - m) / np.pi + (Dg * G)[..., None] * Fr) * nl[..., None] * sun * np.pi * .8; Rr = 2 * (n * Vw).sum(-1, keepdims=True) * n - Vw; Fe = f0 + (np.maximum(1 - r[..., None], f0) - f0) * (1 - nv)[..., None] ** 5
    return c + (a * (1 - m) * env(n, np.ones_like(r)) + Fe * env(Rr, r)) * o[..., :1] * amb
def tone(c): c = c * .62; c = np.clip(c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14), 0, 1); return np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def row(name, S):
    M = {k: mips(np.asarray(Image.open(f'{D}/{name}_{k}.webp').convert('RGB'), np.float32) / 255) for k in ('a', 'n', 'orm')}; s = S.get(name, {}); M['k'] = s.get('normalScale', 1); size = s.get('size', 1); y, x = np.mgrid[0:C, 0:C].astype(np.float32); x = (x + .5) / C; y = (y + .5) / C; o = np.ones((C, C, 1), np.float32); ax = lambda *v: o * np.array(v, np.float32); out = []
    fl = lambda z, L: tone(shade(M, (x * z, y * z), np.full((C, C), max(0, np.log2(z * 1024 / C))), ax(1, 0, 0), ax(0, 0, -1), ax(0, 1, 0), ax(0, 1, 0), nrm(np.array(L, np.float32))))
    out.append(fl(3, (-.75, .38, -.5)))
    # eye 1.6 m up over a floor (or a wall seen from 1.6 m), light from ahead
    d = nrm(np.stack([(x - .5) * 1.1, -(y - .5) * 1.1 - .42, -np.ones_like(x)], -1)); t = 1.6 / np.maximum(-d[..., 1], 1e-3); u, v = d[..., 0] * t, d[..., 2] * t; lod = np.log2(np.maximum(t * 1.1 / C * 1024 / size / np.maximum(-d[..., 1], .05) ** .5, 1e-3)); im = shade(M, (u / size, v / size), np.maximum(lod, 0), ax(1, 0, 0), ax(0, 0, -1), ax(0, 1, 0), -d, nrm(np.array([.55, .32, -.75], np.float32))); f = np.exp(-t / 90)[..., None]; im = np.where(d[..., 1:2] < -.004, im * f + np.array([.8, .84, .9]) * (1 - f) * .8, np.array([.75, .8, .88]) * .8); out.append(tone(im))
    X = (x - .5) * 2.15; Y = -(y - .5) * 2.15; r2 = X * X + Y * Y; m = r2 < 1; Z = np.sqrt(np.maximum(1 - r2, 1e-4)); Nn = np.stack([X, Y, Z], -1); th = np.arctan2(X, Z); ph = np.arcsin(np.clip(Y, -1, 1)); T = np.stack([np.cos(th), 0 * th, -np.sin(th)], -1); Bn = np.cross(Nn, T); k = .5 / size
    im = tone(shade(M, (th * k, -ph * k), np.full((C, C), max(0, np.log2(k * 2.15 * 1024 / C))) - np.log2(np.maximum(Z, .2)), T, Bn, Nn, ax(0, 0, 1), nrm(np.array([-.6, .55, .5], np.float32)))); out.append(np.where(m[..., None], im, .32))
    out.append(fl(C / 1024, (-.6, .5, -.5))); im = Image.fromarray((np.concatenate(out, 1) * 255).astype(np.uint8)); ImageDraw.Draw(im).text((6, 4), f'{name}  {size} m', fill=(255, 60, 60), font_size=20); return np.asarray(im)


if __name__ == '__main__':
    S = json.load(open(f'{D}/sets.json')); Image.fromarray(np.concatenate([row(n, S) for n in sys.argv[2:]], 0)).save(sys.argv[1], quality=90)
