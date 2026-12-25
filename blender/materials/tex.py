"""Tiling texture toolkit: every operation wraps, so every map tiles exactly. numpy + pillow only."""
import os, json, fcntl
import numpy as np
from PIL import Image

N = int(os.environ.get('TEXN', 2048)); OUT = min(N, 1024)   # working and output resolution; TEXN=512 TEXDST=/tmp/x for quick tests
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DST = os.environ.get('TEXDST') or os.path.join(ROOT, 'public', 'textures')
F = np.float32
_ky = (np.fft.fftfreq(N) * N).astype(F)[:, None]
_kx = np.arange(N // 2 + 1, dtype=F)[None, :]
V, U = np.meshgrid((np.arange(N, dtype=F) + .5) / N, (np.arange(N, dtype=F) + .5) / N, indexing='ij')   # V down the image


def rng(seed): return np.random.default_rng(seed)
def clamp(x, a=0., b=1.): return np.clip(x, a, b)
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t):
    if np.ndim(t) == 2 and (np.ndim(a) in (1, 3) or np.ndim(b) in (1, 3)): t = t[..., None]
    return np.asarray(a, F) * (1 - t) + np.asarray(b, F) * t
def rgb(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], F)
def ramp(t, *stops):
    """stops: (position, 'hex')"""
    x = [s[0] for s in stops]; c = np.array([rgb(s[1]) for s in stops])
    return np.stack([np.interp(t, x, c[:, i]).astype(F) for i in range(3)], -1)


def noise(seed, f0=1, f1=N // 2, beta=1.0, sx=1, sy=1):
    """Spectral noise, unit deviation. f0..f1 cycles per tile; beta 1 = equal energy per octave, 2 = smooth clouds; sx, sy stretch."""
    r = rng(seed); sh = (N, N // 2 + 1); z = r.standard_normal(sh, F) + 1j * r.standard_normal(sh, F)
    k = np.sqrt((_kx * sx) ** 2 + (_ky * sy) ** 2); k[0, 0] = 1
    a = k ** -beta * np.clip(k / f0, 0, 1) ** 4 / (1 + (k / f1) ** 6); a[0, 0] = 0
    x = np.fft.irfft2(z * a, s=(N, N)).astype(F); return x / x.std()


def blur(x, px, py=None):
    py = px if py is None else py
    g = np.exp(-2 * np.pi ** 2 * ((_kx / N * px) ** 2 + (_ky / N * py) ** 2)).astype(F)
    if x.ndim == 3: return np.stack([blur(x[..., i], px, py) for i in range(x.shape[2])], -1)
    return np.fft.irfft2(np.fft.rfft2(x) * g, s=(N, N)).astype(F)


def sample(img, u, v):
    """Bilinear, wrapped; u right, v down, in tiles."""
    x = u * N - .5; y = v * N - .5; x0 = np.floor(x).astype(np.int32); y0 = np.floor(y).astype(np.int32); fx = (x - x0).astype(F); fy = (y - y0).astype(F)
    if img.ndim == 3: fx = fx[..., None]; fy = fy[..., None]
    x0 %= N; y0 %= N; x1 = (x0 + 1) % N; y1 = (y0 + 1) % N
    return (img[y0, x0] * (1 - fx) + img[y0, x1] * fx) * (1 - fy) + (img[y1, x0] * (1 - fx) + img[y1, x1] * fx) * fy


def cells(nx, ny=None, seed=0, jitter=.9, wx=0., wy=0.):
    """Wrapped Voronoi. Returns f1 (distance to seed), edge (distance to border), id, dx, dy; lengths in cell units. wx, wy warp in tiles."""
    ny = ny or nx; r = rng(seed); px = .5 + (r.random((ny, nx), F) - .5) * jitter; py = .5 + (r.random((ny, nx), F) - .5) * jitter
    x = (U + wx) * nx; y = (V + wy) * ny; ix = np.floor(x).astype(np.int32); iy = np.floor(y).astype(np.int32); fx = x - ix; fy = y - iy
    best = np.full(x.shape, 9., F); bx = np.zeros_like(best); by = np.zeros_like(best); bid = np.zeros(x.shape, np.int32)
    nb = [(i, j) for j in (-1, 0, 1) for i in (-1, 0, 1)]; vec = []
    for i, j in nb:
        cx = (ix + i) % nx; cy = (iy + j) % ny; dx = i + px[cy, cx] - fx; dy = j + py[cy, cx] - fy; d = dx * dx + dy * dy; vec.append((dx, dy))
        m = d < best; best = np.where(m, d, best); bx = np.where(m, dx, bx); by = np.where(m, dy, by); bid = np.where(m, cy * nx + cx, bid)
    edge = np.full(x.shape, 9., F)
    for dx, dy in vec:
        ex = dx - bx; ey = dy - by; l2 = ex * ex + ey * ey; ok = l2 > 1e-6
        e = ((dx + bx) * .5 * ex + (dy + by) * .5 * ey) / np.sqrt(np.where(ok, l2, 1)); edge = np.where(ok & (e < edge), e, edge)
    return dict(f1=np.sqrt(best), edge=edge, id=bid, dx=bx, dy=by, n=nx * ny)


def percell(c, seed, *shape): return rng(seed).random((c['n'], *shape), F)[c['id']]


class Pile:
    """Stamped surface: stones, leaves, blades. h is height in metres; r1, r2, r3 are per-item random numbers; t runs along or across the item."""
    def __init__(s, size, h=None):
        s.size = size; s.px = N / size; s.h = np.zeros((N, N), F) if h is None else h.astype(F).copy(); s.id = np.zeros((N, N), np.int32); s.t = np.zeros((N, N), F); s.w = np.zeros((N, N), F); s.count = 0

    def _patch(s, cx, cy, rad):
        r = int(np.ceil(rad)) + 1; x0 = int(np.floor(cx)); y0 = int(np.floor(cy)); a = np.arange(-r, r + 1); return np.ix_((y0 + a) % N, (x0 + a) % N), (a - (cx - x0))[None, :].astype(F), (a - (cy - y0))[:, None].astype(F)

    def put(s, ix, z, mask, t=0., w=0.):
        s.count += 1; h = s.h[ix]; m = mask & (z > h); s.h[ix] = np.where(m, z, h); s.id[ix] = np.where(m, s.count, s.id[ix])
        s.t[ix] = np.where(m, t, s.t[ix]); s.w[ix] = np.where(m, w, s.w[ix])

    def stones(s, count, rmin, rmax, seed, flat=.6, planes=9, sink=.3, power=2., tries=3, soft=0.):
        """Crushed (planes) or worn (soft>0) stones, radii in metres, settled into the lowest of a few random spots."""
        r = rng(seed)
        for _ in range(count):
            c = r.random((tries, 2)) * N; k = np.argmin([s.h[int(p[1]) % N, int(p[0]) % N] for p in c]); cx, cy = c[k]; R = (rmin + (rmax - rmin) * r.random() ** power); rp = R * s.px
            ix, x, y = s._patch(cx, cy, rp * 1.25); a = r.random() * 6.283; e = .68 + .32 * r.random(); X = (x * np.cos(a) + y * np.sin(a)) / rp; Y = (-x * np.sin(a) + y * np.cos(a)) / (rp * e)
            if soft >= 1: q = 1 - np.abs(X) ** 2.4 - np.abs(Y) ** 2.4; z = np.sqrt(np.maximum(q, 0)) * flat; mask = q > 0
            else:
                th = (np.arange(planes) + r.random(planes) * .8) * 6.283 / planes; el = np.where(np.arange(planes) % 2 == 0, .15 + .35 * r.random(planes), .7 + .9 * r.random(planes)); d = .78 + .22 * r.random(planes)
                z = np.full(np.broadcast(X, Y).shape, flat * (.75 + .4 * r.random()), F) + X * (r.random() - .5) * .35 + Y * (r.random() - .5) * .35
                for i in range(planes): z = np.minimum(z, (d[i] - X * np.cos(th[i]) - Y * np.sin(th[i])) / el[i] * flat)
                mask = z > 0
                if soft: z = z - soft * .25 * (X * X + Y * Y)
            if not mask.any(): continue
            base = np.percentile(s.h[ix][mask], 35) - sink * R * flat; s.put(ix, base + z * R, mask, z / flat)

    def blades(s, count, lmin, lmax, width, seed, lift=.01, bend=.35, angle=None, spread=3.1416, z0=0., power=1., taper=1.):
        """Grass, straw, twigs, fibres: thin curved strokes. width in metres."""
        r = rng(seed)
        for _ in range(count):
            L = (lmin + (lmax - lmin) * r.random() ** power) * s.px; w = max(width * s.px * (.6 + .8 * r.random()), .75); a = (0 if angle is None else angle) + (r.random() * 2 - 1) * spread; b = bend * (r.random() * 2 - 1)
            ix, x, y = s._patch(r.random() * N, r.random() * N, L * .5 + abs(b) * L * .3 + w); ca, sa = np.cos(a), np.sin(a); u = (x * ca + y * sa) / L * 2; v = -x * sa + y * ca - b * L * .5 * (u * u - .33)
            ww = w * (1 - taper * .85 * clamp(u * .5 + .5) ** 2); q = v / ww; mask = (np.abs(u) < 1) & (np.abs(q) < 1)
            z = s.h[ix] * .35 + z0 + r.random() * lift + lift * .5 * (1 - u * u) + (1 - q * q) * ww / s.px * .6; s.put(ix, z, mask, u * .5 + .5, q)

    def leaves(s, count, lmin, lmax, seed, ratio=.45, lift=.004, curl=.25):
        r = rng(seed)
        for _ in range(count):
            L = (lmin + (lmax - lmin) * r.random()) * s.px * .5; k = ratio * (.75 + .5 * r.random()); a = r.random() * 6.283; b = (r.random() - .5) * .5; ix, x, y = s._patch(r.random() * N, r.random() * N, L * 1.1); u = (x * np.cos(a) + y * np.sin(a)) / L; v = (-x * np.sin(a) + y * np.cos(a)) / L - b * (u * u - .3)
            ww = k * np.maximum(1 - np.abs(u) ** 2.2, 0) * (1 - .25 * u); mask = (np.abs(u) < 1) & (np.abs(v) < ww); q = v / np.maximum(ww, 1e-3); c = curl * (r.random() * 1.6 - .5)
            vein = np.abs(((np.abs(q) * .9 + u * 3.5) * 2.2) % 1 - .5); z = s.h[ix] * .5 + r.random() * lift + (L / s.px) * (c * q * q * k + .12 * c * u * u + (r.random() - .5) * .3 * u + (r.random() - .5) * .3 * q * k) - .0006 * np.exp(-(q * 9) ** 2) - .0002 * step(.12, 0, vein)
            s.put(ix, z + .001, mask, u * .5 + .5, q)

    def rand(s, seed, *shape): return rng(seed).random((s.count + 1, *shape), F)[s.id]


def ao_of(h, size, radii=(.004, .012, .04), k=1.):
    """Cheap multi-scale cavity occlusion. h and radii in metres."""
    o = np.zeros((N, N), F)
    for r in radii: o += clamp((blur(h, r / size * N) - h) / r * 1.6, 0, 1.2)
    return clamp(1 - k * o / len(radii) * 1.5, .12, 1)


def down(x): s = N // OUT; return x.reshape(OUT, s, OUT, s, *x.shape[2:]).mean((1, 3))
def even(x, px=N / 5, k=.8):
    """Remove most large-scale brightness change, so repeats do not show."""
    b = blur(x, px); m = b.mean((0, 1), keepdims=True) if x.ndim == 3 else b.mean(); return x - (b - m) * k


def webp(arr, path, q=82, limit=350_000):
    im = Image.fromarray((clamp(arr) * 255 + .5).astype(np.uint8))
    while True:
        im.save(path + '.tmp', 'WEBP', quality=q, method=5, exact=True)
        if os.path.getsize(path + '.tmp') <= limit or q <= 40: break
        q -= 5
    os.replace(path + '.tmp', path); return os.path.getsize(path), q


def save(name, size, albedo, h, rough, metal=0., ao=None, nk=1., normal_scale=1.):
    """albedo sRGB 0..1; h metres; nk exaggerates relief in the normal map."""
    os.makedirs(DST, exist_ok=True); d = size / N
    # gentle relief is stored exaggerated (8-bit WebP would flatten it) and scaled back by normalScale
    rms = np.sqrt((((np.roll(h, -1, 1) - np.roll(h, 1, 1)) ** 2 + (np.roll(h, -1, 0) - np.roll(h, 1, 0)) ** 2) / (2 * d) ** 2).mean()) * nk; want = rms * normal_scale; nk, normal_scale = nk * max(1, .16 / rms), round(float(want / max(rms, .16)), 3)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * d) * nk; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * d) * nk   # gy: slope going down the image
    n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); n = down(n); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    ao = ao_of(h, size) if ao is None else ao; one = np.ones((N, N), F)
    a = webp(down(albedo), f'{DST}/{name}_a.webp', 84); b = webp(n * .5 + .5, f'{DST}/{name}_n.webp', 90); c = webp(down(np.stack([ao * one, clamp(rough * one, .04, 1), metal * one], -1)), f'{DST}/{name}_orm.webp', 80)
    with open(f'{DST}/.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); p = f'{DST}/sets.json'; s = json.load(open(p)) if os.path.exists(p) else {}
        s[name] = {'size': size, 'normalScale': normal_scale, 'mean': [round(float(x), 3) for x in albedo.mean((0, 1))]}
        json.dump(dict(sorted(s.items())), open(p + '.tmp', 'w'), indent=1); os.replace(p + '.tmp', p)
    print(f'{name:16s} {size} m  a {a[0]//1024}K q{a[1]}  n {b[0]//1024}K q{b[1]}  orm {c[0]//1024}K  mean {albedo.mean():.2f} rough {np.mean(rough):.2f} slope {want:.3f} nscale {normal_scale}', flush=True)
