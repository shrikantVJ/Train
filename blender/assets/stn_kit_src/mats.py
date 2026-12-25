"""Material table for stn_kit: name -> (exported tint, colour used while baking, rough, metal). T_* names pick up the tiling sets at runtime."""
import os
from mb import *
W = '#ffffff'; D = os.path.dirname(os.path.abspath(__file__))
M = {
 'tile': ('T_platform_tile__floor', W, '#7f8078', .55, 0), 'granite': ('T_granite__coping', W, '#8a8781', .4, 0), 'granite_dk': ('T_granite__band', '#8a8580', '#4c4a48', .3, 0), 'tactile': ('T_tactile_yellow__strip', W, '#c99a1c', .6, 0),
 'conc': ('T_concrete__cast', W, '#8f8d80', .85, 0), 'conc_w': ('T_concrete_worn__face', '#e6e0d2', '#7d786a', .9, 0), 'plaster': ('T_plaster__cream', '#f0dfb4', '#d9c391', .8, 0), 'plaster_m': ('T_plaster__maroon', '#8c3a2c', '#6d2a20', .7, 0), 'brick': ('T_brick_red__wall', W, '#8a4a34', .9, 0),
 'yel': ('T_painted_metal__yellow', '#f2b200', '#e0a40c', .5, 0), 'blk': ('T_painted_metal__black', '#1c1c1d', '#1c1c1d', .45, 0), 'frame': ('T_painted_metal__frame', '#cfd3cf', '#c3c7c2', .45, 0), 'maroon': ('T_painted_metal__maroon', '#7a2a22', '#7a2a22', .45, 0), 'blue': ('T_painted_metal__blue', '#1f5d92', '#24577f', .45, 0), 'green': ('T_painted_metal__green', '#1e5a43', '#24523f', .45, 0), 'cream': ('T_painted_metal__cream', '#efe2bb', '#e0d2a8', .5, 0), 'white': ('T_painted_metal__white', '#eeeee8', '#dcdcd5', .45, 0), 'red': ('T_painted_metal__red', '#b3231c', '#a5241d', .45, 0),
 'sheet_t': ('T_painted_metal__roof_top', '#9fb2b8', '#8d9da2', .5, 0), 'sheet_u': ('T_painted_metal__roof_under', '#e4e7e2', '#d5d8d2', .5, 0), 'galv': ('T_painted_metal__galv', '#8f9698', '#83898b', .42, .35), 'ss': ('T_steel_brushed__ss', W, '#b9babc', .25, 1), 'cast': ('T_cast_iron_grime__cast', W, '#4a4945', .7, .6), 'alu': ('T_aluminium__trim', W, '#b5b7b8', .35, 1), 'rust': ('T_rust__old', W, '#6b4128', .9, .2),
 'wood': ('T_wood_planks__deck', W, '#8a6a48', .8, 0), 'timber': ('T_painted_metal__valance', '#efe2bb', '#e0d2a8', .6, 0), 'rubber': ('T_rubber__black', W, '#1d1d1d', .85, 0), 'cloth_r': ('T_fabric__red', '#a83a35', '#9b3631', .9, 0), 'cloth_b': ('T_fabric__blue', '#3a5f9c', '#38588c', .9, 0), 'cloth_k': ('T_fabric__khaki', '#8b8461', '#7e785a', .9, 0), 'cloth_w': ('T_fabric__white', '#e4dccb', '#d6cebd', .9, 0), 'vinyl_b': ('T_rexine__navy', '#29365c', '#29365c', .6, 0), 'vinyl_m': ('T_rexine__maroon', '#77242b', '#6b242a', .6, 0),
 'bolt': ('bolt_zinc', '#8d8f8e', '#8d8f8e', .38, .9), 'plastic_k': ('plastic_black', '#18191b', '#18191b', .42, 0), 'plastic_g': ('plastic_grey', '#8f9393', '#8f9393', .5, 0), 'plastic_w': ('plastic_white', '#dcdcd6', '#dcdcd6', .4, 0), 'plastic_r': ('plastic_teal_case', '#1d6d70', '#1d6d70', .3, 0), 'plastic_o': ('plastic_plum_case', '#5c2442', '#5c2442', .3, 0), 'chrome': ('chrome', '#c9ccce', '#c9ccce', .14, 1), 'brass': ('brass', '#b48a3c', '#b48a3c', .3, 1), 'rope': ('rope_jute', '#a98d5f', '#a98d5f', .95, 0), 'cable': ('cable_black', '#202124', '#202124', .6, 0), 'cable_o': ('cable_orange', '#a8461c', '#a8461c', .6, 0), 'cable_b': ('cable_grey', '#6f757b', '#6f757b', .6, 0), 'dark': ('dark_void', '#0b0c0d', '#0b0c0d', .9, 0), 'water': ('water_basin', '#54707a', '#54707a', .08, 0),
 'glass': ('GLASS_lift', '#bcd3d6', '#bcd3d6', .05, 0), 'lens': ('GLASS_lens', '#20262c', '#20262c', .04, 0), 'poly': ('polycarb_skylight', '#dfeceb', '#dfeceb', .35, 0),
 'sand': ('dry_sand','#a88a5c','#a88a5c',.95,0), 'sign_c': ('carton_board','#a07847','#a07847',.85,0), 'tape': ('parcel_tape','#c7a05c','#c7a05c',.25,0),
 'tube': ('EMIT_led_tube', '#eef2f2', '#eef2f2', .3, 0), 'warm': ('EMIT_lamp_warm', '#fff0d2', '#fff0d2', .3, 0), 'flood': ('EMIT_flood', '#f2f5f5', '#f2f5f5', .3, 0), 'ledr': ('EMIT_led_red', '#ff2a18', '#ff2a18', .4, 0), 'ledg': ('EMIT_led_green', '#28ff70', '#28ff70', .4, 0),
 'screen': ('screen_led', '#0a0b0c', '#0a0b0c', .22, 0), 'face_y': ('screen_board_yellow', '#f5b700', '#e8b010', .5, 0), 'face_b': ('screen_board_blue', '#0d3f86', '#0d3f86', .4, 0), 'face_w': ('screen_board_white', '#efefe8', '#efefe8', .45, 0), 'sign': ('sign_atlas', W, '#888888', .42, 0), 'sign_lit': ('EMIT_sign_atlas', W, '#888888', .35, 0) }
EM = {'tube': ((.93, .97, 1), 5.), 'warm': ((1, .8, .5), 5.), 'flood': ((1, .96, .88), 8.), 'ledr': ((1, .1, .05), 3.), 'ledg': ((.1, 1, .35), 3.)}
def lin(h): h = h.lstrip('#'); return tuple((int(h[k:k+2], 16) / 255) ** 2.2 for k in (0, 2, 4))
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def get(k):
    n, c, bk, r, mt = M[k]; m = bpy.data.materials.get(n)
    if m: return m
    al = {'glass': .25, 'lens': .5, 'poly': .72}.get(k, 1.); m = mat(n, bk, r, mt, alpha=al, coat=.5 if k in ('plastic_r', 'plastic_o') else 0); m['k'] = k
    if k in EM: b = bsdf(m); b.inputs['Emission Color'].default_value = (*EM[k][0], 1); b.inputs['Emission Strength'].default_value = EM[k][1]
    return m
def finish():
    """Swap bake colours for the exported tints and plug the sign atlas in."""
    img = bpy.data.images.load(D + '/signs.png')
    for m in bpy.data.materials:
        if 'k' not in m: continue
        k = m['k']; b = bsdf(m); b.inputs['Base Color'].default_value = (*lin(M[k][1]), 1); del m['k']
        if k in ('sign', 'sign_lit'):
            t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
            if k == 'sign_lit': m.node_tree.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.6
