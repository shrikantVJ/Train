"""Better distance models for the bogies agent's assets: drops tiny parts, then collapses. Reads blender/out/<id>.glb, writes blender/out/<id>_l1.glb and _l2.glb.
Run after tools/asset.mjs:  tools/slot.sh python3 blender/assets/bogie_lods.py <id> <tris1> <tris2>  then  node blender/assets/bogie_lods.mjs <id>"""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/lib'); from kit import *
def islands(bm):
    seen = set()
    for v in bm.verts:
        if v in seen: continue
        st, c = [v], []; seen.add(v)
        while st:
            x = st.pop(); c.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        yield c
def run(id, targets):
    for lvl, want in enumerate(targets, 1):
        reset(); bpy.ops.import_scene.gltf(filepath=f'{OUT}/{id}.glb'); ms = [o for o in bpy.context.scene.objects if o.type == 'MESH']; uniq = {}
        for o in ms: uniq.setdefault(o.data.name, []).append(o)
        full = tris(ms); cut = {1: .035, 2: .11}[lvl]
        for os_ in uniq.values():
            o = os_[0]; rest = os_[1:]; me = o.data
            if me.has_custom_normals: select([o]); bpy.ops.mesh.customdata_custom_splitnormals_clear()
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); dead = []
            for c in islands(bm):
                P = np.array([v.co[:] for v in c])
                if np.linalg.norm(P.max(0) - P.min(0)) < cut: dead += c
            bmesh.ops.delete(bm, geom=dead, context='VERTS'); bm.to_mesh(me); bm.free()
        now = tris(ms); r = min(1, want / now)
        for os_ in uniq.values():
            o = os_[0]
            for q in os_[1:]: q.data = o.data
            n = bpy.data.objects.new('tmp', o.data.copy()); link(n); mod(n, 'DECIMATE', ratio=r, use_collapse_triangulate=True); n = to_mesh(n); smooth_angle(n, 48); d = n.data; bpy.data.objects.remove(n)
            for q in os_: q.data = d
        col = [m for m in ms if not m.data.color_attributes]; assert not col, 'baked light lost'
        for d in {o.data for o in ms}: d.color_attributes.active_color_index = 0; d.color_attributes.render_color_index = 0
        print(id, 'lod', lvl, full, '->', now, '->', tris(ms)); export(f'{id}_l{lvl}')
run(sys.argv[1], [int(x) for x in sys.argv[2:4]])
