"""Branch sprays for the mid and near tree LODs: whole 1.6-3 m leafy branches, built from the modelled leaves and twigs of veg_trees_tex.py
(real geometry, instanced on a small branch skeleton) and rendered in Cycles as colour + clean alpha, normal and light transmission.
Writes blender/out/veg_trees_tex/{spray_a,spray_n}.png and sprays.json. Usage: tools/slot.sh python3 blender/assets/veg_spray.py [--quick]; to change only colours run veg_spray_tone.py
spray_n: R,G = tangent normal, B = how much light passes (thin outer twigs 1, dense middle 0)."""
import sys, json; QUICK = '--quick' in sys.argv; sys.argv = ['x', 'none']; sys.path[:0] = ['/home/user/work/khidki/blender/lib', '/home/user/work/khidki/blender/assets']
import veg_trees_tex as X; from kit import *; from PIL import Image
TEX = X.TEX; R = X.R = np.random.default_rng(41); UP, O, Z = X.UP, X.O, X.Z; GRID = 5; N = 1536 if QUICK else 2560; OUTPX = 2048
arc, stem, leaf, rot, lerp, pinnate, bipinnate = X.arc, X.stem, X.leaf, X.rot, X.lerp, X.pinnate, X.bipinnate

# ---- twigs that veg_trees_tex.py does not have
def mango(cluster):
    g = [(.055, .098, .026), (.07, .118, .03), (.045, .08, .024), (.12, .12, .04)]
    def tw(p, d, L, n):
        pts, dirs = arc(p, d, L, 5, R.normal(0, .4), .1); stem(pts, .006, .003, (.2, .17, .11))
        for i in range(n):      # long hanging blades in a rosette at the shoot tip
            t = .45 + .55 * i / n; s = 1 if i % 2 else -1; leaf(lerp(pts, t) + Z * R.uniform(-.02, .04), rot(dirs[4], s * R.uniform(.15, 1.9)) - UP * .15 + Z * R.uniform(-.3, .35), R.uniform(.17, .26), R.uniform(.04, .055), g[R.choice(4, p=[.4, .33, .22, .05])], n=8, shape=(.8, .8), curl=.3, fold=.22, rib=1.7)
    tw(O, UP, .4, 17); tw(UP * .1, rot(UP, .75), .3, 14); tw(UP * .12, rot(UP, -.75), .3, 14)
def peepal(cluster):
    g = [(.085, .135, .032), (.11, .16, .038), (.07, .11, .03), (.2, .19, .05)]
    def tw(p, d, L, n):
        pts, dirs = arc(p, d, L, 5, R.normal(0, .4), .1); stem(pts, .006, .003, (.22, .19, .14))
        for i in range(n):
            t = .15 + .85 * (i + .5) / n; s = 1 if i % 2 else -1; dd = rot(dirs[3], s * R.uniform(.4, 1.5)); q = lerp(pts, t); m = q + dd * .07 - UP * .02; stem([q, m], .0018, .0015, (.24, .24, .1), 3)
            h = dd - UP * R.uniform(.3, 1.1) + Z * R.uniform(-.2, .4); leaf(m, h, R.uniform(.11, .15), R.uniform(.09, .115), g[R.choice(4, p=[.36, .34, .22, .08])], n=8, shape=(.52, .75), curl=.1, fold=.14, rib=1.8); leaf(m + h / np.linalg.norm(h) * .115, h, .05, .012, g[0], n=2)
    tw(O, UP, .45, 13); tw(UP * .1, rot(UP, .7), .32, 9); tw(UP * .14, rot(UP, -.65), .32, 9)
def babul(cluster):
    g = [(.085, .125, .042), (.105, .145, .048), (.07, .105, .038), (.2, .18, .07)]
    def tw(p, d, L, n):
        pts, dirs = arc(p, d, L, 7, R.normal(0, .9), .1); stem(pts, .004, .0016, (.13, .085, .055))
        for i in range(n):
            t = .12 + .88 * (i + .5) / n; q = lerp(pts, t); s = 1 if i % 2 else -1; bipinnate(q + Z * R.uniform(-.01, .02), rot(dirs[4], s * R.uniform(.5, 1.3)) + Z * R.uniform(-.2, .3), R.uniform(.06, .09), 5, .035, 11, .006, .002, g[R.choice(4, p=[.4, .33, .2, .07])], r=.0007)
            for k in (-1, 1): leaf(q, rot(dirs[4], k * 1.2), .04, .004, (.5, .45, .36), n=2, shape=(.35, .8), fold=0)
            if R.random() < .1: X.add(*X.ball(q + dirs[4] * .03, .008), (.5, .36, .04))
    tw(O, UP, .45, 14); tw(UP * .1, rot(UP, .7), .32, 10); tw(UP * .15, rot(UP, -.7), .32, 10)
def dry(cluster):
    def br(p, d, L, lv):
        pts, dirs = arc(p, d, L, 5, R.normal(0, .5), .1); stem(pts, .0035 * (lv + 1), .002 * (lv + .7), np.array((.2, .165, .12)) * R.uniform(.8, 1.2), 4)
        if lv: [br(lerp(pts, t), rot(dirs[3], s * R.uniform(.4, .9)) + Z * R.uniform(-.4, .4), L * R.uniform(.45, .7), lv - 1) for t, s in ((.35, 1), (.55, -1), (.72, 1), (.9, -1))]
    br(O, UP, .5, 2)

# name: twig function, stem colour, length L, side branches, side length / L, angle at base, tip angle, droop, twig spacing (m), twig size, z depth
S = {}
def sp(name, fn, L, ns, sl, ang, droop, gap, size=1., depth=.35, bark=(.14, .105, .07), leaf_=1., tint=(1, 1, 1), prof=lambda t: math.sin(math.pi * min(1, .22 + .8 * t)) ** .6): S[name] = dict(fn=fn, L=L, ns=ns, sl=sl, ang=ang, droop=droop, gap=gap, size=size, depth=depth, bark=bark, leaf=leaf_, tint=tint, prof=prof)
sp('neem1', X.neem, 1.55, 8, .62, .95, .25, .27); sp('neem2', X.neem, 2.0, 10, .42, .85, .75, .27)
sp('tamarind1', X.tamarind, 1.6, 9, .62, 1.0, .35, .21); sp('tamarind2', X.tamarind, 2.0, 11, .42, .9, .8, .21)
sp('mango1', mango, 1.5, 8, .62, .95, .2, .25); sp('mango2', mango, 1.8, 9, .5, .9, .5, .25)
sp('banyan1', X.banyan, 1.7, 8, .62, .95, .1, .26, bark=(.22, .19, .14)); sp('banyan2', X.banyan, 2.0, 9, .5, .8, .3, .27, bark=(.22, .19, .14))
sp('peepal1', peepal, 1.7, 8, .6, .9, .2, .27, bark=(.24, .21, .16)); sp('peepal2', peepal, 2.1, 10, .45, .8, .5, .28, bark=(.24, .21, .16))
sp('babul1', babul, 1.5, 9, .75, .95, -.05, .2, bark=(.09, .062, .045)); sp('babul2', babul, 1.9, 11, .5, .8, .3, .2, bark=(.09, .062, .045))
sp('prosopis1', X.prosopis, 1.5, 9, .7, .9, .35, .22, bark=(.15, .1, .065)); sp('prosopis2', X.prosopis, 2.1, 12, .42, .7, 1.0, .22, bark=(.15, .1, .065))
sp('teak1', X.teak, 1.7, 6, .5, .75, -.1, .42, size=.95, bark=(.22, .18, .125), leaf_=.62); sp('teak2', X.teak, 1.9, 7, .5, .8, .1, .5, size=.95, bark=(.22, .18, .125), leaf_=.36, tint=(1.25, .98, .8))
sp('eucalyptus1', X.euc, 1.6, 9, .5, .6, .9, .22, bark=(.26, .17, .1)); sp('eucalyptus2', X.euc, 2.3, 12, .32, .55, 1.3, .22, bark=(.26, .17, .1))
sp('bamboo1', X.bamboo, 1.5, 9, .6, .8, .6, .2, bark=(.3, .27, .1)); sp('bamboo2', X.bamboo, 2.2, 13, .36, .7, 1.1, .2, bark=(.3, .27, .1))
sp('gulmohar1', X.gulm, 1.4, 6, .6, 1.05, .1, .34, bark=(.24, .2, .15)); sp('pine1', X.pine, 1.5, 9, .55, .8, -.3, .2, bark=(.2, .12, .07)); sp('pine2', X.pine, 1.9, 11, .4, .7, .1, .2, bark=(.2, .12, .07))
sp('bare1', dry, 1.7, 8, .6, .8, .0, .36, bark=(.2, .165, .12)); 

def take(fn, c, name):
    """Runs a twig function and returns it as a mesh with vertex colours."""
    X.V.clear(); X.F.clear(); X.C.clear(); X.NV = 0; fn(c); v = np.concatenate(X.V); me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], list(X.F)); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[np.clip(np.concatenate(X.C), 0, 1), np.ones(len(v))].astype(np.float32).ravel()); me.shade_smooth(); me.materials.append(MAT); return me, v[:, 1].max()

def main():
    global MAT
    s = reset(7); MAT = m = bpy.data.materials.new('A'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); Nn = nt.nodes.new; L = nt.links.new
    out = Nn('ShaderNodeOutputMaterial'); em = Nn('ShaderNodeEmission'); L(em.outputs[0], out.inputs[0]); at = Nn('ShaderNodeAttribute'); at.attribute_name = 'Col'; oi = Nn('ShaderNodeObjectInfo'); g = Nn('ShaderNodeNewGeometry')
    aos = []
    for dist in (.05, .22):       # small gaps between leaves and the deep inside of the spray (cell units: 1 = the whole card)
        ao = Nn('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = dist; ao.samples = 6; r = Nn('ShaderNodeMapRange'); r.inputs[3].default_value = .5 if dist < .1 else .55; L(ao.outputs['AO'], r.inputs[0]); aos.append(r)
    mu = Nn('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(aos[0].outputs[0], mu.inputs[0]); L(aos[1].outputs[0], mu.inputs[1]); ol = Nn('ShaderNodeVectorMath'); ol.operation = 'MULTIPLY'; L(at.outputs['Color'], ol.inputs[0]); L(oi.outputs['Color'], ol.inputs[1]); mx = Nn('ShaderNodeVectorMath'); mx.operation = 'SCALE'; L(ol.outputs[0], mx.inputs[0]); L(mu.outputs[0], mx.inputs['Scale']); L(mx.outputs[0], em.inputs[0])
    cells = {}
    for k, (name, q) in enumerate(S.items()):
        tw = [take(q['fn'], c, f'{name}{i}') for i, c in enumerate((0, 1, 0))]; pl = []; Ln = q['L']; drp = q['droop']; X.V.clear(); X.F.clear(); X.C.clear(); X.NV = 0
        def curve(p, d, ln, n, sag):
            pts = [np.array(p, float)]; d = np.array(d, float); ds = [d]
            for i in range(n): d = d - UP * sag * (i + 1) / n / n * 1.6 + R.normal(0, .07, 3) * [1, 1, .6]; d /= np.linalg.norm(d); pts.append(pts[-1] + d * ln / n); ds.append(d)
            return pts, ds
        main_, dm = curve(O, UP, Ln, 9, drp * .25); stem(main_, .017 * Ln / 1.6, .004, q['bark'], 6)
        def hang(pts, ds, t0, ln):
            n = max(2, int(ln * (1 - t0) / q['gap']))
            for i in range(n):
                t = t0 + (1 - t0) * (i + .6) / n; dd = ds[min(len(ds) - 1, int(t * len(ds)))]; sd = (1 if i % 2 else -1) * R.uniform(.25, .85) * (1.15 - t); 
                if R.random() > q['leaf']: 
                    if name.startswith('teak') : continue
                pl.append((lerp(pts, t), rot(dd, sd) + Z * R.normal(0, .3) - UP * drp * .22, R.uniform(.82, 1.15)))
            pl.append((pts[-1], ds[-1] - UP * drp * .2, 1.))
        for i in range(q['ns']):
            t = .12 + .8 * (i + R.uniform(.2, .8)) / q['ns']; sd = 1 if i % 2 else -1; ln = Ln * q['sl'] * q['prof'](t) * R.uniform(.75, 1.15); d = rot(dm[min(9, int(t * 10))], sd * q['ang'] * (1.1 - .35 * t)) + Z * R.uniform(-1, 1) * q['depth']; pts, ds = curve(lerp(main_, t), d / np.linalg.norm(d), ln, 5, drp); stem(pts, .008, .003, q['bark'], 5); hang(pts, ds, .22, ln)
        hang(main_, dm, .5, Ln)
        bv = np.concatenate(X.V); bme = bpy.data.meshes.new(name + 'b'); bme.from_pydata(bv.tolist(), [], list(X.F)); ca = bme.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[np.clip(np.concatenate(X.C), 0, 1), np.ones(len(bv))].astype(np.float32).ravel()); bme.shade_smooth(); bme.materials.append(MAT)
        obs = [(bme, np.eye(4), (1, 1, 1))]; lo = bv.min(0); hi = bv.max(0)
        for p, d, z in pl:
            me, top = tw[R.integers(3)]; d = d / np.linalg.norm(d); x = np.cross(d, Z + R.normal(0, .35, 3)); x /= np.linalg.norm(x); y = np.cross(x, d); M = np.eye(4); sc = z * q['size'] * .8; M[:3, 0] = x * sc; M[:3, 1] = d * sc; M[:3, 2] = y * sc; M[:3, 3] = p; b = R.uniform(.8, 1.22); obs.append((me, M, tuple(np.array(q['tint']) * b * R.uniform(.94, 1.06, 3)))); c = np.array([[sx * .3, sy * top, 0] for sx in (-1, 1) for sy in (.1, 1)]) @ M[:3, :3].T + p; lo = np.minimum(lo, c.min(0)); hi = np.maximum(hi, c.max(0))
        cx, cy = k % GRID, GRID - 1 - k // GRID; m_ = .02; W = 2 * max(-lo[0], hi[0]); H = hi[1] - lo[1]; sc = (1 - 2 * m_) / max(W, H); ox = cx + .5; oy = cy + m_ - lo[1] * sc
        Mc = np.array([[sc, 0, 0, ox], [0, sc, 0, oy], [0, 0, sc, 0], [0, 0, 0, 1]])
        for me, M, col in obs: o = link(bpy.data.objects.new(name, me)); o.matrix_world = Matrix((Mc @ M).tolist()); o.color = (*col, 1)
        uw = min(1, W * sc + .01); uh = min(1, H * sc + .02); cells[name] = dict(u0=(ox - uw / 2) / GRID, u1=(ox + uw / 2) / GRID, v0=(cy + m_ * .6) / GRID, v1=(cy + m_ * .6 + uh) / GRID, w=uw / sc, h=uh / sc, base=(-lo[1] * sc + m_ * .4) / uh); print(name, len(pl), 'twigs', round(uw / sc, 2), 'x', round(uh / sc, 2), 'm', flush=True)
    assert len(S) < GRID * GRID
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = GRID; cam.clip_end = 50; co = link(bpy.data.objects.new('c', cam)); co.location = (GRID / 2, GRID / 2, 10); s.camera = co; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = N; s.cycles.samples = 10 if QUICK else 20; s.cycles.use_denoising = False; s.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; s.cycles.filter_width = 1.2; world((0, 0, 0), 0); s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '8'; s.cycles.max_bounces = 0
    s.view_settings.view_transform = 'Standard'; s.render.filepath = f'{TEX}/spray_raw.png'; bpy.ops.render.render(write_still=True)
    fl = Nn('ShaderNodeVectorMath'); fl.operation = 'MULTIPLY_ADD'; fl.inputs[1].default_value = (.5, .5, .5); fl.inputs[2].default_value = (.5, .5, .5); L(g.outputs['Normal'], fl.inputs[0]); L(fl.outputs[0], em.inputs[0]); s.view_settings.view_transform = 'Raw'; s.cycles.samples = 8; s.render.filepath = f'{TEX}/sprayn_raw.png'; bpy.ops.render.render(write_still=True)
    json.dump(cells, open(f'{TEX}/sprays.json', 'w'), indent=0)

import veg_spray_tone
if __name__ == '__main__': main(); veg_spray_tone.finish()
