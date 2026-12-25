"""Ground sets from CC0 photo scans. python3 blender/materials/photo_ground.py <mavrodiev Textures dir> <aframe-enviropacks asset dir>
Sources and licences: docs/ASSET_SOURCES.md. Each scan is levelled (no large blotches, so repeats do not show), recoloured to the soil it
stands for and written as our usual _a, _n, _orm, plus a height picture in blender/materials/heights for blending one ground into another.
Run ground_strip.py afterwards."""
import json, os, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); DST = os.environ.get('TEXDST') or f'{ROOT}/public/textures'; N = 1024; F = np.float32; HGT = f'{ROOT}/blender/materials/heights'  # heights are only needed to build the strips
M, E = sys.argv[1], sys.argv[2]
ky = (np.fft.fftfreq(N) * N).astype(F)[:, None]; kx = np.arange(N // 2 + 1, dtype=F)[None]


def img(p, mode='RGB'): return np.asarray(Image.open(p).convert(mode).resize((N, N), Image.LANCZOS), F) / 255
def blur(x, px):
    if x.ndim == 3: return np.stack([blur(x[..., i], px) for i in range(x.shape[2])], -1)
    return np.fft.irfft2(np.fft.rfft2(x) * np.exp(-2 * np.pi ** 2 * (kx ** 2 + ky ** 2) * (px / N) ** 2), s=(N, N)).astype(F)
def lin(x): return np.clip(x, 0, 1) ** 2.2
def norm01(h, lo=1, hi=99): a, b = np.percentile(h, (lo, hi)); return np.clip((h - a) / (b - a), 0, 1)
def poisson(nr, sign):
    """Height from a normal map: least-squares integration in the frequency domain. sign +1 for OpenGL (y up)."""
    n = nr * 2 - 1; z = np.clip(n[..., 2], .2, 1); gx = np.fft.rfft2(-n[..., 0] / z); gy = np.fft.rfft2(sign * n[..., 1] / z); a = 2j * np.pi * kx / N; b = 2j * np.pi * ky / N; d = np.abs(a) ** 2 + np.abs(b) ** 2; d[0, 0] = 1
    h = np.fft.irfft2((np.conj(a) * gx + np.conj(b) * gy) / d, s=(N, N)); return (h - blur(h.astype(F), 60)).astype(F)


def out(name, size, a, n, rough, ao, h, target=None, chroma=.6, contrast=1., level=.75, tint=None, qa=70):
    """target: mean sRGB colour. chroma: how much of the photo's own colour variety stays."""
    c = lin(a); m = c.mean((0, 1)); L = c @ np.array([.3, .59, .11], F); big = blur(L, N / 7); c = c * (1 + level * (L.mean() / big - 1))[..., None]; m = c.mean((0, 1)); L = c @ np.array([.3, .59, .11], F)
    if target is not None:
        lum = (L / L.mean())[..., None]; ratio = (1 - chroma) * lum + chroma * c / m; ratio = np.maximum(ratio, .02) ** contrast; c = ratio / ratio.mean((0, 1)) * np.array(target, F) ** 2.2
        if tint is not None: c = tint(c, a)
    s = np.clip(c, 0, 1) ** (1 / 2.2); w = lambda x, p, q: Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{DST}/{name}_{p}.webp', 'WEBP', quality=q, method=6)
    w(s, 'a', qa); w(n, 'n', 62); w(np.stack([ao, rough, 0 * ao], -1), 'orm', 55); h = h - .8 * blur(h.astype(F), 40); Image.fromarray((norm01(h) * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(f'{HGT}/{name}_h.webp', 'WEBP', quality=60, method=6)
    J = f'{DST}/sets.json'; d = json.load(open(J)) if os.path.exists(J) else {}; d[name] = {'size': size, 'normalScale': 1.0, 'mean': [round(float(v), 3) for v in s.mean((0, 1))]}; json.dump(dict(sorted(d.items())), open(J, 'w'), indent=1)
    print(name, [round(os.path.getsize(f'{DST}/{name}_{p}.webp') / 1024) for p in ('a', 'n', 'orm')], 'KB', d[name]['mean'])


def mav(n, d='PolyHaven'):
    b = f'{M}/{d}/{n}/{n}'
    if d == 'ambientCG': nr = img(b + '_1K-JPG_NormalGL.jpg'); ao = img(b + '_1K-JPG_AmbientOcclusion.jpg', 'L'); return img(b + '_1K-JPG_Color.jpg'), nr, np.full((N, N), .55, F), ao, poisson(nr, 1)
    k = np.asarray(Image.open(b + '_mask_1k.png'), F) / 255; return img(b + '_diff_1k.jpg'), img(b + '_nor_gl_1k.jpg'), 1 - k[..., 3], k[..., 1], k[..., 2]
def env(n, ao='ao'):
    b = f'{E}/{n}_2k_jpg/{n}'; nr = img(b + '_nor_2k.jpg'); o = img(f'{b}_{ao}_2k.jpg', 'L'); hs = [poisson(nr, s) for s in (1, -1)]; k = [float(np.corrcoef((h - blur(h, 6)).ravel(), (o - blur(o, 6)).ravel())[0, 1]) for h in hs]; i = int(k[1] > k[0])
    print(n, 'normal is', ('OpenGL', 'DirectX')[i], [round(x, 2) for x in k])
    if i: nr = nr.copy(); nr[..., 1] = 1 - nr[..., 1]
    return img(b + '_diff_2k.jpg'), nr, img(b + '_rough_2k.jpg', 'L'), o, hs[i]


a, n, r, o, h = mav('coast_sand_01'); out('soil_red', 3.0, a, n, r, o, h, (.598, .415, .305), .55, 1.25)
out('sand', 3.0, np.rot90(a), np.stack([1 - np.rot90(n)[..., 1], np.rot90(n)[..., 0], np.rot90(n)[..., 2]], -1), np.rot90(r), np.rot90(o), np.rot90(h), (.70, .62, .50), .5, .8)
a, n, r, o, h = env('sandstone_cracks', 'AO'); deep = np.clip((blur(h, 14) - h) / h.std() * .5, 0, 1); out('soil_black', 3.0, a * (1 - .55 * deep)[..., None], n, r * .5 + .5, np.clip(o * (1 - .6 * deep), 0, 1), h - .8 * h.std() * deep, (.335, .30, .262), .35, 1.5)
a, n, r, o, h = env('forrest_ground_03', 'AO'); out('grass_dry', 2.4, a, n, r, o, h, (.585, .505, .355), .7, 1.3)
a, n, r, o, h = mav('forrest_ground_01'); out('grass_green', 2.4, a, n, r, np.clip(o * 1.5, 0, 1), h, (.41, .40, .245), .8, 1.1)
a, n, r, o, h = mav('brown_mud_leaves_01'); out('soil_weeds', 2.6, a, n, r, o, h, (.43, .345, .21), .85, 1.)
a, n, r, o, h = mav('rocky_trail'); out('gravel', 2.4, a, n, r, np.clip(o * 1.35, 0, 1), h, (.56, .48, .40), .9, 1.1)
a, n, r, o, h = mav('Rock020', 'ambientCG'); out('rock_basalt', 4.0, a, n, r + .25, o, h, (.36, .335, .31), .5, .9)
a, n, r, o, h = mav('mossy_rock'); out('rock_granite', 4.0, a, n, r, o, h, (.575, .525, .48), .22, .75)
a, n, r, o, h = mav('rock_face_03'); out('rock_sandstone', 4.0, a, n, r, o, h, (.60, .43, .325), .9, 1.)
# seen from above, about 45 m across: brightness (red) and where grass grows (green) for breaking up natural ground at large scale; packed as one small picture
a = img(f'{E}/aerial_grass_rock_2k_jpg/aerial_grass_rock_diff_2k.jpg'); L = lin(a) @ np.array([.3, .59, .11], F); g = a[..., 1] - .5 * a[..., 2] - .5 * a[..., 0]; sat = a[..., 1] - a[..., 2]
macro = np.stack([norm01(L / blur(L, N / 6), 1, 99), norm01(sat, 3, 97), norm01(L / blur(L, 20), .5, 99.5)], -1); Image.fromarray((macro * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(f'{DST}/ground_macro.webp', 'WEBP', quality=78, method=6); print('macro', os.path.getsize(f'{DST}/ground_macro.webp') // 1024)
