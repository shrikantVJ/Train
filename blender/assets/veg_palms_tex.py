"""Original procedural textures for veg_palms (numpy only). Leaf atlas: 16 columns x 4 vertical variants. Bark atlas: 5 strips, v repeats.
Owner: veg_palms. Called by veg_palms.py; arrays are bottom row first (v up)."""
import numpy as np, os
from PIL import Image
OUT = '/home/user/work/khidki/blender/out/veg_palms_tex'
N = 1024
rs = np.random.RandomState(7)

def lin(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) / 255 for i in (0, 2, 4)])
def noise(h, w, fy, fx, oct=4, seed=0):
    """Tileable value noise 0..1."""
    r = np.random.RandomState(seed); out = np.zeros((h, w)); a = 1; s = 0
    for o in range(oct):
        gy, gx = max(1, int(fy * 2**o)), max(1, int(fx * 2**o)); g = r.rand(gy, gx)
        y = np.arange(h) / h * gy; x = np.arange(w) / w * gx; y0 = y.astype(int); x0 = x.astype(int); ty = y - y0; tx = x - x0; ty = ty * ty * (3 - 2 * ty); tx = tx * tx * (3 - 2 * tx)
        a00 = g[y0 % gy][:, x0 % gx]; a01 = g[y0 % gy][:, (x0 + 1) % gx]; a10 = g[(y0 + 1) % gy][:, x0 % gx]; a11 = g[(y0 + 1) % gy][:, (x0 + 1) % gx]
        out += a * ((a00 * (1 - tx) + a01 * tx) * (1 - ty[:, None]) + (a10 * (1 - tx) + a11 * tx) * ty[:, None]); s += a; a *= .5
    return out / s
def mix(a, b, t): t = np.clip(t, 0, 1)[..., None]; return a * (1 - t) + b * t
def normal(h, sx, sy):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * sx; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * sy
    n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
def save(a, name): Image.fromarray((np.clip(a[::-1], 0, 1) * 255 + .5).astype(np.uint8)).save(f'{OUT}/{name}.png')

def leaflet(w, h, base, mid, tip, rib, veins, seed, dust=.12, tipbrown=.0, spots=.0):
    """One leaflet cell. u across (rib in the centre), v base to tip."""
    u = np.abs(np.linspace(-1, 1, w))[None]; v = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); u = np.repeat(u, h, 0)
    c = mix(mix(np.ones((h, w, 3)) * lin(base), lin(mid), v * 3), lin(tip), (v - .55) * 2.0)
    n = noise(h, w, 6, 3, 4, seed); c = c * (.84 + .32 * n)[..., None]
    fib = noise(h, w, 2, veins, 2, seed + 1); c *= (.88 + .24 * fib)[..., None]
    c = mix(c, lin(rib), np.exp(-(u / .10) ** 2) * .75); c *= (1 - .22 * np.exp(-((u - .2) / .09) ** 2))[..., None]
    c = mix(c, lin('#8d8263'), dust * (noise(h, w, 9, 4, 3, seed + 2) > .5) * noise(h, w, 3, 2, 2, seed + 3) * 1.6)
    edge = np.clip((u - .82) / .18, 0, 1); c = mix(c, lin('#a58f52'), edge * (.25 + .4 * tipbrown))
    if tipbrown: c = mix(c, lin('#8a6a3c'), np.clip((v - (1 - tipbrown) + (n - .5) * .35) * 7, 0, 1))
    if spots: c = mix(c, lin('#6d5128'), (noise(h, w, 20, 5, 3, seed + 5) > 1 - spots * .5) * .7)
    ht = .5 * np.exp(-(u / .12) ** 2) + .16 * fib + .06 * n
    return c, ht

def leaf_atlas():
    A = np.zeros((N, N, 3)); H = np.zeros((N, N)); cw = 64; ch = 256
    def put(col, var, c, h, wide=1): A[var * ch:(var + 1) * ch, col * cw:(col + wide) * cw] = c; H[var * ch:(var + 1) * ch, col * cw:(col + wide) * cw] = h
    # columns: (4 variants, fresh to old)
    coco = [('#7f8d3c', '#4c6a26', '#5b7a2c'), ('#8a9340', '#587530', '#6f8a35'), ('#94964a', '#69803a', '#94913f'), ('#a39a4c', '#8a8c3c', '#b39b49')]
    dry = [('#8f7347', '#a5865a', '#b8976a'), ('#77603c', '#8f7148', '#a07f52'), ('#a08a66', '#b59f7b', '#a88f68'), ('#64503a', '#7d6547', '#8f7552')]
    palmy = [('#8c9a55', '#5b7440', '#667f45'), ('#8a9654', '#6a7f49', '#7d8c4e'), ('#9a9c5c', '#7a8850', '#a09a5c'), ('#a89b5e', '#97935a', '#b09a66')]
    date = [('#8f9a6c', '#66795a', '#6f8260'), ('#929c70', '#728465', '#7e8d6a'), ('#9a9c70', '#808a64', '#97946a'), ('#a79c70', '#94906a', '#a89670')]
    areca = [('#6f8c3a', '#3f6626', '#477029'), ('#78903c', '#4b7029', '#5a7c30'), ('#87963f', '#5f7e30', '#80893a'), ('#a2a048', '#878d38', '#ad9a48')]
    for i in range(4):
        tb = (.02, .035, .06, .14)[i]
        put(0, i, *leaflet(cw, ch, *coco[i], '#b7b56a', 14, 10 + i, .10, tb, .05 * i)); put(1, i, *leaflet(cw, ch, *coco[(i + 1) % 4], '#c2b66c', 11, 20 + i, .2, tb, .1))
        put(2, i, *leaflet(cw, ch, *dry[i], '#c4ab7e', 16, 30 + i, .1, .15, .2)); put(4, i, *leaflet(cw, ch, *palmy[i], '#c3bd7f', 18, 40 + i, .22, tb * 1.6, .08))
        put(6, i, *leaflet(cw, ch, *date[i], '#b9b98d', 10, 50 + i, .25, tb, .05)); put(8, i, *leaflet(cw, ch, *areca[i], '#a7b25c', 9, 60 + i, .1, tb, .04))
        # 3 coconut rachis, 5 palmyra petiole, 7 date rachis, 9 areca crownshaft/rachis: u around, v along
        for col, (a, b, d) in {3: ('#a88b4d', '#98984a', '#8a9344'), 5: ('#7d6f4c', '#8f9458', '#a3a266'), 7: ('#a07f4a', '#a79a5c', '#949c62'), 9: ('#7f9a4a', '#69903f', '#7e9a4a')}.items():
            v = np.linspace(0, 1, ch)[:, None] * np.ones((1, cw)); c = mix(mix(np.ones((ch, cw, 3)) * lin(a), lin(b), v * 5), lin(d), v); f = noise(ch, cw, 2, 20, 3, 70 + col + i); n = noise(ch, cw, 8, 3, 4, 90 + col + i)
            c = c * (.78 + .24 * f + .2 * n)[..., None]; c = mix(c, lin('#6b5636'), np.clip((n - .56) * 6, 0, 1) * .3 * (1 + i * .4) / 2); put(col, i, c, .25 * f + .1 * n)
        # 10-13 banana half lamina: u midrib to margin, v base to tip; parallel side veins running outwards
        w = 4 * cw; u = np.linspace(0, 1, w)[None] * np.ones((ch, 1)); v = np.linspace(0, 1, ch)[:, None] * np.ones((1, w)); g = [('#6f9a3a', '#4f8230'), ('#7ba041', '#5a8a34'), ('#90a848', '#739038'), ('#b0a850', '#94953f')][i]
        ph = (v * 46 - u * u * 3.2); vein = .5 + .5 * np.sin(ph * 2 * np.pi); fine = .5 + .5 * np.sin(ph * 5 * 2 * np.pi + 1); band = noise(ch, w, 14, 1.2, 3, 110 + i)
        c = mix(np.ones((ch, w, 3)) * lin(g[0]), lin(g[1]), u * 1.4 + .1); c = c * (.86 + .07 * vein + .05 * fine + .16 * band)[..., None]; c = mix(c, lin('#c8c77c'), np.exp(-(u / .035) ** 2) * .9)
        m = np.clip((u - (.965 - .05 * i) + (noise(ch, w, 18, 2, 3, 130 + i) - .5) * .12) * 22, 0, 1); c = mix(c, lin('#7a5c34'), m); s = noise(ch, w, 22, 6, 3, 140 + i); c = mix(c, lin('#6e5a2c'), np.clip((s - .66 + .04 * i) * 9, 0, 1) * .4)
        put(10, i, c, .22 * vein + .08 * fine + .4 * np.exp(-(u / .05) ** 2), 4)
        # 14 dry banana / fibre matting
        f = noise(ch, cw, 3, 14, 4, 150 + i); n = noise(ch, cw, 10, 4, 4, 160 + i); c = mix(np.ones((ch, cw, 3)) * lin(['#8a6d45', '#a08257', '#6f5636', '#5f4a30'][i]), lin('#c0a376'), f * .8); put(14, i, c * (.6 + .6 * n)[..., None], .4 * f)
    # 15 fruit swatches, 8 cells of 128 rows
    sw = ['#7f9440', '#b08a3a', '#d98a2b', '#2f2428', '#7d9a3c', '#6b2438', '#6f5736', '#d8c48a']
    for k, s in enumerate(sw):
        n = noise(128, 64, 4, 3, 4, 170 + k); v = np.linspace(0, 1, 128)[:, None] * np.ones((1, 64)); c = lin(s) * (.75 + .5 * n)[..., None]; c = mix(c, lin(s) * .6 + .1, (noise(128, 64, 9, 7, 3, 180 + k) > .62) * .5)
        c = mix(c, lin('#4d3c24'), np.clip((v - .9) * 9, 0, 1) * .8); A[k * 128:(k + 1) * 128, 960:] = c; H[k * 128:(k + 1) * 128, 960:] = n * .1
    save(A, 'leaf_a'); save(normal(H, 2.2, .7), 'leaf_n'); return A

def bark_atlas():
    A = np.zeros((N, N, 3)); H = np.zeros((N, N)); V = np.linspace(0, 1, N, endpoint=False)[:, None]
    def put(x, w, c, h): A[:, x:x + w] = c; H[:, x:x + w] = h
    # coconut 0-256 (v repeat = 1.6 m, 24 leaf scars): grey with darker crescent scars and vertical cracks
    def rings(w, n, wob, seed, amp=.28): u = np.linspace(0, 1, w, endpoint=False)[None]; p = V * n + wob * (noise(N, w, 5, 2, 3, seed) - .5) * 2 + amp * np.sin(u * 2 * np.pi + noise(N, w, n, 1, 1, seed + 1) * 6); return p - np.floor(p), np.floor(p)
    w = 256; f, k = rings(w, 24, .35, 200); n = noise(N, w, 16, 6, 5, 201); cr = noise(N, w, 18, 30, 3, 202); c = mix(np.ones((N, w, 3)) * lin('#8d857a'), lin('#aba294'), n * 1.2 - .1); tone = np.random.RandomState(3).rand(64)[k.astype(int) % 24]
    c *= (.84 + .3 * tone)[..., None]; line = np.exp(-((f - .08) / .07) ** 2); c = mix(c, lin('#4c443b'), line * .85); c = mix(c, lin('#c3b9a8'), np.exp(-((f - .25) / .09) ** 2) * .4)
    crack = np.clip((.36 - cr) * 9, 0, 1); c = mix(c, lin('#3f382f'), crack * .6); c = mix(c, lin('#7d8264'), (noise(N, w, 5, 3, 4, 203) > .58) * .3); c = mix(c, lin('#c9c5ba'), (noise(N, w, 10, 6, 3, 204) > .7) * .35)
    put(0, w, c, .5 * np.clip(f * 1.3, 0, 1) * (1 - f * .4) - .5 * line - .3 * crack + .12 * n)
    # palmyra 256-512 (1.6 m, 30 scars): near black, fibrous, pale worn edges
    f, k = rings(w, 30, .5, 210); n = noise(N, w, 14, 8, 5, 211); fib = noise(N, w, 10, 44, 3, 212); c = mix(np.ones((N, w, 3)) * lin('#2b2724'), lin('#57504a'), n * 1.3 - .25); c *= (.7 + .6 * fib)[..., None]
    line = np.exp(-((f - .06) / .08) ** 2); c = mix(c, lin('#15120f'), line * .8); c = mix(c, lin('#8a8277'), np.exp(-((f - .24) / .09) ** 2) * .5 * (n > .4)); c = mix(c, lin('#6c6a5c'), (noise(N, w, 7, 4, 4, 213) > .63) * .45)
    put(256, w, c, .5 * f * (1 - f * .3) - .5 * line + .35 * fib + .1 * n)
    # banana pseudostem 512-704: smooth green-ochre sheaths with purple-brown blotches
    w = 192; n = noise(N, w, 5, 4, 5, 220); fib = noise(N, w, 2, 26, 2, 221); u = np.linspace(0, 1, w, endpoint=False)[None]; sh = (u * 3 + .22 * np.sin(V * 2 * np.pi) + .1 * n) % 1; c = mix(np.ones((N, w, 3)) * lin('#8d9a52'), lin('#b3a86a'), n * 1.3 - .1); c = mix(c, lin('#5b3a2c'), np.clip((noise(N, w, 8, 6, 4, 222) - .55) * 7, 0, 1) * .75); c = mix(c, lin('#8c6c42'), np.clip((sh - .86) * 9, 0, 1)); c *= (.85 + .3 * fib)[..., None]; put(512, w, c, .6 * sh + .12 * fib)
    # date 704-896: rough brown between stubs
    n = noise(N, w, 18, 6, 5, 230); fib = noise(N, w, 9, 30, 3, 231); c = mix(np.ones((N, w, 3)) * lin('#5e4a35'), lin('#a58c68'), n * fib * 2.4 - .2); c = mix(c, lin('#8d8678'), (noise(N, w, 9, 5, 3, 232) > .6) * .5); put(704, w, c, .5 * fib + .3 * n)
    # areca 896-1024 (1.6 m, 12 rings): green-grey with white rings
    w = 128; f, k = rings(w, 12, .05, 240, .06); n = noise(N, w, 12, 4, 5, 241); c = mix(np.ones((N, w, 3)) * lin('#7a806a'), lin('#9b9c86'), n * 1.2 - .1); c = mix(c, lin('#cbc9ba'), np.exp(-((f - .1) / .05) ** 2) * .85); c = mix(c, lin('#4d4f40'), np.exp(-((f - .2) / .035) ** 2) * .6); c = mix(c, lin('#c4c4b4'), (noise(N, w, 9, 4, 3, 242) > .64) * .5); put(896, w, c, .5 * np.exp(-((f - .1) / .08) ** 2) + .1 * n)
    save(A, 'bark_a'); save(normal(H, 2.6, 2.6), 'bark_n')
def build(): os.makedirs(OUT, exist_ok=True); leaf_atlas(); bark_atlas()
if __name__ == '__main__': build()
