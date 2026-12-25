"""Vehicles for props_life. Invented models with believable Indian proportions; no real brands."""
from props_life_lib import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
V3 = lambda *a: np.array(a, float); pi = math.pi
def B(size, at, c, bev=.008, rot=(0, 0, 0), seg=2): return paint(box('b', size, at, None, bev, seg, rot), c)
def C(r, h, at, c, axis='Z', seg=24, r2=None, bev=.004): return paint(cyl('c', r, h, at, None, seg, axis, r2, bev), c)
def T(pts, r, c, seg=8, closed=False): return paint(tube('t', [tuple(p) for p in pts], r, seg=seg, closed=closed), c)
def curve(pts, n=8): return spline(pts, n)
def sph(r, at, c, seg=16, sc=(1, 1, 1)): o = lathe('s', [(r * math.sin(t), -r * math.cos(t)) for t in np.linspace(0, pi, 9 if r > .04 else 6)], c, at, seg); o.scale = sc; return o
def bolts(pts, r, c, axis='Y', h=.012): return [C(r, h, p, c, axis, 6, bev=0) for p in pts]
def mir(objs):
    """Mirror copies across y=0."""
    out = []
    for o in objs:
        o = apply(o); n = dup(o, linked=False); n.scale = (1, -1, 1); n = apply(n); bm = bmesh.new(); bm.from_mesh(n.data); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(n.data); bm.free(); out += [o, n]
    return out
def shift(objs, at=(0, 0, 0), rot=(0, 0, 0)):
    M = Matrix.Translation(Vector(at)) @ Euler(rot).to_matrix().to_4x4(); out = []
    for o in objs: o = apply(o); o.matrix_world = M; out.append(o)
    return out
glass = lambda: mat('GLASS_life', (.35, .42, .42), .05, 0, alpha=.28); head_e = lambda: mat('EMIT_life_head', (.9, .88, .8), .2, emit=(1, .86, .62), emit_strength=6); tail_e = lambda: mat('EMIT_life_tail', (.45, .02, .015), .25, emit=(1, .05, .02), emit_strength=2.2); tube_e = lambda: mat('EMIT_life_tube', (.9, .92, .9), .3, emit=(.85, .95, 1), emit_strength=3)
def setm(o, m): o.data.materials.clear(); o.data.materials.append(m); (o.data.uv_layers.get('UVMap') or o.data.uv_layers.new(name='UVMap')); return o
def lampx(r, at, d=1, kind='head', sq=None):
    """Round (or sq=(w,h)) lamp facing d along X with bezel and dished lens."""
    O = []; x, y, z = at
    if sq: O += [B((.05, sq[0] + .03, sq[1] + .03), at, col('#8f9190', .3, .9), .01), setm(box('l', (.02, *sq), (x + d * .022, y, z), None, .008, 2), head_e() if kind == 'head' else tail_e())]
    else:
        rg = [(0, -.05), (r * .8, -.045), (r * 1.12, -.02), (r * 1.16, .004), (r * 1.1, .014), (r * 1.0, .008)]; O.append(lathe('bz', rg, col('#b4b5b2', .18, 1), at, 28)); O[-1].rotation_euler = (0, d * pi / 2, 0); l = lathe('ln', [(r, .006), (r * .75, .018), (r * .4, .025), (0, .028)], 0, at, 24); l.rotation_euler = (0, d * pi / 2, 0); O.append(setm(l, head_e() if kind == 'head' else tail_e()))
    return O
# ---------------------------------------------------------------- wheels
RUB = lambda: col('#1b1a19', .85)
def wheel(R, w, at, rim='#8d8e8c', rr=.6, style='disc', lugs=0, side=1, seg=38, nuts=6, dish=.25, hubc=None, tread=True):
    """Axle along Y; `side` = outer face direction."""
    h = w / 2; r1 = R * rr; O = []; prof = [(r1 * .97, -h * .74), (r1 * 1.04, -h * .92), (R * (.55 + rr * .45), -h), (R * .93, -h * .96), (R * .985, -h * .78), (R, -h * .5), (R, -h * .18), (R * .985, -h * .16), (R * .985, h * -.04), (R, 0), (R, h * .18), (R * .985, h * .2), (R * .985, h * .3), (R, h * .5), (R * .985, h * .78), (R * .93, h * .96), (R * (.55 + rr * .45), h), (r1 * 1.04, h * .92), (r1 * .97, h * .74)]; O.append(lathe('ty', prof, RUB(), (0, 0, 0), seg, 'Y'))
    if tread:
        for i in range(seg):
            a = i / seg * 2 * pi
            for q in (-1, 1): O.append(B((R * .026, w * .20, R * .10), (R * .987 * math.cos(a), q * h * .82, R * .987 * math.sin(a)), RUB(), 0, (0, -a, 0)))
    for i in range(lugs):
        a = i / lugs * 2 * pi
        for q in (-1, 1): aa = a + q * pi / lugs * .5; O.append(B((R * .055, w * .54, R * .055), (R * 1.0 * math.cos(aa), q * h * .46, R * 1.0 * math.sin(aa)), RUB(), .006, (q * .0, -aa, 0), 1)); O[-1].rotation_euler = (Matrix.Rotation(-aa, 3, 'Y') @ Matrix.Rotation(q * .62, 3, 'X')).to_euler()
    cr = col(rim, .4, .6); 
    if style == 'disc':
        s = -side; d = h * dish; pr = [(r1, -h * .74), (r1 * .95, -h * .70), (r1 * .93, -h * .2), (r1 * .90, h * .1 - d * .3), (r1 * .72, h * .15), (r1 * .60, h * .32), (r1 * .36, h * .38), (r1 * .33, h * .62), (r1 * .24, h * .70), (0, h * .72)]; q = lathe('ri', [(a, b * s) for a, b in pr], cr, (0, 0, 0), 28, 'Y'); O.append(q); O.append(lathe('rl', [(r1 * .93, h * .55 * s), (r1 * .97, h * .82 * s), (r1 * 1.03, h * .86 * s), (r1 * 1.05, h * .80 * s)], cr, (0, 0, 0), 36, 'Y')); yy = side * (h * .34 + .006)
        for i in range(nuts): a = i / nuts * 2 * pi; O.append(C(r1 * .055, .02, (r1 * .5 * math.cos(a), yy, r1 * .5 * math.sin(a)), col('#5e5b56', .5, .8), 'Y', 6, bev=0))
        for i in range(10): a = (i + .5) / 10 * 2 * pi; O.append(C(r1 * .06, .006, (r1 * .8 * math.cos(a), side * h * .135, r1 * .8 * math.sin(a)), col('#100f0e', .9), 'Y', 10, bev=0))
        O.append(lathe('bk', [(0, h * .4 * -s * -1 * -1), (r1 * .9, h * .4 * -s * -1 * -1)], col('#141312', .9, 0., .3), (0, 0, 0), 20, 'Y'))
    elif style == 'spoke':
        O.append(lathe('ri', [(r1 * 1.0, -h * .7), (r1 * .955, -h * .6), (r1 * .94, 0), (r1 * .955, h * .6), (r1 * 1.0, h * .7)], col('#a9aaa7', .22, 1), (0, 0, 0), 40, 'Y')); hr = hubc or .05; O.append(lathe('hb', [(0, -h * 1.2), (.012, -h * 1.2), (hr * .6, -h * .8), (hr, -h * .7), (hr, h * .7), (hr * .6, h * .8), (.012, h * 1.2), (0, h * 1.2)], col('#77777a', .4, .9), (0, 0, 0), 24, 'Y')); n = 32
        for i in range(n): a = i / n * 2 * pi; q = 1 if i % 2 else -1; b = a + q * (.35 if i % 4 < 2 else -.35); O.append(T([(hr * .9 * math.cos(b), q * h * .6, hr * .9 * math.sin(b)), (r1 * .95 * math.cos(a), 0, r1 * .95 * math.sin(a))], .0014 if R > .31 and w < .05 else .0022, col('#a9aaa7', .25, 1), 4))
    else:
        O.append(lathe('ri', [(r1, -h * .8), (r1 * .93, -h * .7), (r1 * .9, 0), (r1 * .93, h * .7), (r1, h * .8)], cr, (0, 0, 0), 36, 'Y')); O.append(lathe('hb', [(0, h * .3), (r1 * .26, h * .3), (r1 * .28, -h * .4), (0, -h * .4)] if side < 0 else [(0, -h * .3), (r1 * .26, -h * .3), (r1 * .28, h * .4), (0, h * .4)], cr, (0, 0, 0), 20, 'Y')); n = style if isinstance(style, int) else 5
        for i in range(n): a = i / n * 2 * pi; O.append(B((r1 * .72, w * .16, r1 * .24), (r1 * .58 * math.cos(a), side * h * .42, r1 * .58 * math.sin(a)), cr, .008, (0, -a, 0)))
        O.append(lathe('dr', [(0, 0), (r1 * .7, 0), (r1 * .7, .02), (0, .02)], col('#4a4744', .5, .8), (0, 0, 0), 24, 'Y'))
    o = join(O, 'wheel'); o.location = at; return o
# ---------------------------------------------------------------- stacked rounded-rectangle shells (cabs, bus body, greenhouse)
def outline(x0, x1, hw, r, xs, ys, nc=5):
    """Closed plan outline, counter-clockwise from front centre; xs, ys = break points as fractions 0..1 along straight parts."""
    P = []; r = min(r, hw * .98, (x1 - x0) * .49)
    for f in ys: P.append((x1, -hw + r + (2 * hw - 2 * r) * f))
    P += [(x1 - r + r * math.cos(a), hw - r + r * math.sin(a)) for a in np.linspace(0, pi / 2, nc + 2)[1:-1]]
    for f in xs[::-1]: P.append((x0 + r + (x1 - x0 - 2 * r) * f, hw))
    P += [(x0 + r + r * math.cos(a), hw - r + r * math.sin(a)) for a in np.linspace(pi / 2, pi, nc + 2)[1:-1]]
    for f in ys[::-1]: P.append((x0, -hw + r + (2 * hw - 2 * r) * f))
    P += [(x0 + r + r * math.cos(a), -hw + r + r * math.sin(a)) for a in np.linspace(pi, 1.5 * pi, nc + 2)[1:-1]]
    for f in xs: P.append((x0 + r + (x1 - x0 - 2 * r) * f, -hw))
    P += [(x1 - r + r * math.cos(a), -hw + r + r * math.sin(a)) for a in np.linspace(1.5 * pi, 2 * pi, nc + 2)[1:-1]]
    return P
def tower(name, levels, xs, ys, cfn, holes, cap=True, nc=5, rim='#161514', inset=.022, depth=-.014, crown=None):
    """levels: (z, x0, x1, hw, r). cfn(x,y,z)->palette colour. holes: list of (test(x,y,z,nx,ny), 'glass'|'open')"""
    R = [[(*p, z) for p in outline(x0, x1, hw, r, xs, ys, nc)] for z, x0, x1, hw, r in levels]; nu = len(R[0]); V = [p for q in R for p in q]; F = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(len(R) - 1) for i in range(nu)]
    if cap:
        zc, x0, x1, hw, r = levels[-1]; b = (len(R) - 1) * nu; k0 = len(V)
        for s in (.72, .4): V += [((p[0] - (x0 + x1) / 2) * s + (x0 + x1) / 2, p[1] * s, zc + (crown or .02) * (1 - s * s)) for p in R[-1]]
        for q, w in ((b, k0), (k0, k0 + nu)): F += [(q + i, q + (i + 1) % nu, w + (i + 1) % nu, w + i) for i in range(nu)]
        V.append(((x0 + x1) / 2, 0, zc + (crown or .02))); F += [(k0 + nu + i, k0 + nu + (i + 1) % nu, len(V) - 1) for i in range(nu)]
    o = obj(name, V, F, None, True); paint(o, 0); o.data.materials.append(glass()); recalc(o); bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv.verify(); lay = bm.faces.layers.int.new('c')
    for f in bm.faces: c = f.calc_center_median(); f[lay] = cfn(*c)
    rm = col(rim, .6); dele = []
    for test, kind in holes:
        S_ = [f for f in bm.faces if f[lay] >= 0 and test(*f.calc_center_median(), f.normal.x, f.normal.y)]
        if not S_: continue
        r = bmesh.ops.inset_region(bm, faces=S_, thickness=inset, depth=0, use_even_offset=True, use_boundary=True)['faces']
        for f in r: f[lay] = rm
        r = bmesh.ops.inset_region(bm, faces=S_, thickness=.004, depth=depth, use_even_offset=True, use_boundary=True)['faces']
        for f in r: f[lay] = rm; f.smooth = False
        for f in S_:
            if kind == 'glass': f[lay] = -1; f.material_index = 1
            else: dele.append(f)
    bmesh.ops.delete(bm, geom=dele, context='FACES')
    for f in bm.faces:
        k = max(f[lay], 0)
        for l in f.loops: l[uv].uv = ((k % COLS + .5) / COLS, k // COLS)
    bm.to_mesh(o.data); bm.free(); smooth_angle(o, 40); return o
# ---------------------------------------------------------------- painted art atlas
ART = {}; F_ = '/usr/share/fonts/truetype/'; fnt = lambda n, s: ImageFont.truetype(F_ + n, s)
def art_atlas():
    if ART: return ART['mat']
    W = 1024; im = Image.new('RGB', (W, W), '#3a2a20'); d = ImageDraw.Draw(im); y = [0]; SB, SE, TA = 'freefont/FreeSansBold.ttf', 'dejavu/DejaVuSerif-Bold.ttf', 'freefont/FreeSerif.ttf'
    def put(k, x, y, w, h, bg): d.rectangle((x, y, x + w - 1, y + h - 1), fill=bg); ART[k] = (x / W, 1 - (y + h) / W, (x + w) / W, 1 - y / W); return x, y, w, h
    def txt(b, s, f, size, fill, dy=0, dx=0, sh='#1a1210', stroke=0):
        x, y, w, h = b; ft = fnt(f, size); l, t, r, bt = d.textbbox((0, 0), s, font=ft, stroke_width=stroke); px, py = x + (w - (r - l)) / 2 - l + dx, y + (h - (bt - t)) / 2 - t + dy
        if sh: d.text((px + 3, py + 3), s, font=ft, fill=sh, stroke_width=stroke)
        d.text((px, py), s, font=ft, fill=fill, stroke_width=stroke, stroke_fill=sh or fill)
    def flower(cx, cy, r, c1, c2, n=8):
        for i in range(n): a = i / n * 2 * pi; d.ellipse((cx + r * .62 * math.cos(a) - r * .36, cy + r * .62 * math.sin(a) - r * .36, cx + r * .62 * math.cos(a) + r * .36, cy + r * .62 * math.sin(a) + r * .36), fill=c1, outline='#f0dcae')
        d.ellipse((cx - r * .32, cy - r * .32, cx + r * .32, cy + r * .32), fill=c2, outline='#7a2a10')
    def leaf(cx, cy, a, L, c): p = [(cx + math.cos(a) * L * t - math.sin(a) * L * .24 * math.sin(pi * t) * s, cy + math.sin(a) * L * t + math.cos(a) * L * .24 * math.sin(pi * t) * s) for s, ts in ((1, np.linspace(0, 1, 9)), (-1, np.linspace(1, 0, 9))) for t in ts]; d.polygon(p, fill=c)
    def border(b, c1, c2, n=None):
        x, y, w, h = b; d.rectangle((x + 4, y + 4, x + w - 5, y + h - 5), outline=c1, width=5); n = n or w // 22
        for i in range(n): px = x + 12 + (w - 24) * (i + .5) / n; [d.polygon([(px - 6, py), (px, py - 6), (px + 6, py), (px, py + 6)], fill=c2) for py in (y + 17, y + h - 18)]
    def panel(k, x, y, w, h, bg, motif):
        b = put(k, x, y, w, h, bg); border(b, '#e8c24a', '#e9e0c6'); cx, cy = x + w / 2, y + h / 2
        if motif == 'flower':
            for s in (-1, 1):
                for a in (-.7, 0, .7): leaf(cx + s * 26, cy, (0 if s > 0 else pi) + a, 58, '#2f8a4d')
                flower(cx + s * 84, cy, 22, '#e88a2a', '#f3d24a', 7)
            flower(cx, cy, 44, '#d8324a', '#f3c63a')
        elif motif == 'peacock':
            for i in range(13): a = pi + (i + .5) / 13 * pi; px, py = cx + math.cos(a) * h * .40 * 1.4, cy + 26 + math.sin(a) * h * .56; d.line((cx, cy + 30, px, py), fill='#1f7a5a', width=6); d.ellipse((px - 10, py - 10, px + 10, py + 10), fill='#e0b63a'); d.ellipse((px - 6, py - 6, px + 6, py + 6), fill='#1c3f9c')
            d.ellipse((cx - 20, cy, cx + 20, cy + 46), fill='#1d4fae'); d.line((cx, cy + 8, cx + 3, cy - 26), fill='#1d4fae', width=11); d.ellipse((cx - 6, cy - 38, cx + 12, cy - 22), fill='#1d4fae'); d.polygon([(cx + 11, cy - 32), (cx + 22, cy - 28), (cx + 11, cy - 26)], fill='#e8c24a')
        elif motif == 'scene':
            d.rectangle((x + 12, y + 28, x + w - 13, cy + 8), fill='#e79a4e'); d.ellipse((cx - 22, cy - 26, cx + 22, cy + 18), fill='#f6d873'); d.polygon([(x + 12, cy + 8), (cx - 60, y + 40), (cx - 6, cy + 8)], fill='#6a5a8c'); d.polygon([(cx - 20, cy + 8), (cx + 60, y + 46), (x + w - 13, cy + 8)], fill='#54487a'); d.rectangle((x + 12, cy + 8, x + w - 13, y + h - 29), fill='#3f8a58'); d.polygon([(cx - 8, cy + 8), (cx + 8, cy + 8), (cx + 50, y + h - 29), (cx - 40, y + h - 29)], fill='#4f94c4')
            for px in (x + 34, x + w - 40): d.line((px, y + h - 30, px + 8, cy - 14), fill='#5a3a20', width=5); [leaf(px + 8, cy - 14, a, 30, '#1f6b34') for a in (-2.8, -2.2, -1.2, -.4, .2)]
    panel('p1', 0, 0, 256, 150, '#1f4f9c', 'flower'); panel('p2', 256, 0, 256, 150, '#8c1f2a', 'peacock'); panel('p3', 512, 0, 256, 150, '#1d6a4a', 'scene'); panel('p4', 768, 0, 256, 150, '#c96a1c', 'flower')
    b = put('crown', 0, 150, 640, 110, '#a81f22'); border(b, '#f0c94a', '#f2ead0', 26); txt(b, 'SRI VELAN TRANSPORT', SE, 40, '#f7e08a')
    b = put('horn', 0, 260, 700, 100, '#e3b32c'); txt(b, 'HORN  OK  PLEASE', SE, 58, '#a3161c', sh='#5a3a08'); b = put('stop', 700, 260, 160, 100, '#a3161c'); txt(b, 'STOP', SB, 54, '#f2ead0'); b = put('dip', 0, 360, 440, 60, '#1f4f9c'); txt(b, 'USE DIPPER AT NIGHT', SB, 32, '#f3e6b0')
    b = put('ta', 640, 150, 384, 110, '#1f4f9c'); border(b, '#f0c94a', '#f2ead0', 14); txt(b, 'முருகன் துணை', TA, 48, '#f6e6a0', stroke=1); b = put('plate_y', 440, 360, 220, 60, '#e2b020'); txt(b, 'TN 00 L 0420', SB, 32, '#141210', sh=None); b = put('plate_w', 660, 360, 220, 60, '#d9d6cc'); txt(b, 'TN 00 K 2210', SB, 32, '#141210', sh=None)
    b = put('dest', 0, 420, 560, 90, '#14130f'); txt(b, 'மதுரை  MADURAI', TA, 54, '#f2c33a', sh=None, stroke=1); b = put('sideb', 560, 420, 464, 90, '#e8e2d0'); txt(b, 'TRICHY · DINDIGUL · MADURAI', SB, 28, '#8c1f2a', sh=None)
    b = put('busname', 0, 510, 640, 90, '#c9c3b2'); txt(b, 'VAIGAI  TRAVELS', SE, 50, '#1b4f86', sh='#e8c24a'); b = put('auto', 640, 510, 384, 90, '#d59a12'); txt(b, 'SAFE RIDE · 3 SEATS', SB, 30, '#1a1713', sh=None)
    b = put('kisan', 0, 600, 420, 60, '#a8281d'); txt(b, 'VAYAL 45 DI', SB, 40, '#ece6d6', sh=None); b = put('eye', 880, 260, 144, 100, '#a81f22'); d.ellipse((900, 278, 1006, 344), fill='#efe8d6', outline='#111111', width=5); d.ellipse((932, 286, 976, 336), fill='#1d2a4a')
    b = put('grille', 420, 600, 220, 60, '#141312'); [d.line((424, 604 + i * 8, 636, 604 + i * 8), fill='#5d5f60', width=3) for i in range(7)]
    b = put('tarp', 0, 668, 1024, 356, '#5a5138'); 
    a = np.asarray(im, np.float32) / 255; g = np.random.RandomState(2); n = np.asarray(Image.fromarray((g.rand(128, 128) * 255).astype(np.uint8)).resize((W, W), Image.BICUBIC), np.float32)[..., None] / 255; f = np.asarray(Image.fromarray((g.rand(512, 512) * 255).astype(np.uint8)).resize((W, W), Image.BICUBIC), np.float32)[..., None] / 255; a = (a ** 2.2) * (.72 + .22 * n); k = np.clip((n * .5 + f * .6 - .72) * 5, 0, 1) * .55; a = a * (1 - k) + DUST * k; ART['mat'] = tex_mat('life_art', a[::-1], .5); return ART['mat']
def decal(key, c, w, h, face='+X', flip=False):
    """Painted panel centred at c, width w, height h, facing +X -X +Y -Y."""
    m = art_atlas(); x0, y0, x1, y1 = ART[key]; r = {'+X': V3(0, 1, 0), '-X': V3(0, -1, 0), '+Y': V3(-1, 0, 0), '-Y': V3(1, 0, 0)}[face]; c = V3(*c); up = V3(0, 0, 1); P = [c - r * w / 2 - up * h / 2, c + r * w / 2 - up * h / 2, c + r * w / 2 + up * h / 2, c - r * w / 2 + up * h / 2]; o = obj('decal', P, [(0, 1, 2, 3)]); setuv(o, [(x0 + .002, y0 + .002), (x1 - .002, y0 + .002), (x1 - .002, y1 - .002), (x0 + .002, y1 - .002)]); o.data.materials.append(m); return densify(o, .4)
def driver(at, shirt_c='#7f8a94', seat_z=0.):
    """Very simplified seated driver seen through glass."""
    x, y, z = at; f = S().add(chain([(0, 0, .02), (.0, 0, .25), (.02, 0, .46)], [.16, .155, .14], [.12, .12, .09]), .03).add(chain([(.02, .17, .46), (.02, -.17, .46)], .055), .05)
    for q in (1, -1): f.add(chain([(.02, q * .18, .46), (.16, q * .24, .24), (.40, q * .15, .33)], [.055, .045, .035]), .02).add(chain([(.02, q * .09, .03), (.44, q * .11, .06), (.50, q * .11, -.34)], [.085, .06, .045]), .03)
    h = S().add(ell((.035, 0, .68), (.09, .075, .11))).add(chain([(.02, 0, .50), (.03, 0, .6)], .05), .02).add(ell((.12, 0, .67), (.018, .013, .018)), .015); a = sculpt('drv', f, (-.2, -.32, -.4), (.6, .32, .6), .022, 900, col(shirt_c, .9)); repaint(a, col('#33302e', .9), lambda x, y, z: z < .10); repaint(a, col('#68432d', .55), lambda x, y, z: x > .22 and z > .2); b = sculpt('dh', h, (-.1, -.12, .45), (.18, .12, .82), .016, 500, col('#68432d', .55)); repaint(b, col('#14100e', .5), lambda x, y, z: z > .725 or (x < .0 and z > .62)); return shift([a, b], at)

# ---------------------------------------------------------------- auto rickshaw
def auto(mh=False):
    Y = col('#c98f10' if not mh else '#171718', .35); HD = col('#c4921c' if mh else '#1d1c1a', .75); K = col('#171615', .7); G = col('#58564f', .5, .7); O = []; R = .205
    O += [wheel(R, .10, (.98, 0, R), '#a9a79e', .52, side=1), *[wheel(R, .11, (-1.02, q * .53, R), '#a9a79e', .52, side=q) for q in (1, -1)]]
    th = np.linspace(-1.42, 1.42, 25); rows = []                                                            # front cowl
    for z, xf, w, dx in ((.40, 1.10, .20, .20), (.47, 1.14, .26, .27), (.58, 1.10, .37, .34), (.72, 1.02, .50, .38), (.84, .95, .585, .39), (.95, .90, .61, .37), (1.0, .88, .61, .36)): rows.append([(xf - dx * (1 - math.cos(t) ** .8 if math.cos(t) > 0 else 1), w * math.sin(t) / math.sin(1.42), z) for t in th])
    c = grid('cowl', np.array(rows), c=Y, thick=.012); O.append(c); O.append(T([(p[0] + .004, p[1] * 1.01, p[2]) for p in rows[-1]], .014, K)); O.append(T([(p[0] + .006, p[1] * 1.01, p[2]) for p in rows[3]], .006, col('#b9b9b6', .2, 1)))
    f = S().add(chain([(1.21, 0, .30), (1.13, 0, .42), (.98, 0, .445), (.80, 0, .38)], [.062, .075, .078, .06], [.02, .02, .02, .02])); O.append(sculpt('mud', f, (.7, -.1, .2), (1.3, .1, .5), .012, 700, Y)); O += [T([(.98, q * .075, R), (1.0, q * .07, .42), (.95, 0, .60)], .016, G) for q in (1, -1)]
    O += lampx(.075, (1.10, 0, .745)); O += [x for q in (1, -1) for x in (lampx(.032, (.985, q * .36, .80)))]
    for q in (1, -1): f = setm(box('ind', (.03, .06, .035), (1.0, q * .36, .70), None, .008), mat('life_amber', (.6, .22, .02), .25)); f.rotation_euler = (0, 0, q * .6); O.append(paint(f, col('#b5520c', .25)))
    O.append(decal('plate_y', (1.175, 0, .50), .26, .07)); O[-1].rotation_euler = (0, 0, 0)
    xs = (.88, .74); O += [T([(.66, q * .605, .98), (.56, q * .60, 1.30), (.50, q * .57, 1.56)], .019, K, 8) for q in (1, -1)]; O += [T([(.50, -.57, 1.56), (.515, 0, 1.585), (.50, .57, 1.56)], .019, K), T([(.66, -.605, .99), (.86, -.30, 1.0), (.90, 0, 1.0), (.86, .30, 1.0), (.66, .605, .99)], .016, K)]
    g = np.array([[(.905 - .02 - (.375) * t - (.22 * abs(s) ** 2.4) * (1 - t) - .012 * abs(s) ** 2 * t, s * (.595 - .035 * t), 1.0 + .565 * t) for s in np.linspace(-1, 1, 13)] for t in np.linspace(0, 1, 6)]); O.append(setm(grid('ws', g), glass())); O += [T([(.80, .16, 1.02), (.66, -.12, 1.30)], .005, K, 6), T([(.72, -.12, 1.17), (.60, -.22, 1.42)], .007, K, 6)]
    side = [(.72, .30), (-.42, .30), (-.52, .56), (-1.02, .62), (-1.30, .60), (-1.36, .75), (-1.33, 1.02), (-.60, 1.04), (-.50, .90), (-.42, .60), (.60, .56), (.72, .60)]
    for q in (1, -1): s = extrude('side', side, .035, None, 'Y'); s.location = (0, q * .615, 0); O.append(paint(bevel(s, .010, 2), Y)); O.append(T([(-.42, q * .637, .60), (.60, q * .637, .56)], .012, K)); O.append(B((.98, .02, .10), (.10, q * .628, .35), K, .005)); a = np.linspace(.12, pi - .12, 14); O.append(T([(-1.02 + .265 * math.cos(t), q * .64, R + .02 + .265 * math.sin(t)) for t in a], .013, K))
    O += [B((1.75, 1.2, .03), (-.12, 0, .325), K, .004), B((.05, 1.2, .48), (-1.335, 0, .80), Y, .02), B((.25, 1.16, .30), (-1.20, 0, .50), col('#2a2826', .8), .02), B((.06, 1.26, .07), (-1.385, 0, .47), K, .015)]
    O += [B((.03, .06, .40 / 9), (-1.362, y, .64), K, .003) for y in np.linspace(-.35, .35, 9)]; O += [x for q in (1, -1) for x in lampx(0, (-1.365, q * .50, .74), -1, 'tail', (.07, .13))]; O.append(decal('auto', (-1.364, 0, .90), .74, .14, '-X')); O.append(decal('plate_y', (-1.372, 0, .755), .26, .065, '-X'))
    seat = col('#4a1f1c', .55); O += [B((.44, 1.12, .13), (-.72, 0, .70), seat, .04, seg=3), B((.12, 1.12, .42), (-1.0, 0, .97), seat, .045, (0, -.2, 0), 3), B((.42, 1.10, .30), (-.74, 0, .48), K, .01), B((.30, .46, .10), (.10, 0, .74), seat, .035, seg=3), B((.05, .44, .24), (-.06, 0, .92), seat, .025, (0, -.1, 0)), B((.26, .40, .34), (.10, 0, .50), K, .01), B((.05, 1.1, .02), (-.25, 0, .98), G, .008), T([(-.25, -.58, .60), (-.25, -.56, 1.0), (-.25, .56, 1.0), (-.25, .58, .60)], .014, G)]
    O += [T([(.70, 0, .38), (.62, 0, .98)], .028, K, 10), T([(.56, -.30, 1.03), (.62, -.16, 1.04), (.64, 0, 1.0), (.62, .16, 1.04), (.56, .30, 1.03)], .013, G), *[C(.018, .11, (.54, q * .35, 1.03), K, 'Y') for q in (1, -1)], B((.10, .20, .12), (.70, 0, 1.0), K, .02), B((.09, .16, .20), (.40, .52, 1.10), col('#b9ad3a', .5), .01)]
    nx, ny = 31, 25; H = np.zeros((nx, ny, 3))                                                              # canvas hood on hoops
    for i in range(nx):
        t = i / (nx - 1); x = .52 - 1.82 * t; bk = max(0, (t - .86) / .14); top = 1.70 - .06 * (t - .45) ** 2 * 4 - .16 * bk ** 2; lo = 1.42 if t < .30 else 1.42 - .40 * min(1, (t - .30) / .16) ** .8; sag = .010 * math.sin(pi * ((t * 4) % 1))
        for j in range(ny): s = -1 + 2 * j / (ny - 1); a = s * pi / 2; ex = .42; sy = math.copysign(abs(math.sin(a)) ** ex, a); cz = max(0, math.cos(a)) ** .5; zz = lo + (top - lo) * cz; H[i, j] = (x + (.02 * bk), (.625 - .02 * cz) * sy * (1 - .05 * bk), zz - sag * (cz if cz > .5 else .3))
    h = grid('hood', H, c=HD, thick=.008); O.append(h); O += [T(H[i] * [1, 1.004, 1] + [0, 0, .004], .010, HD if i not in (0,) else K) for i in (0, 8, 15, 22)]
    bz = [H[-1][j] for j in range(ny)]; bc = grid('back', np.array([[(p[0] - .03 * (1 - t), p[1] * (1 + .0 * t), 1.02 + (p[2] - 1.02) * t) for p in bz] for t in np.linspace(0, 1, 6)]), c=HD, thick=.006); O.append(bc); O.append(setm(box('rw', (.012, .44, .16), (-1.31, 0, 1.36), None, .03, 3), glass())); O.append(T([(-1.318, y, z) for y, z in ((-.23, 1.27), (.23, 1.27), (.23, 1.45), (-.23, 1.45))], .009, K, closed=True))
    O += mir([T([(.63, .60, 1.12), (.70, .72, 1.18)], .007, K), B((.02, .07, .12), (.71, .75, 1.20), K, .012), setm(box('m', (.004, .058, .10), (.698, .75, 1.20), None, .002), glass())]); O += driver((.06, 0, .78), '#8a7a4c'); return O

# ---------------------------------------------------------------- bus
def bus():
    L0, L1, hw = -5.45, 5.45, 1.25; cr = col('#c7bfa8', .35); gr = col('#1c5f45', .35); st = col('#b3531c', .35); K = col('#161514', .7); G = col('#6a6862', .45, .7); r = .16; bay = [(-4.86 + i * 1.02, -4.86 + i * 1.02 + .92) for i in range(9)]; X = sorted({v for b in bay for v in b} | {4.45, 5.18}); xs = [(x - L0 - r) / (L1 - L0 - 2 * r) for x in X]; xs = [0] + [min(1, max(0, v)) for v in xs if .001 < v < .999] + [1]; ys = [0, .06, .30, .47, .53, .70, .94, 1]
    lv = [(.42, L0 + .03, L1 - .03, 1.21, r), (.50, L0, L1, hw, r), (.95, L0, L1, hw, r), (1.16, L0, L1, hw, r), (1.26, L0, L1, hw, r), (1.62, L0 + .01, L1 - .02, hw, r), (2.42, L0 + .05, L1 - .17, 1.235, r), (2.52, L0 + .06, L1 - .19, 1.23, r), (2.74, L0 + .08, L1 - .21, 1.20, .2), (2.86, L0 + .12, L1 - .25, 1.12, .22), (2.93, L0 + .2, L1 - .34, .98, .25)]
    def cf(x, y, z): return gr if z < .95 or (z > 2.52 and z < 2.74) else (st if 1.16 < z < 1.26 else (cr if z > 1.26 else gr if z < 1.16 and z > .95 and abs(x) > 9 else cr))
    H = [(lambda x, y, z, nx, ny, a=a, b=b: a < x < b and 1.62 < z < 2.42 and abs(ny) > .8, 'open') for a, b in bay]
    H = [(lambda x, y, z, nx, ny, a=a, b=b, q=q: a < x < b and 1.62 < z < 2.42 and ny * q > .8, 'open') for a, b in bay for q in (1, -1)] + [(lambda x, y, z, nx, ny, q=q: x > 5 and 1.62 < z < 2.42 and nx > .7 and y * q > .07, 'glass') for q in (1, -1)] + [(lambda x, y, z, nx, ny: x < -5 and 1.62 < z < 2.42 and nx < -.7 and abs(y) < .75, 'glass')] + [(lambda x, y, z, nx, ny: 4.45 < x < 5.18 and 1.62 < z < 2.42 and ny < -.8, 'glass'), (lambda x, y, z, nx, ny: 4.45 < x < 5.18 and .5 < z < 2.42 and ny > .8, 'open')]
    b = tower('bus', lv, xs, ys, cf, H, crown=.03, rim='#1d1c1a', inset=.026, depth=-.05); O = [densify(b, .5)]
    for a, c in bay:
        for q in (1, -1):
            y = q * 1.205; O += [T([(a + .02, y, z), (c - .02, y, z)], .007, G, 6) for z in (1.74, 1.86, 1.98)]; O.append(B((.03, .02, .78), ((a + c) / 2 + (.05 if q > 0 else -.1), y - q * .01, 2.03), G, .004)); O.append(B((c - a, .03, .10), ((a + c) / 2, y - q * .02, 2.36), col('#22443a', .6), .004))
    for i, x in enumerate(np.linspace(-5.1, 5.1, 21)): O += [B((.012, .006, .42), (x, q * 1.253, .73), gr, .002) for q in (1, -1) if min(abs(x - 3.0), abs(x + 2.6)) > .62]
    O += [T([(-5.3, q * 1.254, z), (4.4, q * 1.254, z)], .009, col('#a9a79f', .3, .9), 6) for q in (1, -1) for z in (.95, 1.26)]
    O.append(B((10.3, 2.36, .05), (-.05, 0, 1.0), col('#3b3936', .8), .004)); seatc = [col('#1f4a6a', .6), col('#6a2a22', .6)]
    for i, x in enumerate(np.arange(-4.6, 4.0, .86)):
        for yc, w in ((.62, .92), (-.70, .82)): O += [B((.42, w, .09), (x, yc, 1.42), seatc[i % 2], .03), B((.09, w, .58), (x - .24, yc, 1.72), seatc[i % 2], .03, (0, -.16, 0)), T([(x - .30, yc - w / 2 + .02, 1.05), (x - .28, yc - w / 2 + .02, 2.04), (x - .28, yc + w / 2 - .02, 2.04), (x - .30, yc + w / 2 - .02, 1.05)], .012, G, 6)]
    O += [T([(-4.9, y, 2.62), (4.6, y, 2.62)], .014, G, 6) for y in (.14, -.24)] + [setm(box('tl', (.62, .05, .04), (x, -.05, 2.80), None, .01), tube_e()) for x in (-3.4, -1.2, 1.0, 3.2)]
    for x in (3.0, -2.6):                                                                                   # wheels and arches
        for q in (1, -1):
            a = np.linspace(-.05, pi + .05, 26); ar = [(x + .60 * math.cos(t), .50 + .58 * max(0, math.sin(t)) - (.06 if t < 0 or t > pi else 0)) for t in a]; s = extrude('arch', [(x + .56, .40)] + ar[1:-1] + [(x - .56, .40)], .02, None, 'Y'); s.location = (0, q * 1.248, 0); O.append(paint(s, col('#0d0c0c', .95, 0., .12))); O.append(T([(p, q * 1.258, z) for p, z in ar], .022, K)); O.append(wheel(.50, .27, (x, q * 1.115, .50), '#a8a49a', .56, side=q, nuts=10, dish=.9 if x > 0 else -1.2))
    O += [B((9.6, 1.9, .16), (0, 0, .60), K, .02), B((.9, .5, .4), (-.6, -.95, .55), K, .04), B((1.1, .55, .42), (.6, .92, .54), K, .03)]
    f = [B((.14, 2.44, .24), (5.48, 0, .50), col('#8f8a7c', .5), .05, seg=3), B((.03, 1.05, .30), (5.452, 0, .88), K, .02), *[B((.02, 1.0, .022), (5.472, 0, .77 + i * .055), G, .004) for i in range(5)]]; O += f
    for q in (1, -1): O += lampx(.085, (5.452, q * .80, .88)) + lampx(.07, (5.452, q * 1.0, .88)) + [paint(box('i', (.02, .10, .06), (5.45, q * .93, 1.06), None, .008), col('#b5520c', .25))]
    O += [decal('dest', (5.262, 0, 2.63), 1.7, .20), B((.03, 1.8, .26), (5.245, 0, 2.63), K, .01), decal('busname', (5.462, 0, 1.40), 1.4, .2), decal('plate_y', (5.555, 0, .50), .5, .12), T([(5.40, .05, 1.66), (5.36, .62, 1.98)], .008, K, 6), T([(5.40, -.95, 1.66), (5.36, -.38, 1.98)], .008, K, 6)]
    for q in (1, -1): O += [decal('busname', (-.4, q * 1.2555, 1.08), 1.9, .17, '+Y' if q > 0 else '-Y'), T([(5.25, q * 1.2, 2.30), (5.52, q * 1.36, 2.36), (5.54, q * 1.38, 2.22)], .011, K, 6), B((.06, .16, .34), (5.54, q * 1.40, 2.02), K, .03)]
    O += [decal('sideb', (2.0, 1.247, 2.63), 1.5, .17, '+Y'), decal('stop', (-5.462, -.72, 1.10), .36, .2, '-X'), decal('horn', (-5.462, .2, 1.40), 1.3, .17, '-X'), decal('plate_y', (-5.462, 0, .74), .5, .12, '-X'), B((.12, 2.42, .2), (-5.48, 0, .48), K, .04)]; O += [x for q in (1, -1) for x in lampx(0, (-5.45, q * 1.02, .90), -1, 'tail', (.13, .30))]
    O += [T([(-5.44, y, .75), (-5.50, y, .8), (-5.44, y, 2.6), (-5.2, y, 3.0)], .016, G, 8) for y in (.82, 1.14)] + [T([(-5.485 + .02 * i * .5, .82, .95 + i * .27), (-5.485 + .02 * i * .5, 1.14, .95 + i * .27)], .012, G, 6) for i in range(7)]
    for y in (.9, -.9): O.append(T([(-5.0, y, 2.95), (-5.0, y, 3.14), (1.0, y, 3.14), (1.0, y, 2.95)], .016, G, 8)); O.append(T([(-5.0, y, 3.05), (1.0, y, 3.05)], .012, G, 6))
    O += [T([(x, -.9, 3.0), (x, .9, 3.0)], .013, G, 6) for x in np.linspace(-5, 1, 9)] + [T([(x, q * .9, 2.93), (x, q * .9, 3.14)], .011, G, 6) for x in np.linspace(-4.2, .2, 6) for q in (1, -1)]; bg = S().add(ell((-3.6, .2, 3.14), (.55, .36, .20)), .02).add(ell((-2.6, -.3, 3.12), (.42, .30, .17)), .03).add(ell((-2.7, .45, 3.10), (.36, .26, .16)), .03).disp(lambda P: .02 * noise3(P, 2.4, 4, 2)); O.append(sculpt('sacks', bg, (-4.3, -.8, 2.9), (-2, .9, 3.45), .035, 1500, col('#8a7a5a', .95)))
    O += [T([(4.78, 0, 1.0), (4.95, .0, 1.55)], .03, K), T([(4.95 + .05 * math.sin(t), -.62 + .23 * math.cos(t), 1.62 + .20 * math.sin(t)) for t in np.linspace(0, 2 * pi, 20, endpoint=False)], .014, K, 6, True), B((.5, 2.2, .35), (5.12, 0, 1.40), K, .05), *[B((.30, .75, .03), (4.8, 1.05, z), G, .006) for z in (.55, .80)], T([(4.42, 1.17, 1.05), (4.42, 1.17, 2.4)], .015, col('#b8902a', .3, 1), 6)]; O += driver((4.42, -.62, 1.48), '#8a7446'); return O

# ---------------------------------------------------------------- decorated lorry
def lorry():
    K = col('#171514', .7); G = col('#5c5852', .5, .7); red = col('#8f1b1a', .35); yel = col('#c9921a', .4); blu = col('#1c4684', .35); grn = col('#1d6a44', .4); wood = col('#6b4526', .8); wh = col('#c9c2ae', .5); ch = col('#b4b4b0', .2, 1); O = []; R = .50
    O += [wheel(R, .26, (2.62, q * 1.0, R), '#a83a22', .56, side=q, nuts=8, dish=.9) for q in (1, -1)] + [wheel(R, .26, (-1.75, q * y, R), '#a83a22', .56, side=q * s, nuts=8, dish=.9 * -s) for q in (1, -1) for y, s in ((1.06, 1), (.76, -1))]
    O += [B((7.9, .09, .22), (-.05, q * .42, .78), K, .012) for q in (1, -1)] + [C(.07, 1.9, (x, 0, R), K, 'Y') for x in (2.62, -1.75)] + [sph(.2, (-1.75, 0, R), K)] + [T([(2.0, 0, .62), (-1.75, 0, .56)], .05, G)]
    for x in (2.62, -1.75):
        for q in (1, -1): O += [B((1.25 - .16 * i, .08, .016), (x, q * (.48 if x < 0 else .5), .66 - .018 * i), K, .003) for i in range(6)]
    O += [C(.26, .95, (.62, -.92, .66), G, 'X', 28, bev=.02), *[C(.27, .03, (.62 + q * .3, -.92, .66), K, 'X', 28) for q in (1, -1)], B((.55, .30, .32), (.75, .95, .66), K, .02), T([(1.6, .5, .55), (.2, .55, .52), (-.4, .9, .5)], .05, G)]
    xs = [0, .14, .20, .80, .86, 1]; ys = [0, .05, .47, .53, .95, 1]; lv = [(.72, 2.02, 3.92, 1.10, .10), (.82, 2.0, 3.95, 1.16, .12), (1.30, 2.0, 3.97, 1.18, .13), (1.72, 2.0, 3.94, 1.18, .13), (2.42, 2.0, 3.78, 1.13, .13), (2.52, 2.0, 3.76, 1.12, .14), (2.62, 2.05, 3.70, 1.05, .2)]
    cf = lambda x, y, z: blu if z < .82 else (red if z < 1.30 else (yel if z < 1.72 and x > 3.8 else red if z < 1.72 else yel))
    O.append(densify(tower('cab', lv, xs, ys, cf, [(lambda x, y, z, nx, ny, q=q: nx > .7 and 1.72 < z < 2.42 and y * q > .05, 'glass') for q in (1, -1)] + [(lambda x, y, z, nx, ny, q=q: ny * q > .8 and 1.72 < z < 2.42 and 2.42 < x < 3.55, 'open') for q in (1, -1)] + [(lambda x, y, z, nx, ny: nx < -.7 and 1.72 < z < 2.42 and abs(y) < .5, 'glass')], crown=.05, inset=.035, depth=-.03), .5))
    for q in (1, -1): O += [T([(2.42, q * 1.185, 1.72), (2.40, q * 1.19, .80), (3.42, q * 1.19, .80), (3.55, q * 1.185, 1.72)], .008, K, 6), T([(3.40, q * 1.2, 1.55), (3.52, q * 1.2, 1.55)], .012, ch), B((.5, .30, .05), (3.0, q * 1.08, .60), G, .01), decal('p1' if q > 0 else 'p4', (2.96, q * 1.195, 1.22), .74, .44, '+Y' if q > 0 else '-Y'), T([(3.80, q * 1.15, 2.30), (4.02, q * 1.42, 2.34), (4.02, q * 1.44, 1.95), (3.86, q * 1.18, 1.80)], .012, ch, 8), B((.05, .20, .36), (4.03, q * 1.42, 2.10), K, .025)]
    # face
    O += [B((.20, 2.42, .24), (4.03, 0, .72), yel, .03), *[B((.012, .16, .20), (4.136, -1.05 + i * .30, .72), [red, blu, wh, grn][i % 4], .003, (.5, 0, 0)) for i in range(8)], B((.05, 1.30, .46), (3.965, 0, 1.14), K, .02), *[B((.03, 1.24, .025), (3.995, 0, .96 + i * .06), ch, .006) for i in range(7)], *[B((.03, .02, .44), (4.0, y, 1.14), ch, .004) for y in (-.4, 0, .4)], decal('eye', (3.985, .0, 1.50), .30, .20), decal('p2', (3.985, .60, 1.52), .62, .28), decal('p2', (3.985, -.60, 1.52), .62, .28), decal('plate_y', (4.142, 0, .70), .5, .12)]
    for q in (1, -1): O += lampx(.10, (3.975, q * .86, 1.14)) + [paint(box('i', (.03, .14, .07), (3.96, q * 1.05, 1.32), None, .01), col('#b5520c', .25))]
    crown = [(-1.2, 0), (1.2, 0), (1.28, .22), (1.12, .42), (.6, .46), (.3, .60), (0, .66), (-.3, .60), (-.6, .46), (-1.12, .42), (-1.28, .22)]; s = extrude('crown', [(y, z + 2.52) for y, z in crown], .05, None, 'X'); s.location = (3.80, 0, 0); O.append(paint(bevel(s, .012, 2), red)); O.append(T([(3.83, y, z + 2.52) for y, z in crown[1:]], .018, yel)); O.append(decal('crown', (3.832, 0, 2.76), 2.1, .32)); O += [setm(sph(.026, (3.86, y, 3.02 + .13 * math.exp(-(y / .35) ** 2)), 0, 10), tail_e() if i % 2 else head_e()) for i, y in enumerate(np.linspace(-.95, .95, 9))]
    for y in np.linspace(-1.05, 1.05, 15): O.append(lathe('tas', [(0, -.01), (.012, -.012), (.018, -.05), (.026, -.19), (.0, -.185)], col('#141110', .95), (4.08, y, .60), 8))
    for q in (1, -1): O += [lathe('tas', [(0, 0), (.014, -.01), (.022, -.06), (.03, -.24), (0, -.23)], col('#141110', .95), (4.03, q * 1.42, 1.90), 9)]
    O += [T([(4.02 + .02 * math.sin(i), 0, .60 - .05 * i) for i in range(4)], .004, K, 4)] + [sph(.028, (4.04, 0, .50), col('#b9a51f', .5), 10)] + [T([(4.04, 0, .47 - .02 * i), (4.04 + .01, .03 * (-1) ** i, .44 - .02 * i)], .006, col('#3a6a1f', .5), 5) for i in range(5)]
    gar = [(3.84, y, 1.70 - .16 * (1 - (abs(y) % .55 / .275 - 1) ** 2)) for y in np.linspace(-1.1, 1.1, 60)]; O += [sph(.03, (3.99 - .02 * abs(p[1]), p[1], p[2]), col('#c96a12' if i % 5 else '#c9a21a', .95), 7) for i, p in enumerate(gar)]
    # wooden body
    x0, x1, zf, zt = -4.05, 1.86, 1.06, 2.32; O += [B((x1 - x0, 2.40, .10), ((x0 + x1) / 2, 0, zf), wood, .01)] + [B((.10, 2.36, .14), (x, 0, .94), wood, .01) for x in np.linspace(x0 + .3, x1 - .3, 8)]
    n = 6; w = (x1 - x0) / n
    for q in (1, -1):
        f = '+Y' if q > 0 else '-Y'
        for j, (z, h, c) in enumerate(((1.21, .20, blu), (1.63, .56, red), (2.02, .16, grn), (2.22, .17, yel))): O.append(densify(B((x1 - x0, .05, h - .015), ((x0 + x1) / 2, q * 1.19, z), c, .008), .6))
        for i in range(n + 1): O += [B((.09, .06, zt - zf + .30), (x0 + .045 + i * (w - .015), q * 1.235, (zt + zf) / 2 - .06), yel, .012)] + bolts([(x0 + .045 + i * (w - .015), q * 1.268, z) for z in (1.22, 1.45, 1.8, 2.03, 2.22)], .014, G)
        for i in range(n): O.append(decal(('p1', 'p2', 'p3', 'p4')[(i + (q < 0)) % 4], (x0 + w * (i + .5) + .03, q * 1.2165, 1.63), w - .16, .50, f)); O += [B((.10, .012, .10), (x0 + w * (i + .5) + d, q * 1.217, 2.02), wh, .004, (0, pi / 4, 0)) for d in (-.3, 0, .3)] + [sph(.035, (x0 + w * (i + .5) + d, q * 1.215, 1.21), yel, 8, (1, .4, 1)) for d in (-.3, 0, .3)]
        O.append(B((x1 - x0 + .06, .09, .06), ((x0 + x1) / 2, q * 1.2, zt + .02), wood, .015)); O += [T([(a, q * 1.21, .92), (a, q * 1.21, .56)], .014, G) for a in (-.2, 1.2)] + ([T([(-.75, q * 1.21, .56), (1.3, q * 1.21, .56)], .02, wh), T([(-.75, q * 1.21, .76), (1.3, q * 1.21, .76)], .02, wh)])
        O.append(paint(box('mf', (.02, .55, .42), (-2.42, q * .92, .52), None, .006), K))
    O += [densify(B((.05, 2.36, zt - zf), (x1, 0, (zt + zf) / 2), blu, .01), .5), densify(B((.06, 2.36, zt - zf - .04), (x0 + .02, 0, (zt + zf) / 2 + .02), red, .012), .5), *[B((.05, .08, zt - zf), (x0 - .03, y, (zt + zf) / 2), yel, .01) for y in (-1.15, -.40, .40, 1.15)], decal('horn', (x0 - .012 - .008, 0, 1.30), .72, .22, '-X'), decal('stop', (x0 - .02, -.78, 1.30), .5, .22, '-X'), decal('ta', (x0 - .02, .78, 1.30), .64, .22, '-X'), decal('p2', (x0 - .02, 0, 1.72), .70, .50, '-X'), decal('p4', (x0 - .02, .78, 1.72), .64, .50, '-X'), decal('p1', (x0 - .02, -.78, 1.72), .64, .50, '-X'), decal('crown', (x0 - .02, 0, 2.12), .72, .2, '-X')]
    O += [B((.10, 2.3, .20), (x0 - .02, 0, .74), yel, .02), decal('dip', (x0 - .075, .0, .75), 1.1, .15, '-X'), decal('plate_y', (x0 - .075, -.86, .75), .42, .11, '-X')]; O += [x for q in (1, -1) for x in lampx(0, (x0 - .03, q * 1.02, .93), -1, 'tail', (.16, .09))]; O += [T([(x0 - .05, q * 1.05, 1.45), (x0 - .09, q * 1.05, 1.5), (x0 - .05, q * 1.05, 1.56)], .012, ch, 6) for q in (1, -1)]
    nx, ny = 44, 23; P = np.zeros((nx, ny, 3))                                                                # roped tarpaulin over the load
    for i in range(nx):
        for j in range(ny): u, s = i / (nx - 1), -1 + 2 * j / (ny - 1); e = min(1, min(u, 1 - u) / .06) ** .5; rp = .035 * abs(math.sin(u * pi * 6)) ** .5; P[i, j] = (x0 + .02 + (x1 - x0 - .06) * u, 1.17 * s * (1 + 0 * e), zt + .02 + (.52 * e * (1 - abs(s) ** 3.2) + .06 * (1 - abs(s) ** 8)) * (1 + .1 * math.sin(u * 9 + 1)) - .035 + rp)
    P[..., 2] += .035 * noise3(P.reshape(-1, 3), .9, 5, 3).reshape(nx, ny); P[:, 0, 2] = P[:, -1, 2] = zt - .10; P[:, 0, 1] = -1.262; P[:, -1, 1] = 1.262; P[:, 1, 1] = -1.255; P[:, -2, 1] = 1.255; P[:, 1, 2] = P[:, -2, 2] = zt + .08; o = grid('tarp', P, c=col('#4c4a35', .75)); O.append(o)
    for k in range(7): i = int(round((k) * (nx - 1) / 6)); O.append(T([p + V3(0, 0, .008) for p in P[min(max(i, 1), nx - 2)]] + [V3(P[i, -1, 0], 1.275, 1.95)], .011, col('#8f7a4c', .9), 6))
    O += [T([(3.0 + .07 * math.sin(t), -.55 + .25 * math.cos(t), 1.80 + .22 * math.sin(t)) for t in np.linspace(0, 2 * pi, 20, endpoint=False)], .016, K, 6, True), B((.6, 2.2, .3), (3.62, 0, 1.55), K, .04), B((.5, 2.0, .15), (2.45, 0, 1.40), col('#5a2a22', .6), .04), B((.12, 2.0, .6), (2.14, 0, 1.75), col('#5a2a22', .6), .04)]; O[-4].location = (.35, 0, 0); return O + driver((2.5, -.55, 1.48), '#a89a6c')

# ---------------------------------------------------------------- two-wheelers
def motorbike():
    K = col('#151414', .45); ch = col('#b3b4b1', .18, 1); al = col('#7d7d7c', .45, .85); bd = col('#7a1414', .22); st = col('#1b1919', .7); O = [wheel(.30, .075, (.62, 0, .30), rr=.78, style='spoke', hubc=.055, seg=40), wheel(.30, .085, (-.62, 0, .30), rr=.76, style='spoke', hubc=.065, seg=40)]
    O += [x for q in (1, -1) for x in (T([(.62, q * .075, .30), (.545, q * .075, .55)], .021, col('#2a2a2a', .4), 10), T([(.545, q * .075, .53), (.41, q * .075, .93)], .015, ch, 10))]; O += [B((.09, .20, .025), (.43, 0, .86), K, .008), T([(.47, 0, .74), (.40, 0, .92)], .028, K, 12)]
    O.append(sculpt('fm', S().add(chain([(.90, 0, .47), (.74, 0, .62), (.58, 0, .635), (.42, 0, .55)], [.05, .054, .054, .045], .008)), (.35, -.09, .35), (1.0, .09, .7), .0085, 700, bd)); O.append(sculpt('rm', S().add(chain([(-.42, 0, .62), (-.62, 0, .655), (-.80, 0, .60), (-.93, 0, .46)], [.06, .066, .066, .055], .008)), (-1.02, -.1, .3), (-.3, .1, .75), .0095, 700, K))
    f = S().add(chain([(.30, 0, .83), (.14, 0, .855), (-.06, 0, .80)], [.10, .125, .075], [.085, .09, .055]), .03).sub(ell((-.02, .17, .74), (.14, .07, .07)), .03).sub(ell((-.02, -.17, .74), (.14, .07, .07)), .03); O.append(sculpt('tank', f, (-.2, -.16, .7), (.42, .16, 1.0), .0085, 1900, bd)); O += [T([(.30, q * .092, .80), (.12, q * .124, .85), (-.05, q * .088, .82)], .006, col('#c9a21a', .3), 6) for q in (1, -1)] + [C(.03, .012, (.16, 0, .948), ch)]
    O.append(sculpt('seat', S().add(chain([(-.03, 0, .79), (-.22, 0, .775), (-.45, 0, .80), (-.70, 0, .83)], [.095, .125, .12, .10], [.03, .036, .036, .03]), .01), (-.84, -.16, .7), (.1, .16, .9), .009, 1100, st)); O.append(sculpt('side', S().add(chain([(-.12, 0, .62), (-.32, 0, .63), (-.62, 0, .74), (-.88, 0, .76)], [.105, .11, .085, .05], [.09, .085, .05, .03])), (-.95, -.15, .5), (.05, .15, .85), .010, 1300, bd)); O += lampx(0, (-.93, 0, .75), -1, 'tail', (.13, .06))
    O += [T([(.40, 0, .88), (.10, 0, .74), (-.45, 0, .72), (-.85, 0, .74)], .022, K), T([(.42, 0, .82), (.30, 0, .45), (.20, 0, .27), (-.18, 0, .25), (-.30, 0, .45), (-.25, 0, .72)], .018, K), *[T([(-.28, q * .10, .34), (-.62, q * .105, .30)], .017, K) for q in (1, -1)]]
    O += [B((.34, .22, .20), (.0, 0, .35), al, .045, seg=3), C(.095, .27, (.07, 0, .335), al, 'Y', 28, bev=.02), C(.075, .29, (-.13, 0, .345), al, 'Y', 28, bev=.02)] + [B((.17 - .006 * abs(i - 5), .19, .009), (.085 + i * .008, 0, .46 + i * .021), al, .002, (0, .3, 0)) for i in range(11)] + [B((.10, .12, .24), (.12, 0, .56), col('#4a4948', .5, .8), .015, (0, .3, 0)), B((.10, .08, .10), (-.05, 0, .58), K, .02)]
    O += [T(curve([(.20, -.05, .58), (.28, -.10, .50), (.24, -.13, .30), (.06, -.14, .215), (-.20, -.14, .24)], 6), .019, ch, 10), T([(-.18, -.145, .235), (-.32, -.15, .27), (-.86, -.155, .38)], .036, ch, 14), B((.20, .012, .05), (-.40, -.195, .30), K, .004)]
    for q in (1, -1): O += [T([(-.62, q * .115, .32), (-.50, q * .12, .72)], .012, ch), T([tuple((-.61 + .19 * t + .0, q * .117, .36 + .24 * t)) for t in (0, 1)], .024, K, 10), *[C(.03, .008, (-.585 + .012 * i * 1.6, q * .117, .41 + .022 * i), ch, 'Z', 12, bev=0) for i in range(8)], T([(.02, q * .06, .255), (.03, q * .24, .245)], .011, K), C(.016, .10, (.03, q * .25, .245), st, 'Y', 12), T(curve([(.36, q * .02, .985), (.38, q * .14, 1.01), (.32, q * .30, 1.03), (.22, q * .37, 1.0)], 5), .011, ch, 8), C(.017, .12, (.235, q * .345, 1.008), st, 'Y', 12), T([(.30, q * .26, 1.03), (.31, q * .32, 1.20)], .006, K, 6), setm(sph(.05, (.31, q * .33, 1.22), 0, 14, (.25, 1.15, .8)), glass()), sph(.052, (.318, q * .33, 1.22), K, 14, (.25, 1.15, .8)), T([(.34, q * .28, 1.0), (.42, q * .34, .985)], .006, ch, 5), sph(.022, (.50, q * .15, .90), col('#b5520c', .25), 10), sph(.022, (-.86, q * .14, .74), col('#b5520c', .25), 10)]
    O += lampx(.082, (.52, 0, .93)) + [lathe('hs', [(0, -.11), (.05, -.10), (.09, -.04), (.096, 0)], K, (.52, 0, .93), 24), B((.05, .20, .05), (.42, 0, 1.02), K, .02)]; O[-2].rotation_euler = (0, pi / 2, 0); O += [B((.40, .02, .09), (-.42, .055, .315), K, .02), T([(-.72, .05, .88), (-.92, .09, .885), (-.95, 0, .885), (-.92, -.09, .885), (-.72, -.05, .88)], .010, ch, 8), decal('plate_w', (-1.0, 0, .55), .19, .06, '-X'), decal('plate_w', (.60, 0, .80), .16, .045), T([(-.05, .12, .24), (-.12, .20, .03)], .010, K, 6)]; return O
def scooter():
    K = col('#171616', .6); bd = col('#4f6a78', .25); al = col('#8b8b88', .4, .8); st = col('#2a1d18', .6); ch = col('#b3b4b1', .2, 1); O = [wheel(.225, .09, (.63, 0, .225), '#3a3a3a', .56, 5, seg=36), wheel(.225, .095, (-.63, 0, .225), '#3a3a3a', .56, 5, seg=36)]
    f = S().add(chain([(.47, 0, .93), (.51, 0, .78), (.46, 0, .55), (.38, 0, .34)], [.10, .155, .19, .16], [.05, .045, .035, .03]), .02).add(chain([(.68, 0, .46), (.52, 0, .62)], [.05, .09], [.03, .05]), .06); O.append(sculpt('apron', f, (.2, -.25, .2), (.85, .25, 1.05), .0115, 2400, bd)); O.append(sculpt('mud', S().add(chain([(.86, 0, .36), (.72, 0, .475), (.56, 0, .47), (.42, 0, .36)], [.055, .062, .062, .055], .012)), (.35, -.1, .25), (.95, .1, .55), .010, 700, bd))
    O.append(sculpt('tail', S().add(chain([(-.05, 0, .52), (-.25, 0, .55), (-.55, 0, .60), (-.90, 0, .68)], [.13, .17, .165, .07], [.12, .16, .13, .055]), .03).sub(ell((-.63, .0, .25), (.27, .10, .25)), .02), (-1.05, -.22, .3), (.1, .22, .85), .0125, 2600, bd)); O.append(sculpt('seat', S().add(chain([(.02, 0, .755), (-.2, 0, .765), (-.45, 0, .785), (-.72, 0, .80)], [.10, .15, .145, .115], [.035, .042, .042, .035])), (-.85, -.18, .68), (.15, .18, .88), .010, 1100, st))
    O += [B((.50, .30, .035), (.17, 0, .285), K, .012), *[B((.42, .012, .010), (.17, y, .306), col('#3a3836', .8), .002) for y in np.linspace(-.12, .12, 7)], B((.10, .20, .30), (-.06, 0, .42), K, .02), T([(.46, 0, .92), (.63, 0, .30)], .024, K), *[T([(.63, q * .07, .23), (.60, q * .065, .42)], .014, al) for q in (1, -1)], B((.34, .10, .16), (-.42, .10, .28), al, .04), C(.085, .05, (-.36, .16, .28), al, 'Y', 24, bev=.012), T([(-.20, -.13, .26), (-.45, -.15, .25), (-.88, -.16, .33)], .042, K, 14), B((.22, .012, .06), (-.62, -.205, .30), ch, .004)]
    O.append(sculpt('hc', S().add(ell((.47, 0, 1.0), (.10, .125, .065))).add(chain([(.44, -.24, 1.01), (.45, 0, 1.0), (.44, .24, 1.01)], [.03, .05, .03]), .03), (.3, -.3, .9), (.62, .3, 1.1), .010, 900, bd)); O += lampx(0, (.565, 0, .995), 1, 'head', (.15, .07)) + lampx(0, (-.955, 0, .69), -1, 'tail', (.14, .05))
    for q in (1, -1): O += [C(.018, .12, (.42, q * .31, 1.01), K, 'Y', 12), T([(.45, q * .20, 1.03), (.44, q * .30, 1.20)], .006, K, 6), sph(.052, (.44, q * .32, 1.23), K, 14, (.25, 1.2, .8)), setm(sph(.05, (.432, q * .32, 1.23), 0, 14, (.25, 1.15, .75)), glass()), paint(box('i', (.03, .07, .03), (.60, q * .13, .72), None, .01), col('#b5520c', .25)), T([(-.60, q * .11, .82), (-.85, q * .13, .85), (-.90, 0, .855)], .011, ch, 8), T([(-.15, q * .175, .60), (-.55, q * .172, .655), (-.86, q * .085, .71)], .005, ch, 6)]
    O += [T([(.0, .10, .26), (-.06, .20, .03)], .010, K, 6), decal('plate_w', (-.99, 0, .52), .19, .06, '-X'), decal('plate_w', (.655, 0, .68), .17, .045), B((.03, .05, .06), (.36, 0, .70), K, .01), *bag_simple((.24, 0, .42), '#7a5a2a')]; return O
def motorbike_rider():
    from props_life_people import rider, fab, check
    return motorbike() + rider((-.24, 0, .875), ((.185, .335, 1.055), (.185, -.335, 1.055)), ((-.01, .215, .315), (-.01, -.215, .315)), fab('check_maroon', check('#a89a86', '#5a2630', '#3a4a3c', 5, .14)), col('#33383f', .85), foot=('shoe', '#241c18'))
def bicycle_rider():
    from props_life_people import rider, fab, stripes
    return bicycle() + rider((-.30, 0, 1.12), ((.06, .275, 1.05), (.06, -.275, 1.05)), ((.0, .115, .245), (-.24, -.115, .455)), col('#8f9a8c', .92), col('#5a5142', .9), bare=True, skin='d', lean=.22)
def bag_simple(at, c): return [shift([sculpt('bg', S().add(ell((0, 0, 0), (.09, .12, .13))).disp(lambda P: .012 * noise3(P, 5, 3, 2)), (-.13, -.16, -.16), (.13, .16, .16), .012, 500, col(c, .9))], at)[0]]
def bicycle():
    K = col('#17181a', .35); ch = col('#b0b1ae', .2, 1); st = col('#3a2416', .55); R = .345; O = [wheel(R, .04, (.56, 0, R), rr=.88, style='spoke', hubc=.02, seg=48, tread=False), wheel(R, .04, (-.56, 0, R), rr=.88, style='spoke', hubc=.024, seg=48, tread=False)]; bb = (-.10, 0, .29); hd, hb, sc = (.36, 0, .92), (.39, 0, .78), (-.27, 0, .86)
    O += [T([hd, sc], .0145, K, 10), T([(.35, 0, .955), (.41, 0, .74)], .019, K, 12), T([hb, bb], .0155, K, 10), T([(-.285, 0, .93), bb], .0145, K, 10), C(.024, .08, bb, K, 'Y'), T([(-.29, 0, .92), (-.30, 0, 1.0)], .012, ch)]
    for q in (1, -1): O += [T([bb, (-.56, q * .055, R)], .010, K), T([sc, (-.56, q * .055, R)], .009, K), T([(.42, q * .05, .71), (.45, q * .05, .60), (.56, q * .05, R)], .011, K), T(curve([(.35, 0, 1.0), (.34, q * .10, 1.02), (.26, q * .24, 1.05), (.12, q * .28, 1.0)], 5), .010, ch, 8), C(.016, .11, (.10, q * .28, .995), K, 'X', 12), B((.09, .07, .02), (-.10 + .16 * q * .8, q * .13, .29 - .10 * q), K, .006), T([bb[:1] + (q * .06, .29), (-.10 + .13 * q, q * .08, .29 - .10 * q)], .009, ch), T([(-.88, q * .07, .74), (-.56, q * .055, R)], .006, K, 6), T([(.18, q * .1, .99), (.30, q * .08, .93)], .004, ch, 5)]
    for x, s in ((.56, 1), (-.56, -1)): a = np.linspace(.35, 2.5, 18) if s > 0 else np.linspace(.75, 2.9, 18); O.append(grid('mud', np.array([[(x + s * (R + .03) * math.cos(t) * (1 if s > 0 else 1), y, R + (R + .03) * math.sin(t) - .012 * abs(y / .028) ** 2) for y in (-.028, -.014, 0, .014, .028)] for t in a]), c=K, thick=.002))
    O.append(sculpt('sad', S().add(chain([(-.14, 0, 1.03), (-.26, 0, 1.03), (-.37, 0, 1.045)], [.022, .05, .10], [.018, .022, .028])), (-.5, -.13, .95), (-.08, .13, 1.1), .008, 700, st)); O += [T(curve([(-.36, q * .06, 1.0), (-.40, q * .06, .97), (-.28, q * .05, .96)], 4), .005, ch, 5) for q in (1, -1)]; O += [T([(-.88, -.07, .745), (-.88, .07, .745), (-.38, .06, .745), (-.38, -.06, .745)], .007, K, 6, True), *[T([(-.85, y, .748), (-.40, y, .748)], .004, K, 5) for y in (-.03, 0, .03)], lathe('ring', [(.095, -.002), (.098, 0), (.095, .002)], ch, (-.10, -.045, .29), 30, 'Y'), T([(-.10, -.045, .385), (-.56, -.045, .385)], .003, col('#4a4440', .6, .6), 5), T([(-.10, -.045, .195), (-.56, -.045, .305)], .003, col('#4a4440', .6, .6), 5), B((.52, .012, .07), (-.32, -.062, .345), K, .02), sph(.02, (.32, .1, 1.045), ch, 10), T([(.62, 0, .62), (.40, 0, .78)], .005, K, 5)]
    for q in (1, -1): O += [T([(-.10, q * .05, .29), (-.10, q * .06, .29)], .006, ch, 5)]
    can = col('#a9a9a2', .3, 1); O += [shift([lathe('milk', [(0, 0), (.10, 0), (.115, .02), (.115, .24), (.10, .28), (.06, .31), (.06, .35), (.068, .355), (.068, .375), (0, .38)], can, (0, 0, 0), 24)], (-.62, q * .19, .36))[0] for q in (1, -1)] + [T([(-.62, .19, .73), (-.62, .10, .77), (-.62, -.10, .77), (-.62, -.19, .73)], .007, K, 6)]; O += lampx(.035, (.46, 0, .90)); return O
# ---------------------------------------------------------------- farm
def tractor():
    rd = col('#96241a', .35); K = col('#1a1918', .65); G = col('#5a5854', .5, .7); cr = col('#c2b796', .45); O = []; X = 2.75
    for q in (1, -1): O += [wheel(.69, .36, (X - .85, q * .72, .69), '#c2b796', .52, lugs=20, side=q, tread=False, dish=.5), wheel(.38, .17, (X + 1.08, q * .62, .38), '#c2b796', .55, side=q, dish=.5, seg=36)]
    pf = [(X + .02, .98), (X + .02, 1.36), (X + .30, 1.42), (X + 1.20, 1.33), (X + 1.42, 1.24), (X + 1.46, .98)]; h = extrude('bon', pf, .52, None, 'Y'); O.append(paint(bevel(h, .045, 3), rd)); O += [B((.70, .30, .46), (X + .70, 0, .78), K, .03), B((1.1, .36, .34), (X - .55, 0, .72), K, .05), B((.12, .46, .60), (X + 1.42, 0, .92), K, .02), decal('grille', (X + 1.483, 0, 1.10), .40, .22), B((.5, .5, .2), (X + 1.32, 0, .55), rd, .03), C(.05, 1.2, (X + 1.08, 0, .42), K, 'Y'), C(.09, 1.3, (X - .85, 0, .69), K, 'Y')]
    O += [decal('kisan', (X + .72, q * .2615, 1.22), .80, .12, '+Y' if q > 0 else '-Y') for q in (1, -1)] + [B((.40, .006, .16), (X + .85, q * .262, 1.07), K, .002) for q in (1, -1)] + [T([(X + .55, .14, 1.36), (X + .55, .14, 1.75)], .035, K, 14), T([(X + .55, .14, 1.75), (X + .55, .14, 2.08), (X + .50, .14, 2.14)], .022, G, 12), C(.06, .16, (X + .9, -.12, 1.50), K), C(.075, .03, (X + .9, -.12, 1.60), K)]
    for q in (1, -1):
        a = np.linspace(-.15, 2.35, 18); O.append(grid('fen', np.array([[(X - .85 + .80 * math.cos(t), q * y, .69 + .80 * math.sin(t)) for y in (.50, .54, .70, .88, .90)] for t in a]) + np.array([0, 0, 0]), c=rd, thick=.012)); O.append(T([(X - .85 + .81 * math.cos(t), q * .90, .69 + .81 * math.sin(t)) for t in a], .012, rd, 6)); O += lampx(.065, (X + 1.50, q * .17, 1.20)) + lampx(.04, (X - .18, q * .78, 1.32)) + lampx(0, (X - 1.42, q * .78, 1.28), -1, 'tail', (.10, .06)) + [B((.45, .24, .03), (X - .12, q * .38, .72), K, .008), T([(X - 1.45, q * .42, 1.2), (X - 1.45, q * .42, 2.02), (X - 1.38, q * .42, 2.12)], .022, K)]
    O += [T([(X - 1.38, -.42, 2.12), (X - 1.38, .42, 2.12)], .022, K), B((1.55, 1.15, .035), (X - .70, 0, 2.15), rd, .015), T([(X + .02, .42, 1.3), (X + .02, .48, 2.13)], .016, K), T([(X + .02, -.42, 1.3), (X + .02, -.48, 2.13)], .016, K), B((.42, .46, .10), (X - .92, 0, 1.14), K, .035), B((.09, .44, .30), (X - 1.14, 0, 1.32), K, .035, (0, -.15, 0)), T([(X + .05, 0, 1.30), (X - .22, 0, 1.52)], .02, K), T([(X - .22 + .10 * math.sin(t), .20 * math.cos(t), 1.54 + .17 * math.sin(t)) for t in np.linspace(0, 2 * pi, 24, endpoint=False)], .013, K, 6, True), T([(X - 1.3, 0, .55), (X - 1.75, 0, .52)], .035, K)] + driver((X - .92, 0, 1.18), '#b8ae93')
    t = S().add(ell((-.012, 0, .055), (.13, .115, .08))).disp(lambda P: .014 * ((.5 + .5 * np.sin((P[:, 2] + .5 * np.abs(P[:, 1])) * 150)) ** 1.5)); O.append(shift([sculpt('tur', t, (-.18, -.16, -.06), (.16, .16, .18), .012, 900, col('#a55a1c', .95))], (X - .88, 0, 1.90))[0])
    bl = col('#1f4c78', .45); Y = col('#c0901c', .45); x0, x1 = -2.95, .55; O += [B((3.5, .10, .16), (-1.2, q * .5, .92), K, .01) for q in (1, -1)] + [B((3.5, 1.95, .06), (-1.2, 0, 1.03), G, .008), T([(1.0, 0, .55), (.45, .45, .90)], .04, K), T([(1.0, 0, .55), (.45, -.45, .90)], .04, K), C(.055, 1.8, (-1.55, 0, .45), K, 'Y')]
    for q in (1, -1):
        O += [densify(B((3.5, .035, .56), (-1.2, q * .975, 1.34), bl, .006), .5), T([(x0, q * .99, 1.63), (x1, q * .99, 1.63)], .025, Y), *[B((.06, .05, .60), (x, q * 1.01, 1.34), Y, .01) for x in np.linspace(x0 + .04, x1 - .04, 7)], *[T([(x, q * .985, 1.6), (x, q * 1.0, 2.35)], .022, K) for x in (x0 + .1, x0 + 1.2, x0 + 2.3, x1 - .1)], decal('p1', (-2.05, q * .998, 1.34), .46, .30, '+Y' if q > 0 else '-Y'), decal('p4', (-.35, q * .998, 1.34), .46, .30, '+Y' if q > 0 else '-Y')]
        O += [wheel(.45, .22, (x, q * .86, .45), '#9d3a20', .54, side=q, dish=.7, seg=36) for x in (-1.0, -2.05)] + lampx(0, (x0 - .02, q * .8, .96), -1, 'tail', (.12, .07))
    O += [densify(B((.035, 1.95, .56), (x, 0, 1.34), bl, .006), .5) for x in (x0, x1)] + [decal('stop', (x0 - .022, 0, 1.34), .5, .26, '-X')]
    r = np.random.RandomState(5); P = []; F = []; cid = []                                                    # sugar cane: crossed bundle, individually modelled ends
    for i in range(330):
        y = r.uniform(-.93, .93); z = 1.12 + r.uniform(0, 1) ** .8 * (1.42 - .35 * abs(y) ** 3); L = r.uniform(2.9, 3.9) if z > 1.72 else r.uniform(2.8, 3.25); xc = (-1.25 if z > 1.72 else -1.22) + r.uniform(-.3, .3) * (1 if z > 1.72 else .3); dz, dy = r.uniform(-.09, .09), r.uniform(-.10, .10); rad = r.uniform(.014, .021); 
        if abs(y) < .62 and z < 1.9 and i % 3: continue
        b = len(P); k = 6
        for s in np.linspace(-.5, .5, 4): c = V3(xc + L * s, np.clip(y + dy * s * 2, -.96, .96), z + dz * s * 2 - .10 * (2 * abs(s)) ** 2); P += [c + [0, rad * math.cos(a), rad * math.sin(a)] for a in np.linspace(0, 2 * pi, k, endpoint=False)]
        q = [(b + j * k + m, b + j * k + (m + 1) % k, b + (j + 1) * k + (m + 1) % k, b + (j + 1) * k + m) for j in range(3) for m in range(k)] + [tuple(b + m for m in range(k))[::-1], tuple(b + 3 * k + m for m in range(k))]; F += q; cid += [i % 4] * (len(q) - 2) + [4, 4]
    o = obj('cane', P, F, None, True); paint(o, 0); cc = [col('#6d6a2a', .6), col('#7f5a34', .6), col('#59632c', .6), col('#8a7a3c', .6), col('#c0ae7a', .8)]; uv = o.data.uv_layers['UVMap'].data
    for p, k in zip(o.data.polygons, cid):
        for li in p.loop_indices: uv[li].uv = ((cc[k] % COLS + .5) / COLS, cc[k] // COLS)
    recalc(o); smooth_angle(o, 50); O.append(o); P = []; F = []
    for i in range(420): a, l, w = r.uniform(0, 6.28), r.uniform(.35, .85), r.uniform(.012, .022); b = V3(-3.0 + r.uniform(-.25, .25) if i % 4 else r.uniform(-2.8, .4), r.uniform(-.85, .85), r.uniform(1.75, 2.42)); d = nrm(V3(-1 if i % 4 else r.uniform(-1, 1), .7 * math.cos(a), .6 * math.sin(a))); s = nrm(np.cross(d, (0, .3, 1))); n = len(P); P += [b - s * w, b + s * w, b + d * l * .5 + s * w * .9, b + d * l * .5 - s * w * .9, b + d * l - V3(0, 0, .28 * l)]; F += [(n, n + 1, n + 2, n + 3), (n + 3, n + 2, n + 4)]
    o = obj('leaves', P, F, None); paint(o, col('#75743a', .8)); m = dup(o, linked=False); m.data.flip_normals(); O += [o, m]; O += [T([(x, y, 2.50 - .32 * abs(y) ** 3 + (0 if abs(y) < .95 else -.2)) for y in np.linspace(-1, 1, 15)], .013, col('#8f7a4c', .9), 6) for x in (-2.3, -.2)]; return O
def cartwheel(at, side, R=.68):
    w = col('#5f3f24', .8); ir = col('#4c4640', .45, .8); O = [lathe('rim', [(R - .09, -.04), (R - .012, -.042), (R - .012, .042), (R - .09, .04), (R - .09, -.04)], w, (0, 0, 0), 48, 'Y'), lathe('tyre', [(R - .012, -.04), (R, -.036), (R, .036), (R - .012, .04)], ir, (0, 0, 0), 48, 'Y'), lathe('hub', [(0, -.17), (.06, -.17), (.065, -.12), (.095, -.08), (.10, .08), (.065, .12), (.06, .17), (0, .17)], w, (0, 0, 0), 20, 'Y'), *[lathe('hr', [(.07, y - .012), (.083, y - .012), (.083, y + .012), (.07, y + .012)], ir, (0, 0, 0), 20, 'Y') for y in (-.13, .13)]]
    for i in range(12): a = i / 12 * 2 * pi; s = C(.030, R - .16, (math.cos(a) * (R + .02) * .5, 0, math.sin(a) * (R + .02) * .5), w, 'Z', 10, .022); s.rotation_euler = (0, pi / 2 - a, 0); O.append(s)
    o = join(O, 'cw'); o.location = at; return o
def cart():
    from props_life_animals import cattle, coat_white
    w = col('#6b4a2c', .8); w2 = col('#553720', .85); ir = col('#4c4640', .45, .8); rp = col('#8f7a4c', .9); O = [cartwheel((-.35, q * .80, .68), q) for q in (1, -1)] + [C(.035, 1.75, (-.35, 0, .68), ir, 'Y'), B((.14, 1.3, .14), (-.35, 0, .76), w2, .015)]
    O += [T([(-1.55, q * .42, .86), (.9, q * .40, .90), (1.7, q * .16, 1.02), (3.25, q * .03, 1.16)], .042, w, 10) for q in (1, -1)] + [B((2.35, .115, .028), (-.40, y, .925 + .003 * (i % 2)), w if i % 3 else w2, .005, (0, -.012, 0)) for i, y in enumerate(np.linspace(-.60, .60, 11))] + [B((.08, 1.36, .07), (x, 0, .885), w2, .01) for x in (-1.5, -.7, .1, .72)]
    for q in (1, -1): O += [T([(x, q * .64, .90), (x, q * .74, 1.52)], .020, w2, 8) for x in np.linspace(-1.5, .7, 6)] + [T([(-1.62, q * .70, z), (.80, q * .70, z + .01)], .022, w, 8) for z in (1.20, 1.46)]
    O += [C(.055, 1.75, (3.12, 0, 1.30), w, 'Y', 16, bev=.02), T([(3.1, -.1, 1.27), (3.15, .1, 1.18)], .02, rp)] + [T([(3.12, q * y, 1.30), (3.10, q * y, .92)], .016, w2, 8) for q in (1, -1) for y in (.33, .75)]
    hay = S().add(ell((-.45, 0, 1.42), (1.12, .66, .52))).add(ell((-1.0, .1, 1.62), (.62, .52, .42)), .12).add(ell((.15, -.1, 1.55), (.6, .5, .38)), .12).cut(lambda P: .95 - P[:, 2]).disp(lambda P: .05 * noise3(P * [1, 1, 1.5], 1.8, 5, 3) + .018 * noise3(P * [1, .4, 3], 7, 6, 2)); st = sculpt('hay', hay, (-1.8, -.85, .9), (.95, .85, 2.15), .035, 4200, col('#9c8246', .98)); O.append(st); r = np.random.RandomState(8); V = co(st); P = []; F = []
    for i in r.choice(len(V), 900): p = V[i]; d = nrm(p - V3(-.45, 0, 1.2) + r.normal(size=3) * .8); s = nrm(np.cross(d, r.normal(size=3))) * .005; l = r.uniform(.08, .24); n = len(P); P += [p - s, p + s, p + d * l - V3(0, 0, .2 * l)]; F += [(n, n + 1, n + 2)]
    o = obj('straw', P, F, None); paint(o, col('#ab9152', .95)); m = dup(o, linked=False); m.data.flip_normals(); O += [o, m, T([(-.4, y, 1.98 - .6 * abs(y / .75) ** 2.5) for y in np.linspace(-.75, .75, 13)], .012, rp, 6)]
    for q, sd in ((1, .05), (-1, -.06)):
        A = cattle('bullock%d' % (q > 0), coat_white, 'lyre', rope='#8c2f22', horn_paint=('#2c4f8a', '#a8321f'), bell=True, h=.022, stride=sd, dust_name='cow_graze' if 0 else 'bullock'); O += shift(A, (2.72, q * .56, 0))
        O.append(T(curve([(3.55, q * .56, 1.05), (2.3, q * .40, 1.35), (.95, q * .15, 1.55)], 8), .006, rp, 5))
    d = driver((.78, 0, .98), '#c9c0aa'); t = S().add(ell((0, 0, .05), (.125, .11, .075))).disp(lambda P: .013 * ((.5 + .5 * np.sin((P[:, 2] + .5 * np.abs(P[:, 1])) * 150)) ** 1.5)); return O + d + shift([sculpt('tur', t, (-.18, -.16, -.06), (.16, .16, .18), .012, 900, col('#b9b09a', .95))], (.81, 0, 1.71)) + [T([(1.1, -.14, 1.30), (1.9, -.3, 1.75)], .008, w2, 6)]
# ---------------------------------------------------------------- invented hatchback
def car(c='#8a8f92', nm=''):
    bd = col(c, .22, .25); K = col('#161617', .55); ch = col('#b3b4b1', .2, 1); O = []; hw = .83; X = np.array([-1.80, -1.785, -1.74, -1.64, -1.45, -1.2, -.9, -.6, -.3, 0, .3, .6, .85, 1.05, 1.25, 1.45, 1.60, 1.72, 1.785, 1.80])
    W = np.interp(X, [-1.80, -1.785, -1.74, -1.64, -1.4, -.5, .5, 1.2, 1.5, 1.66, 1.75, 1.8], [.60, .66, .73, .785, .82, .83, .83, .815, .77, .70, .61, .50]); BZ = np.interp(X, [-1.8, -1.6, -1.2, .6, 1.0, 1.4, 1.65, 1.8], [.93, .96, .955, .915, .90, .82, .72, .62]); LZ = np.interp(X, [-1.8, -1.5, 1.5, 1.8], [.34, .22, .22, .30]); rows = []
    for x, w, b, l in zip(X, W, BZ, LZ):
        h = b - l; p = [(.0, l + .0), (w * .80, l), (w * .945, l + .03), (w * .985, l + h * .22), (w, l + h * .48), (w * .992, l + h * .66), (w * .978, l + h * .84), (w * .945, l + h * .945), (w * .87, l + h * .995), (w * .55, b + .022), (0, b + .034)]; q = spline(p, 3); rows.append([(x, y, z) for y, z in q] + [(x, -y, z) for y, z in q[-2:0:-1]])
    G_ = np.array(rows); b = grid('body', G_, True, c=bd); n = G_.shape[1]; caps = [obj('cap', np.vstack([G_[i], G_[i].mean(0, keepdims=True)]), [((j + 1) % n, j, n) if i == 0 else (j, (j + 1) % n, n) for j in range(n)], None, True) for i in (0, -1)]; b = join([b] + [paint(k, bd) for k in caps], 'body'); bm = bmesh.new(); bm.from_mesh(b.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bm.to_mesh(b.data); bm.free(); recalc(b); mod(b, 'SUBSURF', levels=1, render_levels=1); b = apply(b)
    for x in (1.17, -1.22): b = boolean(b, cyl('cut', .335, 2.4, (x, 0, .285), None, 48, 'Y'))
    repaint(b, col('#0c0b0b', .95, 0., .15), lambda x, y, z: min(math.hypot(x - 1.17, z - .285), math.hypot(x + 1.22, z - .285)) < .3345); repaint(b, K, lambda x, y, z: z < .262); smooth_angle(b, 35); O.append(b)
    for x in (1.17, -1.22):
        for q in (1, -1): yy = .82 if x > 0 else .825; O.append(T([(x + .34 * math.cos(t), q * (yy - .012 - .03 * max(0, x + .34 * math.cos(t) - 1.2)), .285 + .34 * math.sin(t)) for t in np.linspace(-.05, pi + .05, 24)], .011, bd, 6)); O.append(wheel(.285, .175, (x, q * .725, .285), '#9b9da0', .66, 7, side=q, seg=40))
    xs = [0, .10, .16, .47, .53, .84, .90, 1]; ys = [0, .06, .5, .94, 1]; lv = [(.90, -1.66, 1.02, .765, .20), (.965, -1.655, .90, .755, .20), (1.02, -1.64, .80, .74, .20), (1.36, -1.50, .20, .635, .20), (1.41, -1.46, .10, .615, .20), (1.45, -1.38, -.02, .57, .22), (1.475, -1.24, -.16, .48, .24)]
    gz = lambda z: 1.02 < z < 1.36
    O.append(tower('gh', lv, xs, ys, lambda x, y, z: bd, [(lambda x, y, z, nx, ny: gz(z) and nx > .35 and abs(y) < .60, 'glass'), (lambda x, y, z, nx, ny: gz(z) and nx < -.5 and abs(y) < .60, 'glass')] + [(lambda x, y, z, nx, ny, q=q, a=a, bb=bb: gz(z) and ny * q > .6 and a < (x - (-1.64 + .41 * (z - 1.02))) / (2.44 - 2.17 * (z - 1.02)) < bb, 'glass') for q in (1, -1) for a, bb in ((.18, .47), (.53, .82))], crown=.022, inset=.016, depth=-.008, nc=6))
    for q in (1, -1):
        sd = lambda x, z, q=q: (x, q * (np.interp(x, X, W) * np.interp((z - .22) / .72, [0, .22, .48, .66, .84, .95, 1], [.945, .985, 1, .992, .978, .945, .9]) + .0015), z)
        for xx in ((-.93, -.90, -.86), (-.12, -.10, -.08), (.80, .80, .74)): O.append(T([sd(xx[0], .33), sd(xx[1], .60), sd(xx[2], .88)], .0045, K, 5))
        O += [T([sd(x, .33) for x in np.linspace(-.93, .80, 9)], .0045, K, 5), T([sd(x, .52) for x in np.linspace(-.86, .82, 11)], .012, K, 6), T([tuple(np.array(sd(x, .79)) + [0, q * .014, 0]) for x in (-.30, -.24, -.18)], .009, bd, 8), T([tuple(np.array(sd(x, .79)) + [0, q * .014, 0]) for x in (.60, .66, .72)], .009, bd, 8), sculpt('mir', S().add(ell((.72, q * .87, .985), (.05, .085, .055))).add(chain([(.70, q * .75, .95), (.71, q * .83, .97)], .02), .02), (.6, min(q * .7, q * 1.0), .9), (.82, max(q * .7, q * 1.0), 1.06), .012, 350, bd)]
        O.append(setm(sculpt('hl', S().add(chain([(1.60, q * .64, .70), (1.715, q * .52, .66), (1.755, q * .42, .635)], [.055, .05, .03], .055)), (1.4, min(q * .3, q * .8), .5), (1.85, max(q * .3, q * .8), .8), .011, 500, 0), head_e())); O.append(setm(sculpt('tl', S().add(chain([(-1.74, q * .62, .93), (-1.755, q * .66, .74)], [.055, .05], .05)), (-1.85, min(q * .5, q * .8), .6), (-1.6, max(q * .5, q * .8), 1.02), .012, 400, 0), tail_e())); O.append(sph(.045, (1.70, q * .56, .42), ch, 14, (.5, 1, 1)))
    O += [B((.05, .72, .085), (1.785, 0, .62), K, .02), *[B((.02, .68, .010), (1.812, 0, .60 + .02 * i), ch, .003) for i in range(3)], B((.06, .95, .13), (1.775, 0, .42), K, .03), decal('plate_w', (1.822, 0, .505), .42, .09), decal('plate_w', (-1.812, 0, .70), .42, .09, '-X'), B((.05, 1.1, .12), (-1.79, 0, .40), K, .03), B((.03, .46, .025), (-1.80, 0, .79), ch, .008), T([(-1.44, -.4, 1.44), (-1.50, 0, 1.46), (-1.44, .4, 1.44)], .016, bd), T([(-1.1, 0, 1.49), (-1.35, 0, 1.66)], .003, K, 5), T([(.86, .1, 1.0), (.62, .55, 1.11)], .006, K, 5), T([(.86, -.42, 1.0), (.64, .05, 1.11)], .006, K, 5), B((2.2, 1.4, .05), (-.4, 0, .45), K, .01), B((.35, 1.3, .22), (.55, 0, .85), K, .05), T([(.28 + .05 * math.sin(t), -.34 + .17 * math.cos(t), .93 + .16 * math.sin(t)) for t in np.linspace(0, 2 * pi, 18, endpoint=False)], .012, K, 6, True)]
    s = col('#5f594f', .85); O += [x for y in (.34, -.34) for x in (B((.48, .48, .13), (-.12, y, .60), s, .05), B((.12, .46, .55), (-.40, y, .90), s, .05, (0, -.2, 0)), B((.08, .24, .15), (-.47, y, 1.22), s, .035))] + [B((.45, 1.2, .13), (-1.0, 0, .62), s, .05), B((.12, 1.2, .5), (-1.3, 0, .88), s, .05, (0, -.25, 0))] + driver((-.14, -.34, .64), '#5a6a7a'); return O

def build_vehicles(want):
    import traceback
    L = {}; made = {'auto_rickshaw': (auto, .08, .42, .3), 'auto_rickshaw_mh': (lambda: auto(True), .08, .42, .3), 'bus_state': (bus, .10, .45, .5), 'truck_lorry': (lorry, .12, .45, .5), 'motorbike': (motorbike, .07, .35, .18), 'scooter': (scooter, .07, .35, .18), 'bicycle': (bicycle, .07, .35, .18), 'motorbike_rider': (motorbike_rider, .07, .3, .18), 'bicycle_rider': (bicycle_rider, .07, .3, .18), 'tractor_trolley': (tractor, .12, .5, .5), 'bullock_cart': (cart, .08, .35, .3), 'car_hatch': (car, .05, .4, .25)}
    for n, (f, *d) in made.items():
        if not want(n): continue
        before = set(bpy.data.objects)
        try: pack(n, f(), *d)
        except Exception:
            traceback.print_exc(); print('FAILED', n, flush=True)
            for o in [o for o in bpy.data.objects if o not in before]: bpy.data.objects.remove(o)
    L['auto_rickshaw'] = [dict(kind='POINT', at=(-.6, 0, 1.45), power=5, color=(1, .8, .5), size=.04)]; L['truck_lorry'] = [dict(kind='POINT', at=(3.0, 0, 2.3), power=6, color=(1, .5, .3), size=.05)]
    L['bus_state'] = [dict(kind='AREA', at=(x, -.05, 2.76), power=26, color=(.85, .95, 1), size=.6, size_y=.08) for x in (-3.4, -1.2, 1.0, 3.2)]; return L
