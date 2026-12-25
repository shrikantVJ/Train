"""props_urban: Mumbai and town buildings, walls, viaducts and street furniture. Original, procedural. Owner: props_urban.
  python3 blender/assets/props_urban_src/tex.py                          (atlases, only when they change)
  tools/slot.sh python3 blender/assets/props_urban.py [--only a,b] [--nobake] [--samples 24] [--shots name:env:eye:at:lens ...]
  tools/slot.sh node blender/assets/props_urban_src/finish.mjs           (replaces tools/asset.mjs: the three LODs are authored, not decimated)"""
import sys, argparse; sys.path[:0] = ['/home/user/work/khidki/blender/lib', '/home/user/work/khidki/blender/assets/props_urban_src']
from kit import *; import buildings as B, core, json, time
from PIL import Image
AT = core.HERE + '/atlas'; a = argparse.ArgumentParser(); a.add_argument('--only', default=''); a.add_argument('--nobake', action='store_true'); a.add_argument('--samples', type=int, default=24); a.add_argument('--shots', nargs='*', default=[]); a.add_argument('--lod', type=int, default=-1); a = a.parse_args()
H = lambda h: tuple(round((int(h[k:k + 2], 16) / 255) ** 2.2, 4) for k in (1, 3, 5))
TINT = dict(W_conc='#d6d3cb', W_cream='#e8d6a4', W_brown='#8a5a40', W_peach='#ecc3a0', W_teal='#4f8f8f', W_teal2='#8cc0b8', W_white='#efece2', W_slate='#7e8790', W_slate2='#a3a9ab', W_ochre='#dca55a', W_blue='#8fb8cf', W_mint='#b4d3b0', W_pink='#e39f9a', W_maroon='#8c3f3a', W_cement='#b3aea2', W_brick='#fffaf2', W_lime='#ece6d2', W_stone='#c9b7a0', W_sky='#a9cbe0'); TK = list(TINT)
json.dump({k: H(v) for k, v in TINT.items()}, open(f'{AT}/tints.json', 'w'))
# one tinted sheet for the far LODs: 20 rows of 128 px, one per wall colour, so a whole building is a single wall draw call
src = Image.open(f'{AT}/wall_a.png'); W = Image.new('RGB', (1024, 2560))
for i, k in enumerate(TK):
    y0, h = {'W_brick': (1844, 204), 'W_conc': (1640, 204), 'W_white': (820, 410), 'W_slate2': (820, 410)}.get(k, (0, 410) if i % 2 else (410, 410)); im = np.asarray(src.crop((0, y0, 2048, y0 + h)).resize((1024, 128), Image.LANCZOS), np.float32) / 255; t = np.array(H(TINT[k])); W.paste(Image.fromarray((np.clip((im ** 2.2 * t) ** (1 / 2.2), 0, 1) * 255).astype(np.uint8)), (0, i * 128))
W.save(f'{AT}/wallx_a.png')

def image(n, srgb=True): im = bpy.data.images.get(n) or bpy.data.images.load(f'{AT}/{n}.png'); im.name = n; im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; return im
def matf(k):
    name = {'E': 'EMIT_window', 'X': 'URB_X', 'K': 'URB_K', 'WX': 'URB_wallx'}.get(k) or (k if k.startswith('T_') else 'URB_' + k)
    if name in bpy.data.materials: return bpy.data.materials[name]
    if k.startswith('T_'): return mat(name, {'galv': '#c9cfd0', 'rust': '#c08a62', 'blue': '#7fb0dc'}.get(name.split('__urb')[1], '#d98f70' if 'tile' in k else '#8a8a8c'), .6, .0)
    m = mat(name, (1, 1, 1), {'E': .09, 'X': .62, 'K': .7}.get(k, .88)); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links
    def tx(n, srgb=True): t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(n, srgb); return t
    t = tx({'E': 'win_a', 'X': 'misc_a', 'K': 'mask_a', 'WX': 'wallx_a'}.get(k, 'wall_a')); c = t.outputs[0]
    if k in TINT: x = nt.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; x.inputs[1].default_value = H(TINT[k]); L.new(c, x.inputs[0]); c = x.outputs[0]; nm = nt.nodes.new('ShaderNodeNormalMap'); L.new(tx('wall_n', False).outputs[0], nm.inputs[1]); L.new(nm.outputs[0], b.inputs['Normal'])
    L.new(c, b.inputs['Base Color'])
    if k == 'K': L.new(t.outputs[1], b.inputs['Alpha'])
    if k == 'E': L.new(tx('win_e').outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.5
    return m
def far_walls(m):
    """Remap every tinted wall face onto the single far sheet."""
    k = 0; mk = [x for x in m.mats]; wx = m.mi('WX')
    for i, f in enumerate(m.F):
        n = len(f); t = mk[m.M[i]]
        if t in TINT:
            r = TK.index(t); m.M[i] = wx; ys = [(1 - v) * 16 for _, v in m.UV[k:k + n]]; y0, h = next((y0, h) for y0, h in list(core.ROW.values())[::-1] if min(ys) >= y0 - .05)
            m.UV[k:k + n] = [(u, 1 - (r + min(max((y - y0) / h, .03), .97)) / 20) for (u, _), y in zip(m.UV[k:k + n], ys)]
        k += n
    used = sorted(set(m.M)); m.mats = [m.mats[u] for u in used]; m.M = [used.index(x) for x in m.M]
def lights(ls):
    for kind, p, w, c, *f in ls:
        if kind == 'POINT': lamp('POINT', p, w, c, .08)
        elif kind == 'SPOT': lamp('SPOT', p, w, c, .15, (0, 0, 0), spot=2.4)
        elif kind == 'AREA': lamp('AREA', p, w, c, 1.6, (0, 0, 0), .8)
        else: d = Vector(-f[0].w * .9 - f[0].v * .75); lamp('AREA', p, w, c, 1.6, d.to_track_quat('-Z', 'Y').to_euler(), .15)
def unlight():
    for o in [o for o in bpy.context.scene.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
def bake(o, m, samples):
    """Bake on an invisible copy whose vertices sit slightly inside each face and off the surface, then copy back. Vertices buried in corners or behind slab bands would otherwise go black."""
    V = np.array(m.V, np.float64); P = V.copy(); best = np.full(len(V), -1.); k = 0
    for f in m.F:
        n = len(f); ix = list(f); q = V[ix]; c = q.mean(0); r = np.linalg.norm(q - c, axis=1); nn = np.mean(m.N[k:k + n], 0); nn = nn / (np.linalg.norm(nn) + 1e-9); k += n; sz = r.max()
        for j, i in enumerate(ix):
            if sz > best[i]: best[i] = sz; P[i] = q[j] + (c - q[j]) * min(.3, .28 / max(r[j], 1e-6)) + nn * .012
    x = o.copy(); x.data = o.data.copy(); x.name = o.name + '_bk'; bpy.context.scene.collection.objects.link(x); x.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); x.data.update()
    for v in ('shadow', 'diffuse', 'glossy', 'transmission', 'volume_scatter', 'camera'): setattr(x, 'visible_' + v, False)
    x.hide_render = False; bake_light([x], samples, lamp_gain=1.7, smooth_iters=1); src = x.data.color_attributes[BAKE_ATTR]; d = np.empty(len(V) * 4, np.float32); src.data.foreach_get('color', d)
    for c in list(o.data.color_attributes): o.data.color_attributes.remove(c)
    t = o.data.color_attributes.new(BAKE_ATTR, 'FLOAT_COLOR', 'POINT'); t.data.foreach_set('color', d); o.data.color_attributes.active_color = t; o.data.color_attributes.render_color_index = 0; me = x.data; bpy.data.objects.remove(x); bpy.data.meshes.remove(me); print('SKY mean', round(float(d[3::4].mean()), 3), 'lamp max', round(float(d.reshape(-1, 4)[:, :3].max()), 2))
names = a.only.split(',') if a.only else B.ALL; reset(3); g = box('GROUND', (400, 400, .1), (0, 0, -.05), mat('ground', '#8b7f6b', .95)); rep = {}
for lv in ([a.lod] if a.lod >= 0 else (0, 1, 2)):
    objs = []; t0 = time.time()
    for n in names:
        m = getattr(B, n)(lv); lv and far_walls(m); o = m.build(n, matf); objs.append(o); rep.setdefault(n, []).append(m.tris()); [setattr(x, 'hide_render', x is not o) for x in objs]
        if not a.nobake: lights(m.lamps); bake(o, m, a.samples if lv == 0 else 16); unlight()
        print('BUILT', n, lv, m.tris(), f'{time.time() - t0:.0f}s', flush=True)
        for s in a.shots:
            q = s.split(':')
            if q[0] == n and lv == max(0, a.lod):
                v = lambda t: tuple(float(x) for x in t.split(',')); q[1] == 'night' and lights(m.lamps); preview(f'pu_{n}_{lv}_{q[1]}{q[5] if len(q) > 5 else ""}', v(q[2]), v(q[3]), q[1], float(q[4]), (760, 520), 10, sun=(48, 0, 118)); unlight()
    if not a.only: export(f'props_urban.lod{lv}', objs)
    for o in objs: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
for n, t in rep.items(): print(n, *t)
