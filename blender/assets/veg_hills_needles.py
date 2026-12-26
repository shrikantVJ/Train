"""Thickens the conifer sprays of veg_hills: draws more needles along the rendered twigs (deodar rosettes, blue pine and chir pine brushes), lit from above, dark inside. Pillow only. Run after veg_hills_spray.py; keeps the first result in spray_thin.png."""
import json, os, shutil, numpy as np; from PIL import Image, ImageDraw, ImageFilter
T = '/home/user/work/khidki/blender/out/veg_hills_tex'; C = json.load(open(f'{T}/sprays.json')); src = f'{T}/spray_thin.png'
if not os.path.exists(src): shutil.copy(f'{T}/spray_a.png', src)
im = Image.open(src).convert('RGBA'); R = np.random.default_rng(5); K = 2
S = dict(deodar1=(9000, 15, 1.5, .95, [(78, 98, 76), (92, 112, 86), (60, 80, 64), (106, 124, 96)]), deodar2=(10500, 15, 1.5, 1.1, [(78, 98, 76), (92, 112, 86), (60, 80, 64), (106, 124, 96)]), bluepine1=(4200, 30, 1.3, .6, [(86, 106, 80), (104, 124, 92), (66, 88, 68), (120, 136, 100)]), bluepine2=(4600, 30, 1.3, .7, [(86, 106, 80), (104, 124, 92), (66, 88, 68), (120, 136, 100)]), chir1=(3600, 44, 1.4, .5, [(96, 112, 58), (116, 132, 68), (76, 94, 48), (138, 142, 78)]))
for n, (cnt, L, wd, sag, cols) in S.items():
    c = C[n]; x0, x1, y0, y1 = int(c['u0'] * 2048), int(c['u1'] * 2048), int((1 - c['v1']) * 2048), int((1 - c['v0']) * 2048); cell = im.crop((x0, y0, x1, y1)); w, h = cell.size; a = np.asarray(cell)[..., 3] > 120
    top = np.zeros(a.shape, bool); dens = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)), float) / 255; ys, xs = np.nonzero(a); stem = np.abs(xs - w * .5) < w * .035; ok = ~(stem & (ys > h * .45)) & (ys < h * .93); ys, xs = ys[ok], xs[ok]; big = Image.new('RGBA', (w * K, h * K), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    cx, cy = w * .5, h * .95; order = R.integers(len(xs), size=cnt)
    for k, i in enumerate(order):
        x, y = xs[i], ys[i]; r = np.array([x - cx, y - cy]); r /= np.linalg.norm(r) + 1e-6; q = R.normal(0, 1.0, 2) * [1, .9] + r * .9 + [0, sag * .35]; q /= np.linalg.norm(q) + 1e-6; l = L * R.uniform(.5, 1.1); f = .45 + .75 * k / cnt * R.uniform(.7, 1.15); f *= 1.18 - .55 * min(1, dens[y, x] * 1.3) if k < cnt * .55 else 1; col = np.clip(np.array(cols[R.integers(len(cols))]) * f * (1.08 if q[1] < 0 else .86), 0, 255).astype(int); d.line([(x * K, y * K), ((x + q[0] * l) * K, (y + q[1] * l) * K)], fill=(*col, 255), width=round(wd * K))
    big = big.resize((w, h), Image.LANCZOS); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rectangle((3, 3, w - 4, h - 4), fill=255); lay = Image.composite(big, Image.new('RGBA', (w, h), (0, 0, 0, 0)), m); out = cell.copy(); out.alpha_composite(lay); im.paste(out, (x0, y0))
# colour under the clear pixels, so no small size shows a dark rim
A = np.asarray(im).astype(np.float32) / 255; al = A[..., 3:4]; lv = [(A[..., :3] * al, al)]
while lv[-1][0].shape[0] > 8: q, b = lv[-1]; k = q.shape[0] // 2; lv.append((q.reshape(k, 2, k, 2, 3).mean((1, 3)), b.reshape(k, 2, k, 2, 1).mean((1, 3))))
o = lv[-1][0] / np.maximum(lv[-1][1], 1e-4)
for q, b in lv[-2::-1]: up = o.repeat(2, 0).repeat(2, 1); t = np.clip(b * 4, 0, 1); o = up * (1 - t) + q / np.maximum(b, 1e-4) * t
Image.fromarray((np.dstack([np.clip(o, 0, 1), al]) * 255 + .5).astype(np.uint8), 'RGBA').save(f'{T}/spray_a.png'); bg = Image.new('RGBA', im.size, (165, 190, 215, 255)); bg.alpha_composite(Image.open(f'{T}/spray_a.png')); bg.convert('RGB').crop((0, 0, 2048, 1024)).resize((1400, 700)).save('/tmp/w/needles.jpg')
