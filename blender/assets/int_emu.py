"""int_emu: suburban electric multiple unit, trailer second class: facing steel benches, luggage racks, open doorways, barred windows, poles and rods for the grab handles. Owner: interior agent.
Run: tools/slot.sh python3 blender/assets/int_emu.py [--fast] [--nobake] ; then tools/slot.sh node blender/assets/int_lod.mjs int_emu
Windows and doorways share a 1.2575 m grid (bays 2, 6, 10, 14 of 15 are doorways), so light and sound code can use one rule. Bench places must match src/world/interior/seats.ts (EMU). Grab handles are drawn by the app so that they can swing."""
import sys; sys.path[:0] = ['/home/user/work/khidki/blender/lib', '/home/user/work/khidki/blender/assets']
import int_sleeper as S
from int_sleeper import *
P, WW, WH, WZ, HW, CE = 1.2575, .94, .72, .78 + .36, 1.76, 2.30; DOORS = (2, 6, 10, 14); DH = 1.92; END = 10.12
S.P, S.WW, S.WH, S.WZ, S.W, S.CEIL, S.HERO, S.TRAVEL = P, WW, WH, WZ, HW, CE, (7, 8), WH + .02; S.bx = bx = lambda b: -8.8025 + (b - 1) * P
def new(k, *a, **kw): m = mat(k, *a, **kw); m.use_backface_culling = True; S.MATS[k] = m; S.MID[k] = len(S.ML); S.ML.append(m); return k
STEEL = new('T_steel_brushed__bench', '#b9bcbd', .34, 1.); YEL = new('T_painted_metal__yellow', '#c9a227', .45); PANEL = new('T_laminate__cream', '#cfcab6', .45); BLUEP = new('T_laminate__blue', '#5f7f98', .45); TREAD = new('T_steel_brushed__tread', '#8f9294', .5, .8)
S.WALL = PANEL; S.END_LAMPS.clear()
BENCH = [(-9.98, 1), (-8.21, -1)] + [q for c in (-5.03, 0, 5.03) for q in ((c - 1.85, 1), (c - .03, -1), (c + .03, 1), (c + 1.85, -1))] + [(8.21, 1), (9.98, -1)]

# seat section seen from the side, x from the back plane, z above the floor: rolled front edge, dished pan, curved back, rolled top
def section():
    pan = [(.455, .395), (.470, .410), (.474, .432), (.466, .452), (.448, .462)] + [(x, .462 - .016 * math.sin(math.pi * (x - .10) / .34) ** 1.2) for x in np.linspace(.42, .12, 7)] + [(.092, .468), (.070, .488), (.058, .52)]; back = [(.058 - .030 * t - .020 * math.sin(math.pi * t), .52 + .40 * t) for t in np.linspace(.12, 1, 7)]; return np.array(pan + back + [(.022, .945), (.010, .956), (-.004, .950), (-.008, .930)])
def bench(hero, seed):
    """Three pressed stainless places on a tube frame, against the wall at -y .. aisle at +y; back plane at x = 0, faces +x."""
    p = section(); L = 1.17
    if hero: q = np.array(fillet([(*a, 0) for a in p], .004, 1))[:, :2]; p = q if len(q) < 70 else p
    else: p = p[[0, 2, 4, 6, 8, 10, 11, 13, 15, 17, 19, 21, 23]] if len(p) > 23 else p[::2]
    ys = []; 
    for k in range(3): a = -L / 2 + k * .39; ys += [a + .002, a + .010, a + .022, a + .11, a + .195, a + .28, a + .368, a + .380, a + .388] if hero else [a + .002, a + .022, a + .195, a + .368, a + .388]
    ys = np.array(ys); rib = np.array([[min(abs(y - (-L / 2 + j * .39)) for j in range(4)) for y in ys]]); V = np.zeros((len(p), len(ys), 3)); lift = .010 * np.clip(1 - rib / .018, 0, 1); dish = -.007 * np.cos(np.clip((((ys + L / 2) % .39) / .39 - .5) * math.pi, -1.57, 1.57)); flatz = (p[:, 1] < .50) & (p[:, 0] > .1)
    V[..., 0] = p[:, 0][:, None] + np.where(flatz[:, None], 0, lift + dish * .8); V[..., 1] = ys[None]; V[..., 2] = p[:, 1][:, None] + np.where(flatz[:, None], lift + dish, 0); grid(V, STEEL, flip=False); lo = V.copy(); lo[..., 0] -= np.where(flatz[:, None], .0, .006); lo[..., 2] -= np.where(flatz[:, None], .006, 0); grid(lo, STEEL, flip=True)
    if hero:   # rows of drain holes in the pan and the back, as small dark discs
        for k in range(3):
            for i in range(7):
                for j in range(4): cyl_((.16 + .065 * j, -L / 2 + .06 + k * .39 + i * .045, .4475 - .004 * (j in (1, 2)) - .0066 * math.cos((i - 3) / 3.6)), .0052, .0012, DRK, 6)
                for j in range(3): z = .66 + .06 * j; x = .058 - .030 * (z - .52) / .40 - .020 * math.sin(math.pi * (z - .52) / .40) + .0010 - .0055 * math.cos((i - 3) / 3.6); cyl_((x, -L / 2 + .06 + k * .39 + i * .045, z), .0052, .0012, DRK, 6, 'X')
    for y in (-L / 2 + .16, L / 2 - .12):
        rbox((.42, .038, .030), (.24, y, .415), FRAME, .006, 1); rbox((.040, .040, .39), (.36, y, .20), FRAME, .006, 1, (1, 1, 3)); rbox((.040, .040, .39), (.09, y, .20), FRAME, .006, 1, (1, 1, 3)); rbox((.34, .034, .026), (.225, y, .10), FRAME, .005, 1)
        for x in (.36, .09): rbox((.085, .085, .008), (x, y, .004), FRAME, .002, 1); [screw((x + a, y + b_, .008), (0, 0, 1), .006) for a, b_ in ((.03, .03), (-.03, -.03))]
    tubep(fillet([(.36, L / 2 + .004, .40), (.36, L / 2 + .004, .66), (.045, L / 2 + .004, .66)], .05, 5 if hero else 3), .0125, RAIL, 10 if hero else 6)   # aisle arm rest
    tubep(fillet([(.02, L / 2 - .10, .93), (.02, L / 2 - .10, 1.03), (.02, L / 2 - .30, 1.03), (.02, L / 2 - .30, .93)], .03, 4), .011, RAIL, 8 if hero else 5)    # hand hold on the back
def screen(x, sg, hero):
    """Draught screen between the end bench and the doorway, with the floor to ceiling pole."""
    y0 = HW - 1.20; rbox((.022, 1.20, .52), (x, sg * (HW - .60), 1.235), PANEL, .006, 1, (1, 5, 3)); rbox((.026, 1.20, .92), (x, sg * (HW - .60), .50), BLUEP, .006, 1, (1, 5, 5)); [rbox((.034, 1.20, .024), (x, sg * (HW - .60), z), ALU, .005, 1, (1, 5, 1)) for z in (.05, .965, 1.50)]
    if hero: [screw((x + e * .0135, sg * (HW - .60 + d), z), (e, 0, 0), .0045) for e in (-1, 1) for d in np.linspace(-.55, .55, 6) for z in (.93, 1.0)]
    tubep([(x, sg * y0, 0), (x, sg * y0, CE)], .019, RAIL, 14 if hero else 8); S.flange((x, sg * y0, 0), seg=16 if hero else 8)
    with at(x, sg * y0, CE, (math.pi, 0, 0)): S.flange((0, 0, 0), seg=16 if hero else 8)
def rack(x0, x1, sg, hero):
    n = max(2, int((x1 - x0) / .45)); xs = np.linspace(x0, x1, n + 1); [tubep([(x, sg * (HW - .06 - .058 * k), 1.72 + .012 * (k == 6)) for x in xs], .010 if k == 6 else .006, RAIL, 8 if hero else 4, cap=False) for k in range(7)]
    for x in (x0 + .04, (x0 + x1) / 2, x1 - .04): tubep(fillet([(x, sg * HW, 1.56), (x, sg * (HW - .16), 1.66), (x, sg * (HW - .43), 1.712), (x, sg * (HW - .43), 1.76)], .03, 3), .009, RAIL, 8 if hero else 5); rbox((.05, .006, .08), (x, sg * (HW - .003), 1.56), RAIL, .002)
def doorway(b, sg, hero):
    """Open doorway: jambs, header with the runner, edges of the two leaves in their pockets, worn threshold, pole in the middle, rails."""
    w = P - .002
    flat((w / 2, sg * HW, DH) if sg > 0 else (-w / 2, sg * HW, DH), (-sg * w, 0, 0), (0, 0, 1.98 - DH), 4, 1, PANEL)
    for e in (-1, 1):
        rbox((.030, .11, DH), (e * (w / 2 - .013), sg * (HW + .035), DH / 2), ALU, .006, 1, (1, 1, 8)); rbox((.095, .030, DH - .03), (e * (w / 2 - .060), sg * (HW + .055), DH / 2), STEEL, .004, 1, (1, 1, 8)); rbox((.022, .034, DH - .06), (e * (w / 2 - .115), sg * (HW + .055), DH / 2), RUB, .008, 1, (1, 1, 8))
        x = e * (w / 2 + .09); tubep(fillet([(x, sg * HW, .70), (x, sg * (HW - .065), .70), (x, sg * (HW - .065), 1.70), (x, sg * HW, 1.70)], .035, 5 if hero else 3), .0145, RAIL, 10 if hero else 6); [cyl_((x, sg * (HW - .003), z), .028, .006, RAIL, 12, 'Y') for z in (.70, 1.70)]
    rbox((w, .12, .036), (0, sg * (HW + .035), DH + .014), ALU, .006, 1, (4, 1, 1)); rbox((w, .075, .085), (0, sg * (HW - .030), DH + .075), FRAME, .010, 1, (5, 1, 1))
    rbox((w - .02, .26, .010), (0, sg * (HW - .05), .004), TREAD, .003, 1, (6, 2, 1)); [cbox((w - .08, .011, .004), (0, sg * (HW - .16 + j * .034), .0105), RAIL, .001) for j in range(7)]; rbox((w - .02, .050, .012), (0, sg * (HW + .085), .005), YEL, .004, 1, (5, 1, 1))
    tubep([(0, sg * (HW - .30), 0), (0, sg * (HW - .30), CE)], .020, RAIL, 14 if hero else 8); S.flange((0, sg * (HW - .30), 0), seg=16 if hero else 8); decal('door', (0, sg * (HW - .070), DH + .078), .22, .058, (0, -sg, 0))
def bay(b):
    hero = b in S.HERO or b in (6, 9, 10); LOW[0] = not hero; X = bx(b)
    with at(X):
        for sg in (1, -1):
            if b in DOORS: doorway(b, sg, hero); continue
            holed(-P / 2, P / 2, .10, 1.98, WW + .02, WH + .02, .06, WZ, PANEL, sg * HW, sg, (0, .15, .5, 1) if hero else (0, .4, 1)); S.window(b, sg, hero)
            for z, h in ((.62, .028), (1.98, .022)): cbox((P, .003, h), (0, sg * (HW - .0015), z), ALU, .001)
            up = S.TRAVEL if (b * 3 + (sg > 0)) % 5 else .30
            with at(0, 0, WZ + up): S.metal_shutter(sg, hero) if up < .5 else rbox((WW - .034, .013, .036), (0, sg * (HW + .036), -WH / 2 + .018), ALU, .003)
            if b in (4, 8, 12): decal('alarm' if sg > 0 else 'litter', (0, sg * (HW - .003), 1.86 - .20 * 0), .20 if sg > 0 else .30, .10 if sg > 0 else .075, (0, -sg, 0))
            if b in (5, 11): decal('nosmoke', (0, sg * (HW - .003), 1.86), .34, .085, (0, -sg, 0))
            if b in (3, 9, 13):   # framed notice above the window: our own posters
                rbox((.46, .012, .19), (0, sg * (HW - .006), 1.60 + .0), ALU, .003, 1); decal('lug', (0, sg * (HW - .0125), 1.60), .43, .1075, (0, -sg, 0), plate=0) if False else None
        if b not in DOORS:
            with at(0, .30, CE - .006): S.tube_light(hero, .60)
            with at(0, -.30, CE - .006): S.tube_light(hero, .60)
            [S.LIGHTS.append((X, y, .60, 'X', .8)) for y in (.30, -.30)]
        else:
            with at(0, 0, CE - .006): S.tube_light(hero, .60)
            S.LIGHTS.append((X, 0, .60, 'X', .9))
    if b % 2 == 0:
        for k, y in enumerate((.88, -.88)): S.fan_at(b, k + 1, 0, y, (.16 if y > 0 else -.16, 0, 0), hero and b in S.HERO)
chunk = lambda x: 'A' if x < -1.95 else 'B' if x > 1.95 else 'M'
for b in range(1, 16): S.CUR = S.CH[chunk(bx(b))]; bay(b)
for i, (x, f) in enumerate(BENCH):
    S.CUR = S.CH[chunk(x)]; hero = abs(x) < 1.95; LOW[0] = not hero
    for sg in (1, -1):
        with at(x, sg * (HW - .005 - 1.17 / 2), 0, sx=f, sy=-sg): bench(hero, i)
    if i in (1, 10) or (2 <= i <= 9 and (i - 2) % 4 in (0, 3)):
        for sg in (1, -1): screen(x - f * .022, sg, hero)
for x0, x1 in [(-10.0, -8.24)] + [(c - 1.84, c + 1.84) for c in (-5.03, 0, 5.03)] + [(8.24, 10.0)]:
    S.CUR = S.CH[chunk((x0 + x1) / 2)]; hero = abs(x0 + x1) < 1; LOW[0] = not hero; [rack(x0, x1, sg, hero) for sg in (1, -1)]
for c, (x0, x1) in dict(A=(-END, -1.9), M=(-1.9, 1.9), B=(1.9, END)).items():
    S.CUR = S.CH[c]; hero = c == 'M'; LOW[0] = not hero; S.shell_slice(x0, x1, hero); n = int((x1 - x0) / .45); L = x1 - x0; xm = (x0 + x1) / 2
    for y in (.62, -.62):   # rods the grab handles hang from
        tubep([(x, y, 1.98) for x in np.linspace(x0, x1, n + 1)], .0135, RAIL, 10 if hero else 6, cap=False)
        for x in np.arange(x0 + .4, x1, .93): tubep([(x, y, 1.98), (x, y, CE)], .010, RAIL, 8 if hero else 5); cyl_((x, y, 1.98), .019, .034, RAIL, 10, 'X'); lathe([(.026, -.006), (.026, 0)], (x, y, CE - .004), RAIL, 10)
    for y in (.52, -.52): rbox((L, .055, .030), (xm, y, CE - .016), CEILM, .006, 1, (n, 1, 1))
    for x in np.arange(math.ceil((x0 + .01) / (P * 2)) * P * 2, x1, P * 2): S.ceiling_joint(float(x), hero)
for c, s in (('B', 1), ('A', -1)):   # end walls: panel, locked gangway door, extinguisher, notices
    S.CUR = S.CH[c]; LOW[0] = True
    with at(sx=s):
        flat((END, HW, 0), (0, -2 * HW, 0), (0, 0, CE + .02), 16, 11, PANEL); rbox((.03, .78, 1.92), (END - .012, 0, .96), BLUEP, .006, 1, (1, 4, 8)); [rbox((.05, .04, 1.96), (END - .02, y, .98), ALU, .006, 1, (1, 1, 6)) for y in (-.41, .41)]; rbox((.05, .86, .04), (END - .02, 0, 1.97), ALU, .006); rbox((.03, 2 * HW, .10), (END - .012, 0, .05), DADO, .004, 1, (1, 8, 1))
        decal('danger', (END - .032, 0, 1.45), .18, .09, (-1, 0, 0)); decal('litter', (END - .003, .95, 1.72), .34, .085, (-1, 0, 0)); decal('nosmoke', (END - .003, -.95, 1.72), .34, .085, (-1, 0, 0)); rbox((.012, .10, .03), (END - .034, .30, .98), RAIL, .004)
# what people leave on the racks
r = np.random.default_rng(5)
for x in (-9.3, -6.2, -5.5, -4.4, -3.8, -1.2, -.4, .7, 1.4, 3.9, 4.7, 5.6, 6.3, 9.1):
    for sg in (1, -1):
        if r.random() < .45: continue
        S.CUR = S.CH[chunk(x)]; LOW[0] = abs(x) > 1.9; t = r.random(); m = (BAG, BAG2, BAG3)[int(r.integers(3))]; y = sg * (HW - .24); S.duffel((x, y, 1.735), (0, 0, float(r.uniform(-.12, .12))), m, .42) if t < .5 else S.backpack((x, y, 1.845), (0, sg * 1.4, 1.57), m)
S.build_nodes(); bpy.context.view_layer.update(); print('TRIS', tris(S.MESH), {k: tris([bpy.data.objects[f'static_{k}']]) for k in S.CH})
def stills():
    preview('int_emu_seat', (-1.65, -1.52, FL + 1.15), (-.75, -2.25, FL + 1.05), 'day', 22, (560, 900), 20, (58, 0, 150)); preview('int_emu_aisle', (-4.2, .1, FL + 1.62), (3, -.35, FL + 1.0), 'day', 22, (960, 640), 20, (58, 0, 150))
if '--nobake' not in sys.argv:
    add_lights(1.); bake_light(S.MESH, samples=24 if FAST else 44, lamp_gain=.3, smooth_iters=2); repair(S.MESH); finish_bake(S.MESH, 11.)   # steel benches bake dark, so use the gain that a padded coach gets
    if '--prev' in sys.argv: stills()
    for l in [o for o in bpy.context.scene.objects if o.type == 'LIGHT']: bpy.data.objects.remove(l)
    export('int_emu')
elif '--prev' in sys.argv: add_lights(1.); stills()
