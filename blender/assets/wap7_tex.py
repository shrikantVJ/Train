"""Textures for the wap7 asset: body paint atlas (albedo multiplier, normal, ORM) and cab dial sheet. All procedural and original."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = '/home/user/work/khidki/blender/out/wap7_tex'; import os; os.makedirs(D, exist_ok=True)
S = 210.0; W, H = 2048, 1664; ZT = 3.74; ROW = 550  # px per metre, atlas size, z at row top, row height
F = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
rng = np.random.default_rng(7)
def noise(h, w, cy, cx):
    """Smooth value noise with cy, cx cells."""
    g = rng.random((cy + 3, cx + 3)).astype(np.float32); y = np.linspace(0, cy, h, dtype=np.float32); x = np.linspace(0, cx, w, dtype=np.float32); yi = y.astype(int); xi = x.astype(int); fy = y - yi; fx = x - xi; fy = (fy * fy * (3 - 2 * fy))[:, None]; fx = (fx * fx * (3 - 2 * fx))[None]
    a = g[yi][:, xi]; b = g[yi][:, xi + 1]; c = g[yi + 1][:, xi]; d = g[yi + 1][:, xi + 1]; return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
def fbm(h, w, cy, cx, o=4):
    s = 0; a = 1; t = 0
    for k in range(o): s = s + a * noise(h, w, cy * 2 ** k, cx * 2 ** k); t += a; a *= .55
    return s / t
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

def row(width_m, x0, seams, sources, dots=True):
    """One wall panel strip. sources: (xa, xb, z, strength) things that shed dirty water. Returns albedo, rough, height."""
    w = int(width_m * S); h = ROW; x = (x0 + np.arange(w) / S)[None].astype(np.float32); z = (ZT - np.arange(h) / S)[:, None].astype(np.float32)
    al = np.ones((h, w, 3), np.float32) * (.955 + .045 * fbm(h, w, 5, max(2, w // 110)))[..., None]; hg = 1.6 * (fbm(h, w, 5, max(2, w // 95), 2) - .5); dirt = np.zeros((h, w), np.float32)
    st = .55 * noise(h, w, 3, w // 5) + .45 * noise(h, w, 5, w // 14); fine = fbm(h, w, 40, max(4, w // 14))
    dust = ss(2.05, 1.2, z) ** 1.5 * (.35 + .75 * fine) + .10 * fine
    streak = ss(.52, .86, st) * (.28 + .5 * fbm(h, w, 3, max(2, w // 120)))
    for a, b, zz, k in sources: dirt = np.maximum(dirt, k * ss(a - .02, a + .05, x) * ss(b + .02, b - .05, x) * (z < zz) * np.exp(-(zz - z) / .55) * (.25 + .95 * ss(.35, .8, st)))
    gr = np.clip(streak * .42 + dirt, 0, 1)
    al *= 1 - gr[..., None] * np.array([.38, .43, .50], np.float32); al *= 1 - np.clip(dust, 0, 1)[..., None] * np.array([.26, .36, .50], np.float32)
    ro = .30 + .10 * fine + .42 * np.clip(dust, 0, 1) + .30 * gr
    for sx in seams:                                   # vertical butt welds with a dark line and rusty weep
        d = np.abs(x - sx) * S; hg = hg - .55 * np.exp(-(d / 1.1) ** 2) + .25 * np.exp(-((d - 3) / 1.4) ** 2); al *= (1 - .42 * np.exp(-(d / 1.0) ** 2) * (.6 + .5 * fine))[..., None]
        ru = np.exp(-(d / 3.2) ** 2) * ss(.62, .85, fine) * .55; al *= 1 - ru[..., None] * np.array([.3, .55, .75], np.float32)
    if dots:                                           # spot-weld dimples on the frames behind the skin
        fx = np.abs(((x - .15) / .64) % 1 - .5) * .64 * S; fz = (np.abs((z / .14) % 1 - .5) * .14) * S; hg = hg - .28 * np.exp(-(fx ** 2 + fz ** 2) / 5.) - .22 * np.exp(-(fx / 14) ** 2)
    ch = ss(.80, .84, fbm(h, w, 60, max(8, w // 9), 3)) * ss(2.3, 1.2, z); al *= 1 - ch[..., None] * np.array([.45, .6, .7], np.float32); hg = hg - ch * .5; ro = ro + ch * .2
    return al, np.clip(ro, .12, 1), hg
def save(seams, src_l, src_r, src_n):
    A = np.ones((H, W, 3), np.float32); R = np.full((H, W), .4, np.float32); Z = np.zeros((H, W), np.float32)
    for k, (wm, x0, se, so) in enumerate([(9.74, 0, seams, src_l), (9.74, 0, seams, src_r), (3.3, -1.65, [], src_n)]):
        a, r, z = row(wm, x0, se, so, k < 2); a, r, z = a[:, :W], r[:, :W], z[:, :W]; y = k * ROW; A[y:y + ROW, :a.shape[1]] = a[:H - y]; R[y:y + ROW, :a.shape[1]] = r; Z[y:y + ROW, :a.shape[1]] = z
    dx = np.gradient(Z, axis=1) * .55; dy = np.gradient(Z, axis=0) * .55; n = np.stack([-dx, dy, np.ones_like(dx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    I = lambda x: Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)); I(A).save(f'{D}/body_a.png'); I(n * .5 + .5).save(f'{D}/body_n.png'); I(np.stack([np.ones_like(R), R, np.zeros_like(R)], -1)).save(f'{D}/body_orm.png')
def dials():
    """1024x512 sheet. Left: 4 gauges 256 px. Right: main display 512x384, label strips below."""
    k = 2; im = Image.new('RGB', (1024 * k, 512 * k), (12, 14, 16)); d = ImageDraw.Draw(im); f = lambda s: ImageFont.truetype(F, int(s * k)); c = lambda x: tuple(int(v * k) for v in x)
    for i, (t, u, n, v, red) in enumerate([('SPEED', 'km/h', 160, 109, 140), ('BRAKE PIPE', 'kg/cm2', 10, 5, 8), ('FEED PIPE', 'kg/cm2', 10, 6, 8), ('OHE', 'kV', 35, 25, 30)]):
        cx, cy = 128 + 256 * (i % 2), 128 + 256 * (i // 2); d.ellipse(c((cx - 126, cy - 126, cx + 126, cy + 126)), fill=(16, 17, 19)); st = 8 if n == 160 else 10 if n == 10 else 7
        for j in range(st * 5 + 1):
            a = np.radians(135 + 270 * j / (st * 5)); r0 = 96 if j % 5 == 0 else 106; val = n * j / (st * 5); col = (225, 60, 40) if val > red else (235, 235, 225); d.line(c((cx + r0 * np.cos(a), cy + r0 * np.sin(a), cx + 117 * np.cos(a), cy + 117 * np.sin(a))), fill=col, width=(4 if j % 5 == 0 else 2) * k)
            if j % 5 == 0: d.text(c((cx + 78 * np.cos(a), cy + 78 * np.sin(a))), str(int(round(val))), font=f(19), fill=col, anchor='mm')
        d.text(c((cx, cy + 46)), t, font=f(14), fill=(220, 220, 210), anchor='mm'); d.text(c((cx, cy - 38)), u, font=f(14), fill=(190, 190, 180), anchor='mm'); a = np.radians(135 + 270 * v / n); p = np.array([np.cos(a), np.sin(a)]); q = np.array([-p[1], p[0]]); o = np.array([cx, cy])
        d.polygon([tuple(k * (o + p * 100)), tuple(k * (o + q * 5 - p * 22)), tuple(k * (o - q * 5 - p * 22))], fill=(255, 140, 40)); d.ellipse(c((cx - 12, cy - 12, cx + 12, cy + 12)), fill=(60, 60, 62))
    x0 = 512; d.rectangle(c((x0, 0, 1024, 384)), fill=(6, 14, 24)); d.rectangle(c((x0 + 8, 8, 1016, 46)), fill=(16, 54, 84)); d.text(c((x0 + 20, 27)), 'WAP 7   DRIVER DISPLAY', font=f(18), fill=(200, 230, 250), anchor='lm'); d.text(c((1008, 27)), 'NODE 590', font=f(16), fill=(255, 190, 70), anchor='rm')
    for j, (n, v) in enumerate([('TE kN', .42), ('BE kN', .0), ('OHE kV', .72), ('LINE A', .5), ('BUR V', .83)]):
        y = 66 + j * 40; d.text(c((x0 + 20, y + 13)), n, font=f(16), fill=(160, 190, 205), anchor='lm'); d.rectangle(c((x0 + 110, y, x0 + 330, y + 26)), outline=(60, 100, 120), width=k); d.rectangle(c((x0 + 112, y + 2, x0 + 112 + 216 * v, y + 24)), fill=(40, 190, 130) if j != 2 else (230, 170, 50))
    for j, t in enumerate(['PAN 2 UP', 'VCB CLOSED', 'HOG ON', 'SANDER OFF', 'BOGIE 1 OK', 'BOGIE 2 OK']): d.rectangle(c((x0 + 350, 62 + j * 34, x0 + 500, 90 + j * 34)), fill=(20, 80, 56) if 'OFF' not in t else (50, 50, 56)); d.text(c((x0 + 425, 76 + j * 34)), t, font=f(15), fill=(220, 245, 230), anchor='mm')
    d.text(c((x0 + 120, 318)), '109', font=f(74), fill=(240, 245, 250), anchor='mm'); d.text(c((x0 + 215, 334)), 'km/h', font=f(22), fill=(160, 180, 190), anchor='mm')
    for j in range(8): d.rectangle(c((x0 + 270 + j * 28, 350 - j * 9, x0 + 290 + j * 28, 366)), fill=(60, 150, 220) if j < 5 else (36, 56, 70))
    for j, t in enumerate(['PANTO', 'VCB', 'HEAD LT', 'MARKER', 'SAND', 'CAB LT', 'WIPER', 'HORN']): d.rectangle(c((x0 + j * 64, 392, x0 + j * 64 + 60, 446)), fill=(200, 200, 190)); d.text(c((x0 + j * 64 + 30, 419)), t, font=f(11), fill=(20, 20, 20), anchor='mm')
    im = im.resize((1024, 512), Image.LANCZOS); im.save(f'{D}/dials.png')
    e = np.asarray(im).astype(np.float32) / 255; e[392:448, 512:] *= .15; Image.fromarray((e * 255).astype(np.uint8)).save(f'{D}/dials_e.png')
