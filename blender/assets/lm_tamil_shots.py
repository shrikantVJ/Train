"""Cycles look-dev for lm_tamil: --shots [names,comma] renders the standard views to blender/preview/lmt_*.png (add --backface to paint reversed faces red)."""
from lm_tamil_geo import *
VIEWS = dict(sri=('rajagopuram_srirangam', (-62, -118, 12), (0, 0, 35), 'day', 35), sri_c=('rajagopuram_srirangam', (-20, -42, 34), (-2, 0, 32), 'day', 40), mee=('meenakshi_gopuram', (-42, -80, 14), (0, 0, 26), 'day', 35), mee_c=('meenakshi_gopuram', (-14, -28, 24), (-1, 0, 23), 'day', 40),
  small=('gopuram_small', (-20, -38, 6), (0, 0, 13), 'day', 35), rock=('rockfort_trichy', (-120, -250, 60), (0, 0, 38), 'day', 35), rock_c=('rockfort_trichy', (-40, -125, 78), (8, -10, 56), 'day', 40), rock_n=('rockfort_trichy', (-230, 90, 40), (0, 0, 40), 'day', 35), temple=('temple_village', (-34, -58, 22), (0, -2, 4), 'day', 35), church=('church_village', (-26, -46, 9), (0, -4, 12), 'day', 32), mosque=('mosque_small', (-20, -36, 7), (0, -3, 8), 'day', 35))
def run(POS, a, res=(800, 600), samples=14):
    k = a.index('--shots'); pick = a[k + 1].split(',') if len(a) > k + 1 and not a[k + 1].startswith('--') else list(VIEWS); g = box('G', (4000, 4000, .1), (400, 0, -.06), mat('ground', (.30, .25, .18), .95))
    if '--backface' in a:
        for m in bpy.data.materials:
            nt = m.node_tree
            if not nt: continue
            o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); q = nt.nodes.new('ShaderNodeNewGeometry'); e = nt.nodes.new('ShaderNodeEmission'); r = nt.nodes.new('ShaderNodeMix'); r.data_type = 'RGBA'; r.inputs[6].default_value = (.2, .3, .6, 1); r.inputs[7].default_value = (1, 0, 0, 1); nt.links.new(q.outputs['Backfacing'], r.inputs[0]); nt.links.new(r.outputs[2], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); samples = 4
    for n in pick:
        id, e, t, env, lens = VIEWS[n]; x = POS[id]; preview(('lmtb_' if '--backface' in a else 'lmt_') + n, (e[0] + x, e[1], e[2]), (t[0] + x, t[1], t[2]), env=env, lens=lens, res=res, samples=samples, sun=(48, 0, -35))
    bpy.data.objects.remove(g)
