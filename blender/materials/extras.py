"""Single maps: water ripples, noise, window dirt, glass scratches."""
from tex import *
from registry import mat


def norm(x, lo=.5, hi=99.5): a, b = np.percentile(x[::4, ::4], (lo, hi)); return clamp((x - a) / (b - a))
def shrink(x, n): s = N // n; return x.reshape(n, s, n, s, *x.shape[2:]).mean((1, 3))
def put(name, x, n, q=88): os.makedirs(DST, exist_ok=True); b, q = webp(shrink(x, n), f'{DST}/{name}.webp', q, 250_000); print(name, b // 1024, 'K q', q, flush=True)


@mat
def water_n():
    """512 px. Wind ripples running mostly along +V with crossing chop; covers about 3 m."""
    r = rng(1); h = np.zeros((N, N), F)
    for _ in range(90):
        k = 3 * (14 / 3) ** r.random(); a = 1.5708 + r.normal(0, .55); kx, ky = round(k * np.cos(a)), round(k * np.sin(a)); m = np.hypot(kx, ky)
        if m < 2: continue
        p = 2 * np.pi * (kx * U + ky * V) + r.random() * 6.283 + noise(int(r.integers(1 << 30)), 1, 4, 1.8) * .5 if _ % 6 == 0 else 2 * np.pi * (kx * U + ky * V) + r.random() * 6.283; h += (np.exp(np.sin(p) - 1) * m ** -1.25).astype(F)
    h = h / h.std() + noise(2, 10, 70, 1.6, 1, 1) * .22; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)); s = .36 / np.sqrt((gx ** 2 + gy ** 2).mean()); n = np.stack([-gx * s, gy * s, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); put('water_n', n * .5 + .5, 512, 92)


@mat
def noise_rgba():
    """256 px, lossless. R soft clouds, G independent fine fbm, B white-ish grain, A cell distance. Each spans 0..1 evenly."""
    n = 256; s = N // n; ch = [noise(11, 3, 60, 1.5), noise(12, 6, 120, 1.1), None, cells(12, seed=13, jitter=1)['f1']]; out = []
    for c in ch:
        x = rng(14).random((n, n)) if c is None else shrink(c, n); o = np.empty(n * n); o[np.argsort(x.ravel())] = np.linspace(0, 1, n * n); out.append(o.reshape(n, n))
    Image.fromarray((np.stack(out, -1) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{DST}/noise_rgba.webp', 'WEBP', lossless=True, exact=True); print('noise_rgba', os.path.getsize(f'{DST}/noise_rgba.webp') // 1024, 'K', flush=True)


@mat
def caustic_dirt():
    """1024 px window dirt. R all dirt together (use this as opacity), G rain runs and dried drops, B grease smears."""
    dust = norm(noise(21, 3, 600, 1.0)) ** 1.6; fine = norm(noise(22, 100, 1024, .3)) ; r = rng(23); drops = np.zeros((N, N), F)
    for i in range(900):
        R = (2.5 + 15 * r.random() ** 3.5); cx, cy = r.random(2) * N; P = Pile(1); ix, X, Y = P._patch(cx, cy, R * 1.6)
        d = np.hypot(X, Y * (.85 + .1 * r.random())) / R + .08 * np.sin(np.arctan2(Y, X) * 3 + r.random() * 6); ring = np.exp(-((d - .92) * 6) ** 2) * .9 + step(1, .8, d) * .22; drops[ix] = np.maximum(drops[ix], ring * (.35 + .65 * r.random()))
    runs = np.zeros((N, N), F)
    for i in range(70):
        x0 = r.random() * N; y0 = r.random() * N; L = int((.12 + .5 * r.random() ** 2) * N); w = 1.6 + 3.2 * r.random(); ys = np.arange(L); wob = np.cumsum(r.normal(0, .35, L)); wob -= np.linspace(0, wob[-1], L) * .3; x = x0 + np.convolve(wob, np.ones(25) / 25, 'same'); o = np.arange(-9, 10); xi = np.floor(x).astype(int)[:, None] + o; g = np.abs(xi - x[:, None]) / w; e = np.exp(-((g - .9) * 3) ** 2) + .3 * (g < 1); e *= (np.linspace(.25, 1, L) * step(0, 20, ys))[:, None] * (.3 + .7 * r.random()); iy = (int(y0) + ys)[:, None] % N; runs[iy, xi % N] = np.maximum(runs[iy, xi % N], e)
    sm = np.zeros((N, N), F); sw = norm(noise(24, 6, 700, .9, .10, 1.)); sw2 = norm(noise(25, 6, 700, .9, 1., .10)); mask = step(.4, 1.6, noise(26, 2, 14, 1.6)); mask2 = step(.6, 1.7, noise(27, 2, 14, 1.6)); sm = clamp(mask * sw * .8 + mask2 * sw2 * .8)
    for i in range(26):  # finger prints
        P = Pile(1); cx, cy = r.random(2) * N; R = 15 + 7 * r.random(); ix, X, Y = P._patch(cx, cy, R * 1.6); a = r.random() * 6.28; x = X * np.cos(a) + Y * np.sin(a); y = (-X * np.sin(a) + Y * np.cos(a)) / 1.35; d = np.hypot(x, y) / R; sm[ix] = np.maximum(sm[ix], step(1, .7, d) * (.5 + .5 * np.sin(np.hypot(x, y * .8 + 5) * 1.5)) * .6)
    G = clamp(blur(np.maximum(drops, runs), .8)); R_ = clamp(dust * .42 * (.75 + .5 * fine) + G * .62 + sm * .26 + step(.985, 1., norm(noise(28, 120, 700, .2))) * .5); put('caustic_dirt', np.stack([R_, G, sm], -1), 1024, 84)


@mat
def glass_scratches():
    """1024 px. R fine hairlines from wiping, G few deep scratches, B both plus small chips."""
    a = Pile(1); a.blades(5200, .02, .28, .0004, 31, lift=0, bend=.12, taper=.7); f = blur((a.h > 0) * a.rand(32) ** 2.5, .5); arc = Pile(1); arc.blades(1600, .1, .5, .0004, 33, lift=0, bend=.5, angle=.25, spread=.35, taper=.6); f = clamp(np.maximum(f, blur((arc.h > 0) * arc.rand(34) ** 2 * .7, .5)) * 1.25); d = Pile(1); d.blades(46, .05, .4, .0010, 35, lift=0, bend=.1, taper=.7); D = clamp(blur((d.h > 0) * d.rand(36), .8) * 1.3); c = cells(60, seed=37, jitter=1); ch = step(.12, .05, c['f1']) * (percell(c, 38) > .95); put('glass_scratches', np.stack([f, D, clamp(np.maximum(f * .6, D) + ch * .8)], -1), 1024, 84)
