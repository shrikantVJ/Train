"""WAP-7 electric locomotive. Original model; proportions from published dimensions, details approximate.
The loco is 180 degree symmetric: one `end` (x>0 half) is modelled and instanced for the rear, plus a `mid` group (roof plant, underframe).
Usage: tools/slot.sh python3 blender/assets/wap7.py [--nobake] [--prev a,b,c]"""
import sys; sys.path[:0] = ['/home/user/work/khidki/blender/assets', '/home/user/work/khidki/blender/lib']
from wap7_lib import *; from specs import WAP7; import wap7_tex as tx
NOBAKE = '--nobake' in sys.argv; PREVS = (sys.argv[sys.argv.index('--prev') + 1].split(',') if '--prev' in sys.argv else []); pi = math.pi
reset(7); R180 = Matrix.Rotation(pi, 4, 'Z'); NUM, SHED = '30584', 'KALYAN'
# ------------------------------------------------------------------ materials
def paint(name, col, rough_mul=1.):
    m = mat(name, col, .35); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); im = lambda f, cs: (lambda t: (setattr(t, 'image', bpy.data.images.load(f'{tx.D}/{f}.png', check_existing=True)), setattr(t.image.colorspace_settings, 'name', cs), t)[-1])(nt.nodes.new('ShaderNodeTexImage'))
    a = im('body_a', 'sRGB'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; c = b.inputs['Base Color'].default_value[:]; nt.links.new(a.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = c; nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    n = im('body_n', 'Non-Color'); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    o = im('body_orm', 'Non-Color'); sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(o.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], b.inputs['Roughness']); nt.links.new(sp.outputs[2], b.inputs['Metallic']); return m
XS = [.62, 1.9, 3.18, 4.46, 5.74]                       # louvre centres on the sloping cantrail, front half
WINM = [2.54, 4.46]                                     # small machine-room windows
seams = [.02, 1.26, 2.54, 3.82, 5.10, 6.38, 7.45]
src = [(x - .46, x + .46, 3.0, .75) for x in XS] + [(6.6, 7.3, 1.45, .7), (7.78, 8.72, 2.18, .6)] + [(x - .17, x + .17, 2.40, .55) for x in WINM]
tx.save(seams, src, [(a + .13, b + .1, z, k) for a, b, z, k in src], [(-.35, .35, 1.8, .5), (-1.2, -.8, 1.8, .55), (.8, 1.2, 1.8, .55), (-1.1, 1.1, 2.42, .45)]); tx.dials()
WHITE = paint('WAP_white', '#e9e6da'); RED = paint('WAP_red', '#b3161c')
ROOF = mat('T_painted_metal__roof', '#8f918c', .6); BLK = mat('T_painted_metal__chassis', '#24262a', .55); GREY = mat('T_painted_metal__grey', '#6d7378', .5); CREAM = mat('T_painted_metal__cab', '#c9cbb8', .55); DESK = mat('T_painted_metal__desk', '#4d5a60', .52); YEL = mat('T_painted_metal__yellow', '#e0a81c', .5)
STEEL = mat('T_steel_worn__bare', '#a9adb0', .42, .9); BRIGHT = mat('METAL_bright', '#d5d7d8', .22, 1.); RUB = mat('RUBBER_black', '#15161a', .82); DARK = mat('VOID_dark', '#07080a', .92); CER = mat('CERAMIC_brown', '#5a2316', .16, 0, coat=.6); COP = mat('METAL_copper', '#a8633a', .4, .95); SEAT = mat('T_rexine__seat', '#2d3a4a', .6); LRED = mat('DECAL_red', '#b8151b', .42); LWHT = mat('DECAL_white', '#f0eee6', .43); CARB = mat('CARBON_strip', '#26282b', .5, .3)
RCOCK = mat('T_painted_metal__redcock', '#b01a1a', .45); GCOCK = mat('T_painted_metal__greencock', '#1d6b3a', .45); HOGM = mat('T_painted_metal__orange', '#c75a14', .5)
GLASS = mat('GLASS_cab', (.055, .085, .08), .04, 0, alpha=.24, spec=.7); LENS = mat('LENS_dead', '#b9bec2', .12, .85)
EH = mat('EMIT_headlight', (1, .97, .9), .3, emit=(1, .95, .84), emit_strength=14.); EW = mat('EMIT_marker_white', (1, .98, .95), .31, emit=(1, .96, .88), emit_strength=5.); ER = mat('EMIT_tail_red', (.7, .02, .02), .32, emit=(1, .04, .02), emit_strength=5.); EL = mat('EMIT_cab_lamp', (1, 1, .95), .4, emit=(1, .95, .82), emit_strength=2.)
def sheet():
    m = mat('EMIT_cab_dials', (1, 1, 1), .28, emit=(1, 1, 1), emit_strength=.9); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for f, k in (('dials', 'Base Color'), ('dials_e', 'Emission Color')): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{tx.D}/{f}.png'); nt.links.new(t.outputs[0], b.inputs[k])
    return m
DIAL = sheet()
# ------------------------------------------------------------------ body surface
HW = 1.545; LV = [(1.22, 9.51, 1.18, 1.545), (2.32, 9.64, 1.18, 1.545), (2.95, 9.40, 1.18, 1.545), (3.42, 9.22, 1.18, 1.387), (3.56, 9.12, 1.08, 1.25), (3.65, 8.95, .95, 1.08), (3.69, 8.72, .80, .90)]; VS = .22 / 1.18
def level(z):
    for a, b in zip(LV, LV[1:]):
        if a[0] <= z <= b[0]: t = (z - a[0]) / (b[0] - a[0]); return tuple(p + (q - p) * t for p, q in zip(a, b))
    return LV[-1] if z > 3 else LV[0]
def outline(xc, y1, hw, x0, ins=0., n=10):
    xc -= ins; hw -= ins; y1 = min(y1, hw - .08); f = lambda y: xc - VS * y; P0 = Vector((f(y1), y1)); C = Vector((f(hw), hw)); P2 = Vector((f(hw) - .30, hw)); half = [(f(0), 0.)] + [tuple(P0 * (1 - t) ** 2 + C * 2 * t * (1 - t) + P2 * t * t) for t in [j / n for j in range(n + 1)]] + [(x0, hw)]
    return [(x, -y) for x, y in half[:0:-1]] + half
def loft(name, levels, x0, ins=0., crown=.018, K=6):
    V = []; Fc = []; n = 0; rows = []
    for z, xc, y1, hw in levels: o = outline(xc, y1, hw, x0, ins); n = len(o); rows.append(len(V)); V += [(x, y, z) for x, y in o]
    for a, b in zip(rows, rows[1:]): Fc += [(a + i, a + i + 1, b + i + 1, b + i) for i in range(n - 1)] + [(a + n - 1, a, b, b + n - 1)]
    for r, up in ((rows[0], 0), (rows[-1], 1)):              # caps: strips from left to right point pairs
        m = n // 2; z = V[r][2]; g = []
        for i in range(m): p, q = r + i, r + n - 1 - i; y = V[p][1]; x = V[p][0]; ids = [p]; [(ids.append(len(V)), V.append((x, y - 2 * y * k / K, z + (crown * (1 - (2 * k / K - 1) ** 2) if up else 0)))) for k in range(1, K)]; g.append(ids + [q])
        for a, b in zip(g, g[1:]): Fc += [(a[k], a[k + 1], b[k + 1], b[k]) for k in range(K)]
        Fc.append(tuple(g[-1]) + (r + m,)); Fc += [tuple([g[0][k] for k in range(K, -1, -1)])] if K > 1 else []
        if up: V[r + m] = (V[r + m][0], 0, V[r + m][2])
    o = obj(name, V, Fc); bm = bmesh.new(); bm.from_mesh(o.data)
    big = [f for f in bm.faces if all(abs(v.co.x - x0) < 1e-6 for v in f.verts)]; bmesh.ops.dissolve_faces(bm, faces=big) if len(big) > 1 else None
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
Xh, Yh, Zh = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
def nose(y, z, off=0.):
    """Frame on the front face: X to the viewer's right (+Y), Y up, Z outward."""
    xc = level(z)[1]; a, b = (LV[0], LV[1]) if z < 2.32 else (LV[1], LV[3]) if z < 3.42 else (LV[3], LV[4]); s = 1 if y > 0 else -1 if y < 0 else 0; u = Vector((-VS * s, 1, 0)).normalized(); w = Vector(((b[1] - a[1]) / (b[0] - a[0]), 0, 1)); n = u.cross(w).normalized(); w = n.cross(u); return basis(Vector((xc - VS * abs(y), y, z)) + n * off, u, w, n)
def side(s, x, z, off=0.):
    """Frame on a body side (s=1 left): X along the side to the viewer's right, Y up, Z outward."""
    if z <= 2.95: n = Vector((0, s, 0)); w = Zh; y = HW
    else: a = math.atan2(.158, .47); n = Vector((0, s * math.cos(a), math.sin(a))); w = Vector((0, -s * math.sin(a), math.cos(a))); y = HW - (z - 2.95) * .158 / .47
    return basis(Vector((x, s * y, z)) + n * off, Vector((-s, 0, 0)), w, n)
def wsf(s): M = nose(s * .60, 2.885); return M
WS_W, WS_H, WS_R = 1.02, .92, .09
SW = (8.24, 2.55, .86, .62)                                 # cab side window x, z, w, h
DR = (6.92, 2.075, .66, 1.62)                               # door
# shell and cutters
MI = [WHITE, RED, ROOF, CREAM, DARK, BLK]
shell = loft('shell', LV, -.12); mod(shell, 'BEVEL', width=.022, segments=3, limit_method='ANGLE', angle_limit=.21, use_clamp_overlap=True); shell = apply(shell)
for m in MI: shell.data.materials.append(m)
def cut(geos, mi):
    g = Group('c')
    for a, M in geos: g.add(a, MI[mi], M)
    me = bpy.data.meshes.new('c'); me.from_pydata(np.concatenate(g.V).tolist(), [], g.F)
    for m in MI: me.materials.append(m)
    me.polygons.foreach_set('material_index', [mi] * len(me.polygons)); c = link(bpy.data.objects.new('c', me)); recalc(c); boolean(shell, c)
cav = loft('cav', [l for l in [(1.40,) + level(1.40)[1:], LV[1], LV[2], LV[3], (3.52,) + level(3.52)[1:]]], 7.36, .075, 0.)
for m in MI: cav.data.materials.append(m)
cav.data.polygons.foreach_set('material_index', [3] * len(cav.data.polygons)); shell = boolean(shell, cav)
D3 = lambda M, z: M @ Matrix.Translation((0, 0, z))
def ringcut(w, h, t, d, r): V, Fc = pring(w, h, t, d, r, .0005); return V, Fc
cuts = [(pext(rrect(WS_W, WS_H, WS_R, 6), .3), D3(wsf(s), -.2)) for s in (1, -1)] + [(pext(rrect(SW[2], SW[3], .08, 5), .3), D3(side(s, SW[0], SW[1]), -.2)) for s in (1, -1)]
cut(cuts, 3); shell = bpy.context.view_layer.objects.active
cut([(pext(rrect(1.0, .37, .02, 2), .2), D3(side(s, x, 3.19), -.055)) for s in (1, -1) for x in XS] + [(pext(rrect(.36, .50, .06, 4), .2), D3(side(s, x, 2.66), -.045)) for s in (1, -1) for x in WINM] + [(pext(rrect(.40, .56, .06, 4), .2), D3(side(s, DR[0], 2.50), -.045)) for s in (1, -1)], 4); shell = bpy.context.view_layer.objects.active
cut([(ringcut(DR[2] + .012, DR[3] + .012, .010, .2, .07), D3(side(s, DR[0], DR[1]), -.02)) for s in (1, -1)] + [(ringcut(.012 + 1.5, .012 + .30, .008, .2, .03), D3(side(s, 3.18, 1.50), -.012)) for s in (1, -1)], 4); shell = bpy.context.view_layer.objects.active
BZ = (1.66, 2.20)
bm = bmesh.new(); bm.from_mesh(shell.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), dist=1e-5, clear_inner=True)
for z in (1.45, BZ[0], 1.93, BZ[1], 2.42, 2.68, 2.9, 3.40): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), dist=1e-4)
for i in range(1, 30): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(i * .32, 0, 0), plane_no=(1, 0, 0), dist=1e-4)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
for f in bm.faces:
    if f.material_index == 0: c = f.calc_center_median(); f.material_index = 5 if c.z < 1.2215 else 2 if c.z > 3.40 and c.x < 9.0 and f.normal.z > .5 else 1 if BZ[0] < c.z < BZ[1] else 0
bm.to_mesh(shell.data); bm.free()
def atlas(uv, co, nr, mi, me):
    p = np.isin(mi, [i for i, m in enumerate(me.materials) if m and m.name.startswith('WAP_')]); no = nr[:, 0] > .72; k = np.where(no, 2, np.where(co[:, 1] > 0, 0, 1)); x = np.where(no, co[:, 1] + 1.65, co[:, 0]); y = k * tx.ROW + (tx.ZT - co[:, 2]) * tx.S; a = np.stack([x * tx.S / tx.W, 1 - y / tx.H], 1); return np.where(p[:, None], a, uv)
end = Group('end'); end.absorb(shell)
# ------------------------------------------------------------------ front
glass = Group('glass')
def wiper(par, s, name):
    M = D3(wsf(s), .035) @ T(s * .30, -WS_H / 2 - .035, 0); e = empty(name, par, M); g = Group(name + '_mesh'); a = math.radians(158 if s > 0 else 22)
    d = Vector((math.cos(a), math.sin(a), 0)); g.cyl(.022, .05, T(0, 0, .0), BLK, 16, b=.004); g.tube([d * -.05 + Vector((0, 0, .02)), d * .28 + Vector((0, 0, .03)), d * .52 + Vector((0, 0, .012))], .0075, BLK, 8); q = Vector((-d.y, d.x, 0))
    c = d * .50 + Vector((0, 0, -.002)); X = d; g.box((.56, .012, .012), basis(c, X, q, Zh), BLK, .002); g.box((.56, .006, .02), basis(c + Vector((0, 0, -.014)), X, q, Zh), RUB, .001); return e, g.build(e)
for s in (1, -1):
    M = wsf(s); end.add(pring(WS_W + .07, WS_H + .07, .055, .022, WS_R + .03, .006, 6), RUB, D3(M, -.004)); end.add(pring(WS_W + .012, WS_H + .012, .02, .05, WS_R, .003, 6), BLK, D3(M, -.05)); glass.add(pext(rrect(WS_W - .01, WS_H - .01, WS_R, 6), .012), GLASS, D3(M, -.022))
def lampbox(M, w, h, lamps, r, g=end):
    g.add(pext(rrect(w + .05, h + .05, .05, 5), .014, .004), BLK, M); g.add(pext(rrect(w, h, .045, 5), .05, .010), BRIGHT, M); g.bolts(D3(M, .012), STEEL, w + .02, h + .022, 4, 2, .006)
    for dx, _ in lamps: g.add(plathe(((r + .014, .048), (r + .014, .060), (r + .002, .064), (r, .058), (r * .9, .046), (r * .45, .028), (.001, .024)), 28, False), LENS, M @ T(dx, 0, 0))
LAMPS = {}
def lens(name, m, M, dx, r):
    g = LAMPS.setdefault(name, Group(name)); g.add(plathe(((r * .97, .052), (r * .8, .0575), (r * .45, .0615), (.001, .0625)), 24, False), m, M @ T(dx, 0, 0))
MH = nose(0, 1.93, .002); end.add(pext(rrect(.61, .32, .05, 5), .065, .004), BLK, D3(MH, -.062)); lampbox(MH, .56, .27, [(-.135, 0), (.135, 0)], .098); [lens('EMIT_headlight', EH, MH, d, .098) for d in (-.135, .135)]
for s in (1, -1): M = nose(s * .97, 1.93); lampbox(M, .33, .17, [(-.078, 0), (.078, 0)], .056); lens('EMIT_marker_white', EW, M, -s * .078, .056); lens('EMIT_tail_red', ER, M, s * .078, .056)
# amber flasher on the brow and a small LED ditch lamp each side
end.add(plathe(((.05, 0), (.05, .02), (.042, .03), (.042, .07), (.03, .092), (.001, .1)), 20), mat('LENS_amber', '#d9790f', .15, coat=.5), T(9.0, 0, 3.655)); end.cyl(.06, .02, T(9.0, 0, 3.66), BLK, 24, b=.004)
# HOG coupler sockets between headlight and markers, with capped plugs and looped cable
for s in (1, -1):
    M = nose(s * .545, 1.86); end.box((.20, .24, .05), D3(M, .025), BLK, .008); end.box((.17, .19, .10), D3(M, .07), HOGM, .014, 3); end.cyl(.066, .05, D3(M, .13), BLK, 24, b=.006); end.cyl(.03, .02, D3(M, .16), STEEL, 6); end.bolts(D3(M, .05), STEEL, .172, .214, 2, 3, .006); end.box((.03, .16, .02), D3(M, .165) @ T(-.0, .02, 0), STEEL, .004)
    end.tube([M @ Vector((0, -.09, .08)), M @ Vector((0, -.20, .10)), M @ Vector((-s * .05, -.32, .07)), M @ Vector((-s * .07, -.56, .05))], .021, RUB, 12, .12)
    # grab rails under the windscreen and at the corners
    r = [nose(s * .10, 2.27) @ Vector((0, 0, 0)), nose(s * .10, 2.27) @ Vector((0, 0, .06)), nose(s * 1.12, 2.27) @ Vector((0, 0, .06)), nose(s * 1.12, 2.27) @ Vector((0, 0, 0))]; end.tube(r, .013, BRIGHT, 10, .04)
    for y in (.10, .60, 1.12): N = nose(s * y, 2.27); end.cyl(.026, .008, D3(N, .004), STEEL, 16, b=.002); end.cyl(.009, .06, D3(N, .03), BRIGHT, 8)
    v = [nose(s * 1.13, 1.36) @ Vector((0, 0, a)) for a in (0, .065)] + [nose(s * 1.13, 1.78) @ Vector((0, 0, a)) for a in (.065, 0)]; end.tube(v, .012, BRIGHT, 10, .04); [end.cyl(.024, .008, D3(nose(s * 1.13, z), .004), STEEL, 14) for z in (1.36, 1.78)]
    # inspection covers, drain slots, horn grille
    M = nose(s * .72, 1.42); end.box((.34, .22, .014), D3(M, .005), WHITE, .006); end.bolts(D3(M, .011), STEEL, .30, .18, 4, 3, .0055)
E1 = lambda t, h, M, m: end.add(ptext(t, h), m, M)
def wrapped(t, h, z, m):
    """Lettering that follows the shallow V of the nose."""
    V, Fc = ptext(t, h); end.add((np.array([(nose(y if abs(y) > 1e-4 else 1e-4, z + w, .005) @ Vector((0, 0, 0)))[:] for y, w, _ in V]), Fc), m)
wrapped(NUM, .15, 1.53, LRED); E1('KYN', .07, nose(-.72, 1.42, .017), LRED); E1('WAP 7', .06, nose(.72, 1.42, .017), LRED)
# headstock, buffers, coupler pocket
end.box((.24, 2.96, .46), T(9.63, 0, 1.075), BLK, .018, 3); end.box((.30, 2.9, .03), T(9.63, 0, 1.318), STEEL, .006); 
for i in range(22): end.box((.24, .012, .006), T(9.63, -1.36 + i * .1295, 1.335), STEEL, .002, 1)
fr = lambda y, z, x=9.75: basis((x, y, z), Yh, Zh, Xh)
end.bolts(fr(0, 1.075), STEEL, 2.84, .38, 24, 2, .011)
for s in (1, -1):
    y = s * .978; end.box((.42, .36, .03), fr(y, 1.105, 9.765), BLK, .008); end.bolts(fr(y, 1.105, 9.78), STEEL, .34, .28, 2, 2, .02); end.add(plathe(((.155, 0), (.155, .03), (.125, .05), (.118, .19), (.126, .20), (.126, .235), (.098, .24)), 32), BLK, fr(y, 1.105, 9.78)); end.cyl(.088, .24, fr(y, 1.105, 10.10), STEEL, 28); end.add(plathe(((.10, 0), (.20, .012), (.232, .02), (.236, .032), (.228, .046), (.15, .058), (.06, .0635), (.001, .064)), 40), STEEL, fr(y, 1.105, 10.217)); end.add(plathe(((.135, 0), (.12, .002), (.08, .0045), (.001, .005)), 24, False), mat('GREASE_dark', '#2a2219', .34, .3), fr(y, 1.105, 10.2745))
    for dy, col, z in ((.62, RCOCK, .93), (.40, GCOCK, .93)):   # brake pipe and feed pipe hoses
        yy = s * dy; end.cyl(.03, .10, fr(yy, z, 9.79), BLK, 16); end.box((.05, .05, .09), T(9.86, yy, z), BLK, .012); end.cyl(.032, .05, T(9.86, yy, z - .06), STEEL, 6); end.tube([(9.86, yy, z + .05), (9.86, yy + s * .015, z + .10), (9.93, yy + s * .02, z + .11)], .008, col, 8, .02); pts = [(9.86, yy, z - .08), (9.90, yy, z - .26), (9.98, yy - s * .05, z - .42), (10.05, yy - s * .13, z - .36), (10.06, yy - s * .16, z - .20)]; end.tube(pts, .021, RUB, 12, .16, k=7); end.cyl(.027, .05, T(9.863, yy, z - .10), STEEL, 12); end.box((.05, .035, .10), T(10.06, yy - s * .16, z - .16), STEEL, .01); end.box((.012, .05, .07), T(10.085, yy - s * .16, z - .15), col, .004)
    end.box((.34, .40, .025), T(9.80, s * 1.33, .62), STEEL, .006); [end.box((.03, .03, .34), T(9.66 + k * .28, s * 1.33 + 0 * k, .79), BLK, .005) for k in (0, 1)]; [end.box((.02, .38, .008), T(9.68 + k * .06, s * 1.33, .636), STEEL, .002, 1) for k in range(5)]
    # uncoupling lever
    end.tube([(9.80, s * .20, 1.40), (9.82, s * .5, 1.40), (9.82, s * 1.18, 1.40), (9.86, s * 1.34, 1.30), (9.86, s * 1.34, 1.12)], .011, STEEL, 8, .06); [end.box((.05, .03, .08), T(9.80, s * k, 1.375), BLK, .006) for k in (.30, 1.12)]
end.add(pring(.46, .40, .05, .07, .03, .006), BLK, fr(0, 1.09)); end.box((.36, .30, .02), fr(0, 1.09, 9.752), DARK, .002); end.bolts(fr(0, 1.09, 9.82), STEEL, .41, .35, 4, 4, .013); end.box((.30, .34, .05), T(9.90, 0, .905), BLK, .008); end.box((.18, .24, .02), T(9.90, 0, .935), STEEL, .004)
cbc = Group('cbc_head'); cbc.box((.34, .15, .16), T(9.90, 0, 1.075), STEEL, .025, 3)
knk = tuple((x, y) for x, y in [(0, -.15), (.05, -.20), (.13, -.21), (.17, -.17), (.165, -.12), (.12, -.09), (.10, -.03), (.13, .02), (.20, .05), (.245, .09), (.25, .14), (.21, .175), (.13, .18), (.06, .165), (0, .13)]); cbc.add(pext(knk, .30, .016), STEEL, T(10.04, 0, .925)); cbc.add(pext(tuple((.075 * math.cos(a), .06 * math.sin(a)) for a in [k * pi / 8 for k in range(16)]), .35, .012), STEEL, T(10.17, .115, .90)); cbc.cyl(.022, .42, T(10.15, .125, 1.08), BRIGHT, 14, b=.005); cbc.tube([(10.05, 0, 1.23), (10.02, 0, 1.33), (9.88, 0, 1.40)], .012, STEEL, 8, .04)
# cattle guard: raked V plough with vertical flats
def cg(y, z): return Vector((9.86 - .24 * abs(y) / 1.3 + .20 * (.80 - z) / .60, y, z))
for z, b in ((.80, .075), (.50, .05), (.205, .09)):
    for s in (1, -1): a, c = cg(s * .0, z), cg(s * 1.34, z); X = (c - a).normalized(); Z = X.cross(Zh) * (1 if s < 0 else -1); mid = (a + c) / 2; end.box(((c - a).length + .012, b, .022), basis(mid, X, Zh, X.cross(Zh)), BLK, .005)
for i in range(17):
    y = -1.28 + i * .16; a, c = cg(y, .19), cg(y, .82); Z = (c - a).normalized(); X = (Xh - Z * Xh.dot(Z)).normalized(); end.box((.055, .014, .64), basis((a + c) / 2 + X * -.02, X, Z.cross(X), Z), BLK, .004, 1); end.bolt(basis(cg(y, .80) + Vector((.012, 0, 0)), Yh, Zh, Xh), STEEL, .012, .01)
for s in (1, -1):
    for y in (.5, 1.2): end.tube([(9.55, s * y, .90), cg(s * y, .5) + Vector((-.03, 0, 0))], .022, BLK, 10); end.box((.10, .10, .10), T(9.76, s * y, .84), BLK, .01)
    end.box((.012, .42, .19), T(9.80, s * 1.10, .115), RUB, .003)   # rail guard flaps
# ------------------------------------------------------------------ body sides (front half)
for s in (1, -1):
    for x in XS:                                                    # intake louvres
        M = side(s, x, 3.19); end.add(pring(1.05, .42, .045, .018, .03, .004, 3), GREY, D3(M, -.003)); end.bolts(D3(M, .014), STEEL, 1.01, .38, 9, 3, .006)
        for k in range(11): end.box((.99, .042, .0045), M @ T(0, -.165 + k * .033, -.022, math.radians(-48)), GREY, .001, 1)
        for k in (-.25, .25): end.box((.012, .37, .03), M @ T(k, 0, -.02), GREY, .002, 1)
    for x in WINM: M = side(s, x, 2.66); end.add(pring(.42, .56, .045, .02, .08, .006, 5), RUB, D3(M, -.004)); glass.add(pext(rrect(.35, .49, .055, 4), .008), GLASS, D3(M, -.016))
    # door furniture
    M = side(s, DR[0], 2.50); end.add(pring(.46, .62, .045, .02, .08, .006, 5), RUB, D3(M, -.004)); glass.add(pext(rrect(.39, .55, .055, 4), .008), GLASS, D3(M, -.016)); fx = s
    M = side(s, DR[0], 1.95); end.box((.06, .17, .012), M @ T(fx * .24, 0, .005), STEEL, .004); end.tube([M @ Vector((fx * .24, .03, 0)), M @ Vector((fx * .24, .03, .055)), M @ Vector((fx * .11, .03, .055))], .011, BRIGHT, 10, .02); end.cyl(.014, .012, M @ T(fx * .24, -.05, .012), BRIGHT, 14)
    for z in (1.45, 2.05, 2.72): N = side(s, DR[0], z); end.cyl(.014, .13, N @ T(-fx * .345, 0, .012, pi / 2), STEEL, 12, b=.003); end.box((.09, .05, .008), N @ T(-fx * .30, 0, .003), STEEL, .002)
    end.box((.76, .07, .02), side(s, DR[0], 1.245) @ T(0, 0, .03), STEEL, .005); end.box((.80, .03, .035), side(s, DR[0], 2.925) @ T(0, 0, .015), GREY, .006)
    for dx in (-.47, .47):                                          # long handrails beside the door
        N = side(s, DR[0] + dx, 1.9); end.tube([N @ Vector((0, -.60, 0)), N @ Vector((0, -.60, .075)), N @ Vector((0, .80, .075)), N @ Vector((0, .80, 0))], .0145, BRIGHT, 12, .04); [end.cyl(.03, .009, N @ T(0, k, .005), STEEL, 16, b=.002) for k in (-.60, .10, .80)]; end.cyl(.009, .07, N @ T(0, .10, .035), BRIGHT, 8)
    for z, w in ((.98, .60), (.70, .58), (.42, .54)):                   # hanging steps
        end.box((w, .17, .02), T(DR[0], s * 1.47, z), STEEL, .005); end.box((w, .012, .05), T(DR[0], s * 1.555, z - .012), YEL, .003); [end.box((w - .04, .008, .006), T(DR[0], s * (1.41 + k * .03), z + .012), STEEL, .001, 1) for k in range(5)]
    for dx in (-.30, .30): end.box((.045, .012, .84), T(DR[0] + dx, s * 1.40, .81), BLK, .003); end.box((.045, .15, .012), T(DR[0] + dx, s * 1.47, 1.215), BLK, .003)
    # cab side window: fixed + sliding pane, deep frame, rain lip, mirror
    M = side(s, SW[0], SW[1]); w, h = SW[2], SW[3]; end.add(pring(w + .09, h + .09, .065, .024, .11, .006, 5), BRIGHT, D3(M, -.004)); end.add(pring(w + .012, h + .012, .018, .07, .08, .003, 5), RUB, D3(M, -.074)); end.bolts(D3(M, .019), STEEL, w + .035, h + .035, 6, 4, .005); end.box((.028, h, .03), D3(M, -.028), BRIGHT, .004); end.box((w - .02, .02, .034), M @ T(0, -h / 2 + .012, -.03), BRIGHT, .003)
    for k in (-1, 1): glass.add(pext(rrect(w / 2 - .02, h - .012, .06, 4), .006), GLASS, M @ T(k * w / 4, 0, -.03 - .012 * (k > 0)))
    end.tube([side(s, SW[0] - w / 2 - .10, 2.91) @ Vector((0, 0, .02)), side(s, SW[0] + w / 2 + .12, 2.91) @ Vector((0, 0, .02))], .012, GREY, 8)
    P = side(s, 8.86, 2.62); end.tube([P @ Vector((0, .10, 0)), P @ Vector((0, .12, .15)), P @ Vector((0, -.18, .16)), P @ Vector((0, -.16, 0))], .009, BLK, 8, .03); Q = T(8.875, s * (HW + .165), 2.58, 0, 0, -s * .30); end.box((.035, .15, .26), Q, BLK, .014, 3); end.box((.004, .125, .235), Q @ T(-.018, 0, 0), BRIGHT, .001, 1)
    # cantrail gutter, sole bar, stiffeners
    N = side(s, 4.30, 3.40); end.box((8.58, .016, .045), D3(N, .015), GREY, .004); end.box((8.58, .045, .010), N @ T(0, .0, .035) @ T(0, .012, 0), GREY, .003)
    end.box((9.36, .05, .25), T(4.70, s * 1.505, 1.10), BLK, .008); end.box((9.36, .09, .025), T(4.70, s * 1.50, .985), BLK, .005); end.box((8.9, .02, .022), T(4.45, s * 1.548, 1.222), GREY, .004)
    [end.box((.018, .05, .20), T(.35 + k * .62, s * 1.535, 1.09), BLK, .004, 1) for k in range(15) if abs(.35 + k * .62 - DR[0]) > .4]
    for x in (4.05, 7.95): end.box((.32, .06, .22), T(x, s * 1.53, 1.06), BLK, .012); end.cyl(.055, .07, T(x, s * 1.545, 1.06, pi / 2), DARK, 20); end.add(plathe(((.075, 0), (.075, .012), (.058, .014)), 24, False), YEL, side(s, x, 1.06) @ T(0, 0, .015))
    # access hatch (cut line in the shell), latches, sockets, filler
    M = side(s, 3.18, 1.50); [end.box((.05, .035, .012), M @ T(k, -.11, .006), STEEL, .004) for k in (-.6, 0, .6)]; [end.cyl(.010, .09, M @ T(k, .15, .010, 0, pi / 2), STEEL, 10) for k in (-.5, .5)]
    M = side(s, 5.55, 1.42); end.box((.18, .22, .03), D3(M, .012), BLK, .008); end.cyl(.055, .04, D3(M, .04), YEL, 20, b=.006); end.bolts(D3(M, .027), STEEL, .15, .19, 2, 2, .006)
    # pipes and conduit under the sole bar
    for k, (yy, zz, r, m) in enumerate(((1.44, .945, .017, STEEL), (1.395, .942, .013, BLK), (1.35, .94, .021, BLK))): end.tube([(0, s * yy, zz), (9.45, s * yy, zz)], r, m, 8)
    [end.box((.03, .15, .014), T(.3 + k * .9, s * 1.395, .965), STEEL, .003, 1) for k in range(11)]
    # lettering
    E1(NUM, .17, side(s, 8.24, 1.93, .005), LWHT); E1(SHED, .085, side(s, 8.24, 1.52, .005), LRED); E1('C. RLY', .085, side(s, 8.24, 1.37, .005), LRED)
    # simple original roundel: ring with a wheel of five spokes and a rail bar
    M = side(s, 5.10, 1.93, .004); end.add(plathe(((.205, 0), (.205, .001), (.175, .001), (.175, 0)), 40, False), LWHT, M); end.add(plathe(((.06, 0), (.06, .001), (.03, .001), (.03, 0)), 24, False), LWHT, M); [end.box((.115, .018, .001), M @ T(.115 * math.cos(a), .115 * math.sin(a), 0, 0, 0, a), LWHT, 0) for a in [pi / 2 + k * 2 * pi / 5 for k in range(5)]]
    E1('Lifting point', .035, side(s, 7.95, 1.30, .004), LRED)
# ------------------------------------------------------------------ roof, front half
RZ = 3.70
def insul(g, M, h, r=.055, sheds=6):
    p = [(r * .62, 0), (r * .62, .012)]
    for k in range(sheds): z0 = .015 + (h - .03) * k / sheds; dz = (h - .03) / sheds; p += [(r * .60, z0 + dz * .1), (r * 1.0, z0 + dz * .42), (r * 1.02, z0 + dz * .52), (r * .60, z0 + dz * .72)]
    g.add(plathe(tuple(p + [(r * .6, h - .012), (r * .6, h)]), 20), CER, M); g.cyl(r * .72, .018, M @ T(0, 0, .009), STEEL, 16, b=.003); g.cyl(r * .68, .02, M @ T(0, 0, h - .01), STEEL, 16, b=.003)
def slats(g, M, w, h, n, m=GREY, a=-48): [g.box((w, h / n * 1.25, .004), M @ T(0, (k + .5) * h / n - h / 2, 0, math.radians(a)), m, .001, 1) for k in range(n)]
# cab roof air-conditioner
ax = 7.75; end.box((1.15, 1.30, .05), T(ax, 0, RZ), GREY, .008); end.box((1.05, 1.18, .19), T(ax, 0, RZ + .11), ROOF, .035, 4)
for s in (1, -1): M = basis((ax, s * .595, RZ + .11), (-s, 0, 0), Zh, (0, s, 0)); end.add(pring(.86, .15, .015, .012, .02, .002, 2), BLK, D3(M, -.002)); end.box((.83, .12, .006), D3(M, -.002), DARK, 0); slats(end, D3(M, .004), .83, .12, 6)
end.add(plathe(((.235, 0), (.235, .018), (.215, .020), (.215, .004), (.001, .004)), 36, False), BLK, T(ax, 0, RZ + .205)); [end.add(plathe(((r, .016), (r + .004, .020), (r + .008, .016)), 32, False), STEEL, T(ax, 0, RZ + .205)) for r in (.03, .065, .10, .135, .17, .20)]; [end.box((.44, .008, .006), T(ax, 0, RZ + .222, 0, 0, a), STEEL, .001, 1) for a in (0, pi / 3, 2 * pi / 3)]; [end.box((.17, .055, .004), T(ax, 0, RZ + .214, 0, 0, a) @ T(.105, 0, 0, .5), GREY, .001, 1) for a in [k * pi / 3 for k in range(6)]]
end.bolts(T(ax, 0, RZ + .026), STEEL, 1.11, 1.26, 8, 8, .008); end.tube([(7.15, .4, RZ + .10), (6.95, .4, RZ + .10), (6.95, .4, RZ)], .02, RUB, 10, .05)
# walkway boards, antenna, conduit
for s in (1, -1):
    for x0, x1 in ((.1, 3.6), (3.75, 6.9)):
        L = x1 - x0; end.box((L, .24, .02), T((x0 + x1) / 2, s * .98, RZ + .015), GREY, .004); [end.box((.012, .23, .006), T(x0 + .03 + k * .07, s * .98, RZ + .027), STEEL, .001, 1) for k in range(int(L / .07))]
    end.box((.10, .10, .015), T(8.6, s * .55, RZ + .0), GREY, .004)
end.add(plathe(((.07, 0), (.07, .015), (.055, .03), (.045, .07), (.02, .085), (.001, .088)), 24), GREY, T(8.42, -.35, RZ - .005)); end.cyl(.006, .30, T(8.42, .35, RZ + .15), BLK, 8, .003); end.cyl(.03, .02, T(8.42, .35, RZ), BLK, 14)
# HV line: roof bar on post insulators from the pantograph to the middle
for x in (.55, 2.05, 3.55): insul(end, T(x, -.62, RZ + (0 if x > 3 else .10)), .30 - (0 if x > 3 else .10), .06); end.box((.09, .07, .03), T(x, -.62, RZ + .305), BRIGHT, .008)
end.tube([(0, -.62, RZ + .33), (3.62, -.62, RZ + .33), (4.05, -.60, RZ + .30), (4.45, -.56, RZ + .235)], .016, COP, 12, .12)
end.tube([(4.45, -.56, RZ + .235), (4.58, -.50, RZ + .17), (4.72, -.44, RZ + .215)], .012, COP, 10, .05)
# roof joints, lifting eyes, vents, patches
RUST = mat('T_painted_metal__roofstain', '#6e5a4a', .7)
for x in (3.72, 6.95):
    end.box((.07, 2.0, .012), T(x, 0, RZ + .012), ROOF, .003); [end.bolt(T(x + d, -.96 + k * .08, RZ + .016), STEEL, .008) for k in range(25) for d in (-.022, .022)]
for s in (1, -1):
    for x in (2.75, 4.25, 6.72): end.tube([(x - .06, s * .80, RZ), (x - .06, s * .80, RZ + .07), (x + .06, s * .80, RZ + .07), (x + .06, s * .80, RZ)], .012, STEEL, 8, .04); end.box((.18, .07, .01), T(x, s * .80, RZ + .01), GREY, .003)
    end.box((2.6, .05, .012), T(5.2, s * .62, RZ + .012), GREY, .003)
    end.add(plathe(((.075, 0), (.075, .05), (.12, .055), (.125, .07), (.10, .095), (.05, .11), (.001, .113)), 28), GREY, T(6.55, s * .30, RZ)); end.tube([(6.85, s * .52, RZ + .03), (5.0, s * .52, RZ + .03), (4.2, s * .70, RZ + .03), (2.9, s * .70, RZ + .03)], .014, GREY, 8, .1); [end.box((.03, .06, .02), T(4.5 + k * .55, s * .52, RZ + .012), STEEL, .003) for k in range(5)]
end.add(pext(tuple((.95 * math.cos(a) * (1 + .12 * math.sin(3 * a)), .42 * math.sin(a) * (1 + .15 * math.cos(5 * a))) for a in [k * pi / 20 for k in range(40)]), .001), RUST, T(5.3, 0, RZ + .0125))
for s in (1, -1): end.box((.50, .02, .10), T(8.86, s * .30, RZ - .03, 0, .20), GREY, .004)
# ------------------------------------------------------------------ middle: roof hatches, VCB, underframe
mid = Group('mid')
for hx, hl in ((-1.32, 2.42), (1.32, 2.42)):
    mid.box((hl, 1.62, .085), T(hx, 0, RZ + .035), ROOF, .012, 3); mid.box((hl - .12, 1.42, .03), T(hx, 0, RZ + .085), ROOF, .012, 3); mid.bolts(T(hx, 0, RZ + .077), STEEL, hl - .06, 1.56, 16, 11, .010)
    for s in (1, -1): mid.tube([(hx - s * .95, s * .62, RZ + .095), (hx - s * .95, s * .62, RZ + .15), (hx - s * .80, s * .62, RZ + .15), (hx - s * .80, s * .62, RZ + .095)], .010, STEEL, 8, .02)
def fan(g, x, y, z, r):
    g.add(plathe(((r + .05, 0), (r + .05, .035), (r + .035, .042), (r, .042), (r, -.02), (.001, -.02)), 44, False), GREY, T(x, y, z)); g.add(pcyl(r, .004, 32), DARK, T(x, y, z - .012)); [g.box((r * .86, .10, .005), T(x, y, z + .002, 0, 0, k * pi / 4) @ T(r * .5, 0, 0, .55), GREY, .001, 1) for k in range(8)]; g.cyl(.07, .03, T(x, y, z + .012), GREY, 20, b=.006)
    k = .055
    while k < r: g.add(plathe(((k, .036), (k + .003, .040), (k + .006, .036)), 40, False), STEEL, T(x, y, z)); k += .042
    [g.box((r * 2, .010, .008), T(x, y, z + .034, 0, 0, a), STEEL, .001, 1) for a in [j * pi / 4 for j in range(4)]]; g.bolts(T(x, y, z + .038), STEEL, 0, 0, 1, 1) ; [g.bolt(T(x + (r + .025) * math.cos(a), y + (r + .025) * math.sin(a), z + .040), STEEL, .008) for a in [j * pi / 8 for j in range(16)]]
for x in (-1.85, -.78): fan(mid, x, .12, RZ + .10, .42)
mid.box((1.5, .9, .02), T(1.15, .18, RZ + .11), DARK, 0); mid.add(pring(1.56, .96, .04, .05, .02, .004, 2), GREY, T(1.15, .18, RZ + .09)); [mid.box((.05, .90, .004), T(.42 + k * .0405, .18, RZ + .122, 0, .75), GREY, .001, 1) for k in range(37)]; [mid.box((1.5, .012, .03), T(1.15, .18 + d, RZ + .125), GREY, .002, 1) for d in (-.22, 0, .22)]
# vacuum circuit breaker (T form), earthing switch, surge arrester, potential transformer
vx, vy = 3.05, .28; mid.box((.62, .46, .05), T(vx, vy, RZ + .02), GREY, .01); mid.bolts(T(vx, vy, RZ + .045), STEEL, .56, .40, 4, 4, .010); insul(mid, T(vx, vy, RZ + .04), .30, .085, 6); mid.box((.15, .15, .10), T(vx, vy, RZ + .385), BRIGHT, .02, 3); insul(mid, basis((vx - .06, vy, RZ + .39), Zh, Yh, (-1, 0, 0)), .34, .072, 7); mid.cyl(.06, .05, T(vx - .42, vy, RZ + .39, 0, pi / 2), BRIGHT, 20, b=.01); mid.tube([(vx - .42, vy, RZ + .39), (vx - .42, vy - .35, RZ + .36), (vx - .38, -.62, RZ + .335)], .012, COP, 10, .1); mid.tube([(vx + .07, vy, RZ + .39), (vx + .35, vy + .10, RZ + .36), (vx + .48, .55, RZ + .30)], .012, COP, 10, .1); insul(mid, T(vx + .48, .55, RZ), .29, .055)
for x, y, h, r in ((-3.05, .30, .40, .06), (-3.35, .30, .40, .06)): insul(mid, T(x, y, RZ + .02), h, r, 8); mid.cyl(.05, .02, T(x, y, RZ + .43), BRIGHT, 20, b=.004)
mid.box((.62, .34, .05), T(-3.2, .30, RZ + .01), GREY, .01); mid.tube([(-3.05, .30, RZ + .445), (-3.05, .5, RZ + .43), (-3.05, .62, RZ + .335)], .012, COP, 10, .1); mid.tube([(-3.35, .30, RZ + .445), (-3.05, .30, RZ + .445)], .012, COP, 10)
mid.tube([(0, -.62, RZ + .33), (0, -.3, RZ + .36), (0, .3, RZ + .36), (0, .62, RZ + .33)], .016, COP, 12, .1); insul(mid, T(0, 0, RZ), .33, .06)
for s in (1, -1): mid.add(ptext('WAP 7', .32), LWHT, side(s, 0, 1.93, .005))
# transformer tank with fins and flange
mid.box((2.7, 2.16, .56), T(0, 0, .63), BLK, .05, 4); mid.box((2.86, 2.34, .035), T(0, 0, .925), BLK, .006); mid.box((2.4, 1.9, .05), T(0, 0, .335), BLK, .015)
for s in (1, -1):
    [mid.box((.022, .10, .46), T(-1.22 + k * .0905, s * 1.12, .63), BLK, .005, 1) for k in range(28)]; [mid.box((2.62, .06, .045), T(0, s * 1.13, z), BLK, .008) for z in (.44, .82)]; [mid.bolt(T(-1.38 + k * .12, s * 1.145, .942), STEEL, .012) for k in range(24)]
    mid.tube([(-1.5, s * .7, .80), (-1.75, s * .7, .80), (-1.75, s * .7, .98)], .05, BLK, 14, .12); mid.cyl(.085, .02, T(-1.36, s * .7, .80, 0, pi / 2), STEEL, 24, b=.003); [mid.bolt(T(-1.375, s * .7 + .065 * math.cos(a), .80 + .065 * math.sin(a), 0, -pi / 2), STEEL, .009) for a in [k * pi / 3 for k in range(6)]]
    # battery boxes
    bx = 2.32; mid.box((1.36, .62, .56), T(bx, s * 1.14, .66), BLK, .018, 3); mid.box((1.42, .66, .03), T(bx, s * 1.14, .945), BLK, .006)
    for k in (-.34, .34):
        M = basis((bx + k, s * 1.452, .66), (-s, 0, 0), Zh, (0, s, 0)); mid.box((.63, .48, .016), D3(M, .006), GREY, .006); slats(mid, M @ T(0, .13, .02), .44, .12, 5, BLK); [mid.box((.06, .05, .02), M @ T(d, -.19, .022), STEEL, .005) for d in (-.2, .2)]; [mid.cyl(.011, .10, M @ T(d, .238, .016, 0, pi / 2), STEEL, 10) for d in (-.2, .2)]; mid.box((.12, .05, .002), M @ T(0, -.06, .016), YEL, 0)
    for k in (-.6, .6): mid.box((.03, .5, .05), T(bx + k, s * 1.15, .365), STEEL, .005)
    # main air reservoirs in straps
    rx, ry, rr = -2.28, s * 1.14, .215; mid.add(plathe(((.001, -.62), (rr * .45, -.612), (rr * .8, -.58), (rr * .97, -.53), (rr, -.49), (rr, .49), (rr * .97, .53), (rr * .8, .58), (rr * .45, .612), (.001, .62)), 36, False), GREY, T(rx, ry, .66, 0, pi / 2))
    for k in (-.34, .34): mid.add(plathe(((rr + .002, -.03), (rr + .008, -.028), (rr + .008, .028), (rr + .002, .03)), 36, False), BLK, T(rx + k, ry, .66, 0, pi / 2)); mid.box((.06, .34, .16), T(rx + k, ry, .91), BLK, .01); [mid.bolt(T(rx + k, ry + d, .985), STEEL, .013) for d in (-.12, .12)]
    mid.tube([(rx - .62, ry, .66), (rx - .72, ry, .66), (rx - .72, ry, .93), (rx - .72, s * 1.44, .945)], .016, STEEL, 10, .06); mid.tube([(rx + .2, ry, .45), (rx + .2, ry, .37), (rx + .2, ry + s * .12, .35)], .012, STEEL, 8, .03); mid.box((.03, .02, .06), T(rx + .2, ry + s * .13, .35), RCOCK, .004)
mid.box((.9, .8, .42), T(2.3, 0, .66), GREY, .03, 3); mid.cyl(.16, .55, T(2.3, 0, .50, pi / 2), GREY, 28, b=.02); mid.box((1.2, 1.3, .35), T(-2.3, 0, .72), BLK, .02, 3); [mid.box((.02, 1.2, .30), T(-2.85 + k * .05, 0, .70), GREY, .003, 1) for k in range(22)]
for s in (1, -1): mid.box((6.3, .16, .18), T(0, s * .62, 1.05), BLK, .01); mid.box((19.0, .14, .16), T(0, s * .42, 1.10), BLK, .008)
mid.box((18.9, 2.92, .03), T(0, 0, 1.205), BLK, .004); [mid.box((.10, 2.8, .13), T(-8.8 + k * 1.1, 0, 1.13), BLK, .008) for k in range(17)]
# ------------------------------------------------------------------ cab interior
cab = Group('cab'); fl = mat('T_vinyl_floor__cab', '#4a4d4c', .7); cab.box((1.95, 2.9, .02), T(8.35, 0, 1.415), fl, .002)
dsk = ((8.62, 1.42), (8.62, 2.10), (8.50, 2.13), (8.50, 2.165), (8.86, 2.195), (9.04, 2.345), (9.27, 2.345), (9.24, 2.18), (9.17, 1.42)); dv = tuple((x, z) for x, z in dsk)
cab.add(pext(dv, 2.24, .010), DESK, basis((0, 1.12, 0), Xh, Zh, (0, -1, 0)), True); cab.box((.36, 2.05, .012), T(9.38, 0, 2.352), RUB, .003); cab.box((.012, .7, .62), T(8.618, .62, 1.73), DARK, .002); cab.box((.012, .6, .62), T(8.618, -.62, 1.73), DARK, .002); cab.box((.28, .5, .03), T(8.50, .62, 1.50, 0, -.35), STEEL, .006); cab.cyl(.045, .05, T(8.44, .80, 1.53, 0, -.35), RUB, 20, b=.01)
A = math.atan2(.15, .18); pn = lambda y, t=.5: basis((8.86 + .18 * t, y, 2.195 + .15 * t), (0, -1, 0), (math.cos(A), 0, math.sin(A)), (-math.sin(A), 0, math.cos(A)))   # inclined panel
rect = lambda x0, y0, x1, y1, w, h: (lambda V: np.stack([(x0 + (V[:, 0] / w + .5) * (x1 - x0)) / 1024, 1 - (y1 - (V[:, 1] / h + .5) * (y1 - y0)) / 512], 1))
def disc(r, seg=32): return np.array([(0, 0, 0)] + [(r * math.cos(2 * pi * k / seg), r * math.sin(2 * pi * k / seg), 0) for k in range(seg)]), [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)]
quad = lambda w, h: (np.array([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]), [(0, 1, 2, 3)])
for i, (y, r) in enumerate(((.86, .088), (.36, .066), (.21, .066), (.06, .066))):
    M = pn(y, .52); cab.add(plathe(((r + .014, 0), (r + .014, .018), (r + .004, .024), (r, .018), (r, .006)), 32, False), BLK, M); cab.add(disc(r), DIAL, D3(M, .007), True, rect(256 * (i % 2), 256 * (i // 2), 256 * (i % 2 + 1), 256 * (i // 2 + 1), 2 * r / .985, 2 * r / .985))
M = pn(.61, .52); cab.box((.29, .225, .03), D3(M, .010), BLK, .01, 3); cab.add(quad(.25, .1875), DIAL, D3(M, .0262), True, rect(512, 0, 1024, 384, .25, .1875))
M = pn(-.45, .52); cab.box((.29, .225, .03), D3(M, .010), BLK, .01, 3); cab.add(quad(.25, .1875), DIAL, D3(M, .0262), True, rect(512, 0, 1024, 384, .25, .1875))
for j in range(12): y = -.70 - (j % 6) * .068; M = pn(y, .3 + .42 * (j // 6)); cab.cyl(.017, .012, D3(M, .006), BRIGHT, 16, b=.002); cab.cyl(.012, .012, D3(M, .014), (RCOCK, GCOCK, YEL, GREY)[j * 5 % 4], 14, b=.003)
dt = lambda x, y: T(x, y, 2.165 + (x - 8.5) * .083, 0, -.083)
cab.add(quad(.48, .054), DIAL, dt(8.80, .55) @ T(0, 0, .0115, 0, 0, -pi / 2), True, rect(512, 392, 1024, 446, .48, .054)); [cab.box((.03, .014, .022), dt(8.80, .55 + (k - 3.5) * .06) @ T(-.034, 0, .012, 0, .3 if k % 3 else -.3), BLK, .004) for k in range(8)]
def lever(x, y, h, m, slot=.24, tilt=.25): D = dt(x, y); cab.box((slot, .10, .016), D @ T(0, 0, .006), BLK, .006); cab.box((slot - .04, .014, .004), D @ T(0, 0, .0145), DARK, 0); cab.cyl(.008, h, D @ T(0, 0, h / 2, 0, tilt) , BRIGHT, 10); cab.add(plathe(((.012, 0), (.021, .01), (.024, .03), (.019, .052), (.008, .06), (.001, .061)), 20), m, D @ T(math.sin(tilt) * h, 0, h * .96, 0, tilt))
lever(8.66, .95, .16, BLK, tilt=.35); lever(8.66, .28, .13, RCOCK, tilt=-.3); lever(8.68, .14, .11, BLK, .18, .2); lever(8.66, -.55, .11, RCOCK, .18, .15)
cab.cyl(.04, .02, dt(8.60, .74) @ T(0, 0, .01), STEEL, 24, b=.004); cab.add(plathe(((.034, 0), (.036, .012), (.026, .024), (.001, .028)), 24), RCOCK, dt(8.60, .74) @ T(0, 0, .018))   # emergency mushroom
cab.box((.17, .12, .006), dt(8.64, .60) @ T(0, 0, .010), LWHT, .001, 1); cab.box((.20, .15, .012), dt(8.64, .60) @ T(0, 0, .004), BLK, .003)                                                       # working timetable
cab.box((.07, .19, .05), dt(8.68, -.12) @ T(0, 0, .02), BLK, .012, 3); cab.tube([dt(8.68, -.03) @ Vector((0, 0, .03)), dt(8.60, .02) @ Vector((0, 0, .02)), dt(8.56, -.08) @ Vector((0, 0, .015)), dt(8.60, -.2) @ Vector((0, 0, .015))], .005, RUB, 6, .04)                              # radio handset
cab.box((.09, .30, .13), T(9.15, 0, 2.41), BLK, .015, 3); cab.add(quad(.24, .08), DIAL, basis((9.104, 0, 2.41), (0, -1, 0), Zh, (-1, 0, 0)), True, rect(520, 50, 1016, 210, .24, .08))
def seat(x, y):
    cab.cyl(.21, .02, T(x, y, 1.435), STEEL, 28, b=.004); cab.cyl(.045, .36, T(x, y, 1.62), BRIGHT, 20); cab.add(plathe(((.10, 0), (.09, .05), (.065, .10), (.055, .22)), 20), RUB, T(x, y, 1.55)); cab.box((.40, .40, .05), T(x, y, 1.81), BLK, .012); cab.box((.50, .50, .12), T(x, y, 1.885), SEAT, .045, 4); cab.box((.13, .48, .56), T(x - .27, y, 2.22, 0, -.14), SEAT, .05, 4); cab.box((.10, .28, .18), T(x - .335, y, 2.60, 0, -.14), SEAT, .04, 4); cab.box((.02, .44, .5), T(x - .345, y, 2.22, 0, -.14), BLK, .008)
    [(cab.box((.34, .06, .045), T(x - .03, y + s * .285, 2.09), RUB, .018, 3), cab.box((.03, .03, .20), T(x - .19, y + s * .285, 1.99), BLK, .006)) for s in (1, -1)]; [cab.tube([(x - .20, y + k, 1.95), (x + .22, y + k, 1.948)], .004, BLK, 5) for k in (-.12, .12)]
seat(8.02, .62); seat(8.02, -.62)
bk = 7.37; cab.box((.02, 2.86, 1.98), T(bk, 0, 2.42), CREAM, .002); cab.box((.03, .62, 1.80), T(bk + .015, 0, 2.33), CREAM, .008); cab.add(pring(.36, .46, .03, .02, .04, .004), RUB, basis((bk + .03, 0, 2.75), (0, 1, 0), Zh, Xh)); cab.box((.004, .32, .42), T(bk + .032, 0, 2.75), DARK, 0); cab.tube([(bk + .03, .24, 2.25), (bk + .08, .24, 2.25), (bk + .08, .12, 2.25)], .010, BRIGHT, 8, .02)
for s in (1, -1):
    cab.box((.22, .78, 1.9), T(bk + .12, s * .92, 2.38), CREAM, .012); cab.add(pring(.66, .8, .012, .008, .02, .002), DESK, basis((bk + .23, s * .92, 2.72), Yh, Zh, Xh)); cab.box((.012, .04, .12), T(bk + .24, s * .66, 2.6), STEEL, .004)
    for k in range(10): cab.box((.03, .018, .055), T(bk + .24, s * .92 - .26 + k * .058, 2.05), BLK, .004); cab.box((.012, .008, .02), T(bk + .26, s * .92 - .26 + k * .058, 2.06 + .01 * (k % 3 == 0)), LWHT, .002, 1)
    cab.box((.62, .05, .06), T(8.24, s * 1.43, 2.19), RUB, .02, 3); cab.box((.9, .02, .7), T(8.25, s * 1.455, 1.80), CREAM, .006); cab.tube([(9.28, s * 1.10, 2.46), (9.28 - .07, s * 1.10, 2.6), (9.10, s * 1.10, 2.95)], .013, YEL, 10, .05)
    M = wsf(s); cab.box((.46, .30, .012), D3(M, -.16) @ T(-s * .02, .40, 0, -.25), mat('VISOR_smoke', '#1b2420', .25), .004); cab.tube([M @ Vector((-.26, .52, -.13)), M @ Vector((.26, .52, -.13))], .007, STEEL, 8)
    cab.box((.05, .10, .10), T(9.02, s * 1.28, 3.13), BLK, .012); cab.add(pcyl(.055, .02, 24), BLK, T(8.98, s * 1.28, 3.13, 0, pi / 2)); [cab.box((.004, .10, .012), T(8.968, s * 1.28, 3.13, k * pi / 3), GREY, .001, 1) for k in range(3)]  # small fans
for x in (7.95,): cab.box((.16, .62, .04), T(x, 0, 3.49), CREAM, .01); lampg = Group('EMIT_cab_lamp'); lampg.box((.12, .56, .02), T(x, 0, 3.465), EL, .006)
cab.cyl(.11, .05, T(8.45, -.95, 3.47), GREY, 24, b=.01); cab.cyl(.11, .05, T(8.45, .95, 3.47), GREY, 24, b=.01)
cab.cyl(.055, .42, T(7.66, -1.38, 1.66), RCOCK, 20, b=.02); cab.cyl(.018, .06, T(7.66, -1.38, 1.90), BLK, 12)            # extinguisher
# ------------------------------------------------------------------ pantograph
L1, L2, HX, HZ = 1.50, 1.95, 5.55, 4.05; TH0, PH0 = math.radians(3.), math.radians(1.2); TOP = .085
assert abs(HZ + L1 * math.sin(TH0) + L2 * math.sin(PH0) + TOP - WAP7['panto_down_h']) < .004, HZ + L1 * math.sin(TH0) + L2 * math.sin(PH0) + TOP
PB, PL, PU, PH = Group('panto_base_mesh'), Group('panto_lower_mesh'), Group('panto_upper_mesh'), Group('panto_head_mesh'); ALU = mat('T_painted_metal__panto', '#7d3b2b', .5); dz = RZ - HZ
for x in (-1.0, .42):
    for y in (-.44, .44): insul(PB, T(x, y, dz - .005), .235, .062, 5); PB.box((.13, .13, .012), T(x, y, dz + .002), GREY, .003); PB.box((.10, .08, .02), T(x, y, dz + .235), STEEL, .004)
zb = dz + .262
for y in (-.44, .44): PB.box((1.62, .055, .045), T(-.29, y, zb), ALU, .007, 3)
for x in (-1.05, -.35, .02, .47): PB.box((.05, .86, .045), T(x, 0, zb), ALU, .007, 3)
for y in (-.17, .17): PB.box((.11, .035, .14), T(0, y, .0), ALU, .012); PB.cyl(.04, .05, T(0, y, 0, pi / 2), BRIGHT, 20, b=.005)
for y in (-.27, .27):                                                      # raising springs / air bellows
    PB.add(ptube([(-.30 + .5 * t / 60 * .8, y + .032 * math.cos(t * pi / 5), zb + .045 + .032 * math.sin(t * pi / 5)) for t in range(61)], .0065, 6), STEEL); PB.tube([(-.42, y, zb + .045), (.14, y, zb + .045)], .007, BRIGHT, 8); PB.box((.03, .05, .09), T(-.42, y, zb + .045), ALU, .006)
PB.cyl(.05, .30, T(-.62, 0, zb + .02, 0, pi / 2), GREY, 24, b=.01); PB.tube([(-.47, 0, zb + .02), (-.10, 0, zb + .03)], .012, BRIGHT, 10); PB.tube([(-.77, 0, zb + .02), (-.9, .1, zb), (-.95, .3, dz + .05)], .011, RUB, 8, .06)
PB.box((.10, .10, .05), T(-1.03, .0, zb + .045), RUB, .01); PB.box((.06, .30, .025), T(.42, 0, zb + .05), RUB, .006); PB.tube([(-1.0, -.44, zb + .02), (-.86, -.44, zb + .06), (-.83, -.44, zb - .02)], .011, COP, 8, .03)
di = lambda a, L, back=True: Vector((-L * math.cos(a) if back else L * math.cos(a), 0, L * math.sin(a)))
kn = di(TH0, L1); PL.cyl(.05, .42, T(0, 0, 0, pi / 2), ALU, 24, b=.006); PL.add(ptube([di(TH0, .0), di(TH0, .5), di(TH0, L1)], .043, 18), ALU); PL.box((.26, .02, .16), basis(di(TH0, .12), di(TH0, 1), Yh, Zh), ALU, .006); PL.cyl(.047, .30, T(*kn, pi / 2), ALU, 24, b=.006); PL.cyl(.03, .46, T(*kn, pi / 2), BRIGHT, 16, b=.004); PL.tube([(-.02, .11, -.055), kn + Vector((.05, .11, -.05))], .013, STEEL, 10); [PL.add(plathe(((.05, -.02), (.054, -.018), (.054, .018), (.05, .02)), 20, False), STEEL, basis(di(TH0, l), Zh, Yh, Xh)) for l in (.35, .75, 1.15)]; PL.tube([(0, .20, .03), (-.05, .24, .06), (-.12, .20, .03), (-.10, .10, .04)], .010, COP, 8, .04)
ap = di(PH0, L2, False)
for s in (1, -1): PU.cyl(.042, .05, T(0, s * .205, 0, pi / 2), ALU, 22, b=.005); PU.add(ptube([(0, s * .205, 0), Vector((.18, s * .20, 0)) + di(PH0, .0), ap + Vector((-.12, s * .07, 0)), ap + Vector((0, s * .055, 0))], .021, 14), ALU)
for t in (.22, .5, .74): p = di(PH0, L2 * t, False); hw_ = .20 - (.20 - .07) * (t * L2 - .18) / (L2 - .3); PU.cyl(.012, 2 * hw_, T(*p, pi / 2), ALU, 10)
p, q = di(PH0, L2 * .22, False), di(PH0, L2 * .5, False); PU.tube([p + Vector((0, .165, 0)), q + Vector((0, -.12, 0))], .009, ALU, 8); PU.tube([p + Vector((0, -.165, 0)), q + Vector((0, .12, 0))], .009, ALU, 8); PU.tube([(-.05, 0, -.05), (.1, 0, -.035), ap + Vector((-.06, 0, -.035))], .009, STEEL, 8); PU.cyl(.02, .30, T(*ap, pi / 2), BRIGHT, 16, b=.003)
for s in (1, -1):
    PH.box((.05, .02, .07), T(0, s * .13, .02), ALU, .005); PH.box((.34, .025, .02), T(0, s * .36, .045), ALU, .005); PH.box((.035, .50, .02), T(0, s * .20, .045), ALU, .005)
    for x in (-.15, .15): PH.add(plathe(((.018, 0), (.022, .006), (.022, .014), (.018, .02)), 14), RUB, T(x, s * .36, .05))
for x in (-.155, .155):
    PH.box((.038, 1.10, .020), T(x, 0, .066), BRIGHT, .004); PH.box((.034, 1.06, .012), T(x, 0, TOP - .006), CARB, .004)
    for s in (1, -1): PH.tube([(x, s * .53, .070), (x, s * .68, .066), (x, s * .82, .035), (x, s * .92, -.03), (x, s * .965, -.10)], .011, BRIGHT, 10, .06, k=4)
for s in (1, -1): PH.tube([(-.155, s * .80, .04), (.155, s * .80, .04)], .008, BRIGHT, 8)
PH.tube([(0, .12, .03), (-.05, .18, -.01), (-.09, .10, -.03)], .008, COP, 6, .03)
# solve raised pose
def pose(h):
    up = h - TOP - HZ; xp = -L1 * math.cos(TH0) + L2 * math.cos(PH0); lo, hi = TH0, math.radians(80)
    for _ in range(60):
        t = (lo + hi) / 2; s = (up - L1 * math.sin(t)) / L2; f = L1 * math.sin(t) + L2 * math.sin(math.acos(max(-1, min(1, (xp + L1 * math.cos(t)) / L2))) ) - up; lo, hi = (t, hi) if f < 0 else (lo, t)
    p = math.acos((xp + L1 * math.cos(t)) / L2); return t, p
# ------------------------------------------------------------------ assemble
def horn_geo(g):
    for y, l in ((-.09, .42), (.09, .32)): g.add(plathe(((.018, 0), (.020, .10), (.026, l * .55), (.040, l * .8), (.066, l * .95), (.080, l), (.076, l), (.060, l * .94), (.030, l * .78), (.012, l * .5)), 28, False), BRIGHT, basis((-.16, y, .10), Yh, Zh, Xh)); g.cyl(.036, .05, T(-.17, y, .10, 0, pi / 2), BLK, 18, b=.006); g.box((.05, .03, .09), T(.0, y, .05), BLK, .005)
    g.box((.24, .28, .014), T(-.05, 0, .008), GREY, .003); g.tube([(-.19, -.09, .10), (-.24, 0, .10), (-.19, .09, .10)], .010, COP, 8, .04)
def place_end(tag, first):
    """tag '' = front, '_rear' = rear. first: dict of meshes to share."""
    rear = tag != ''; root = empty('end' + ('_rear' if rear else '_front'), None, R180 if rear else Matrix.Identity(4)); o = {}
    def put(name, g, par=root, M=None, **k):
        if name in first: x = link(bpy.data.objects.new(name + tag, first[name].data)); x.parent = par; x.matrix_local = M or Matrix.Identity(4)
        else: x = g.build(par, M, **k); x.name = name + tag
        o[name] = x; return x
    put('body', end, uvfix=atlas); put('glass', glass); put('cab', cab); put('cab_lamp', lampg); put('cbc_head', cbc)
    for n, g in LAMPS.items(): put(n, g)
    for s, n in ((1, 'wiper_l'), (-1, 'wiper_r')):
        if n in first: e = empty(n + tag, root, D3(wsf(s), .035) @ T(s * .30, -WS_H / 2 - .035, 0)); put(n + '_mesh', None, e)
        else: e, m = wiper(root, s, n); o[n + '_mesh'] = m
    h = empty('horn' + tag, root, T(8.62, .0, RZ - .005)); hg = Group('horn_mesh'); horn_geo(hg) if not rear else None; put('horn_mesh', hg, h)
    p = 'panto_rear' if rear else 'panto_front'; b = empty(p, root, T(HX, 0, HZ)); a = empty(p + '_lower', b); u = empty(p + '_upper', a, Matrix.Translation(kn)); hd = empty(p + '_head', u, Matrix.Translation(ap)); put('panto_base_mesh', PB, b); put('panto_lower_mesh', PL, a); put('panto_upper_mesh', PU, u); put('panto_head_mesh', PH, hd); return o
F0 = place_end('', {}); midO = mid.build(); RR = place_end('_rear', F0)
bpy.context.view_layer.update(); dg = math.degrees
for h in (5.0, 5.4, 5.6, 5.8): t, p = pose(h); print(f'POSE strip {h:.2f} m: theta {dg(t):.2f} phi {dg(p):.2f} -> three.js rotation.z lower {-(t-TH0):.4f} upper {(t-TH0)+(p-PH0):.4f} head {-(p-PH0):.4f}')
allm = [o for o in bpy.context.scene.objects if o.type == 'MESH']; print('TRIS', tris(allm), {k: tris([v]) for k, v in F0.items()}, 'mid', tris([midO])); 
bb = np.array([o.matrix_world @ Vector(c) for o in allm for c in o.bound_box]); print('BBOX', bb.min(0).round(3), bb.max(0).round(3))
bpy.ops.wm.save_as_mainfile(filepath='/tmp/wap7/wap7.blend') if not NOBAKE else None
VIEWS = dict(q=((17.5, 8.5, 3.0), (5.5, 0, 1.9), 'day', 42), front=((16.5, 0.6, 2.2), (9, 0, 1.9), 'day', 45), side=((4.8, 13, 2.4), (4.8, 0, 2.2), 'day', 40), roof=((9, 7, 8.2), (3, 0, 3.6), 'day', 38), under=((3.2, 6.2, .9), (-.6, 1.2, .9), 'day', 35), cab=((7.75, .30, 2.75), (9.3, .1, 2.25), 'day', 20), nose=((12.2, 2.2, 2.3), (9.6, .3, 1.75), 'day', 40), far=((22, 12, 5.5), (0, 0, 2), 'day', 45), panto=((9.4, 3.2, 5.2), (5.4, 0, 4.0), 'day', 40))
gp = None
for k in [k for k in PREVS if k != 'up']:
    if not gp: gp = box('ground', (80, 80, .1), (0, 0, -.05), mat('gr', '#6b6152', .95))
    preview('wap7-' + k, *VIEWS[k][:2], env=VIEWS[k][2], lens=VIEWS[k][3], res=(960, 600), samples=12)
if gp: bpy.data.objects.remove(gp)
if not NOBAKE:
    for o in [F0['glass'], RR['glass']]: o.hide_render = True
    for e in (0, 1): s = 1 - 2 * e; lamp('AREA', (s * 7.95, 0, 3.44), 9, (1, .92, .76), .5, (0, 0, 0), .12); lamp('POINT', (s * 8.8, s * .55, 2.75), .25, (.6, .85, 1), .1)
    gp = box('ground', (40, 40, .1), (0, 0, -.05), mat('gr', '#6b6152', .95)); bake = [v for k, v in F0.items() if k != 'glass' and not k.startswith('EMIT') and k != 'cab_lamp'] + [midO]; bake_light(bake, samples=40); bpy.data.objects.remove(gp)
    export('wap7')
if 'up' in PREVS:                                        # check the raised pose given in the report
    t, p = pose(5.6)
    for n, a in (('lower', t - TH0), ('upper', -(t - TH0) - (p - PH0)), ('head', p - PH0)): bpy.data.objects['panto_front_' + n].rotation_euler.y = a
    bpy.context.view_layer.update(); hd = bpy.data.objects['panto_front_head'].matrix_world; print('HEAD top', hd @ Vector((0, 0, TOP)), 'tilt', hd.to_euler()[:]); preview('wap7-up', (10.5, 6.5, 5.4), (4.9, 0, 4.4), lens=38, res=(960, 600), samples=12)
