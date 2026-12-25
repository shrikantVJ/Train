"""Shared modelling + texture-atlas helpers for bogie_fiat, bogie_wap7 and coupler. Owner: bogies agent.
Model unique parts once -> register with part(obj, [matrices]) -> finish() unwraps, bakes ONE worn-paint atlas (colour, ORM, normal), instances, bakes sky light, exports.
"""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/lib')
from kit import *
from kit import _bake
I = Matrix.Identity(4); C2 = Matrix.Rotation(math.pi, 4, 'Z'); MX = Matrix.Diagonal((-1, 1, 1, 1)); MY = Matrix.Diagonal((1, -1, 1, 1)); Q4 = [I, MX, MY, C2]
T = lambda x, y=0, z=0: Matrix.Translation((x, y, z))
PARTS = []; SRC = {}; DUST_Z = [0.]  # height of the model's z=0 above rail, for dust that thickens near the ground

# ---------- procedural source materials (baked away) ----------
def src(name, color, rough=.55, metal=0., wear=.5, dust=.5, oil=.0, rust=.25, bump=.35, wearcol=(.30, .29, .28), spin=False, dustcol=(.235, .165, .10)):
    """Layered paint: base + mottling, chipped edges (Bevel node), rust in cavities, oil streaks, dust on top faces and low down."""
    m = bpy.data.materials.new('S_' + name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    def val(x): n = N('ShaderNodeValue'); n.outputs[0].default_value = x; return n.outputs[0]
    def ma(op, a, b=None, c=None, clamp=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    def noise(scale, detail=5, rough=.6, vec=None): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; L(vec or co, n.inputs['Vector']); return n.outputs[0]
    def ramp(x, lo, hi): n = N('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; n.inputs[1].default_value = lo; n.inputs[2].default_value = hi; L(x, n.inputs[0]); return n.outputs[0]
    def mix(f, a, b):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'
        if isinstance(f, (int, float)): n.inputs[0].default_value = f
        else: L(f, n.inputs[0])
        for k, x in ((6, a), (7, b)):
            if isinstance(x, tuple): n.inputs[k].default_value = (*x, 1)
            else: L(x, n.inputs[k])
        return n.outputs[2]
    def fmix(f, a, b): return ma('ADD', ma('MULTIPLY', a, ma('SUBTRACT', 1., f)), ma('MULTIPLY', b, f))
    geo = N('ShaderNodeNewGeometry'); tc = N('ShaderNodeTexCoord'); co = tc.outputs['Object']; sep = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0]); pz = N('ShaderNodeSeparateXYZ'); L(co, pz.inputs[0])
    bev = N('ShaderNodeBevel'); bev.samples = 6; bev.inputs[0].default_value = .009; dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L(bev.outputs[0], dot.inputs[0]); L(geo.outputs['Normal'], dot.inputs[1])
    ao = N('ShaderNodeAmbientOcclusion'); ao.samples = 6; ao.inputs['Distance'].default_value = .09; aof = ao.outputs['AO']
    n1, n2, n3, n4 = noise(4.5), noise(28), noise(140, 3), noise(11, 6, .7)
    sv = N('ShaderNodeVectorMath'); sv.operation = 'MULTIPLY'; L(co, sv.inputs[0]); sv.inputs[1].default_value = (16, 16, 1.6); streak = noise(1.5, 5, .65, sv.outputs[0])
    edge = ma('MULTIPLY', ma('SUBTRACT', 1., dot.outputs['Value']), 9., clamp=True); chips = ramp(ma('ADD', ma('MULTIPLY', edge, .42), n2), .72 - .1 * wear, .80 - .1 * wear) if wear > 0 else val(0.); chips = ma('MULTIPLY', chips, min(1, wear * 1.6))
    cav = ma('SUBTRACT', 1., aof); up = ma('MULTIPLY', sep.outputs[2], 1., clamp=True)
    c = mix(ramp(n1, .3, .7), tuple(x * .78 for x in color), tuple(min(1, x * 1.22) for x in color)); r = fmix(ramp(n2, .3, .7), max(.05, rough - .08), min(1, rough + .1)); me = val(metal)
    ru = ma('MULTIPLY', ramp(ma('ADD', n4, ma('MULTIPLY', cav, .25)), .70 - .16 * rust, .82 - .12 * rust), min(1., rust * 2.2)); c = mix(ru, c, mix(n2, (.055, .022, .011), (.21, .078, .028))); r = fmix(ru, r, .88); me = ma('MULTIPLY', me, ma('SUBTRACT', 1., ma('MULTIPLY', ru, .9)))
    c = mix(chips, c, wearcol); r = fmix(chips, r, .42); me = fmix(chips, me, .85)
    if oil > 0: o = ma('MULTIPLY', ramp(ma('ADD', streak, ma('MULTIPLY', cav, .2)), .66 - .3 * oil, .84 - .3 * oil), min(1, oil * 1.3)); c = mix(o, c, (.010, .0085, .007)); r = fmix(o, r, .27); me = ma('MULTIPLY', me, ma('SUBTRACT', 1., ma('MULTIPLY', o, .8)))
    dm = ma('MULTIPLY', cav, .55) if spin else ma('ADD', ma('MULTIPLY', ma('POWER', up, 1.3), 1.0), ma('ADD', ma('MULTIPLY', cav, .40), ma('MULTIPLY', ramp(ma('SUBTRACT', -DUST_Z[0], pz.outputs[2]), -.95, -.15), .62)))
    d = ma('MULTIPLY', ma('MULTIPLY', dm, ramp(ma('ADD', ma('MULTIPLY', n4, .6), ma('MULTIPLY', streak, .4)), .28, .68)), dust * 1.55, clamp=True); d = ma('MULTIPLY', d, ma('SUBTRACT', 1., ma('MULTIPLY', chips, .6)))
    c = mix(d, c, mix(n3, tuple(x * .75 for x in dustcol), dustcol)); r = fmix(d, r, .94); me = ma('MULTIPLY', me, ma('SUBTRACT', 1., d))
    c = mix(ma('MULTIPLY', ma('POWER', cav, 1.4), .62), c, (.012, .009, .007))
    bmp = N('ShaderNodeBump'); bmp.inputs['Distance'].default_value = .0022; bmp.inputs['Strength'].default_value = bump; L(ma('ADD', ma('ADD', ma('MULTIPLY', n3, .5), ma('MULTIPLY', n2, .6)), ma('SUBTRACT', ma('MULTIPLY', d, .35), ma('MULTIPLY', chips, .5))), bmp.inputs['Height']); L(bev.outputs[0], bmp.inputs['Normal'])
    out = N('ShaderNodeOutputMaterial'); e1 = N('ShaderNodeEmission'); L(c, e1.inputs[0]); e2 = N('ShaderNodeEmission'); cb = N('ShaderNodeCombineColor'); L(ma('ADD', ma('MULTIPLY', aof, .85), .15), cb.inputs[0]); L(r, cb.inputs[1]); L(me, cb.inputs[2]); L(cb.outputs[0], e2.inputs[0])
    b = N('ShaderNodeBsdfPrincipled'); L(c, b.inputs['Base Color']); L(r, b.inputs['Roughness']); L(me, b.inputs['Metallic']); L(bmp.outputs[0], b.inputs['Normal']); L(b.outputs[0], out.inputs[0])
    img = N('ShaderNodeTexImage'); nt.nodes.active = img; SRC[name] = dict(m=m, out=out, col=e1.outputs[0], orm=e2.outputs[0], pbr=b.outputs[0], img=img); return m

def palette():
    s = {}
    s['frame'] = src('frame', (.052, .054, .057), .55, 0, .55, .62, .12, .30)
    s['cast'] = src('cast', (.048, .043, .039), .66, 0, .55, .60, .30, .42, .6)
    s['spring'] = src('spring', (.030, .031, .034), .45, 0, .45, .50, .12, .28, .2)
    s['steel'] = src('steel', (.42, .41, .395), .27, 1, 0, .10, .10, .03, .10)
    s['tread'] = src('tread', (.60, .585, .56), .16, 1, 0, .0, .03, .0, .05, spin=True)
    s['wheel'] = src('wheel', (.060, .044, .034), .64, .15, .35, .55, .42, .55, .5, spin=True)
    s['axle'] = src('axle', (.050, .042, .036), .5, .2, .4, .45, .45, .40, .3, spin=True)
    s['disc'] = src('disc', (.36, .345, .33), .30, 1, 0, .12, .0, .10, .08, spin=True)
    s['vane'] = src('vane', (.10, .06, .04), .8, .2, .2, .4, .1, .8, .5, spin=True)
    s['rubber'] = src('rubber', (.017, .017, .018), .72, 0, 0, .50, .08, 0, .2)
    s['damper'] = src('damper', (.050, .072, .100), .40, 0, .6, .60, .38, .12, .12)
    s['yellow'] = src('yellow', (.50, .27, .03), .48, 0, .8, .62, .34, .34, .15)
    s['red'] = src('red', (.42, .030, .020), .42, 0, .5, .40, .10, .1, .1)
    s['white'] = src('white', (.62, .60, .55), .6, 0, .5, .45, .05, .05, .1)
    s['galv'] = src('galv', (.34, .345, .35), .42, .8, .2, .45, .08, .15, .2)
    s['cable'] = src('cable', (.022, .022, .024), .5, 0, 0, .40, .05, 0, .08)
    s['motor'] = src('motor', (.060, .058, .055), .6, 0, .5, .60, .45, .32, .7)
    s['pad'] = src('pad', (.085, .070, .060), .85, 0, .2, .4, 0, .3, .6)
    return s
S = {}
def begin(seed=7): reset(seed); PARTS.clear(); SRC.clear(); S.clear(); S.update(palette()); return S

# ---------- geometry ----------
QL = .58  # global facet budget; bevels are single-segment because the normal map rounds them
qs = lambda n, lo=6: max(lo, int(round(n * QL)))
def fil(pts, r=.03, n=5, closed=True):
    n = qs(n, 2)
    """Round polyline corners. pts: (a, b[, radius])."""
    out = []; m = len(pts)
    for i, p in enumerate(pts):
        q = Vector(p[:2]); rr = p[2] if len(p) > 2 else r
        if (not closed and i in (0, m - 1)) or rr <= 0: out.append(tuple(q)); continue
        a = Vector(pts[i - 1][:2]) - q; b = Vector(pts[(i + 1) % m][:2]) - q; la, lb = a.length, b.length; a /= la; b /= lb; ang = a.angle(b)
        if ang > 3.05: out.append(tuple(q)); continue
        t = min(rr / math.tan(ang / 2), la * .48, lb * .48); rr = t * math.tan(ang / 2); c = q + (a + b).normalized() * (rr / math.sin(ang / 2)); s = q + a * t - c; e = q + b * t - c; w = s.angle_signed(e)
        for k in range(n + 1): v = Matrix.Rotation(-w * k / n, 2) @ s; out.append(tuple(c + v))
    return out
def circ(cx, cz, r, n=20, a0=0, a1=2 * math.pi): full = abs(a1 - a0 - 2 * math.pi) < 1e-6; return [(cx + r * math.cos(a0 + (a1 - a0) * i / (n if full else n - 1)), cz + r * math.sin(a0 + (a1 - a0) * i / (n if full else n - 1))) for i in range(n)]
def oval(cx, cz, w, h, n=6): r = min(w, h) / 2; return fil([(cx - w / 2, cz - h / 2), (cx + w / 2, cz - h / 2), (cx + w / 2, cz + h / 2), (cx - w / 2, cz + h / 2)], r * .999, n)
def hull(*cs, n=28):
    """Convex outline round several circles (cx, cz, r)."""
    n = qs(n, 8); p = [q for c in cs for q in circ(*c, n)]; p = sorted(set((round(a, 5), round(b, 5)) for a, b in p)); cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); h = []
    for seq in (p, p[::-1]):
        k = []
        for q in seq:
            while len(k) > 1 and cr(k[-2], k[-1], q) <= 1e-9: k.pop()
            k.append(q)
        h += k[:-1]
    return h
AX = {'Y': lambda p, q, t: (p, t, q), 'X': lambda p, q, t: (t, p, q), 'Z': lambda p, q, t: (p, q, t)}
def prism(profile, a, b, mat, axis='Y', bev=.004, holes=(), seg=1):
    bm = bmesh.new(); f3 = AX[axis]
    if holes:
        ed = []
        for lp in (profile, *holes): vs = [bm.verts.new(f3(p, q, a)) for p, q in lp]; ed += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
        g = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=ed); fs = [x for x in g['geom'] if isinstance(x, bmesh.types.BMFace)]
    else: fs = [bm.faces.new([bm.verts.new(f3(p, q, a)) for p, q in profile])]
    r = bmesh.ops.extrude_face_region(bm, geom=fs); bmesh.ops.translate(bm, vec=Vector(f3(0, 0, b - a)), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bev > 0:
        es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 1.2]
        bmesh.ops.bevel(bm, geom=es, offset=bev, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    return from_bm('p', bm, mat, True)
def ribbon(line, th, y0, y1, mat, bev=.003):
    """Flange plate following an open (x, z) line, thickness th to its left, from y0 to y1."""
    n = len(line); P = [Vector(p) for p in line]; off = []
    for i in range(n):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); off.append(P[i] + Vector((-d.y, d.x)) * th)
    return prism([tuple(p) for p in P] + [tuple(p) for p in off[::-1]], y0, y1, mat, bev=bev, seg=1)
def bx(size, at, mat, bev=.005, seg=1, rot=(0, 0, 0)): return box('b', size, at, mat, bev, seg, rot)
def cy(r, h, at, mat, axis='Z', seg=24, bev=.003, r2=None): return cyl('c', r, h, at, mat, qs(seg), axis, r2, 0 if seg < 20 else bev)
def lathe(prof, seg, mats, at=(0, 0, 0), axis='Y'):
    """prof: [(r, y, matIndex)], open or touching the axis; material index applies to the band after the point."""
    seg = qs(seg, 8) if seg < 56 else seg; bm = bmesh.new(); rings = []
    for r, y, *_ in prof: rings.append([bm.verts.new((r * math.sin(2 * math.pi * i / seg), y, r * math.cos(2 * math.pi * i / seg))) for i in range(seg)] if r > 1e-5 else [bm.verts.new((0, y, 0))])
    for k in range(len(prof) - 1):
        a, b = rings[k], rings[k + 1]; mi = prof[k][2] if len(prof[k]) > 2 else 0
        for i in range(seg):
            j = (i + 1) % seg; q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]; q = [v for n_, v in enumerate(q) if v not in q[:n_]]
            if len(q) > 2: bm.faces.new(q).material_index = mi
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = from_bm('l', bm, None, True)
    for m in mats: o.data.materials.append(m)
    if axis == 'Z': o.rotation_euler = (math.pi / 2, 0, 0)
    if axis == 'X': o.rotation_euler = (0, 0, -math.pi / 2)
    o.location = at; return o
def sweep(pts, r, mat, sides=8, brk=.5, cap=True, closed=False):
    """Tube through points with its own metre UVs, cut every `brk` metres so the atlas packs well."""
    P = [Vector(p) for p in pts]; n = len(P); V = []; F = []; UV = []; t = [(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized() for i in range(n)]; u = t[0].orthogonal().normalized(); L_ = [0.]
    for i in range(1, n): L_.append(L_[-1] + (P[i] - P[i - 1]).length)
    for i in range(n):
        if i: u = (u - t[i] * u.dot(t[i])).normalized()
        w = t[i].cross(u); V += [P[i] + (u * math.cos(2 * math.pi * k / sides) + w * math.sin(2 * math.pi * k / sides)) * (r[i] if isinstance(r, (list, tuple)) else r) for k in range(sides)]
    rr = max(r) if isinstance(r, (list, tuple)) else r; per = 2 * math.pi * rr; step = 0; base = 0.
    for i in range(n - 1):
        if L_[i] - base > brk: step += 1; base = L_[i]
        for k in range(sides): k2 = (k + 1) % sides; F.append((i * sides + k, i * sides + k2, (i + 1) * sides + k2, (i + 1) * sides + k)); v0, v1 = per * k / sides + step * per * 1.5, per * (k + 1) / sides + step * per * 1.5; a, b = L_[i] - base, L_[i + 1] - base; UV += [(a, v0), (a, v1), (b, v1), (b, v0)]
    if cap:
        for f in (tuple(range(sides))[::-1], tuple(range((n - 1) * sides, n * sides))): F.append(f); UV += [(3 + rr * math.cos(2 * math.pi * k / sides), (3 if f[0] else 4) + rr * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    o = obj('t', V, F, mat, True); l = o.data.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.array(UV, np.float32).ravel()); return o
def curve(ctrl, n=24):
    """Catmull-Rom through control points."""
    P = [Vector(c) for c in ctrl]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []; m = len(P) - 3
    for i in range(n + 1):
        x = min(i / n * m, m - 1e-6); k = int(x); f = x - k; a, b, c, d = P[k:k + 4]; out.append(.5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return out
def pipe(pts, r, mat, bend=.05, sides=8, brk=.5):
    """Bent steel pipe: straight runs with rounded corners in 3D."""
    P = [Vector(p) for p in pts]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        d0 = min(bend, (a - b).length * .45); d1 = min(bend, (c - b).length * .45); p0 = b + (a - b).normalized() * d0; p1 = b + (c - b).normalized() * d1
        out += [p0 * (1 - f) ** 2 + b * 2 * f * (1 - f) + p1 * f * f for f in (0, .25, .5, .75, 1)]
    return sweep(out + [P[-1]], r, mat, sides, brk)
def coil(R, w, turns, z0, z1, mat, at=(0, 0), sides=8, seg=24, hand=1):
    """Compression spring with closed, ground ends between z0 and z1."""
    n = int(turns * seg); h = z1 - z0 - 1.7 * w; end = min(1.9 * w, h / turns); pitch = (h - 2 * end) / max(turns - 2, .1); P = []; Rr = []
    for i in range(n + 1):
        t = i / seg; e = min(1, min(t, turns - t) / .35); z = z0 + .85 * w + end * min(t, 1) + pitch * min(max(t - 1, 0), turns - 2) + end * max(0, t - turns + 1)
        P.append((at[0] + R * math.cos(2 * math.pi * t * hand), at[1] + R * math.sin(2 * math.pi * t * hand), z)); Rr.append(w * (.55 + .45 * e))
    return sweep(P, Rr, mat, sides, brk=2 * math.pi * R * .5)
def along(o, p0, p1):
    """Place an object modelled along +Z from the origin so that it runs p0 -> p1."""
    p0, p1 = Vector(p0), Vector(p1); o.matrix_world = Matrix.Translation(p0) @ (p1 - p0).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ o.matrix_world; return o
def damper(p0, p1, r=.038, body='damper', eye='Y', split=.52, w=.07):
    """Hydraulic damper: reservoir tube, dust tube, crimp rings, bushed eyes with pins."""
    L_ = (Vector(p1) - Vector(p0)).length; s = split * L_; pr = [(.0, .045), (r * .72, .045), (r * .95, .055), (r, .066), (r, s - .02), (r * 1.06, s - .016), (r * 1.06, s), (r * .95, s + .004), (r * .95, s + .012), (r * 1.17, s + .014), (r * 1.17, L_ * .80), (r * 1.1, L_ - .085), (r * 1.0, L_ - .062), (r * .6, L_ - .052), (0, L_ - .05)]
    b = lathe([(a, z, 0) for a, z in pr], 24, [S[body]], axis='Z'); b = apply(b)
    if b.data.vertices[0].co.z < 0 or max(v.co.z for v in b.data.vertices) < .01: b.data.transform(Matrix.Diagonal((1, 1, -1, 1))); b.data.flip_normals()
    out = [along(b, p0, p1)]
    for p in (p0, p1): out += [lathe([(.012, -w / 2, 0), (.036, -w / 2, 0), (.040, -w / 2 + .004, 0), (.040, w / 2 - .004, 0), (.036, w / 2, 0), (.012, w / 2, 0)], 20, [S['cast']], p, eye), lathe([(.0, -w / 2 - .012, 0), (.026, -w / 2 - .012, 0), (.028, -w / 2, 1), (.028, w / 2, 0), (.026, w / 2 + .012, 0), (0, w / 2 + .012, 0)], 14, [S['steel'], S['rubber']], p, eye)]
    d = (Vector(p1) - Vector(p0)).normalized(); out += [along(cy(r * .5, .06, (0, 0, .03), S['cast'], seg=12), p0, p1), along(cy(r * .5, .06, (0, 0, L_ - .035), S['cast'], seg=12), p0, p1)]; return out
def bolt_mesh(mat='galv', washer=True, stud=False):
    """Unit hex bolt, across-flats 1, base on z=0 pointing +Z."""
    def rev(pr, n, sq=0): # open-bottomed turned solid
        bm = bmesh.new(); R_ = [[bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)] for r, z in pr]
        for a, b in zip(R_, R_[1:]): [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
        bm.faces.new(R_[-1]); return from_bm('h', bm, S[mat])
    o = [rev([(.577, .10), (.577, .64), (.48, .72)], 6)]
    if washer: o.append(rev([(.82, 0), (.82, .12)], 10))
    if stud: o.append(rev([(.28, .7), (.28, 1.06)], 6))
    return join(o, 'bolt')
def bolts(places, mat='galv', stud=False, inst=(I,)):
    """places: [(pos, dir, size)]. One tiny atlas patch, many instances."""
    M = []; rnd = random.Random(3)
    for p, d, s in places: M.append(Matrix.Translation(p) @ Vector(d).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(rnd.random() * 1.05, 4, 'Z') @ Matrix.Diagonal((s, s, s, 1)))
    part(bolt_mesh(mat, stud=stud), [k @ m for k in inst for m in M], dens=3.5)
def ring_bolts(c, axis, R, n, s, a0=0.):
    out = []; c = Vector(c)
    for k in range(n): a = a0 + 2 * math.pi * k / n; q = R * math.cos(a), R * math.sin(a); v = {'Y': (q[0], 0, q[1]), 'Z': (*q, 0), 'X': (0, *q)}[axis[-1]]; d = {'Y': (0, 1, 0), 'Z': (0, 0, 1), 'X': (1, 0, 0)}[axis[-1]]; out.append((c + Vector(v), Vector(d) * (-1 if axis[0] == '-' else 1), s))
    return out
def weld(pts, r=.0045, mat='frame'):
    P = [Vector(p) for p in pts]; out = [P[0]]
    for a, b in zip(P, P[1:]): n = max(1, int((b - a).length / .10)); out += [a.lerp(b, (k + 1) / n) for k in range(n)]
    return sweep(out, [r * random.uniform(.75, 1.25) for _ in out], S[mat], 5, .6, cap=False)
def text(s, h, M, mat='white'):
    """Stencilled paint letters; M maps the XY text plane to the surface."""
    c = bpy.data.curves.new('tx', 'FONT'); c.body = s; c.size = h; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 1; c.space_character = 1.12; o = link(bpy.data.objects.new('tx', c)); o = to_mesh(o); o.data.materials.clear(); o.data.materials.append(S[mat]); o.matrix_world = M; return o
FACE_Y = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # text readable when looking at a +Y face

# ---------- assembly ----------
NODE = ['frame']
def part(objs, inst=(I,), dens=1., node=None):
    node = node or NODE[0]
    objs = [o for o in (objs if isinstance(objs, (list, tuple)) else [objs])]
    own = [o for o in objs if o.data.uv_layers]; auto = [o for o in objs if not o.data.uv_layers]
    for g, flag in ((own, True), (auto, False)):
        if g: PARTS.append(dict(o=join(g, f'P{len(PARTS)}'), inst=list(inst), dens=dens, node=node, own=flag))
def _merge(items, name, sharp=38):
    """items: [(mesh, matrix, pid)] -> one object; keeps UVs, materials and a face pid."""
    bm = bmesh.new(); pid = bm.faces.layers.int.new('pid'); mats = []
    for me, M, p in items:
        nv, nf = len(bm.verts), len(bm.faces); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); vs = bm.verts[nv:]; fs = bm.faces[nf:]; bmesh.ops.transform(bm, matrix=M, verts=vs); mp = []
        for m in me.materials:
            if m not in mats: mats.append(m)
            mp.append(mats.index(m))
        for f in fs: f.material_index = mp[f.material_index] if mp else 0; f[pid] = p
        if M.determinant() < 0: bmesh.ops.reverse_faces(bm, faces=fs)
    o = from_bm(name, bm, None, True)
    for m in mats: o.data.materials.append(m)
    smooth_angle(o, sharp); return o
def _shade(o): mod(o, 'WEIGHTED_NORMAL', keep_sharp=True); return apply(o)
def finish(id, nodes, size=2048, samples=8, draft=False, occluder=True, shots=(), rough_uv=False, tex_only=False):
    """nodes: {'frame': [(0,0,0)], 'wheelset': [(x,0,z), ...]} positions of each node's instances."""
    import time; t0 = time.time(); s = bpy.context.scene
    if 'smoke' in sys.argv: size, samples, shots = 256, 1, shots[:1]
    print('UNIQUE PARTS', len(PARTS), 'unique tris', tris([p['o'] for p in PARTS])); base = {n: Matrix.Translation(v[0]) for n, v in nodes.items()}
    if 'stats' in sys.argv:
        q = sorted(((tris([p['o']]) * len(p['inst']) * len(nodes[p['node']]), tris([p['o']]), len(p['inst']), i, p['o'].data.materials[0].name, [round(x, 2) for x in p['o'].dimensions]) for i, p in enumerate(PARTS)), reverse=True); print('TOTAL', sum(x[0] for x in q)); [print(*x) for x in q[:40]]; return
    if draft:
        for n, v in nodes.items():
            o = _merge([(p['o'].data, M, 0) for p in PARTS if p['node'] == n for M in p['inst']], n); print('NODE', n, tris([o]), 'x', len(v))
            for q in v: dup(o, at=q)
            o.location = (0, 0, -50)
        for p in PARTS: bpy.data.objects.remove(p['o'])
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -DUST_Z[0])); bpy.context.object.data.materials.append(mat('gr', (.16, .14, .115), .95)); [preview(f'{id}_draft{i}', e, t, samples=14, lens=l, res=(900, 560)) for i, (e, t, l) in enumerate(shots)]; return
    # --- atlas object: each unique part once, in place
    uni = _merge([(p['o'].data, base[p['node']] @ p['inst'][0], i) for i, p in enumerate(PARTS)], 'atlas'); me = uni.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); pid = np.empty(len(me.polygons), np.int32); me.attributes['pid'].data.foreach_get('value', pid)
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    c2 = co.reshape(-1, 3).copy()
    vp = np.zeros(len(me.vertices), np.int32); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); vp[lv] = np.repeat(pid, lt); dens = np.array([p['dens'] for p in PARTS], np.float32); c2 *= dens[vp][:, None]; me.vertices.foreach_set('co', c2.ravel()); me.update()
    own = np.array([p['own'] for p in PARTS]); select([uni]); s.tool_settings.mesh_select_mode = (False, False, True)
    sel = ~own[pid]; me.polygons.foreach_set('select', sel); vs_ = np.zeros(len(me.vertices), bool); vs_[lv] = np.repeat(sel, lt); me.vertices.foreach_set('select', vs_); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.001, area_weight=.2)
    bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.0014, margin_method='ADD', shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); me.vertices.foreach_set('co', co); me.update()
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); print('UV range', uv.min(), uv.max())
    # --- final node meshes from the atlas object (UVs included)
    def pick(i):
        bm = bmesh.new(); bm.from_mesh(me); l = bm.faces.layers.int['pid']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[l] != i], context='FACES'); m = bpy.data.meshes.new('u'); bm.to_mesh(m); bm.free()
        for x in me.materials: m.materials.append(x)
        m.transform((base[PARTS[i]['node']] @ PARTS[i]['inst'][0]).inverted())
        if PARTS[i]['inst'][0].determinant() < 0: m.flip_normals()
        return m
    U = [pick(i) for i in range(len(PARTS))]; F = {n: _shade(_merge([(U[i], M, i) for i, p in enumerate(PARTS) if p['node'] == n for M in p['inst']], n + '_mesh')) for n in nodes}
    for p in PARTS: bpy.data.objects.remove(p['o'])
    _shade(uni); inst = []
    for n, v in nodes.items():
        F[n].location = v[0]; inst += [dup(F[n], at=q) for q in v[1:]]
    # --- bake atlas; surroundings = all other instances (uni overlaps node originals, so hide those and show the rest slightly displaced copies)
    rest = [o for o in F.values()] + inst; near = _merge([(U[i], Matrix.Translation(v) @ M, i) for i, p in enumerate(PARTS) for k, v in enumerate(nodes[p['node']]) for j, M in enumerate(p['inst']) if k or j], 'near')
    for o in rest: o.hide_render = True
    s.cycles.samples = samples; s.cycles.use_denoising = False; b = s.render.bake; b.target = 'IMAGE_TEXTURES'; b.margin = 5; b.use_clear = True; world((1, 1, 1), 1); im = {}
    for k, noncol in (('col', False), ('orm', True), ('nrm', True)):
        g = bpy.data.images.new(f'{id}_{k}', size, size, alpha=False, is_data=noncol); im[k] = g
        for d in SRC.values(): d['img'].image = g; nt = d['m'].node_tree; nt.links.new(d['pbr' if k == 'nrm' else k], d['out'].inputs[0])
        s.cycles.samples = 4 if k == 'nrm' else samples; select([uni]); bpy.ops.object.bake(type='NORMAL' if k == 'nrm' else 'EMIT'); g.filepath_raw = f'{PREV}/{id}_{k}.png'; g.file_format = 'PNG'; os.makedirs(PREV, exist_ok=True); g.save(); print('BAKED', k, round(time.time() - t0), flush=True)
    bpy.data.objects.remove(uni); bpy.data.objects.remove(near)
    m = bpy.data.materials.new(f'{id}_worn'); m.use_nodes = True; nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links.new
    def tex(k): n = nt.nodes.new('ShaderNodeTexImage'); n.image = im[k]; return n.outputs[0]
    L(tex('col'), bs.inputs['Base Color']); sp = nt.nodes.new('ShaderNodeSeparateColor'); L(tex('orm'), sp.inputs[0]); L(sp.outputs[1], bs.inputs['Roughness']); L(sp.outputs[2], bs.inputs['Metallic']); nm = nt.nodes.new('ShaderNodeNormalMap'); L(tex('nrm'), nm.inputs['Color']); L(nm.outputs[0], bs.inputs['Normal'])
    grp = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); grp.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat'); gi = nt.nodes.new('ShaderNodeGroup'); gi.node_tree = grp; L(sp.outputs[0], gi.inputs[0])
    for o in F.values():
        o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', np.zeros(len(o.data.polygons), np.int32)); a = o.data.attributes.get('pid'); o.data.attributes.remove(a)
    for o in rest: o.hide_render = False
    # --- sky visibility with the vehicle floor above and ground below
    oc = [box('floor', (9, 3.0, .05), (0, 0, 1.22 if id != 'bogie_wap7' else 1.27), mat('oc', (.12, .12, .12), 1))] if occluder else []; bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -.18 if occluder else -1.05)); gr = bpy.context.object; gr.data.materials.append(mat('gr', (.24, .20, .16), .95)); print('LIGHT BAKE', round(time.time() - t0), flush=True)
    for o in F.values(): o.data.materials[0] = mat('light_grey', (.32, .32, .32), .9)  # metals have no diffuse, so bake light on plain grey
    bake_light(list(F.values()), samples=4 if 'smoke' in sys.argv else 24, lamps=False)
    for o in F.values(): o.data.materials[0] = m
    for n, o in F.items():
        if n == 'frame': continue
        a = o.data.color_attributes[BAKE_ATTR]; k = len(o.data.vertices); c = np.empty(k * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4); v = np.empty(k * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); key = (np.round(np.hypot(v[:, 0], v[:, 2]) * 100).astype(np.int64) << 20) + np.round((v[:, 1] + 3) * 60).astype(np.int64)
        _, inv = np.unique(key, return_inverse=True); inv = inv.ravel(); mean = np.bincount(inv, c[:, 3]) / np.bincount(inv); c[:, 3] = mean[inv]; a.data.foreach_set('color', c.ravel())
    # --- node tree: clean pivots with a mesh child each, so runtime can spin wheelsets
    ex = []
    for n, v in nodes.items():
        for i, q in enumerate(v):
            nm_ = n if n == 'frame' or len(v) == 1 and n != 'wheelset' else f'{n}_{i}'; e = link(bpy.data.objects.new(nm_, None)); e.location = q; ch = F[n] if i == 0 else dup(F[n]); ch.name = nm_ + '_mesh'; ch.parent = e; ch.location = (0, 0, 0); ch.matrix_parent_inverse = Matrix.Identity(4); ex += [e, ch]
    for o in inst: bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); export(id, ex)
    for o in oc: bpy.data.objects.remove(o)
    gr.location.z = 0 if occluder else -1.05
    for i, (e, t, l) in enumerate(shots): preview(f'{id}_{i}', e, t, samples=16, lens=l, res=(960, 600))
