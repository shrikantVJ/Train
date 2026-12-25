"""Khidki Blender kit. Owner: lead. Import from every asset script:
    import sys; sys.path.insert(0, '/home/user/work/khidki/blender/lib'); from kit import *
Run:  tools/slot.sh python3 blender/assets/<id>.py
Axes in Blender: front +X, up +Z, left +Y, metres, origin at rail top (vehicles) or ground (props).

Materials: name them `T_<set>__<use>` to get a tiling texture set at runtime (UVs must be in METRES: use uv_box),
  any other name keeps its own values/textures. `GLASS_*` becomes glass, `EMIT_*` is an emissive lamp driven by night/lamps.
Baked light: call bake_light(objs) last. It stores COLOR_0 = sqrt(lamp irradiance / 4) in RGB and sky visibility in A.
"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix, Euler
import numpy as np
ROOT = '/home/user/work/khidki'
OUT = f'{ROOT}/blender/out'; PREV = f'{ROOT}/blender/preview'
BAKE_ATTR = 'Baked'

def reset(seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(seed); np.random.seed(seed)
    s = bpy.context.scene; s.unit_settings.system = 'METRIC'; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = 2
    w = bpy.data.worlds.new('W'); s.world = w; w.use_nodes = True
    return s

def mat(name, color=(.8, .8, .8), rough=.5, metal=0., emit=None, emit_strength=1., alpha=1., coat=0., transmission=0., spec=.5):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); i = b.inputs
    if isinstance(color, str): h = color.lstrip('#'); color = tuple(((int(h[k:k+2], 16) / 255) ** 2.2) for k in (0, 2, 4))
    i['Base Color'].default_value = (*color[:3], 1); i['Roughness'].default_value = rough; i['Metallic'].default_value = metal; i['Alpha'].default_value = alpha
    i['Coat Weight'].default_value = coat; i['Transmission Weight'].default_value = transmission; i['Specular IOR Level'].default_value = spec
    if emit: i['Emission Color'].default_value = (*emit[:3], 1); i['Emission Strength'].default_value = emit_strength
    if alpha < 1: m.surface_render_method = 'BLENDED'
    return m

def link(o):
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    return o
def obj(name, verts, faces, material=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate(); me.update(); o = link(bpy.data.objects.new(name, me))
    if material: me.materials.append(material)
    if smooth: me.shade_smooth()
    return o
def from_bm(name, bm, material=None, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(name, me))
    if material: me.materials.append(material)
    if smooth: me.shade_smooth()
    return o
def box(name, size, at=(0, 0, 0), material=None, bevel=0., seg=2, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * .49), segments=seg, profile=.5, affect='EDGES')
    o = from_bm(name, bm, material, bevel > 0); o.location = at; o.rotation_euler = rot; return o
def cyl(name, r, h, at=(0, 0, 0), material=None, seg=32, axis='Z', r2=None, bevel=0.):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if bevel > 0: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .6], offset=bevel, segments=2, profile=.5, affect='EDGES')
    o = from_bm(name, bm, material, True); o.location = at
    if axis == 'X': o.rotation_euler = (0, math.pi / 2, 0)
    if axis == 'Y': o.rotation_euler = (math.pi / 2, 0, 0)
    return o
def tube(name, pts, r, material=None, seg=10, closed=False):
    """Round pipe through points (a real bevelled curve converted to mesh)."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = max(1, seg // 4); c.use_fill_caps = True
    sp = c.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = closed
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = link(bpy.data.objects.new(name, c)); o = to_mesh(o)
    if material: o.data.materials.append(material)
    o.data.shade_smooth(); return o
def extrude(name, profile, length, material=None, axis='X', smooth=False, center=True):
    """Extrude a closed 2D profile. axis X: profile is (y, z); Y: (x, z); Z: (x, y)."""
    n = len(profile); a = -length / 2 if center else 0; v = []
    for t in (a, a + length):
        for p, q in profile: v.append({'X': (t, p, q), 'Y': (p, t, q), 'Z': (p, q, t)}[axis])
    f = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    o = obj(name, v, f, material, smooth); recalc(o); return o
def recalc(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
def to_mesh(o):
    select([o]); bpy.ops.object.convert(target='MESH'); return bpy.context.view_layer.objects.active
def select(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    if objs: bpy.context.view_layer.objects.active = objs[0]
def apply(o):
    """Apply modifiers and transforms."""
    select([o]); bpy.ops.object.convert(target='MESH'); o = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o
def mod(o, kind, **kw):
    m = o.modifiers.new(kind, kind)
    for k, v in kw.items(): setattr(m, k, v)
    return m
def bevel(o, w=.005, seg=2, angle=.6):
    mod(o, 'BEVEL', width=w, segments=seg, limit_method='ANGLE', angle_limit=angle, harden_normals=False); o.data.shade_smooth(); mod(o, 'WEIGHTED_NORMAL', keep_sharp=True); return o
def boolean(o, cutter, op='DIFFERENCE'):
    mod(o, 'BOOLEAN', object=cutter, operation=op, solver='EXACT'); o = apply(o); bpy.data.objects.remove(cutter); return o
def dup(o, at=None, rot=None, scale=None, name=None, linked=True):
    n = link(bpy.data.objects.new(name or o.name, o.data if linked else o.data.copy())); n.matrix_world = o.matrix_world.copy()
    if at is not None: n.location = at
    if rot is not None: n.rotation_euler = rot
    if scale is not None: n.scale = scale
    return n
def join(objs, name):
    objs = [o for o in objs if o]
    for o in objs:
        if o.data.users > 1: o.data = o.data.copy()
    objs = [apply(o) for o in objs]; select(objs)
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name; return o
def smooth_angle(o, deg=35):
    select([o]); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(deg)); return o
def densify(o, max_edge=.25, iters=8):
    """Split long edges so per-vertex baked light has enough samples."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(iters):
        e = [e for e in bm.edges if e.calc_length() > max_edge]
        if not e: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(o.data); bm.free(); return o
def uv_box(o, scale=1.):
    """Box-projected UVs in metres (1 UV unit = `scale` metres). Needs applied transforms."""
    me = o.data; uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda k: abs(n[k]))
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = ((c.y, c.z) if ax == 0 else (c.x, c.z) if ax == 1 else (c.x, c.y)); uv.data[li].uv = Vector(uv.data[li].uv) / scale
    return o
def tris(objs=None):
    n = 0
    for o in (objs or bpy.context.scene.objects):
        if o.type == 'MESH': o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
    return n

def world(color=(1, 1, 1), strength=1.):
    nt = bpy.context.scene.world.node_tree; bg = next((n for n in nt.nodes if n.type == 'BACKGROUND'), None) or nt.nodes.new('ShaderNodeBackground')
    out = next((n for n in nt.nodes if n.type == 'OUTPUT_WORLD'), None) or nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], out.inputs[0])
    for l in list(bg.inputs[0].links): nt.links.remove(l)
    bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = strength
def lamp(kind, at, power=20, color=(1, .95, .85), size=.1, rot=(0, 0, 0), size_y=None, spot=None):
    """kind POINT / AREA / SPOT. Watts. Only used by bake_light and night previews; not exported."""
    l = bpy.data.lights.new('L', kind); l.energy = power; l.color = color
    if kind == 'AREA':
        l.size = size
        if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    else: l.shadow_soft_size = size
    if spot: l.spot_size = spot
    o = link(bpy.data.objects.new('L', l)); o.location = at; o.rotation_euler = rot; return o

def _bake(objs, samples):
    s = bpy.context.scene; s.cycles.samples = samples; s.cycles.use_denoising = False; s.cycles.max_bounces = 5; b = s.render.bake; b.target = 'VERTEX_COLORS'; b.use_pass_direct = True; b.use_pass_indirect = True; b.use_pass_color = False
    out = {}
    for o in objs: select([o]); bpy.ops.object.bake(type='DIFFUSE'); a = o.data.color_attributes[BAKE_ATTR]; d = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get('color', d); out[o.name] = d.reshape(-1, 4)[:, :3].copy()
    return out
def bake_light(objs, samples=48, lamps=True, sky=True, lamp_gain=1., smooth_iters=2):
    """Bake sky visibility (white world, bounces on) and lamp light into one vertex colour per object. All transforms must be applied. Metals should be metal=0 while baking is handled for you."""
    objs = [o for o in objs if o.type == 'MESH']; L = [o for o in bpy.context.scene.objects if o.type == 'LIGHT']; metals = []
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED': metals.append((n, n.inputs['Metallic'].default_value, n.inputs['Emission Strength'].default_value)); n.inputs['Metallic'].default_value = 0
    for o in objs:
        for a in list(o.data.color_attributes): o.data.color_attributes.remove(a)
        a = o.data.color_attributes.new(BAKE_ATTR, 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = a; o.data.color_attributes.render_color_index = 0
    one = {o.name: np.ones((len(o.data.vertices), 3), np.float32) for o in objs}; zero = {k: v * 0 for k, v in one.items()}
    for l in L: l.hide_render = True
    for n, me, e in metals: n.inputs['Emission Strength'].default_value = 0
    world((1, 1, 1), 1); S = _bake(objs, samples) if sky else one
    for l in L: l.hide_render = False
    for n, me, e in metals: n.inputs['Emission Strength'].default_value = e
    world((0, 0, 0), 0); P = _bake(objs, samples) if lamps else zero
    for n, me, e in metals: n.inputs['Metallic'].default_value = me
    for o in objs:
        me = o.data; sk = S[o.name].mean(1); lp = P[o.name] * lamp_gain
        ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
        for _ in range(smooth_iters):
            if not len(ed): break
            cnt = np.bincount(ed.ravel(), minlength=len(sk)).astype(np.float32); f = lambda x: (x + (np.bincount(ed[:, 0], x[ed[:, 1]], len(x)) + np.bincount(ed[:, 1], x[ed[:, 0]], len(x))) / np.maximum(cnt, 1)) / 2
            sk = f(sk); lp = np.stack([f(lp[:, k]) for k in range(3)], 1)
        c = np.concatenate([np.sqrt(np.clip(lp / 4, 0, 1)), np.clip(sk, 0, 1)[:, None]], 1).astype(np.float32); me.color_attributes[BAKE_ATTR].data.foreach_set('color', c.ravel()); me.update()

def export(id, objs=None):
    """Write blender/out/<id>.glb. Then run: tools/slot.sh node tools/asset.mjs <id>"""
    os.makedirs(OUT, exist_ok=True); objs = objs or [o for o in bpy.context.scene.objects if o.type in ('MESH', 'EMPTY')]; select(objs); p = f'{OUT}/{id}.glb'
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_animations=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_image_format='AUTO', export_extras=True)
    print(f'EXPORT {id}: {tris(objs)} tris, {os.path.getsize(p)/1e6:.2f} MB -> {p}'); return p

def preview(name, eye, target, env='day', lens=35, res=(720, 480), samples=24, sun=(50, 0, 140)):
    """Cycles still to blender/preview/<name>.png. Look at it with Read."""
    os.makedirs(PREV, exist_ok=True); s = bpy.context.scene; s.cycles.samples = samples; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = res; s.view_settings.view_transform = 'AgX'
    c = bpy.data.cameras.new('C'); c.lens = lens; o = link(bpy.data.objects.new('C', c)); o.location = eye; o.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); s.camera = o; su = None
    if env == 'day': world((.55, .7, 1), .9); su = lamp('SUN', (0, 0, 9), 4, (1, .93, .82), .01, tuple(math.radians(a) for a in sun))
    elif env == 'dusk': world((.35, .3, .5), .35); su = lamp('SUN', (0, 0, 9), 1.5, (1, .5, .25), .03, (math.radians(82), 0, math.radians(sun[2])))
    else: world((.02, .03, .06), .5)
    s.render.filepath = f'{PREV}/{name}.png'; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)
    if su: bpy.data.objects.remove(su)
    print('PREVIEW', s.render.filepath)
