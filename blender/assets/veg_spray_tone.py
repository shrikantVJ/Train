"""Second half of veg_spray.py, numpy only: turns spray_raw.png and sprayn_raw.png into spray_a.png (colour, clean alpha) and spray_n.png (normal, light transmission)."""
import json, numpy as np; from PIL import Image
TEX = '/home/user/work/khidki/blender/out/veg_trees_tex'; GRID = 5; OUTPX = 2048
def finish():
    """Downsample, bleed colour under the transparent pixels, dust, light transmission, and a bark strip in the last cell."""
    cells = json.load(open(f'{TEX}/sprays.json'))
    def bleed(c, w, it):
        w = w.astype(np.float32); c = c * w[..., None]
        for _ in range(it):
            cs = c.copy(); ws = w.copy()
            for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): cs += np.roll(c, d, ax); ws += np.roll(w, d, ax)
            f = (w == 0) & (ws > 0); c[f] = cs[f] / ws[f][:, None]; w[f] = 1
        return c, w
    def pull(c, a):      # fills everything transparent from ever smaller mips, so no level of detail ever meets a dark texel
        lv = [(c * a[..., None], a)]; 
        while lv[-1][0].shape[0] > 8: q, b = lv[-1]; n = q.shape[0] // 2; lv.append((q.reshape(n, 2, n, 2, 3).mean((1, 3)), b.reshape(n, 2, n, 2).mean((1, 3))))
        out = lv[-1][0] / np.maximum(lv[-1][1], 1e-4)[..., None]
        for q, b in lv[-2::-1]: up = out.repeat(2, 0).repeat(2, 1); w = np.clip(b * 4, 0, 1)[..., None]; out = up * (1 - w) + q / np.maximum(b, 1e-4)[..., None] * w
        return out
    def load(f): return np.asarray(Image.open(f'{TEX}/{f}').convert('RGBA').resize((OUTPX, OUTPX), Image.LANCZOS)).astype(np.float32) / 255
    A = load('spray_raw.png'); al = A[..., 3]; lin = A[..., :3] ** 2.2; g = lin.mean(2, keepdims=True); lin = (lin * .88 + g * .12) * .98 + np.array([.19, .155, .105]) * .07   # December dust
    def blur(x, r):
        for ax in (0, 1): c = np.cumsum(np.pad(x, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode='edge'), ax); x = (np.take(c, range(2 * r + 1, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), ax)) / (2 * r + 1)
        return x
    # Twig-scale contrast: from the train a leaf is smaller than a pixel, so what the eye reads is lit twigs over dark gaps. Raise it, and open the deepest gaps.
    L_ = lin.mean(2); m_ = (al > .5).astype(np.float32); loc = lambda r: blur(blur(L_ * m_, r), r) / np.maximum(blur(blur(m_, r), r), .02); r1 = L_ / np.maximum(loc(3), 1e-4); r2 = L_ / np.maximum(loc(13), 1e-4); r3 = loc(5) / np.maximum(loc(26), 1e-4)
    lin = lin * np.clip(r1 ** .4 * r2 ** .75 * r3 ** 1.7, .22, 2.6)[..., None]; q_ = OUTPX // GRID
    hole = np.clip((loc(4) / np.maximum(loc(20), 1e-4) - .56) / .16, 0, 1); leafy = blur(blur(al, 9), 9) > .55; al = np.where(leafy, al * hole, al)
    rng = np.random.default_rng(3); noise = lambda px: np.asarray(Image.fromarray(rng.random((OUTPX // px + 1,) * 2).astype(np.float32)).resize((OUTPX, OUTPX), Image.BICUBIC)); g_ = noise(8) * .3 + noise(15) * .5 + noise(34) * .2 + .42 * np.clip(r1 * r2, 0, 1.8); dense = np.clip((blur(blur(al, 7), 7) - .62) / .2, 0, 1); lv = np.quantile(g_[dense > .5], .3)
    al = al * (1 - dense * np.clip((lv - g_) / .03 + .5, 0, 1)); edge = np.clip(1 - (g_ - lv) / .22, 0, 1) * dense; lin = lin * (1 - .45 * edge)[..., None]      # daylight through the thick parts, with shade around each gap
    for n_, c in cells.items():      # hair-thin dry twigs must survive the small mips
        if n_.startswith('bare') or n_ == 'teak2': x0, x1, y0, y1 = int(c['u0'] * OUTPX), int(c['u1'] * OUTPX), int((1 - c['v1']) * OUTPX), int((1 - c['v0']) * OUTPX); w_ = al[y0:y1, x0:x1]; al[y0:y1, x0:x1] = np.clip(np.maximum(w_, blur(w_, 1) * 2.4), 0, 1)
    # species colour balance, judged against daylight photographs through the app's tone curve
    GAIN = dict(neem=(1.0, 1.36, .95), tamarind=(.98, 1.26, .95), mango=(1.0, 1.22, .9), banyan=(1.0, 1.2, .9), peepal=(1.05, 1.22, .9), babul=(.95, 1.24, .92), prosopis=(.92, 1.3, .9), teak=(1.05, 1.12, .95), eucalyptus=(1.0, 1.24, 1.05), bamboo=(1.05, 1.16, .85), gulmohar=(.98, 1.2, .9), pine=(.95, 1.15, .9), bare=(1.05, 1.02, 1.))
    for k, (n_, c) in enumerate(cells.items()):
        key = n_.rstrip('12')
        if key in GAIN: x, y = k % GRID, k // GRID; q = OUTPX / GRID; b = lin[int(y * q):int((y + 1) * q), int(x * q):int((x + 1) * q)]; green = np.clip((b[..., 1:2] / np.maximum(b[..., :1], 1e-4) - 1.0) * 5, 0, 1) if key not in ('teak', 'bare') else 1.; b *= 1 + (np.array(GAIN[key]) * 1.12 - 1) * green      # leaves only, not bark
    col = pull(lin, (al > .55) * al); keep = al > .9; col = np.where(keep[..., None], lin, col)
    n = load('sprayn_raw.png'); nn = n[..., :3] * 2 - 1; flip = nn[..., 2] < 0; nn[flip] *= -1; nn = pull(nn, (al > .55) * al); nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-6
    thin = np.clip(1.25 - blur(blur(al, 14), 14) * 1.15, 0, 1)
    # bark strip in the last cell: lets the far wood share this texture
    px = OUTPX // GRID; b = np.asarray(Image.open(f'{TEX}/bark_fissure_a.png').convert('RGB').resize((px, px), Image.LANCZOS)).astype(np.float32) / 255; y0 = OUTPX - px * 1; x0 = (GRID - 1) * px; col[y0:y0 + px, x0:x0 + px] = b ** 2.2; al = al.copy(); al[y0:y0 + px, x0:x0 + px] = 1; nn[y0:y0 + px, x0:x0 + px] = [0, 0, 1]; thin[y0:y0 + px, x0:x0 + px] = 0
    cells['bark'] = dict(u0=(GRID - 1 + .06) / GRID, u1=1 - .06 / GRID, v0=.06 / GRID, v1=.94 / GRID, w=1, h=1)
    Image.fromarray((np.dstack([np.clip(col, 0, 1) ** (1 / 2.2), al]) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{TEX}/spray_a.png'); Image.fromarray((np.dstack([nn[..., 0] * .5 + .5, nn[..., 1] * .5 + .5, thin]) * 255 + .5).astype(np.uint8), 'RGB').save(f'{TEX}/spray_n.png'); json.dump(cells, open(f'{TEX}/sprays.json', 'w'), indent=0)
    bg = Image.new('RGBA', (OUTPX, OUTPX), (165, 190, 215, 255)); bg.alpha_composite(Image.open(f'{TEX}/spray_a.png')); bg.convert('RGB').resize((1280, 1280)).save('/tmp/w/spray.jpg')
if __name__ == '__main__': finish()
