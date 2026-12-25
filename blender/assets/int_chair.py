"""int_chair: LHB air conditioned chair car, 78 reclining seats (3 left, 2 right, both halves face the middle), sealed wide windows with curtains, luggage racks. Owner: interior agent.
Run: tools/slot.sh python3 blender/assets/int_chair.py [--fast] [--nobake] ; then tools/slot.sh node blender/assets/int_lod.mjs int_chair
Parts, light and mesh building come from int_sleeper.py. z here is metres above the coach floor. Seat places must match src/world/interior/seats.ts (CHAIR)."""
import sys; sys.path[:0] = ['/home/user/work/khidki/blender/lib', '/home/user/work/khidki/blender/assets']
import int_sleeper as S
from int_sleeper import *
WW, WH, P, WZ = 1.40, .72, 1.84, .74 + .36; X0, ROWS, PITCH = -7.72, 16, 1.0; LEFT, RIGHT = (1.29, .81, .33), (-.81, -1.29)
S.WW, S.WH, S.P, S.WZ, S.HERO = WW, WH, P, WZ, (3, 4); S.bx = bx = lambda b: -8.28 + (b - 1) * P
def new(k, *a, **kw): m = mat(k, *a, **kw); m.use_backface_culling = True; S.MATS[k] = m; S.MID[k] = len(S.ML); S.ML.append(m); return k
SEAT = new('T_rexine__seat_blue', '#27476f', .5); BOL = new('T_rexine__seat_navy', '#18263f', .5); LINEN = new('T_fabric__headrest', '#cfcabb', .9); CURT = new('T_fabric__curtain', '#7d8fa3', .9); SHELL = new('plastic_grey', '#8d9192', .45); PU = new('T_rubber__armrest', '#23262a', .6); NET = new('net_black', '#16181a', .8); CARP = new('T_rubber__aisle', '#3c4046', .8); LEDR = new('EMIT_board', '#ff3a1c', .4, emit=(1, .16, .05), emit_strength=2.2)
S.CEILM = CEILM = new('T_laminate__ceiling', '#e2e0d8', .45)   # smooth panels, not the enamelled sheet of the sleeper
TILT = .20

def seat(hero, seed=0):
    """One place: cushion, back, wings, headrest with linen cover, back shell with net pocket. Faces +X, origin on the floor under the cushion."""
    n = seed * 1.7; sg = 2 if hero else 1
    def cush(v): x, y, z = v.T; t = np.clip(z / .05, 0, 1); e = np.clip(1 - (y / .225) ** 6, 0, 1) * np.clip(1 - (x / .235) ** 6, 0, 1); return np.stack([x, y, z + .014 * t * e - .012 * t * np.exp(-((x + .05) / .13) ** 2 - (y / .13) ** 2) + .003 * t * noise(x * 14 + n, y * 14, 0, 1.4) - .008 * t * np.exp(-((abs(y) - .165) / .010) ** 2) - .006 * t * np.exp(-((x - .13) / .010) ** 2)], 1)
    rbox((.47, .445, .105), (.01, 0, .412), SEAT, .026, sg, (7, 9, 1) if hero else (3, 3, 1), fn=cush)
    for y in (-.215, .215): rbox((.45, .030, .035), (.01, y, .378), BOL, .010, 1, (2, 1, 1))
    with at(-.215, 0, .43, (0, -TILT, 0)):
        def back(v): x, y, z = v.T; f = np.clip(x / .04, 0, 1); lum = .018 * np.exp(-((z + .16) / .12) ** 2) - .010 * np.exp(-((z - .10) / .12) ** 2); wing = .022 * np.clip((abs(y) - .15) / .07, 0, 1) ** 1.5; return np.stack([x + f * (lum + wing - .008 * np.exp(-((abs(y) - .145) / .009) ** 2) - .006 * np.exp(-((z - .02) / .009) ** 2) + .0025 * noise(y * 15 + n, z * 13, 1, 1.3)), y, z], 1)
        rbox((.085, .44, .66), (0, 0, .345), SEAT, .028, sg, (1, 9, 11) if hero else (1, 4, 4), fn=back)
        def headp(v): x, y, z = v.T; return np.stack([x + .016 * np.clip((abs(y) - .10) / .1, 0, 1) ** 1.4 * (x > 0), y, z], 1)
        rbox((.095, .40, .185), (.012, 0, .715), BOL, .034, sg, (1, 7, 3) if hero else (1, 3, 1), fn=headp)
        if hero:   # linen cover folded over the top with a hanging, slightly rumpled front
            u = np.linspace(-.5, .5, 15); prof = np.array([(-.0595, .61), (-.0600, .72), (-.054, .795), (-.02, .824), (.02, .822), (.052, .800), (.068, .75), (.072, .69), (.071, .63), (.074, .60)]); V = np.zeros((len(prof), len(u), 3)); V[..., 0] = prof[:, 0][:, None] + .017 * np.clip((abs(u[None]) - .26) / .24, 0, 1) ** 1.4 * (prof[:, 0] > .03)[:, None] + .0022 * np.sin(u[None] * 40 + n + prof[:, 1][:, None] * 30); V[..., 1] = u[None] * .345; V[..., 2] = prof[:, 1][:, None] + .003 * np.sin(u[None] * 11 + n); grid(V, LINEN, flip=True)
        else: rbox((.104, .33, .17), (.012, 0, .735), LINEN, .034, 1, (1, 2, 1))
        rbox((.020, .435, .66), (-.050, 0, .36), SHELL, .009, sg, (1, 2, 3)); rbox((.012, .40, .19), (-.044, 0, .715), SHELL, .005, 1)
        # recess frame for the tray, its latch, net pocket below
        if hero:
            for y in (-.203, .203): cbox((.005, .010, .30), (-.0615, y, .385), DRK, .001)
            rbox((.012, .034, .016), (-.066, 0, .545), DRK, .004); tubep([(-.064, -.19, .215), (-.069, 0, .211), (-.064, .19, .215)], .005, NET, 5)
            for k in range(13): y = -.18 + k * .03; tubep([(-.0635, y, .214), (-.074, y + .010, .13), (-.0635, y, .05)], .0009, NET, 3, cap=False)
            for z in (.06, .09, .12, .15, .18): tubep([(-.064, -.19, z), (-.074, 0, z - .004), (-.064, .19, z)], .0009, NET, 3, cap=False)
            grid(np.array([[(-.0632, y, z) for z in (.045, .13, .212)] for y in np.linspace(-.19, .19, 3)]), NET, flip=True)
def armrest(hero):
    rbox((.40, .052, .034), (-.02, 0, .652), PU, .014, 2 if hero else 1, (4, 1, 1)); rbox((.34, .020, .05), (-.03, 0, .615), ALU, .004, 1)
    for x in (-.17, .12): rbox((.036, .016, .22), (x, 0, .50), ALU, .004, 1)
    if hero: cyl_((.155, .0275, .632), .010, .006, ALU, 12, 'Y'); cbox((.022, .006, .010), (.10, .0275, .640), DRK, .001)
def group(ys, hero, seed):
    for k, y in enumerate(ys):
        with at(0, y, 0): seat(hero, seed * 3 + k)
    lo, hi = min(ys) - .24, max(ys) + .24; L = hi - lo; c = (lo + hi) / 2
    for y in np.linspace(lo, hi, len(ys) + 1):
        with at(0, y, 0): armrest(hero)
    rbox((.40, L - .05, .035), (-.01, c, .345), FRAME, .006, 1, (1, 4, 1))
    for y in (c - L * .30, c + L * .30):
        rbox((.060, .050, .33), (-.02, y, .17), FRAME, .010, 1, (1, 1, 2)); rbox((.44, .060, .022), (-.02, y, .012), ALU, .006, 1)
        if hero: [screw((dx, y, .023), (0, 0, 1), .007) for dx in (-.20, .16)]
    for y in np.linspace(lo + .05, hi - .05, 2): tubep(fillet([(-.21, y, .33), (-.32, y, .24), (-.36, y, .165)], .04, 3), .008, FRAME, 6)
    tubep([(-.36, lo + .05, .165), (-.36, hi - .05, .165)], .013, PU, 8 if hero else 5)

def curtain(x, sg, side, w, hero):
    """Pleated curtain gathered against one side of a window."""
    nu, nv = (57, 9) if hero else (9, 3); u = np.linspace(0, 1, nu); z = np.linspace(WZ - WH / 2 - .05, WZ + WH / 2 + .055, nv); V = np.zeros((nu, nv, 3)); V[..., 0] = (x + side * (WW / 2 + .045 - w * u))[:, None] + .006 * np.sin(z[None] * 9 + x); k = 7.0 if hero else 3.0
    V[..., 1] = sg * (S.W - .034 - .015 * np.sin((u + .035 * np.sin(u * 9 + x)) * k * 2 * math.pi)[:, None] * (1 - .3 * np.cos(z[None] * 5 + u[:, None] * 6 + x * 3))); V[..., 2] = z[None] - .008 * np.cos(u * k * 2 * math.pi)[:, None] * (z[None] < WZ); fl = (sg * side) > 0; grid(V, CURT, flip=fl); grid(V, CURT, flip=not fl)
SURR = [(0, -.060), (0, -.02), (.002, .004), (.010, .010), (.055, .010), (.066, .004), (.068, 0)]
def bay(b):
    hero = b in S.HERO; LOW[0] = not hero; X = bx(b)
    with at(X):
        for sg in (1, -1):
            holed(-P / 2, P / 2, .10, 1.98, WW + .02, WH + .02, .09, WZ, WALL, sg * S.W, sg, (0, .15, .4, .7, 1) if hero else (0, .3, 1))
            with at(0, 0, WZ):
                ringframe(WW, WH, .085, SURR, SHELL, 7 if hero else 3, sg * S.W, sg); ringframe(WW - .002, WH - .002, .084, [(.0, -.048), (-.018, -.050), (-.018, -.060), (.0, -.062)], RUB, 7 if hero else 3, sg * S.W, sg); rbox((WW - .03, .006, WH - .03), (0, sg * (S.W + .055), 0), GLS, .001)
            tubep([(-P / 2 + .10, sg * (S.W - .030), WZ + WH / 2 + .062), (P / 2 - .10, sg * (S.W - .030), WZ + WH / 2 + .062)], .007, ALU, 8 if hero else 5); [cyl_((x, sg * (S.W - .015), WZ + WH / 2 + .062), .012, .03, ALU, 10, 'Y') for x in (-P / 2 + .12, P / 2 - .12)]
            r = np.random.default_rng(b * 7 + sg); curtain(0, sg, 1, float(r.uniform(.15, .22)), hero); curtain(0, sg, -1, float(r.uniform(.14, .42 if not hero else .17)), hero)
            for x in (P / 2,): rbox((.018, .004, 1.88), (x, sg * (S.W - .002), 1.04), ALU, .0015, 1, (1, 1, 6))
            cbox((P, .003, .022), (0, sg * (S.W - .0015), 1.98), ALU, .001); rbox((P, .055, .115), (0, sg * (S.W - .028), .058), ALU, .010, 1, (6, 1, 1)); rbox((P, .030, .030), (0, sg * (S.W - .016), .60), SHELL, .008, 1, (6, 1, 1))
            if hero: [cbox((.10, .002, .006), (x, sg * (S.W - .0565), .06 + dz), DRK, .0004) for x in np.linspace(-.75, .75, 7) for dz in (-.018, 0, .018)]
            if b in (2, 5, 9): decal('emwin', (-.40, sg * (S.W - .004), WZ + WH / 2 + .14), .24, .055, (0, -sg, 0))
def rack(x0, x1, hero):
    """Aluminium front rail and bars on cast brackets, with a panel of reading lamps and air slots below."""
    n = max(2, int((x1 - x0) / .46)); xs = np.linspace(x0, x1, n + 1)
    for sg in (1, -1):
        rbox((x1 - x0, .040, .050), ((x0 + x1) / 2, sg * 1.03, 1.745), ALU, .012, 2 if hero else 1, (n, 1, 1)); [tubep([(x, sg * (1.10 + .058 * k), 1.742) for x in xs], .0078, RAIL, 8 if hero else 4, cap=False) for k in range(8)]
        for x in xs[::2]: rbox((.030, .52, .030), (x, sg * 1.285, 1.722), ALU, .008, 1, (1, 3, 1)); rbox((.030, .03, .13), (x, sg * (S.W - .02), 1.70), ALU, .008, 1)
        rbox((x1 - x0, .15, .022), ((x0 + x1) / 2, sg * (S.W - .10), 1.685), SHELL, .008, 1, (n, 1, 1))
def rows(i):
    x = X0 + i * PITCH; f = 1 if i < ROWS / 2 else -1; hero = i in (2, 3, 4); LOW[0] = not hero
    with at(x, 0, 0, (0, 0, 0 if f > 0 else math.pi)):
        for ys in (LEFT, RIGHT if i < ROWS - 1 else ()):
            if ys: group([y * f for y in ys], hero, i + (3 if ys is RIGHT else 0))
    n0 = i * 5
    for sg, k in ((1, 1), (-1, 5)):
        if sg < 0 and i == ROWS - 1: continue
        decal(f'n{n0 + k}', (x + f * .10, sg * 1.0085, 1.745), .052, .032, (0, -sg, 0), plate=.0008)
        for q in range(3 if sg > 0 else 2): y = sg * (S.W - .06 - .045 * q); cyl_((x + f * (.18 + .06 * q), y, 1.672), .015, .008, LED if (i * 3 + q) % 4 else WHT, 12 if hero else 6); lathe([(.016, -.005), (.021, -.004), (.022, .002)], (x + f * (.18 + .06 * q), y, 1.672), ALU, 14 if hero else 7)
        with at(x - f * .42, sg * (S.W - .001), .50): S.sockets((0, 0, 0), sg, hero) if hero else rbox((.12, .02, .07), (0, -sg * .01, 0), WHT, .004)
CUTS = dict(A=(-9.02, -5.52), M=(-5.52, -1.84), B=(-1.84, 9.02)); chunk = lambda x: 'A' if x < -5.5 else 'M' if x < -1.85 else 'B'
for b in range(1, 11): S.CUR = S.CH[chunk(bx(b))]; bay(b)
for i in range(ROWS): S.CUR = S.CH[chunk(X0 + i * PITCH)]; rows(i)
for c, (x0, x1) in CUTS.items():
    S.CUR = S.CH[c]; hero = c == 'M'; LOW[0] = not hero; S.shell_slice(x0, x1, hero); rack(x0, x1, hero); n = max(2, int((x1 - x0) / .5)); L = x1 - x0; xm = (x0 + x1) / 2
    grid(np.array([[(x, y, .0035) for y in np.linspace(-.52, .06, 4)] for x in np.linspace(x0, x1, n * 2 + 1)]), CARP); [rbox((L, .020, .006), (xm, y, .003), ALU, .002, 1, (n, 1, 1)) for y in (-.535, .075)]
    # ceiling: central air duct with slots, a continuous lamp on each side
    rbox((L, .42, .030), (xm, 0, S.CEIL - .020), CEILM, .010, 1, (n * 2, 4, 1)); [cbox((L / n - .10, .008, .004), (x0 + (k + .5) * L / n, y, S.CEIL - .037), DRK, .0006) for k in range(n) for y in (-.16, -.14, -.12, .12, .14, .16)]
    for y in (.36, -.36): rbox((L, .13, .026), (xm, y, S.CEIL - .016), CEILM, .008, 1, (n * 2, 1, 1)); [rbox((L / n - .05, .075, .012), (x0 + (k + .5) * L / n, y, S.CEIL - .033), LED, .004, 1, (2, 1, 1)) for k in range(n)]
    for k in range(n): [S.LIGHTS.append((x0 + (k + .5) * L / n, y, L / n - .05, 'X', .62)) for y in (.36, -.36)]
    for x in np.arange(math.ceil(x0 / P) * P, x1, P): S.ceiling_joint(float(x), hero)
for c, s in (('B', 1), ('A', -1)):
    S.CUR = S.CH[c]; LOW[0] = True
    with at(sx=s):
        S.shell_slice(9.02, S.XA, False); S.end_module()
        # saloon bulkhead with a glazed sliding door and the next-stop board
        for a, d in ((-S.W, -.62), (.16, S.W)): flat((9.02, a, .0), (0, d - a, 0), (0, 0, 2.33), 5, 10, WALL) if False else flat((9.02, d, .0), (0, a - d, 0), (0, 0, 2.33), 5, 10, WALL)
        flat((9.02, .16, 1.96), (0, -.78, 0), (0, 0, .37), 3, 2, WALL); [rbox((.05, .04, 1.96), (9.01, y, .98), ALU, .008, 1, (1, 1, 6)) for y in (-.62, .16)]; rbox((.05, .82, .05), (9.01, -.23, 1.97), ALU, .008, 1, (1, 4, 1))
        rbox((.03, .74, .16), (9.0, -.23, .10), ALU, .004); [rbox((.03, .05, 1.90), (9.0, y, .97), ALU, .006, 1, (1, 1, 6)) for y in (-.585, .125)]; rbox((.006, .66, 1.68), (9.0, -.23, 1.04), GLS, .001); tubep(fillet([(8.985, .06, .82), (8.94, .06, .82), (8.94, .06, 1.22), (8.985, .06, 1.22)], .02, 3), .010, RAIL, 8)
        rbox((.035, .62, .11), (8.995, -.23, 2.14), DRK, .006); [cbox((.004, .014, .044), (8.976, -.23 + (k - 9.5) * .027, 2.14), LEDR, .0004) for k in range(20) if (k * 7) % 5]
        decal('lug', (9.017, .62, 1.62), .30, .075, (-1, 0, 0)); decal('nosmoke', (9.017, -.98, 1.62), .30, .075, (-1, 0, 0)); decal('litter', (9.017, .62, 1.52), .30, .075, (-1, 0, 0))
    E = 'F' if s > 0 else 'R'
    for sg in (-1, 1):
        def local(): S.door_leaf(LHB['door_w'] - .04, 1.93)
        S.node(f"door_{E}_{'L' if sg > 0 else 'R'}", (s * (LHB['door_x'] + LHB['door_w'] / 2 - .02), sg * (S.W + .02), .012), local, dict(swing_axis='y', state='closed'), (0, 0, math.pi if s > 0 else 0))
# bags on the racks: none alike next to each other
r = np.random.default_rng(12)
for k, x in enumerate(np.arange(-8.4, 8.5, .62)):
    for sg in (1, -1):
        if r.random() < .30: continue
        x_ = float(x + r.uniform(-.1, .1)); S.CUR = S.CH[chunk(x_)]; LOW[0] = not (-5.5 < x_ < -1.8); y = sg * 1.29; t = r.random(); m = (BAG, BAG2, BAG3)[int(r.integers(3))]
        if t < .4: S.duffel((x_, y, 1.755), (0, 0, float(r.uniform(-.1, .1))), m, .5)
        elif t < .72: S.suitcase((x_ - .28, y, 1.862), (0, math.pi / 2, float(r.uniform(-.08, .08))))
        else: S.backpack((x_, y, 1.87), (0, sg * 1.4, 1.57), m)
S.build_nodes(); bpy.context.view_layer.update(); print('TRIS', tris(S.MESH), {k: tris([bpy.data.objects[f'static_{k}']]) for k in S.CH})
def stills(tag):
    preview(f'int_chair_{tag}seat', (-4.85, -1.27, FL + 1.17), (-3.85, -2.1, FL + 1.1), 'day', 22, (560, 900), 20, (58, 0, 150)); preview(f'int_chair_{tag}aisle', (-7.6, -.2, FL + 1.62), (0, -.25, FL + .95), 'day', 24, (960, 640), 20, (58, 0, 150))
if '--nobake' not in sys.argv:
    add_lights(1.); bake_light(S.MESH, samples=24 if FAST else 44, lamp_gain=.3, smooth_iters=2); repair(S.MESH); finish_bake(S.MESH)
    if '--prev' in sys.argv: stills('')
    for l in [o for o in bpy.context.scene.objects if o.type == 'LIGHT']: bpy.data.objects.remove(l)
elif '--prev' in sys.argv: add_lights(1.); stills('')
if '--nobake' not in sys.argv: export('int_chair')
