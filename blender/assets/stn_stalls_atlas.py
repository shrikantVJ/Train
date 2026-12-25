"""Original label atlas for stn_stalls: signs, packets, magazines, newspaper, food skins and flat colour swatches. All brands invented.
Fonts (OFL, google/fonts): Baloo 2, Noto Sans Tamil, Poppins, Bebas Neue, Lobster, Old Standard, Rozha One. Usage: build() -> (png path, {name: (u0, v0, u1, v1)})."""
import os, random, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = os.environ.get('STN_FONTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stn_stalls_fonts')); OUTD = '/tmp/stnlife'; os.makedirs(OUTD, exist_ok=True); N = 2048; SS = 2
R = random.Random(7); NR = np.random.RandomState(7)
_fc = {}
def font(k, s, w=None):
    key = (k, s, w)
    if key not in _fc:
        f = ImageFont.truetype(f'{F}/{k}.ttf', int(s), layout_engine=ImageFont.Layout.RAQM)
        if k in ('baloo',): f.set_variation_by_axes([w or 700])
        if k in ('dev', 'tam'): f.set_variation_by_axes([w or 700, 100])
        _fc[key] = f
    return _fc[key]
class C:
    """Canvas drawn at SS x size."""
    def __init__(s, w, h, bg): s.w, s.h = w, h; s.im = Image.new('RGB', (w * SS, h * SS), bg); s.d = ImageDraw.Draw(s.im)
    def r(s, x0, y0, x1, y1, c, rad=0, ol=None, ow=0): s.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], rad * SS, fill=c, outline=ol, width=int(ow * SS))
    def e(s, x, y, rx, c, ry=None, ol=None, ow=0): ry = ry or rx; s.d.ellipse([(x - rx) * SS, (y - ry) * SS, (x + rx) * SS, (y + ry) * SS], fill=c, outline=ol, width=int(ow * SS))
    def p(s, pts, c): s.d.polygon([(x * SS, y * SS) for x, y in pts], fill=c)
    def l(s, pts, c, w=1): s.d.line([(x * SS, y * SS) for x, y in pts], fill=c, width=max(1, int(w * SS)), joint='curve')
    def t(s, x, y, txt, c, k='baloo', z=20, w=None, a='mm', maxw=None, st=0, sc=None):
        z = z * SS; f = font(k, z, w)
        while maxw and s.d.textlength(txt, font=f) > maxw * SS and z > 8: z *= .94; f = font(k, z, w)
        s.d.text((x * SS, y * SS), txt, fill=c, font=f, anchor=a, stroke_width=int(st * SS), stroke_fill=sc)
    def grad(s, a, b, horiz=False):
        a, b = (np.array(Image.new('RGB', (1, 1), q).getpixel((0, 0)), float) for q in (a, b)); n = s.im.size[0 if horiz else 1]; g = a + (b - a) * np.linspace(0, 1, n)[:, None]
        g = np.repeat(g[None] if horiz else g[:, None], s.im.size[1 if horiz else 0], 0 if horiz else 1); s.im.paste(Image.fromarray(g.astype(np.uint8))); s.d = ImageDraw.Draw(s.im)
    def done(s, grime=0.):
        im = s.im.resize((s.w, s.h), Image.LANCZOS)
        if grime: im = dirt(im, grime)
        return im
def noise(w, h, sc, oct=4):
    o = np.zeros((h, w)); a = 1.
    for i in range(oct):
        q = max(2, int(w / sc * 2 ** i)), max(2, int(h / sc * 2 ** i)); g = Image.fromarray((NR.rand(q[1], q[0]) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC); o += a * np.asarray(g) / 255; a *= .5
    return (o - o.min()) / (np.ptp(o) + 1e-6)
def dirt(im, k):
    a = np.asarray(im).astype(float); h, w = a.shape[:2]; n = noise(w, h, 60)
    edge = np.minimum.reduce([np.arange(w)[None].repeat(h, 0), np.arange(w)[::-1][None].repeat(h, 0), np.arange(h)[:, None].repeat(w, 1), np.arange(h)[::-1][:, None].repeat(w, 1)]); e = np.exp(-edge / 7.) * .6
    m = np.clip(np.clip(n * 1.4 - .5, 0, 1) * .5 + e, 0, 1)[..., None] * k; return Image.fromarray((a * (1 - m) + np.array([88, 72, 52]) * m).astype(np.uint8))
RED, YEL, CRM, BLU, GRN = '#b3231d', '#f2b632', '#f3e7cc', '#123f7a', '#1c6b3c'
def cupicon(c, x, y, s, col, st):
    c.p([(x - s, y - s * .7), (x + s, y - s * .7), (x + s * .7, y + s), (x - s * .7, y + s)], col)
    for k in (-.4, 0, .4): c.l([(x + s * (k + .12 * math.sin(i * .9)), y - s * (.95 + i * .14)) for i in range(8)], st, s * .1)
def trainicon(c, x, y, s, col, win):
    c.r(x - s * 1.6, y - s * .7, x + s * 1.6, y + s * .45, col, s * .25)
    for k in range(5): c.r(x - s * 1.35 + k * s * .56, y - s * .42, x - s * .98 + k * s * .56, y - s * .05, win, s * .05)
    for k in (-1, -.6, .6, 1): c.e(x + s * k, y + s * .55, s * .17, col)
def signs(A):
    c = C(1024, 150, RED); c.grad('#c42a20', '#8f1813'); c.r(8, 8, 1016, 142, None, 10, YEL, 4); c.t(260, 70, 'चाय', '#fff3d6', z=86, w=800); c.t(520, 70, 'TEA STALL', '#fff3d6', z=80, w=800, maxw=340); c.t(784, 68, 'தேநீர்', '#fff3d6', 'tam', 50, 700, maxw=180); cupicon(c, 88, 82, 34, '#fff3d6', YEL); cupicon(c, 936, 82, 34, '#fff3d6', YEL); c.t(512, 126, 'GARAM CHAI  ·  NASHTA  ·  PLATFORM KA SWAD', YEL, 'popm', 17); A['s_tea'] = c.done(.5)
    c = C(1024, 140, CRM); c.r(8, 8, 1016, 132, None, 4, '#5a1d10', 5); c.t(512, 60, 'पुस्तक भंडार   BOOK STALL', '#6d1c12', 'rozha', 70, maxw=690); c.t(512, 114, 'MAGAZINES · NEWSPAPERS · NOVELS · CHILDREN · MAPS', '#33251a', 'popm', 18); trainicon(c, 80, 70, 34, '#6d1c12', CRM); trainicon(c, 944, 70, 34, '#6d1c12', CRM); A['s_book'] = c.done(.7)
    c = C(1024, 140, GRN); c.grad('#1f8a4d', '#0e4a28'); c.t(420, 66, 'जलपान  SNACKS & COLD DRINKS', '#ffffff', z=64, w=800, maxw=760); c.t(420, 118, 'BISCUIT · NAMKEEN · JUICE · PANI', '#ffe08a', 'popm', 19); c.r(824, 14, 1010, 126, '#ffd34d', 16); c.t(917, 54, 'ताज़ा', '#a11c12', z=46, w=800); c.t(917, 98, 'FRESH DAILY', '#a11c12', 'popb', 18); A['s_snack'] = c.done(.45)
    c = C(900, 170, '#f7b21c'); c.grad('#ffc12e', '#ef8f13'); c.r(8, 8, 892, 162, None, 12, '#8d140f', 5); c.t(330, 88, 'गरम वडा पाव', '#a31510', z=108, w=800, maxw=560, st=2, sc='#fff2cc'); c.r(640, 26, 868, 144, '#a31510', 14); c.t(754, 66, 'VADA PAV', '#fff', 'bebas', 60); c.t(754, 116, 'झणझणीत!', '#ffd34d', z=34); A['s_vada'] = c.done(.6)
    c = C(512, 128, '#0d5fae'); c.grad('#1277cf', '#0b4a8c'); c.t(300, 44, 'शुद्ध पेयजल', '#fff', z=52, w=800); c.t(300, 96, 'WATER ATM', '#bfe6ff', 'popb', 38); c.p([(70, 14), (104, 74), (36, 74)], '#e9f7ff'); c.e(70, 80, 35, '#e9f7ff'); c.e(58, 86, 10, '#7cc4f0'); A['s_water'] = c.done(.35)
    c = C(420, 150, '#0f2f5c'); c.r(6, 6, 414, 144, None, 6, '#e8e2d0', 3); c.t(210, 50, 'स्टेशन प्रबंधक', '#fff', z=52, w=700); c.t(210, 108, 'STATION MANAGER', '#ffd766', 'popb', 34, maxw=390); A['s_sm'] = c.done(.5)
    c = C(640, 96, '#0f2f5c'); c.t(320, 50, 'टिकट काउंटर   TICKETS', '#fff', z=52, w=700, maxw=600); A['s_ticket'] = c.done(.45)
    c = C(400, 130, '#e8a013'); c.grad('#ffc02b', '#e59a0d'); c.t(230, 42, 'मोबाइल चार्जिंग', '#141414', z=38, w=800, maxw=310); c.t(230, 90, 'CHARGING POINT', '#141414', 'popb', 28, maxw=310); c.p([(42, 14), (20, 70), (40, 70), (30, 116), (68, 54), (46, 54), (60, 14)], '#141414'); A['s_charge'] = c.done(.5)
    c = C(360, 500, '#14231c'); c.r(6, 6, 354, 494, None, 6, '#b58a4a', 6); c.t(180, 44, 'दर सूची · RATES', '#ffd766', z=34, w=700); c.l([(24, 72), (336, 72)], '#ffd766', 2)
    for i, (n, p) in enumerate([('चाय  Tea 150 ml', '5'), ('Tea, tea bag', '10'), ('कॉफ़ी  Coffee', '10'), ('समोसा  Samosa', '15'), ('वडा  Vada (2)', '20'), ('ब्रेड पकोड़ा', '20'), ('Bun Maska', '20'), ('बिस्कुट  Biscuit', '10'), ('Janata Khana', '15'), ('पानी  Water 1 L', '15')]): c.t(26, 104 + i * 38, n, '#eef0e6', z=23, w=500, a='lm'); c.t(334, 104 + i * 38, '₹' + p, '#ffd766', z=24, w=700, a='rm')
    c.t(180, 478, 'कृपया बिल अवश्य लें  ·  PLEASE TAKE A BILL', '#9fb3a5', z=13, w=500); A['menu'] = c.done(.35)
    c = C(240, 300, '#ffffff'); c.r(0, 0, 240, 50, '#0d5fae'); c.t(120, 28, 'दर · RATES', '#fff', z=28); c.t(152, 68, 'REFILL', '#345', 'popb', 13, a='rm'); c.t(228, 68, 'BOTTLE', '#345', 'popb', 13, a='rm')
    for i, (n, p, q) in enumerate([('300 ml', '1', '2'), ('500 ml', '3', '5'), ('1 L', '5', '8'), ('2 L', '8', '12'), ('5 L', '20', '25')]): y = 98 + i * 36; c.r(8, y - 16, 232, y + 16, '#e6f2fb' if i % 2 == 0 else '#fff', 4); c.t(16, y, n, '#123', 'popb', 19, a='lm'); c.t(150, y, '₹' + p, '#0d5fae', z=22, a='rm'); c.t(226, y, '₹' + q, '#0d5fae', z=22, a='rm')
    c.t(120, 284, 'RO + UV', '#789', 'popb', 14); A['w_rates'] = c.done(.3)
    c = C(420, 420, '#0e66b8'); c.grad('#1a86dc', '#0a3f7c')
    for k in range(9): y = 210 + k * 26; c.l([(x, y + 9 * math.sin(x * .03 + k * .8)) for x in range(-5, 430, 6)], ['#2f9ff0', '#62bdf7', '#1776c8'][k % 3], 7 - k * .5)
    for k in range(26): c.e(R.uniform(10, 410), R.uniform(20, 400), R.uniform(3, 14), None, ol='#a7dcff', ow=1.6)
    c.p([(210, 40), (278, 170), (142, 170)], '#f0faff'); c.e(210, 184, 70, '#f0faff'); c.e(184, 200, 20, '#a7dcff'); A['w_side'] = c.done(.3)
    for k, (t, s2, bg, fg) in {'led_t1': ('काउंटर 1  UNRESERVED', '', '#0a0503', '#ff5a1f'), 'led_t2': ('काउंटर 2  CURRENT BKG', '', '#0a0503', '#ff5a1f'), 'led_w': ('1 L   ₹5', '', '#04110a', '#4dff9a')}.items():
        c = C(256, 48, bg); c.t(128, 27, t, fg, 'baloo', 30, 700, maxw=240); im = np.asarray(c.done()).astype(float); g = ((np.arange(48)[:, None] % 3 != 2) & (np.arange(256)[None] % 3 != 2)).astype(float) * .4 + .6; A[k] = Image.fromarray((im * g[..., None]).astype(np.uint8))
    for k, bg, ti, ln in [('n1', '#fdf6d8', 'NOTICE  सूचना', 9), ('n2', '#ffffff', 'TIME TABLE  समय सारणी', 14), ('n3', '#f6d7d2', 'SAFETY FIRST', 7)]:
        c = C(150, 200, bg); c.r(0, 0, 150, 30, '#8d140f' if k != 'n2' else BLU); c.t(75, 16, ti, '#fff', z=15, maxw=140)
        for i in range(ln): y = 46 + i * 148 / ln; c.r(10, y, 10 + R.uniform(60, 90), y + 3, '#556'); c.r(108, y, 140, y + 3, '#889')
        A[k] = c.done(.5)
    c = C(150, 190, '#ffffff'); c.r(0, 0, 150, 36, '#4a2a86'); c.t(75, 20, 'SCAN · PAY', '#fff', 'popb', 18)
    for i in range(21):
        for j in range(21):
            if R.random() < .5: c.r(24 + i * 4.9, 46 + j * 4.9, 28.9 + i * 4.9, 50.9 + j * 4.9, '#111')
    for x, y in ((24, 46), (93, 46), (24, 115)): c.r(x, y, x + 34, y + 34, '#111'); c.r(x + 5, y + 5, x + 29, y + 29, '#fff'); c.r(x + 11, y + 11, x + 23, y + 23, '#111')
    c.t(75, 170, 'UPI ACCEPTED HERE', '#333', 'popb', 11); A['qr'] = c.done()
    c = C(200, 260, '#f7efe0'); c.r(0, 0, 200, 120, '#e0761b'); c.e(100, 64, 44, '#ffd766'); c.e(100, 64, 32, '#f2a024')
    for i in range(12): q = i * math.pi / 6; c.l([(100 + 46 * math.cos(q), 64 + 46 * math.sin(q)), (100 + 57 * math.cos(q), 64 + 57 * math.sin(q))], '#ffd766', 4)
    c.t(100, 142, 'दिसंबर 2026', '#8d140f', z=20)
    for i in range(31): d = i + 2; c.t(26 + d % 7 * 25, 168 + d // 7 * 17, str(i + 1), '#b3231d' if d % 7 == 0 else '#222', 'popm', 11)
    A['calendar'] = c.done(.2)
def packets(A):
    P = [('MIRCHO', 'चटपटा मिर्ची', '#d3261c', '#ffb01f', 'chips'), ('ALOO BOL', 'नमक पारे', '#f0b414', '#c62218', 'chips'), ('TIKKO', 'pudina punch', '#1f8f43', '#d8f06a', 'chips'), ('GOL GAPSHAP', 'masala rings', '#5b2a8c', '#ff9d2e', 'ring'), ('SEVJI', 'रतलामी सेव', '#e0691a', '#ffe27a', 'sev'), ('CHANA DOST', 'भुना चना', '#7a4a1e', '#f5d28a', 'nut'),
         ('GOLU GOLD', 'ग्लूकोज़ बिस्कुट', '#f3cf3c', '#b3231d', 'bis'), ('CHOCO MITRA', 'cream biscuit', '#3d1d10', '#f7d9a0', 'bis'), ('NARIYAL TIP', 'नारियल बिस्कुट', '#1273b5', '#ffffff', 'bis'), ('KHATTA AAM', 'mango candy', '#ff9c1a', '#1d7a34', 'ring'), ('MOONG MAST', 'मूंग दाल', '#c9b22c', '#205c2e', 'nut'), ('PHULLAK', 'popcorn', '#e8e3d6', '#c1271d', 'nut')]
    for i, (n, h, a, b, k) in enumerate(P):
        c = C(126, 172, a); c.grad(a, '#%02x%02x%02x' % tuple(int(int(a[j:j + 2], 16) * .62) for j in (1, 3, 5)))
        for q in range(16): t = q * math.pi / 8; c.p([(63, 104), (63 + 130 * math.cos(t), 104 + 130 * math.sin(t)), (63 + 130 * math.cos(t + .16), 104 + 130 * math.sin(t + .16))], tuple(min(255, int(int(a[j:j + 2], 16) * 1.12)) for j in (1, 3, 5)))
        c.r(0, 0, 126, 9, '#d9d9d9'); c.r(0, 163, 126, 172, '#d9d9d9')
        for x in range(0, 126, 3): c.l([(x, 0), (x, 9)], '#9a9a9a', .8); c.l([(x, 163), (x, 172)], '#9a9a9a', .8)
        c.e(63, 112, 42, b, 34)
        for q in range(11):
            x, y = 63 + R.uniform(-28, 28), 116 + R.uniform(-18, 20)
            if k == 'chips': c.e(x, y, 15, '#f4c65a', 10, '#b8791f', 1)
            elif k == 'ring': c.e(x, y, 10, None, ol='#e8892c', ow=4)
            elif k == 'sev': c.l([(x - 14, y), (x, y + R.uniform(-9, 9)), (x + 14, y + 4)], '#f2b52b', 2.5)
            elif k == 'bis': c.r(x - 13, y - 9, x + 13, y + 9, '#d9a04e', 3, '#8c5a20', 1)
            else: c.e(x, y, 7, '#c98d42', 6, '#7d4d18', 1)
        c.r(6, 24, 120, 66, b, 10); c.t(63, 46, n, a if b not in ('#ffffff',) else a, 'popb', 26, maxw=106); c.t(63, 78, h, '#fff', z=16, w=700, maxw=112); c.e(16, 152, 5, '#fff'); c.e(16, 152, 3, '#1b8f3a'); c.t(110, 152, '₹10' if i % 3 else '₹5', '#fff', z=15, a='rm'); A[f'p{i}'] = c.done()
    for i, (n, a, b) in enumerate([('JHATPAT COLA', '#3a0f0c', '#ff4b2e'), ('NIMBU POP', '#157a3c', '#f4f06a'), ('SANTRA FIZZ', '#e8640f', '#ffffff'), ('NEELKUND  शुद्ध जल', '#1f7fc9', '#ffffff'), ('AAM RAS', '#f2a313', '#8d140f'), ('LASSI LAL', '#f4e8ee', '#b01e4e')]):
        c = C(250, 70, a); c.p([(0, 48), (250, 20), (250, 34), (0, 62)], b if i != 3 else '#0c4a8a'); c.t(125, 33, n, b, 'lob' if i != 3 else 'baloo', 34, maxw=220); c.t(125, 61, 'NET 250 ML' if i != 3 else 'PACKAGED DRINKING WATER 1 L', '#fff' if i != 5 else '#555', 'popm', 9); A[f'b{i}'] = c.done()
    for i, (n, bg) in enumerate([('GOLU GOLD', '#f3cf3c'), ('CHOCO MITRA', '#4a2413'), ('NARIYAL TIP', '#1273b5'), ('KESAR TOFFEE', '#d3651a'), ('CHAI PATTI', '#7d1a13'), ('MAACHIS', '#c2281c')]):
        c = C(160, 64, bg); c.r(5, 5, 155, 59, None, 5, '#fff5d8', 2); c.t(80, 28, n, '#fff5d8' if i else '#8d140f', 'popb', 24, maxw=140); c.t(80, 48, ['ग्लूकोज़', 'चॉकलेट', 'नारियल', 'टॉफ़ी', 'कड़क चाय', 'सुरक्षित'][i], '#fff5d8' if i else '#8d140f', z=14); A[f'x{i}'] = c.done()
def cards(A):
    for i, (n, p, c1) in enumerate((('संतरा', '₹80 kg', '#c2410c'), ('सेब', '₹160 kg', '#a31510'), ('अमरूद', '₹60 kg', '#2a6a24'))): c = C(100, 46, '#f6efd6'); c.r(2, 2, 98, 44, None, 3, c1, 2); c.t(50, 13, n, c1, z=15, w=800); c.t(50, 32, p, '#1a1a1a', z=19, w=800); A[f'pr{i}'] = c.done(.25)
def books(A):
    M = [('CRICKET ADDA', '#0b6e4f', '#ffd23f', 'bat'), ('फ़िल्मी रंग', '#b0174a', '#ffe9b8', 'star'), ('GYAN YATRA', '#17407a', '#fff', 'globe'), ('RASOI RANG', '#d9531e', '#fff4d0', 'pot'), ('बाल टोली', '#f4b41a', '#b3231d', 'kite'), ('VIGYAN KHOJ', '#1b1b3a', '#5be0ff', 'atom'), ('RAIL TIMES', '#7a1f1a', '#f6e7c1', 'train'), ('कथा नदी', '#2d5d50', '#f7d9a0', 'river'), ('GRAM VANI', '#5c7a1f', '#fff', 'sun'), ('AUTO PATRIKA', '#333', '#ff5a1f', 'car'), ('YOGA DIN', '#e8d9c0', '#6b3fa0', 'sun'), ('NAUKRI KHABAR', '#f5f5f0', '#b3231d', 'text')]
    for i, (n, bg, fg, k) in enumerate(M):
        c = C(126, 166, bg); c.grad(bg, '#%02x%02x%02x' % tuple(int(int(('#' + ''.join(q * 2 for q in bg[1:]) if len(bg) == 4 else bg)[j:j + 2], 16) * .6) for j in (1, 3, 5))); cx, cy = 63, 98
        if k == 'bat': c.e(cx + 20, cy + 6, 13, '#c22'); c.l([(cx + 11, cy), (cx + 28, cy + 13)], '#fff', 1.5); c.p([(30, 130), (42, 138), (74, 84), (64, 77)], '#e4bd7a'); c.l([(69, 80), (80, 62)], '#3a2212', 5)
        elif k == 'star':
            c.e(cx, cy, 42, '#ff6f91'); c.p([(cx + (38 if q % 2 == 0 else 16) * math.sin(q * math.pi / 5), cy - (38 if q % 2 == 0 else 16) * math.cos(q * math.pi / 5)) for q in range(10)], '#ffd23f')
        elif k == 'globe':
            c.e(cx, cy, 40, '#3fa3e0', ol='#fff', ow=2)
            for q in (12, 26): c.e(cx, cy, q, None, 40, '#dff', 1.5)
            c.l([(23, cy), (103, cy)], '#dff', 1.5)
        elif k == 'pot': c.e(cx, cy + 12, 40, '#7a2a12', 28); c.e(cx, cy - 6, 38, '#f2b632', 11); [c.e(cx + R.uniform(-26, 26), cy - 6 + R.uniform(-5, 5), 4, R.choice(['#c22', '#2a8a3a', '#fff'])) for _ in range(12)]
        elif k == 'kite': c.p([(cx, 58), (cx + 30, 96), (cx, 134), (cx - 30, 96)], '#e23b2e'); c.p([(cx, 58), (cx + 30, 96), (cx, 96)], '#2a8ad0'); c.l([(cx, 134), (cx + 12, 146), (cx - 6, 156)], '#fff', 2)
        elif k == 'atom': [c.l([(cx + 42 * math.cos(t) * math.cos(a) - 14 * math.sin(t) * math.sin(a), cy + 42 * math.cos(t) * math.sin(a) + 14 * math.sin(t) * math.cos(a)) for t in np.linspace(0, 6.3, 40)], fg, 2) for a in (0, 1.05, 2.1)]; c.e(cx, cy, 8, '#ff7a3c')
        elif k == 'train': c.p([(0, 150), (126, 150), (126, 120), (60, 104), (0, 128)], '#d8a24a'); trainicon(c, cx, 96, 28, '#c0392b', '#ffe'); c.e(100, 62, 11, '#ffd766')
        elif k == 'river': c.p([(0, 110), (40, 72), (80, 104), (126, 66), (126, 166), (0, 166)], '#6f9a5c'); c.p([(50, 104), (64, 104), (110, 166), (18, 166)], '#79b8d8')
        elif k == 'car': c.r(18, 92, 108, 122, '#d8d8d8', 8); c.p([(34, 92), (48, 72), (82, 72), (98, 92)], '#8ec7e8'); c.e(38, 122, 10, '#111'); c.e(90, 122, 10, '#111')
        elif k == 'sun': c.e(cx, cy, 24, '#ffce3a'); [c.l([(cx + 29 * math.cos(q * .52), cy + 29 * math.sin(q * .52)), (cx + 42 * math.cos(q * .52), cy + 42 * math.sin(q * .52))], '#ffce3a', 4) for q in range(12)]
        else: [c.r(8 + (q % 2) * 57, 60 + q // 2 * 14, 60 + (q % 2) * 57, 64 + q // 2 * 14, '#444') for q in range(14)]
        c.r(0, 0, 126, 38, fg if i % 3 == 0 else None); c.t(63, 21, n, bg if i % 3 == 0 else fg, 'baloo' if any(ord(z) > 2000 for z in n) else 'bebas', 34, maxw=116); c.t(63, 156, R.choice(['DEC 2026 · ₹40', 'वार्षिक अंक · ₹60', 'SPECIAL ISSUE · ₹50']), '#fff' if bg not in ('#e8d9c0', '#f5f5f0') else '#222', z=11); A[f'm{i}'] = c.done(.12)
    c = C(512, 150, '#222'); x = 0
    T = ['KATHA', 'नदी', 'MONSOON MAIL', 'SAFAR', 'पहाड़', 'NIGHT EXPRESS', 'ATLAS', 'किस्सा', 'LAST SIGNAL', 'CHAI PE', 'कविता', 'GUIDE 2027', 'TARA', 'DECCAN DAYS', 'PRATHAM', 'सफ़र', 'KHEL', 'MATHS']
    i = 0
    while x < 512:
        w = R.randint(16, 32); col = R.choice(['#8d1f1a', '#1d4d7a', '#e3c98b', '#2a5a3a', '#d9762b', '#3a2a55', '#efe9da', '#111d2e', '#b8912f', '#5e2333']); c.r(x, R.randint(0, 5), x + w - 1, 150, col); dk = col in ('#e3c98b', '#efe9da', '#b8912f'); t = Image.new('L', (130 * SS, w * SS), 0); ImageDraw.Draw(t).text((65 * SS, w * SS / 2), T[i % len(T)], fill=255, font=font('baloo', w * .62 * SS, 700), anchor='mm'); t = t.rotate(-90, expand=True); c.im.paste(Image.new('RGB', t.size, '#221' if dk else '#f6e6b4'), (int(x * SS), 12 * SS), t); c.r(x + 2, 8, x + w - 3, 10, '#d9b45a'); x += w; i += 1
    A['spines'] = c.done(.2)
def paper(A):
    c = C(400, 560, '#e9e2d0'); k = '#1c1b1a'; c.t(200, 36, 'The Window Seat', k, 'old', 46, maxw=370); c.l([(12, 64), (388, 64)], k, 1.5); c.t(200, 73, 'MADURAI · SOLAPUR · MUMBAI     FRIDAY 25 DECEMBER 2026     ₹5', k, 'oldr', 10.5); c.l([(12, 82), (388, 82)], k, .8)
    c.t(200, 106, 'Full moon follows night train', k, 'old', 29, maxw=370); c.t(200, 130, 'across the southern plain', k, 'old', 24)
    c.r(12, 146, 262, 296, '#8f8a7e'); c.e(205, 180, 16, '#efeadd'); c.p([(12, 250), (90, 226), (160, 244), (262, 220), (262, 296), (12, 296)], '#4f4b43'); trainicon(c, 120, 252, 24, '#2b2926', '#e6dcc0')
    def col(x, y0, y1, w=78):
        y = y0
        while y < y1:
            xx = x; end = x + w * (1 if R.random() > .12 else R.uniform(.3, .8))
            while xx < end: q = R.uniform(3, 12); c.r(xx, y, min(xx + q, end), y + 1.7, '#4a4843'); xx += q + 2
            y += 4.6
    c.t(328, 154, 'Chai prices', k, 'old', 19); c.t(328, 174, 'hold steady', k, 'old', 19)
    for x in (270, 332): col(x, 190, 296, 56)
    for x in (12, 107, 202, 297): col(x, 308 if x < 200 else 336, 430, 88)
    c.t(292, 320, 'Mango crop looks early', k, 'old', 18); c.l([(12, 438), (388, 438)], k, 1); c.t(105, 454, 'सर्दी की दस्तक', k, 'rozha', 24); c.t(296, 454, 'Cricket: draw at tea', k, 'old', 20)
    for x in (12, 107, 297): col(x, 474, 548, 88)
    c.r(202, 472, 290, 548, '#b9b2a2'); c.e(246, 510, 24, '#6a655b'); A['news'] = c.done(.25)
def skins(A):
    # tea: rich milky brown, bright thin edge, foam bubbles, a slight skin
    n = 380; y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; r = np.hypot(x, y); w = noise(n, n, 120); v = noise(n, n, 34); base = np.array([164, 96, 48.]); im = base[None, None] * (0.93 + .13 * w[..., None]) + np.array([26, 20, 14]) * (np.clip(v * 1.6 - .8, 0, 1))[..., None]
    e = np.clip((r - .86) / .12, 0, 1)[..., None]; im = im * (1 - e * .55) + np.array([216, 150, 82]) * e * .55; im = Image.fromarray(im.clip(0, 255).astype(np.uint8)).resize((n * 2, n * 2), Image.BICUBIC); d = ImageDraw.Draw(im, 'RGBA')
    for i in range(420):
        a = R.uniform(0, 6.283); q = (R.uniform(.87, .965) if R.random() < .72 else R.uniform(.1, .85)); 
        if q > .8 and math.sin(a * 2 + .7) + .5 * math.sin(a * 5) < -.35: continue
        s = R.choice([2, 2, 3, 3, 4, 6, 9]) * (1 if q > .8 else .7); X, Y = n + q * n * math.cos(a), n + q * n * math.sin(a); d.ellipse([X - s, Y - s, X + s, Y + s], fill=(222, 172, 116, 90), outline=(243, 212, 168, 210), width=1); d.ellipse([X - s * .5, Y - s * .6, X, Y - s * .1], fill=(255, 244, 220, 170))
    A['tea'] = im.resize((n, n), Image.LANCZOS)
    # clay wrap with throwing lines, soot and salt bloom
    W, H = 512, 220; ln = np.repeat(noise(8, H, 3, 3)[:, :1], W, 1); a = noise(W, H, 90); a = (a + a[:, ::-1]) / 2; g = NR.rand(H, W); L = .8 + .16 * ln + .16 * a + .09 * (g - .5); im = np.array([196, 101, 60.])[None, None] * L[..., None]; b = np.clip(a * 2.1 - 1.35, 0, 1)[..., None]; im = im * (1 - .5 * b) + np.array([92, 52, 40]) * .5 * b; p = (g > .994)[..., None]; im = np.where(p, im * .55, im); A['clay'] = Image.fromarray(im.clip(0, 255).astype(np.uint8))
    c = C(512, 180, '#f7f3ea')
    for q in range(4): cx = 64 + q * 128; c.r(cx - 58, 34, cx + 58, 146, '#b3231d', 0); 
    c.r(0, 34, 512, 146, '#b3231d'); 
    for q in range(16): cx = 16 + q * 32; c.p([(cx - 16, 146), (cx, 158), (cx + 16, 146)], '#b3231d'); c.p([(cx - 16, 34), (cx, 22), (cx + 16, 34)], '#b3231d'); c.e(cx, 140, 3, YEL); c.e(cx, 40, 3, YEL)
    for q in range(2): cx = 64 + q * 256; c.t(cx, 84, 'चाय', '#fff5dd', z=66, w=800); c.t(cx, 124, 'KHIDKI TEA CO.', YEL, 'popb', 15); trainicon(c, cx + 128, 92, 26, '#fff5dd', '#b3231d'); c.l([(cx + 80, 112), (cx + 176, 112)], YEL, 2)
    A['cup'] = c.done()
    c = C(256, 256, '#b58550'); im = np.asarray(c.done()).astype(float); im *= (.86 + .2 * noise(256, 256, 80) + .05 * NR.rand(256, 256) + .03 * np.sin(np.arange(256) * .9)[None])[..., None]; im[118:138] = im[118:138] * .3 + np.array([196, 160, 104]) * .75; c = C(256, 256, '#000'); c.im = Image.fromarray(im.clip(0, 255).astype(np.uint8)).resize((512, 512)); c.d = ImageDraw.Draw(c.im); c.t(64, 44, 'FRAGILE', '#5a2a16', 'bebas', 34); c.p([(196, 22), (224, 22), (213, 52), (207, 52)], '#5a2a16'); c.r(208, 50, 212, 72, '#5a2a16'); c.r(198, 72, 222, 76, '#5a2a16'); c.t(64, 220, 'MDU - LTT', '#3a2a1a', 'popb', 24); c.t(190, 220, '14 / 22', '#3a2a1a', 'popb', 24); A['carton'] = c.done(.3)
    c = C(150, 100, '#fbf7ea'); c.r(0, 0, 150, 22, '#b3231d'); c.t(75, 12, 'पार्सल  PARCEL', '#fff', z=15); c.t(10, 38, 'FROM', '#555', 'popm', 9, a='lm'); c.t(44, 38, 'MADURAI JN', '#111', 'popb', 13, a='lm'); c.t(10, 56, 'TO', '#555', 'popm', 9, a='lm'); c.t(44, 56, 'MUMBAI LTT', '#111', 'popb', 13, a='lm'); [c.l([(12 + i * 3.1, 70), (12 + i * 3.1, 94)], '#111', R.choice([.6, 1.2, 1.9])) for i in range(40)]; A['tag'] = c.done(.3)
    def skin(name, col, dark, sc, k, s=96, spots=0):
        v = noise(s, s, sc)[..., None]; v2 = NR.rand(s, s, 1); im = np.array(col, float) * (1 - k * v) + np.array(dark, float) * k * v; im *= .93 + .12 * v2; im = Image.fromarray(im.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for _ in range(spots): q, w_ = R.uniform(0, s), R.uniform(0, s); d.ellipse([q, w_, q + 2, w_ + 2], fill=tuple(int(z * .8) for z in dark))
        A[name] = im
    skin('f_vada', (206, 134, 42), (110, 54, 14), 26, .95, spots=40); skin('f_samosa', (214, 158, 86), (142, 82, 32), 40, .8, spots=30); skin('f_orange', (238, 130, 22), (205, 92, 10), 50, .6, spots=60); skin('f_apple', (176, 26, 26), (214, 150, 60), 60, .55, spots=40); skin('f_guava', (150, 178, 66), (190, 196, 110), 50, .7, spots=25); skin('f_banana', (236, 192, 46), (170, 140, 40), 60, .4, spots=22); skin('f_pome', (166, 36, 44), (206, 140, 84), 60, .6, spots=20); skin('f_papaya', (222, 150, 40), (92, 128, 46), 70, .9); skin('f_biscuit', (214, 158, 82), (166, 104, 44), 30, .5, spots=30); skin('f_oil', (150, 88, 14), (214, 150, 40), 40, .7); skin('f_green', (58, 118, 40), (110, 150, 50), 30, .7); skin('jute', (166, 134, 88), (112, 84, 50), 14, .8); skin('cloth_w', (214, 204, 184), (156, 142, 116), 40, .7)
    # bread: golden top fading to pale sides (v)
    s = 96; t = np.linspace(0, 1, s)[:, None, None]; m = np.clip((.62 - t) * 3.2, 0, 1); im = (np.array([184, 106, 40.]) * m + np.array([238, 214, 168.]) * (1 - m)) * (.9 + .14 * noise(s, s, 30)[..., None]); A['f_pav'] = Image.fromarray(np.broadcast_to(im, (s, s, 3)).clip(0, 255).astype(np.uint8))
SW = dict(white='#e6e3da', black='#17171a', red='#b0201a', yellow='#eeb02a', blue='#1b5aa6', green='#1d7a3c', orange='#e06a16', pink='#d84d84', brown='#4c2a16', cream='#ecdcb8', grey='#7f8186', dgrey='#3a3c40', tan='#b98a54', milk='#efe2cc', tea='#9c5a2c', teal='#1c8c8c', maroon='#6d1616', purple='#5a2d82', lime='#a6c93a', gold='#c99a38', chutney_g='#4f7a26', chutney_r='#8f2412', leaf='#2f6a2a', rope='#b79a64', skyblue='#6fb4e0', marigold='#f08c12', rubber='#1e1d1c', garlic='#c2532a')
def build():
    A = {}; signs(A); packets(A); cards(A); books(A); paper(A); skins(A)
    for k, v in SW.items():
        im = np.asarray(Image.new('RGB', (24, 24), v)).astype(float); A['sw_' + k] = Image.fromarray(im.astype(np.uint8))
    P = 4; at = Image.new('RGB', (N, N), '#777'); x = y = sh = 0; rect = {}
    for k, im in sorted(A.items(), key=lambda q: (-q[1].size[1], -q[1].size[0])):
        w, h = im.size
        if x + w + 2 * P > N: x = 0; y += sh; sh = 0
        assert y + h + 2 * P <= N, f'atlas full at {k}'
        at.paste(Image.fromarray(np.pad(np.asarray(im.convert('RGB')), ((P, P), (P, P), (0, 0)), 'edge')), (x, y)); rect[k] = ((x + P + .5) / N, 1 - (y + P + h - .5) / N, (x + P + w - .5) / N, 1 - (y + P + .5) / N); x += w + 2 * P; sh = max(sh, h + 2 * P)
    p = f'{OUTD}/stalls_atlas.png'; at.save(p); json.dump(rect, open(f'{OUTD}/stalls_atlas.json', 'w')); print('ATLAS used', y + sh, 'of', N); return p, rect
if __name__ == '__main__': build()
