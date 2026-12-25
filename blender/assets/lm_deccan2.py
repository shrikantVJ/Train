"""Industrial half of lm_deccan: wind turbine, cement plant, sugar mill, thermal plant, dam, grain silos. Same frame rules; all layouts are typical, not surveyed."""
from lm_deccan_lib import *
import lm_deccan as A1
from lm_deccan import ladder, rail, deck, frame, gallery, stack, lampmast, shed, ctx_heap, rock, WARM, SOD, COOL

# ------------------------------------------------------------------ 5. wind turbine (80 m hub, 88 m rotor class)
def airfoil(n=26, th=.18, cam=.03):
    x = (1 - np.cos(np.linspace(0, PI, n // 2 + 1))) / 2; y = 5 * th * (.2969 * np.sqrt(x) - .126 * x - .3516 * x**2 + .2843 * x**3 - .1036 * x**4); c = cam * 4 * x * (1 - x); return np.r_[np.c_[x[::-1], (c + y)[::-1]], np.c_[x[1:-1], (c - y)[1:-1]]]
def wind_turbine(g):
    hub = 80.; b = B(5); w = g['gfrp']; R = lambda z: 2.1 - .95 * (z / hub) ** 1.1
    b.lathe([(4.4, -.6), (4.4, .05), (3.9, .12), (3.2, .30), (2.75, .34)], g['conc'], seg=40, crease=25); prof = [(R(z), z) for z in np.linspace(.34, hub - 1.7, 34)]; b.lathe(prof, w, seg=48)
    for z in (.34, 20.5, 41, 61, hub - 1.75): b.lathe([(R(z) + .0, z - .06), (R(z) + .035, z - .05), (R(z) + .035, z + .05), (R(z), z + .06)], w, seg=48)
    for i in range(36): a = TAU * i / 36; b.cyl(.035, .10, (math.cos(a) * 2.45, math.sin(a) * 2.45, .33), g['galv'], 6)
    b.lathe([(2.6, .34), (2.6, .40), (2.1, .41)], g['galv'], seg=40, crease=20)
    # door, steps, vents, number band
    with b.at(0, 0, 0): 
        yd = -R(2.4) + .03; b.bx(-.45, .45, yd - .10, yd + .15, 1.75, 3.85, w, .05); b.bx(-.36, .36, yd - .13, yd, 1.85, 3.75, g['steelw'], .03); b.tube([(.26, yd - .17, 2.7), (.26, yd - .17, 2.95)], .015, g['dark'], 5); [b.bx(-.26, .26, yd - .145, yd - .10, 2.05 + k * .06, 2.08 + k * .06, g['dark'], 0, 9) for k in range(7)]
        for k in range(8): b.bx(-.55, .55, yd - .55 - .28 * (8 - k) , yd - .25 - .28 * (8 - k), .1 + .2 * k + .0, .14 + .2 * k, g['galv'], 0, 9)
        b.bx(-.6, .6, yd - .55, yd + .1, 1.70, 1.75, g['galv'], 0); [b.tube([(s * .58, yd - 2.8, .1), (s * .58, yd - 2.8, 1.1), (s * .58, yd - .5, 2.8), (s * .58, yd - .1, 2.8)], .022, g['galv'], 6) for s in (-1, 1)]; b.lathe([(.10, 0), (.12, .05), (.08, .14), (0, .15)], g['tube'], (0, yd - .2, 4.05), 8); b.lamp('POINT', (0, yd - .7, 4.0), 220, COOL, .2)
    b.bx(6, 9.2, -2.2, .4, -.1, .15, g['conc'], .03); b.bx(6.2, 9.0, -2.0, .2, .15, 2.4, g['steelw'], .05); b.prism([(-2.2, 2.4), (.4, 2.4), (.4, 2.5), (-.9, 2.75), (-2.2, 2.5)], 6.0, 9.2, g['steelr'], 'X'); [b.bx(6.35 + k * .65, 6.9 + k * .65, -2.03, -2.0, .4, 2.2, g['steelw'], .02) for k in range(4)]; [b.bx(6.42 + k * .65, 6.83 + k * .65, -2.05, -2.02, .6 + j * .06, .63 + j * .06, g['dark'], 0, 9) for k in range(4) for j in range(8)]
    # nacelle: rotor faces -Y
    hz = hub
    secs = []; ys = [-2.6, -2.5, -1.6, 0, 3.5, 6.2, 7.4, 7.7]; sw = [1.35, 1.5, 1.75, 1.85, 1.85, 1.7, 1.45, 1.2]; st = [1.35, 1.5, 1.75, 1.95, 2.0, 1.85, 1.55, 1.3]; sb = [1.35, 1.5, 1.6, 1.7, 1.7, 1.5, 1.1, .8]
    for y, hw, tt, bb in zip(ys, sw, st, sb): t = np.linspace(0, TAU, 33); e = .45; cx, sx = np.cos(t), np.sin(t); secs.append(np.c_[np.sign(cx) * np.abs(cx) ** e * hw, np.full(33, y), np.where(sx > 0, np.abs(sx) ** e * tt, -np.abs(sx) ** e * bb)])
    P = np.stack(secs, 1); 
    with b.at(0, 0, hz):
        b.surf(P[:-1], w, 45, True, flip=True); b.add(P[:-1, -1], np.array([[0, i, i + 1] for i in range(1, 31)])[:, ::-1], w); b.add(P[:-1, 0], np.array([[0, i, i + 1] for i in range(1, 31)]), g['dark'])
        b.bx(-1.1, 1.1, 5.0, 7.2, 1.95, 2.5, w, .08); [b.bx(-1.0, 1.0, 7.18, 7.24, 2.02 + k * .09, 2.06 + k * .09, g['dark'], 0, 9) for k in range(5)]; [b.bx(s * 1.84 - .02, s * 1.84 + .02, 2.6, 4.6, -.6 + k * .12, -.54 + k * .12, g['dark'], 0, 9) for s in (-1, 1) for k in range(9)]
        rail(b, g['galv'], [(-1.4, 1.0), (1.4, 1.0), (1.4, 4.6), (-1.4, 4.6)], 1.95, .9, True); b.tube([(-.6, 6.4, 2.5), (-.6, 6.4, 3.7), (.6, 6.4, 3.7), (.6, 6.4, 2.5)], .03, g['galv'], 6); b.lathe([(.10, 3.7), (.10, 3.9), (0, 3.95)], g['galv'], (-.6, 6.4, 0), 8); b.lathe([(0, 2.4), (.14, 2.42), (.16, 2.7), (.08, 2.85), (0, 2.86)], g['redl'], (0, 3, 0), 10); b.lamp('POINT', (0, 3, 3.4), 500, (1, .06, .03), .2)
        for s in (-1, 1): b.bx(s * 1.86 - .012, s * 1.86 + .012, -.2, 5.8, .55, .78, g['steelb'], 0)
    b.lathe([(1.15, hub - 1.9), (1.45, hub - 1.8), (1.45, hub - 1.5)], g['galv'], seg=32, crease=20)
    tower = b.build('wind_turbine_mesh'); 
    c = B(6); tilt = 0
    # hub + spinner; axis = -Y is toward the wind. The empty is turned so its local X is the shaft.
    c.lathe([(1.35, -.2), (1.62, .25), (1.66, 1.2), (1.5, 2.0), (1.15, 2.7), (.62, 3.2), (.2, 3.42), (0, 3.45)], w, seg=36, crease=50); 
    for k in range(3):
        bl = []; Lb = 42.5; st_ = [(0, 1.0, 1, 0), (.02, 1.0, 1, 0), (.05, 1.12, .8, 16), (.09, 1.7, .5, 15), (.14, 2.35, .34, 13), (.20, 2.75, .27, 11), (.28, 2.6, .23, 8.5), (.38, 2.25, .21, 6), (.5, 1.85, .19, 4), (.62, 1.5, .18, 2.5), (.74, 1.2, .17, 1.4), (.85, .92, .16, .6), (.93, .68, .15, .2), (.975, .42, .15, 0), (.995, .18, .15, 0), (1, .04, .15, 0)]
        for j, (u, ch, th, tw) in enumerate(st_):
            n = 26; af = airfoil(n, max(th, .12) if th < .9 else .5, .03 if th < .6 else 0); 
            circ = np.c_[.5 + .5 * np.cos(np.linspace(0, TAU, n + 1)[:-1]), .5 * np.sin(np.linspace(0, TAU, n + 1)[:-1])]; mixc = np.clip((th - .34) / .66, 0, 1) ** .7; af = af[:n]; s_ = (af * [1, 1]) * (1 - mixc) + circ * mixc; p = (s_ - [.30 + .2 * mixc, 0]) * ch; a = math.radians(tw + 3); q = np.c_[p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a), p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a)]; bl.append(np.c_[q[:, 0], np.full(n, 1.3 + u * Lb), 1.0 + q[:, 1] + 1.1 * u ** 2.2])
        P = np.stack(bl, 1)
        with c.at(rz=TAU * k / 3 + .35):
            m2 = [i for i, s_ in enumerate(st_) if s_[0] <= .74]; e = len(m2); c.surf(P[:, :e], w, 60, True, flip=True); c.surf(P[:, e - 1:e + 1], g['gfrpr'], 60, True, flip=True); c.surf(P[:, e:e + 2], w, 60, True, flip=True); c.surf(P[:, e + 1:], g['gfrpr'], 60, True, flip=True); 
            c_ = c.at(0, 1.3, 1.0, rx=-PI / 2); c_.__enter__(); c.lathe([(.62, -.1), (.66, .0), (.66, .22), (.54, .26)], g['galv'], seg=28, crease=20); c_.__exit__(None, None, None)
    # check outward orientation of blade skin
    rot = c.build('rotor_mesh')
    e = node('wind_turbine'); tower.parent = e; r = node('rotor', (0, -2.75, hub), e); r.rotation_euler = (0, 0, -PI / 2)
    # lathe axis Z -> local X ; blades built in XY plane (perpendicular to Z)
    rot.data.transform(Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))); rot.parent = r; bpy.context.view_layer.update(); kit_wind(tower, rot, b.lamps); print('PART wind_turbine', b.tris(), '+', c.tris(), flush=True)
def kit_wind(tower, rot, lamps):
    if NOBAKE: return finish.extra(tower, 'wind_turbine', lamps)
    s = SAMPLES; bake_part(tower, lamps, s); rot.parent, p = None, rot.parent; rot.matrix_world = Matrix.Identity(4); bake_part(rot, [], s, ground=False); rot.parent = p; rot.matrix_parent_inverse = Matrix.Identity(4); rot.matrix_basis = Matrix.Identity(4)
NOBAKE = False; SAMPLES = 24

# ------------------------------------------------------------------ 6. cement plant
def cyclone(b, m, x, y, z, r, h):
    b.lathe([(r * .28, z), (r * .30, z + h * .12), (r * .95, z + h * .58), (r, z + h * .60), (r, z + h * .93), (r * .92, z + h * .96), (r * .45, z + h * .98), (r * .45, z + h * 1.12)], m, (x, y, 0), 24, 30); [b.lathe([(r * 1.0, z + h * q), (r * 1.05, z + h * q + .03), (r * 1.05, z + h * q + .22), (r, z + h * q + .25)], m, (x, y, 0), 24, 20) for q in (.60, .76, .90)]; b.bx(x - r * 1.9, x - r * .2, y - r * .95, y - r * .35, z + h * .66, z + h * .90, m, .04)
def cement_plant(g):
    b = B(6); st, du, sh = g['steel'], g['dust'], g['sheet']
    # preheater tower
    with b.at(-10, 6, 0):
        zs = [14, 27, 39, 51, 63, 74, 84]; frame(b, g['conc'], -9, 9, -8, 8, zs[:2], 2, 2, 1.1, False); frame(b, st, -9, 9, -8, 8, zs, 2, 2, .55, True)
        for z in zs: deck(b, g['galv'], g['steely'], -9.6, 9.6, -8.6, 8.6, z + .1, .18)
        for k, z in enumerate(zs[1:-1]):
            s = 1 if k % 2 else -1; cyclone(b, du, s * 3.8, -1.5, z + 1.2, 3.1, 10.6); 
            if k < 4: b.tube([(s * 3.8, -1.5, z + 13), (s * 3.8, -1.5, z + 14.6), (-s * 1.0, -1.5, z + 14.8), (-s * 1.6, -1.5, z + 19)], 1.15, du, 14); b.tube([(s * 3.8, -1.5, z + 1.5), (s * 3.0, 1, z - 2.4), (0, 3.2, z - 5)], .42, du, 10)
        b.tube([(5, 6, 86), (5, 9.5, 88), (5, 12, 84), (5, 13, 40), (5, 14, 8)], 1.5, du, 16); [b.lathe([(1.5, z), (1.72, z + .05), (1.72, z + .4), (1.5, z + .45)], du, (5, 12.6, 0), 16, 20) for z in (30, 45, 60, 75)]; b.lathe([(2.3, 14), (2.3, 26), (1.2, 29)], du, (-1, 3.6, 0), 20, 30)
        for k in range(7):  # stair flights
            z0 = ([0] + zs)[k]; z1 = zs[k]; x0, x1 = (-8, 7) if k % 2 == 0 else (7, -8); b.beam((x0, -9.6, z0), (x1, -9.6, z1), .9, .12, g['galv']); [b.tube([(x0, -9.6 + s, z0 + 1), (x1, -9.6 + s, z1 + 1)], .035, g['steely'], 4) for s in (-.45, .45)]
            for x in (-7, 0, 7): b.tubelight((x, -8.4, z1 - .7), g['tube'], g['steelw'], 1.4, 'X', 900); b.lamp('POINT', (x * .7, 0, z1 - 1.5), 1600, SOD if k % 2 else COOL, .4)
        b.lathe([(.18, 84), (.12, 94)], g['steelr'], (-8, -7, 0), 8); b.lathe([(0, 94), (.25, 94.05), (.25, 94.5), (0, 94.7)], g['redl'], (-8, -7, 0), 8)
    # kiln on three piers, with girth gear, tyres and burner hood
    a, c = np.array([4., 4, 14.5]), np.array([72., 4, 11.2]); d = (c - a) / np.linalg.norm(c - a); L = np.linalg.norm(c - a); q = Vector(d).to_track_quat('Z', 'Y').to_euler()
    with b.at(*a, rz=q.z, rx=q.x, ry=q.y):
        b.lathe([(2.3, 0), (2.3, 6)] + [(2.25, z) for z in np.linspace(6, L, 14)], g['rust'], seg=36); [b.lathe([(2.25, z - .7), (2.75, z - .68), (2.75, z + .68), (2.25, z + .7)], st, seg=36, crease=20) for z in (10, 34, 58)]; b.lathe([(2.3, 39), (3.0, 39.05), (3.0, 39.9), (2.3, 40)], g['steelr'], seg=72, crease=20, flute=lambda t: 1 + .012 * math.copysign(1, math.sin(36 * t))); [b.lathe([(2.25, z), (2.32, z + .02), (2.32, z + .18), (2.25, z + .2)], g['rust'], seg=36, crease=20) for z in np.arange(3, 66, 4.2)]
    for s_ in (10, 34, 58):
        p = a + d * s_; b.bx(p[0] - 2.6, p[0] + 2.6, .4, 7.6, 0, p[2] - 4.0, g['conc'], .15, 5); b.bx(p[0] - 3.1, p[0] + 3.1, 0, 8, p[2] - 4.0, p[2] - 3.4, g['conc'], .08); [b.box((1.6, .9, 1.1), (p[0], 4 + sy * 2.2, p[2] - 2.7), g['steelb'], .06) for sy in (-1, 1)]
        for sy in (-1, 1): cc = b.at(p[0] - .7, 4 + sy * 1.75, p[2] - 2.35, ry=PI / 2); cc.__enter__(); b.lathe([(0, 0), (.62, 0), (.62, 1.4), (0, 1.4)], st, seg=18); cc.__exit__(None, None, None)
        rail(b, g['steely'], [(p[0] - 3, .1), (p[0] + 3, .1)], p[2] - 3.4); b.lamp('POINT', (p[0], -1, p[2] - .5), 1800, SOD, .3)
    b.bx(70, 82, -3, 11, 0, 15.5, sh, .05); b.prism([(-3.6, 15.4), (4, 18), (11.6, 15.4), (11.6, 15.2), (4, 17.8), (-3.6, 15.2)], 69.5, 82.5, g['sheetb'], 'X', 5)
    for i in range(4):
        with b.at(76, -3, 0): b.window(-4.2 + i * 2.8, 9.5, 2.2, 2.2, -.03, g['dark'], g['win'], 3, 2)
    # clinker dome, silos with corrugation bands and head house
    with b.at(98, 6, 0): b.lathe([(15, 0), (15, 5), (15.4, 5.1), (15.4, 5.6), (15, 5.7), (14.2, 9.5), (12, 13.5), (8.8, 16.6), (5, 18.6), (2.2, 19.3)], du, seg=56, crease=30); [b.tube([(math.cos(t) * r_, math.sin(t) * r_, z) for r_, z in ((15.05, 5.7), (14.3, 9.6), (12.1, 13.6), (8.9, 16.7), (5.05, 18.7), (2.2, 19.4))], .12, st, 5, False) for t in np.linspace(0, TAU, 25)[:-1]]; b.lathe([(2.4, 19), (2.4, 22), (2.8, 22.1), (0, 23)], sh, seg=20, crease=20)
    for i in range(4):
        x = 46 + i * 15; r = 6.8
        with b.at(x, 34, 0): b.lathe([(r, 0), (r, 42), (r + .25, 42.1), (r + .25, 43), (r - .2, 43.1), (0, 44)], g['conc'], seg=44, crease=25); [b.lathe([(r, z), (r + .03, z + .03), (r, z + .06)], g['concw'], seg=44, crease=60) for z in np.arange(3, 42, 3)]; rail(b, g['steely'], [(math.cos(t) * 6.7, math.sin(t) * 6.7) for t in np.linspace(0, TAU, 20)[:-1]], 43.2, closed=True, step=3)
        for ox in (-3, 3): b.lathe([(.0, 0), (.22, .02), (.22, .3), (0, .35)], g['sod'], (x + ox, 34 - 6.9, 41.2), 8); b.lamp('POINT', (x + ox, 34 - 8.2, 40.8), 2200, SOD, .3)
    ladder(b, g['galv'], 46, 34 - 7.05, 0, 42.5); b.bx(40, 98, 32.5, 35.5, 44, 48, sh, .03, 6); b.prism([(32.2, 48), (34, 49), (35.8, 48)], 39.6, 98.4, g['sheetb'], 'X', 5); [b.bx(41 + k * 3.6, 43.4 + k * 3.6, 32.44, 32.5, 45.6, 46.8, g['winc'], 0) for k in range(16)]
    b.bx(38, 46, 38, 48, 0, 26, sh, .04, 6); shed(b, g, 50, 92, 44, 58, 9, 3, sh, g['sheetb'], False, 7)
    # raw mill, bag house with hoppers, stack
    b.bx(-34, -22, 12, 26, 0, 30, sh, .05, 6); b.prism([(11.4, 30), (19, 32.6), (26.6, 30)], -34.6, -21.4, g['sheetb'], 'X', 5); [b.bx(-32.5 + k * 3.6, -30.2 + k * 3.6, 11.94, 12, z, z + 1.6, g['win'] if (k + z) % 2 else g['winc'], 0) for k in range(3) for z in (8, 15, 22)]
    with b.at(-14, 30, 0):
        frame(b, st, -9, 9, -5, 5, [7], 3, 1, .4); b.bx(-9.4, 9.4, -5.4, 5.4, 11, 20, du, .08, 5); [b.add([(x - 3, -5, 11), (x + 3, -5, 11), (x + 3, 5, 11), (x - 3, 5, 11), (x - .5, -.5, 6.6), (x + .5, -.5, 6.6), (x + .5, .5, 6.6), (x - .5, .5, 6.6)], [[4, 5, 1, 0], [5, 6, 2, 1], [6, 7, 3, 2], [7, 4, 0, 3]], du) for x in (-6, 0, 6)]; [b.bx(x - .15, x + .15, -5.7, -5.3, 11, 20, st, 0) for x in np.linspace(-9, 9, 10)]; deck(b, g['galv'], g['steely'], -9.8, 9.8, -5.8, 5.8, 20.2); [b.cyl(.5, 1.2, (x, 0, 20.3), st, 12) for x in np.linspace(-7, 7, 6)]
    stack(b, 88, 3.2, 2.0, g['conc'], g['gfrpr'], 5, 6, 34, 40, 2, g); b.tube([(-4.6, 30, 16), (1, 32, 16), (3.6, 33.4, 16)], 1.3, du, 14)
    gallery(b, sh, st, (-70, -12, 1.5), (-30, 12, 27), 2.8, 2.6, 4, g['winc']); gallery(b, sh, st, (84, 10, 3), (97, 6, 20), 2.6, 2.4, 0, None); gallery(b, sh, st, (112, 14, 2), (94, 33, 45), 2.6, 2.4, 3, g['winc']); ctx_heap(b, g['grav'], -80, -16, 17, 11, 3, 1.5); ctx_heap(b, g['grav'], -52, -22, 12, 7.5, 4, 1.3); ctx_heap(b, g['coal'], -58, 26, 13, 6, 5, 1.5)
    shed(b, g, -34, 34, -26, -12, 8, 3, g['asb'], g['asb'], True, 11); b.bx(20, 34, 14, 24, 0, 11, g['cream'], .05, 5); b.bx(19.6, 34.4, 13.6, 24.4, 11, 11.4, g['conc'], .03)
    for z in (1.6, 5.2, 8.4):
        with b.at(27, 14, 0): [b.window(x, z, 1.9, 1.5, -.02, g['steelw'], g['winc'], 3, 2, sill=g['conc']) for x in (-5.2, -2.6, 0, 2.6, 5.2)]
    for x, y in ((-44, -8), (-14, -8), (12, -8), (40, -8), (62, -8), (90, -14), (34, 30)): lampmast(b, g, x, y, 12)
    b.bx(-104, 118, -34.2, -34, -.2, 2.2, g['concw'], 0, 12); [b.bx(x - .2, x + .2, -34.35, -33.9, -.2, 2.4, g['conc'], .02) for x in np.arange(-104, 119, 6)]
    finish(b, 'cement_plant')

# ------------------------------------------------------------------ 7. sugar mill
def sugar_mill(g):
    b = B(7); st, sh, ab = g['steel'], g['sheet'], g['asb']; shed(b, g, -48, 22, -10, 14, 15, 5.5, ab, ab, True, 12); shed(b, g, -48, 10, 14, 32, 12, 4.4, sh, g['sheetb'], True, 9, False); shed(b, g, 26, 74, -8, 14, 10, 4, ab, g['asb'], True, 8)
    # boiler house with drum, ducts, ESP
    with b.at(34, 32, 0):
        frame(b, st, -11, 11, -9, 9, [8, 15, 22, 29], 3, 2, .5); b.bx(-8.5, 8.5, -6.5, 6.5, 3, 27, g['rust'], .08, 4); [b.bx(-8.8, 8.8, -6.8, 6.8, z, z + .3, st, 0, 6) for z in np.arange(5, 27, 2.6)]; b.prism([(-9.8, 30), (0, 33), (9.8, 30), (9.8, 29.8), (0, 32.8), (-9.8, 29.8)], -11.6, 11.6, sh, 'X', 5)
        for z in (8, 15, 22): deck(b, g['galv'], g['steely'], -11.6, 11.6, -9.6, 9.6, z + .1); [b.lamp('POINT', (x, -8, z + 4), 1500, SOD, .3) for x in (-6, 6)]; [b.box((.3, .3, .2), (x, -9.4, z + 4.4), g['sod'], .03, div=99) for x in (-6, 0, 6)]
        cc = b.at(-10, 0, 28.2, ry=PI / 2); cc.__enter__(); b.lathe([(0, 0), (.9, .15), (1.2, .6), (1.2, 19.4), (.9, 19.85), (0, 20)], g['galv'], seg=20, crease=30); cc.__exit__(None, None, None)
        b.tube([(11, 0, 20), (16, 0, 20), (16, 0, 10), (20, 0, 9)], 1.4, g['rust'], 14)
    with b.at(60, 32, 0): frame(b, st, -7, 7, -5, 5, [6], 2, 1, .4); b.bx(-7.4, 7.4, -5.4, 5.4, 9.5, 19, g['steelw'], .08, 5); [b.add([(x - 3.5, -5, 9.5), (x + 3.5, -5, 9.5), (x + 3.5, 5, 9.5), (x - 3.5, 5, 9.5), (x - .5, -.5, 5.4), (x + .5, -.5, 5.4), (x + .5, .5, 5.4), (x - .5, .5, 5.4)], [[4, 5, 1, 0], [5, 6, 2, 1], [6, 7, 3, 2], [7, 4, 0, 3]], st) for x in (-3.6, 3.6)]; [b.bx(x - .12, x + .12, -5.65, -5.3, 9.5, 19, st, 0) for x in np.linspace(-7, 7, 8)]; deck(b, g['galv'], g['steely'], -7.8, 7.8, -5.8, 5.8, 19.2)
    stack(b, 62, 2.9, 1.7, g['conc'], g['gfrpr'], 4, 74, 34, 36, 2, g); stack(b, 40, 1.9, 1.2, g['brick'], None, 0, -56, 30, 28, 1, g, False); b.lathe([(1.35, 38), (1.75, 38.6), (1.75, 39.4), (1.5, 39.5), (1.5, 40.6)], g['brick'], (-56, 30, 0), 28, 20)
    # evaporator and vacuum pans standing over the roof, crystallisers
    for i in range(5): x = -8 + i * 5.2; b.lathe([(1.7, 12), (1.7, 22), (1.2, 23.4), (.5, 24), (.5, 25.4), (0, 25.5)], g['galv'], (x, 24, 0), 20, 30); [b.lathe([(1.7, z), (1.8, z + .03), (1.8, z + .18), (1.7, z + .2)], g['galv'], (x, 24, 0), 20, 20) for z in (17, 19, 21.4)]; b.tube([(x, 24, 25.3), (x, 24, 26.4), (x + 2.6, 24, 26.4)], .4, g['galv'], 10)
    b.tube([(-8, 26.5, 26.4), (16, 26.5, 26.4), (22, 28, 24), (24, 30, 22)], .5, g['galv'], 10)
    # molasses tanks with stairs, ethanol columns
    for i, (x, y) in enumerate(((-66, 4), (-66, 21), (-82, 12))): r = 6.8; b.lathe([(r + .3, 0), (r + .3, .3), (r, .3), (r, 11), (r + .12, 11.02), (r + .12, 11.2), (r, 11.25), (0, 13)], g['steelw'] if i else g['steelr'], (x, y, 0), 48, 20); [b.lathe([(r, z), (r + .02, z + .02), (r, z + .05)], g['steelw'] if i else g['steelr'], (x, y, 0), 48, 60) for z in (2.5, 5, 7.5)]; rail(b, g['steely'], [(x + math.cos(t) * (r - .1), y + math.sin(t) * (r - .1)) for t in np.linspace(0, TAU, 20)[:-1]], 11.2, closed=True, step=3); [b.box((.9, .5, .05), (x + math.cos(t) * (r + .5), y + math.sin(t) * (r + .5), .4 + 10.6 * k / 40), g['galv'], 0, rz=t, div=99) for k in range(41) for t in [-2.6 + 1.7 * k / 40]]; b.tube([(x + math.cos(t) * (r + .95), y + math.sin(t) * (r + .95), 1.4 + 10.6 * k / 20) for k in range(21) for t in [-2.6 + 1.7 * k / 20]], .03, g['steely'], 4)
    with b.at(-84, 34, 0):
        frame(b, st, -6, 6, -4, 4, [6, 12, 18, 24], 2, 1, .3); [deck(b, g['galv'], g['steely'], -6.4, 6.4, -4.4, 4.4, z + .1) for z in (6, 12, 18, 24)]
        for x, r, h in ((-4, .9, 32), (-1.4, 1.1, 36), (1.6, .8, 30), (4.2, 1.0, 34)): b.lathe([(r, .5), (r, h), (r * .6, h + .7), (0, h + .9)], g['galv'], (x, 0, 0), 20, 40); [b.lathe([(r, z), (r + .06, z + .02), (r + .06, z + .14), (r, z + .16)], g['galv'], (x, 0, 0), 20, 20) for z in np.arange(3, h, 3)]; b.tube([(x, 0, h + .8), (x, 0, h + 1.6), (x + 1.2, 0, h + 1.6), (x + 1.2, 1.4, 2)], .16, g['galv'], 8)
        b.lamp('POINT', (0, -5.5, 14), 3000, COOL, .4); b.lamp('POINT', (0, -5.5, 26), 3000, COOL, .4)
    # cane yard: gantry crane, feeder carrier, trucks' piles, bagasse heap with stacker
    for x in (28, 46): [b.beam((x, y0, 0), (x, y1, 13), .4, .4, g['steely']) for y0, y1 in ((-42, -40), (-38, -40), (-16, -18), (-20, -18))]; b.beam((x, -43, 13), (x, -15, 13), .5, 1.0, g['steely']); [b.beam((x, -41 + k * 2.2, 12.6), (x, -39.9 + k * 2.2, 13.5), .1, .1, st) for k in range(11)]
    for y in (-40, -18): b.beam((26, y, 13.8), (48, y, 13.8), .5, .9, g['steely'])
    b.beam((37, -42, 14.6), (37, -16, 14.6), .9, 1.3, g['steely']); b.box((2.6, 3, 1.6), (37, -30, 15.6), g['steelb'], .08); b.tube([(37, -30, 14.8), (37, -30, 8.4)], .04, g['dark'], 5); [b.beam((37 + s * .2, -30, 8.4), (37 + s * 1.3, -30, 6.2), .2, .7, g['steely']) for s in (-1, 1)]
    r = np.random.RandomState(1); cane = mat('CANE_stalks', '#8a7f4c', .9)
    for i in range(420): x, y = 37 + r.normal() * 4.6, -30 + r.normal() * 4; z = max(.1, 2.6 - .10 * ((x - 37) ** 2 + (y + 30) ** 2) ** .9) * r.uniform(.5, 1.05); a = r.uniform(-.5, .5) + (PI if r.rand() < .5 else 0); b.tube([(x - math.cos(a) * 1.3, y - math.sin(a) * 1.3, z + r.uniform(-.2, .2)), (x + math.cos(a) * 1.3, y + math.sin(a) * 1.3, z + r.uniform(-.2, .3))], .05, cane, 4, False)
    ctx_heap(b, cane, 37, -30, 9.5, 2.6, 8, 1.1); gallery(b, g['steelb'], st, (20, -26, .8), (0, -9.5, 9), 3.2, 1.6, 2, None); ctx_heap(b, g['bagasse'], 92, 14, 19, 14, 11, 1.4); gallery(b, sh, st, (52, 24, 14), (90, 14, 17.5), 2.4, 2.2, 3, None)
    b.bx(-34, -14, -34, -24, 0, 7.6, g['cream'], .05, 5); b.bx(-34.4, -13.6, -34.4, -23.6, 7.6, 7.95, g['conc'], .03); b.bx(-27, -21, -37, -34, 3.3, 3.55, g['conc'], .03); [b.bx(x - .18, x + .18, -36.8, -36.4, 0, 3.3, g['steelw'], .02) for x in (-26.6, -21.4)]
    with b.at(-24, -34, 0):
        [b.window(x, z, 1.8, 1.5, -.02, g['steelw'], g['win'], 3, 2, sill=g['conc']) for x in (-8, -5.4, 5.4, 8) for z in (1.2, 4.9)]; [b.window(x, 4.9, 1.8, 1.5, -.02, g['steelw'], g['win'], 3, 2, sill=g['conc']) for x in (-2.2, 0, 2.2)]; b.bx(-1.2, 1.2, -.05, .02, 0, 2.6, g['wood'], .02); b.lamp('POINT', (0, -1.6, 2.9), 500, WARM, .3)
    for x, y in ((-50, -16), (-20, -16), (6, -18), (54, -16), (66, 20), (-60, -8), (86, -8)): lampmast(b, g, x, y, 11)
    b.bx(-96, 112, -44.2, -44, -.2, 2, g['concw'], 0, 12); [b.bx(x - .2, x + .2, -44.35, -43.9, -.2, 2.2, g['conc'], .02) for x in np.arange(-96, 113, 6)]
    finish(b, 'sugar_mill')

# ------------------------------------------------------------------ 8. thermal plant (Raichur-like: units in a row, two natural draught towers and tall stacks)
def tower_mat():
    W, H = 1024, 1024; x, y = np.meshgrid(np.linspace(0, TAU, W), np.linspace(1, 0, H)); C = lambda f, v: np.stack([np.cos(x) * f, np.sin(x) * f, y * v], -1); n = fbm(C(3, 3), 4, 1); s = fbm(C(40, 1.2), 4, 2); s2 = fbm(C(90, 5), 3, 3); c = srgb('#b9b3a8') * (1 + .10 * n + .06 * s2)[..., None]; dk = (sstep(.0, .5, s) * (.25 + .5 * sstep(.45, 1, y)))[..., None]; c = c * (1 - dk * .55) ; top = sstep(.90, 1.0, y + .05 * s)[..., None]; c = c * (1 - .45 * top); bot = (1 - sstep(0, .16, y + .06 * s))[..., None]; c = c * (1 - .30 * bot) + srgb('#6d6b52') * .30 * bot * .8
    lift = (np.abs((y * 62) % 1 - .5) > .46).astype(float)[..., None]; c = c * (1 - .10 * lift); vert = (np.abs((x / TAU * 72) % 1 - .5) > .485)[..., None]; c = c * (1 - .07 * vert); return tmat('CONCRETE_cooling_tower', img('ct_a', c), roughness=.92)
def thermal_plant(g):
    b = B(8); st, sh, sb = g['steel'], g['sheet'], g['sheetb']; ct = tower_mat()
    def ctower(x, y, h=118., r0=46., seg=96):
        rt = r0 * .575; zt = h * .77; R = lambda z: rt * math.sqrt(1 + ((zt - z) / (h * .565)) ** 2) if z < zt else rt * math.sqrt(1 + ((z - zt) / (h * .62)) ** 2); z0 = 8.5; pr = [(R(z), z) for z in np.linspace(z0, h, 34)]
        with b.at(x, y, 0):
            b.lathe(pr, ct, seg=seg, uvr=(1, 1)); b.lathe([(R(h), h), (R(h) + .5, h + .1), (R(h) + .5, h + .9), (R(h) - .5, h + .9), (R(h) - .9, h - 1)], g['conc'], seg=seg, crease=20); b.lathe([(q - .8, z) for q, z in pr[::-1][:22]], g['concw'], seg=seg); b.lathe([(R(z0) - 1.2, z0 - .2), (R(z0) + .3, z0 - .2), (R(z0) + .3, z0 + .9), (R(z0), z0 + 1)], g['conc'], seg=seg, crease=20)
            n = 40; ra = R(z0) - .3; rb = R(z0) + 2.6
            for i in range(n): a0, a1, a2 = (TAU * (i + q) / n for q in (0, .5, 1)); [b.tube([(math.cos(a1) * rb, math.sin(a1) * rb, 0), (math.cos(a) * ra, math.sin(a) * ra, z0)], .48, g['conc'], 8, False) for a in (a0, a2)]; b.cyl(1.0, .7, (math.cos(a1) * rb, math.sin(a1) * rb, 0), g['concw'], 10)
            b.lathe([(rb + 5, -.2), (rb + 5, 1.6), (rb + 4.5, 1.6), (rb + 4.5, .7), (0, .7)], g['concw'], seg=seg, crease=20); b.lathe([(rb + 4.4, .95), (0, .96)], g['water'], seg=48); b.lathe([(ra - 3, 1), (ra - 3, z0 + 2), (0, z0 + 2.2)], g['dark'], seg=48, crease=20)
            for z in (h * .55, h - .2):
                for i in range(8): a = TAU * i / 8 + .2; p = (math.cos(a) * (R(z) + .4), math.sin(a) * (R(z) + .4), z); b.lathe([(0, 0), (.45, .03), (.45, .9), (0, 1.1)], g['redl'], p, 8, 60); b.lamp('POINT', (p[0] * 1.05, p[1] * 1.05, z + .4), 900, (1, .06, .03), .3)
            for i in range(8): a = -PI * (i + .5) / 8; b.lamp('SPOT', (math.cos(a) * (rb + 14), math.sin(a) * (rb + 14), 1), 26000, SOD, .5, (math.radians(155) , 0, a + PI / 2 + PI), spot=1.3)
            ladder(b, g['galv'], 0, -R(10) - .3, 1, 9, False)
    ctower(-150, 70); ctower(-38, 82)
    # four boiler units with turbine hall in front
    U = 4; x0 = 50
    for k in range(U):
        with b.at(x0 + k * 44, 40, 0):
            zs = [12, 24, 36, 48, 60, 68]; frame(b, st, -15, 15, -14, 14, zs, 3, 2, .9); b.bx(-11, 11, -10, 10, 8, 66, sh, .1, 6); b.bx(-15.5, 15.5, -14.5, 14.5, 60, 69, sb, .05, 8); b.prism([(-15.4, 69), (0, 72.5), (15.4, 69), (15.4, 68.7), (0, 72.2), (-15.4, 68.7)], -16.4, 16.4, sh, 'X', 5); [b.bx(-11.3, 11.3, -10.3, 10.3, z, z + .5, st, 0, 8) for z in np.arange(12, 60, 6)]
            for z in zs[:-1]: deck(b, g['galv'], g['steely'], -15.8, 15.8, -14.8, 14.8, z + .1, .2); [(b.box((.5, .3, .25), (x, -14.6, z + 4), g['sod'] if z % 24 else g['tube'], .03, div=99), b.lamp('POINT', (x, -13, z + 4), 5200, SOD if z % 24 else COOL, .4)) for x in (-10, 0, 10)]
            [b.tube([(x, -13, 2), (x, -13, 58), (x, -8, 62)], .6, g['galv'], 10) for x in (-7, 7)]; b.bx(-12, 12, -26, -15, 0, 40, sh, .08, 6); b.prism([(-26.6, 40), (-20.5, 42.6), (-14.4, 40)], -12.6, 12.6, sb, 'X', 5); [b.bx(x - 1.6, x + 1.6, -26.06, -26, z, z + 2, g['win'] if (x + z) % 3 else g['winc'], 0) for x in (-8, -4, 0, 4, 8) for z in (12, 20, 28, 35)]
            # precipitators and duct behind
            frame(b, st, -13, 13, 24, 50, [10], 3, 3, .6); b.bx(-13.6, 13.6, 24, 50, 15, 31, g['steelw'], .1, 5); [b.add([(x - 4.4, y - 4.2, 15), (x + 4.4, y - 4.2, 15), (x + 4.4, y + 4.2, 15), (x - 4.4, y + 4.2, 15), (x - .7, y - .7, 9), (x + .7, y - .7, 9), (x + .7, y + .7, 9), (x - .7, y + .7, 9)], [[4, 5, 1, 0], [5, 6, 2, 1], [6, 7, 3, 2], [7, 4, 0, 3]], st) for x in (-9, 0, 9) for y in (28.4, 37, 45.6)]; [b.bx(s * 13.6 - .2, s * 13.6 + .2, y - .2, y + .2, 15, 31, st, 0) for s in (-1, 1) for y in np.linspace(24, 50, 9)]; deck(b, g['galv'], g['steely'], -14, 14, 23.6, 50.4, 31.2); b.bx(-6, 6, 14, 24, 20, 28, st, .1); b.tube([(0, 50, 22), (0, 58, 22), (0, 64, 20)], 3.4, st, 18)
    X0, X1 = x0 - 20, x0 + (U - 1) * 44 + 20; shed(b, g, X0, X1, -22, 12, 26, 5, sh, sb, True, 26); b.bx(X0, X1, -22.12, -22, 8, 9.4, g['steelb'], 0, 12); [b.lamp('POINT', (x, -26, 9), 5200, SOD, .5) for x in np.linspace(X0 + 8, X1 - 8, 9)]
    for i in range(int((X1 - X0) / 7)):
        x = X0 + 3.5 + i * 7
        with b.at(x, -22.0, 0): b.window(0, 2, 5.4, 4.2, -.05, g['dark'], g['win'] if i % 3 else g['winc'], 6, 3, .08, .1)
    stack(b, 218, 9.5, 5.2, g['conc'], g['gfrpr'], 7, x0 + 22, 112, 48, 3, g); stack(b, 218, 9.5, 5.2, g['conc'], g['gfrpr'], 7, x0 + 110, 112, 48, 3, g)
    # transformer bay, gantries, coal gallery and bunker conveyor, stock pile, ash silo
    for k in range(U):
        with b.at(x0 + k * 44, -34, 0): b.bx(-4, 4, -3, 3, 0, .5, g['conc'], .05); b.bx(-3, 3, -1.8, 1.8, .5, 4.6, g['steelb'], .1); [b.bx(-2.8 + q * .4, -2.65 + q * .4, s * 1.8 - .7 * (s < 0), s * 1.8 + .7 * (s > 0), 1, 4.2, g['steelb'], 0) for q in range(15) for s in (-1, 1)]; b.tube([(-2.4, 0, 6), (2.4, 0, 6)], .6, g['steelb'], 14); [b.lathe([(.22, 4.6)] + [(.34 if j % 2 else .16, 4.7 + j * .16) for j in range(10)] + [(.05, 6.4), (.05, 6.9)], g['steelr'], (x, -1, 0), 10, 80) for x in (-1.8, 0, 1.8)]
    for k in range(5): x = X0 + 8 + k * 38; [b.beam((x + s * 1.2, -48, 0), (x, -48, 18), .3, .3, g['galv']) for s in (-1, 1)]; [b.beam((x + s * (1.2 - j * .13), -48, j * 1.9), (x - s * (1.2 - (j + 1) * .13), -48, (j + 1) * 1.9), .1, .1, g['galv']) for j in range(9) for s in (-1, 1)]
    b.beam((X0 + 8, -48, 17.6), (X0 + 160, -48, 17.6), .8, .8, g['galv']); [b.tube([(X0 + 8 + k * 38 + 38 * u, -48.0 + q, 16.6 - 2.2 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 9)], .05, g['dark'], 4, False) for k in range(4) for q in (-1, 0, 1)]
    gallery(b, sh, st, (258, 96, 2), (X1 - 2, 26, 62), 4.2, 3.6, 5, g['winc']); b.bx(X0, X1, 22, 27, 58, 63, sh, .05, 8); ctx_heap(b, g['coal'], 292, 60, 38, 13, 15, 1.7); ctx_heap(b, g['coal'], 300, 8, 30, 11, 16, 1.6)
    with b.at(262, 34, 0): b.beam((-2, 0, 9), (38, 0, 17), 1.6, 2.2, g['steely'], .05); frame(b, g['steely'], -5, 5, -4, 4, [9], 1, 1, .6); b.beam((-2, 0, 9), (-2, 0, 22), .8, .8, g['steely']); b.tube([(-2, 0, 22), (30, 0, 16)], .12, g['dark'], 5); b.box((5, 5, 5), (-10, 0, 11), g['steelb'], .1)
    for i in range(3): b.lathe([(6, 0), (6, 22), (6.3, 22.1), (6.3, 23), (0, 25)], g['conc'], (-4 + i * 15, 138, 0), 32, 25)
    for x in np.arange(-190, 290, 32): lampmast(b, g, x, -20 if x < X0 or x > X1 else -56, 14)
    b.bx(-230, 330, -70.2, -70, -.2, 2.4, g['concw'], 0, 16); b.bx(-86, -46, -40, -22, 0, 13, g['cream'], .05, 6); b.bx(-86.6, -45.4, -40.6, -21.4, 13, 13.5, g['conc'], .04)
    with b.at(-66, -40, 0): [b.window(x, z, 2.6, 1.8, -.02, g['steelw'], g['winc'], 4, 2, sill=g['conc']) for x in cs_(38, 10) for z in (1.4, 5.4, 9.4)]
    finish(b, 'thermal_plant')
def cs_(L, n): return [(-L / 2 + L * (i + .5) / n) for i in range(n)]

# ------------------------------------------------------------------ 9. dam: masonry gravity dam with gated spillway (front = downstream face)
def dam_wall(g):
    b = B(9); H = 38.; ng = 11; pitch = 15.; W = ng * pitch; cn, cw = g['conc'], g['concw']; Lw = 95.
    # spillway: ogee crest with chute and flip bucket, water sheets by two open gates
    y = np.linspace(0, 40, 26); crest = 26.; oz = [crest - .055 * max(0, q) ** 1.85 if q < 18 else None for q in y]; z18 = crest - .055 * 18 ** 1.85; prof = [(5, crest - 4.5), (3, crest - 1.2), (1, crest - .15), (0, crest)] + [(-q, crest - .050 * q ** 1.85) for q in np.linspace(1, 14, 12)] + [(-17, 14.0), (-22, 8.6), (-26, 4.8), (-30, 3.0), (-33, 2.8), (-36, 3.6), (-38, 4.8), (-38.2, 4.7), (-38.2, -3)]
    z14 = crest - .050 * 14 ** 1.85; k0 = 16; prof = prof[:16] + [(-14 - (12 * u), z14 + (3.4 - z14) * (1 - (1 - u) ** 1.6)) for u in np.linspace(.12, 1, 8)] + [(-29, 2.7), (-32, 2.9), (-34.5, 3.9), (-34.8, 3.8), (-34.8, -4)]; xs = np.linspace(-W / 2, W / 2, ng * 3 + 1); P = np.stack([np.array([(x, q, z) for q, z in prof]) for x in xs], 0); b.surf(P, cw, 35, flip=True)
    wx, wy = np.meshgrid(np.linspace(0, 1, 256), np.linspace(1, 0, 512)); wn = fbm(np.stack([wx * 26, wy * 5, 0 * wx], -1), 5, 77); wt = np.clip(.62 + .55 * wn, 0, 1)[..., None]; water = tmat('WATER_white', img('spill_a', srgb('#6f8486') * (1 - wt) + srgb('#eef2f2') * wt), img('spill_n', nmap(wn * .35, 12 / 256, 60 / 512), True), roughness=.35)
    foam = mat('WATER_foam', (.78, .82, .83), .6)
    for i in range(ng + 1):
        x = -W / 2 + i * pitch; w = 1.35; pr = [(9, -4), (9, H - 4), (7.4, H - 1.0), (-8.6, H - 1.0), (-9.5, 30), (-13, 22), (-15, 16), (-19, -4)]; b.prism([(q, z) for q, z in pr], x - w, x + w, cn, 'X', 40); b.lathe([(w, -4), (w, H - 4)], cn, (x, 9, 0), 20, a0=0, a1=PI); b.bx(x - w - .3, x + w + .3, -8.9, 8.4, H - 1.6, H - 1.0, cn, .06)
        b.bx(x - 1.0, x + 1.0, -8.4, -4.8, H - .1, H + 6.6, g['cream'], .05); b.bx(x - 1.4, x + 1.4, -8.8, -4.4, H + 6.6, H + 6.9, cn, .04)
        with b.at(x, -8.4, 0): b.window(0, H + 3.4, 1.0, 1.4, -.02, g['steelw'], g['win'], 2, 2, .05)
        lamp_z = H + 7.8; b.tube([(x, 3.6, H), (x, 3.6, H + 7), (x, 2.0, H + 7.8)], .07, g['galv'], 6); b.box((.3, .7, .12), (x, 1.8, H + 7.8), g['steelw'], .03, div=99); b.box((.2, .5, .03), (x, 1.8, H + 7.73), g['sod'], 0, div=99); b.lamp('POINT', (x, 1.8, H + 7.3), 3000, SOD, .3)
    for i in range(ng):
        cx = -W / 2 + (i + .5) * pitch; hw = pitch / 2 - 1.35; op = {3: 1.6, 4: 2.2, 5: 1.4}.get(i, 0.); R = 11.; pz = crest + 5.0; py = -8.5; th = np.linspace(math.asin(-5.0 / R), math.asin(6.0 / R), 12) + op / R; yy = [py + R * math.cos(t) - 0 for t in th]; zz = [pz + R * math.sin(t) for t in th]; P = np.stack([np.array([(cx + s, q, z) for q, z in zip(yy, zz)]) for s in np.linspace(-hw, hw, 5)], 0); b.surf(P, g['steelr'], 40); b.surf(P + [0, -.18, 0], g['steelr'], 40, flip=True)
        for q, z in list(zip(yy, zz))[1::2]: b.bx(cx - hw, cx + hw, q - .65, q - .15, z - .09, z + .09, g['steelr'], 0, 9)
        for s in (-1, 1):
            for j in (2, 9): b.beam((cx + s * (hw - .6), yy[j] - .5, zz[j]), (cx + s * (hw - .35), py, pz), .35, .45, g['steelr'])
            b.cyl(.5, .1, (cx, py, pz), st_(g), 10) if False else None; b.tube([(cx + s * (hw - .1), py, pz), (cx + s * (hw - .8), py, pz)], .45, g['galv'], 12)
        if op:
            pp = [(1.8, crest + op * .8), (0, crest + op * .75)] + [(-q, crest - .050 * q ** 1.85 + op * .6) for q in np.linspace(1, 14, 10)] + [(-14 - 12 * u, z14 + (3.4 - z14) * (1 - (1 - u) ** 1.6) + op * .5) for u in np.linspace(.12, 1, 8)] + [(-29, 3.6), (-33, 4.4), (-37, 7.4), (-42, 8.0), (-47, 5.2), (-51, .4)]; xs = np.linspace(-hw + .02, hw - .02, 9); P = np.stack([np.array([(cx + x, q, z + .16 * float(vnoise(np.array([[x * .9 + i * 7, q * .5, 2.]]))[0])) for q, z in pp]) for x in xs], 0); lu = np.linspace(0, 1, len(pp)); b.surf(P, water, True, flip=True, uv=np.stack(np.meshgrid(np.linspace(0, 1, 9), 1 - lu, indexing='ij'), -1)); [rock(b, foam, cx + rr.uniform(-hw, hw), rr.uniform(-58, -47), .1, rr.uniform(.8, 2.2), 900 + i * 40 + j, 2, (1.5, 1.2, .35)) for rr in [np.random.RandomState(i)] for j in range(26)]
        b.bx(cx - hw - .1, cx + hw + .1, -8.2, -4.9, H + 5.4, H + 5.8, st_(g), .03); b.box((2.2, 1.6, 1.5), (cx, -6.5, H + 6.6), g['steelb'], .08); [b.tube([(cx + s * (hw - .8), -6.5, H + 6.2), (cx + s * (hw - .8), -5.5, H + 5.4), (cx + s * (hw - .8), yy[1], zz[1])], .035, g['dark'], 4, False) for s in (-1, 1)]; b.tube([(cx - hw + .5, -6.5, H + 6.2), (cx + hw - .5, -6.5, H + 6.2)], .10, g['galv'], 8); rail(b, g['steely'], [(cx - hw, -8.2), (cx + hw, -8.2)], H + 5.8)
        b.prism([(-2.6, H - 1.0), (-2.6, H - .1), (6.4, H - .1), (6.4, H - 1.0), (5.6, H - 2.0), (4.8, H - 1.0), (-1.0, H - 1.0), (-1.8, H - 2.0)], cx - hw - .2, cx + hw + .2, cn, 'X', 10)
    # non-overflow walls in stone masonry
    for s in (-1, 1):
        x0, x1 = sorted((s * (W / 2 + 1.3), s * (W / 2 + Lw))); st = g['basalt']; pr = [(6.5, -4), (6.5, H - .1), (-2.8, H - .1), (-2.8, H - 5), (-28, -4)]; b.grid = 6; b.prism(pr, x0, x1, st, 'X', 10); b.grid = 3; b.bx(x0, x1, -3.2, -2.6, H - 1.0, H - .1, cn, .03, 8); [b.prism([(-2.8 - .02, H - 5.02), (-2.8 - .7, H - 5.0), (-28.4, -4), (-27.7, -4)], x - .55, x + .55, st, 'X') for x in np.arange(x0 + 6, x1, 12)]
        for x in np.arange(x0 + 8, x1, 16): b.tube([(x, 3.6 + 2, H), (x, 5.6, H + 7), (x, 4, H + 7.8)], .07, g['galv'], 6); b.box((.3, .7, .12), (x, 3.8, H + 7.8), g['steelw'], .03, div=99); b.box((.2, .5, .03), (x, 3.8, H + 7.73), g['sod'], 0, div=99); b.lamp('POINT', (x, 3.8, H + 7.3), 3000, SOD, .3)
    xa, xb = -W / 2 - Lw, W / 2 + Lw
    for yy in (-2.7, 6.3): b.bx(xa, xb, yy - .12, yy + .12, H - .1, H + .1, cn, .02, 12); b.bx(xa, xb, yy - .15, yy + .15, H + .85, H + .98, cn, .02, 12); [b.bx(x - .14, x + .14, yy - .13, yy + .13, H, H + .95, cn, .02) for x in np.arange(xa, xb, 3)]; [b.bx(x - .035, x + .035, yy - .04, yy + .04, H + .1, H + .86, cn, 0, 9) for x in np.arange(xa + .5, xb, .75) if False]; [b.bx(xa, xb, yy - .04, yy + .04, H + z, H + z + .07, cn, 0, 30) for z in (.35, .6)]
    b.bx(xa, xb, -2.5, 6.1, H - .12, H - .02, mat('T_asphalt__road', (.8, .8, .8), .9), 0, 12)
    # outlet house, training walls, tail apron, reservoir
    for s in (-1, 1): b.prism([(-6, -4), (-6, 24), (-14, 19), (-26, 11), (-36, 10), (-46, 9), (-46, -4)], s * (W / 2 + 1.0) - .9, s * (W / 2 + 1.0) + .9, cn, 'X', 40)
    with b.at(-W / 2 - 34, -34, 0): b.bx(-13, 13, -5, 6, -2, 11, g['cream'], .05, 5); b.bx(-13.6, 13.6, -5.6, 6.6, 11, 11.5, cn, .04); [b.window(x, 3.5, 3, 5, -5.03, g['steelw'], g['win'], 4, 4, .08) for x in cs_(24, 6)]; b.lamp('POINT', (0, -8, 6), 3000, WARM, .4)
    b.surf(np.stack([np.array([(x, -34.8, .6), (x, -60, .1), (x, -95, -.4)]) for x in np.linspace(-W / 2 - 6, W / 2 + 6, 14)], 0), g['water'], True, flip=True); b.surf(np.stack([np.array([(x, 120, H - 6), (x, 60, H - 6), (x, 6.4, H - 6)]) for x in np.linspace(xa, xb, 14)], 0), g['water'], True, flip=True)
    r = np.random.RandomState(2); 
    for i in range(90): rock(b, g['basaltr'], r.uniform(-W / 2, W / 2), r.uniform(-62, -40), r.uniform(-.8, .3), r.uniform(.8, 2.6), i, 2, (1.2, 1, .7))
    finish(b, 'dam_wall', gz=-1.)
def st_(g): return g['steel']

# ------------------------------------------------------------------ 10. steel grain silos
def grain_silo(g):
    b = B(10); gv = g['galv']; n = 4; r = 6.4; H = 17.; ys = 0
    for i in range(n):
        x = -26 + i * 15.2
        with b.at(x, 0, 0):
            b.lathe([(r + .7, -.3), (r + .7, .5), (r + .5, .6), (r, .62)], g['conc'], seg=56, crease=20); z = np.arange(.62, H, .115); b.lathe([(r + (.028 if j % 2 else -.0), q) for j, q in enumerate(z)], gv, seg=56, crease=180)
            for k in range(28): a = TAU * k / 28; c_ = b.at(math.cos(a) * (r + .05), math.sin(a) * (r + .05), 0, rz=a); c_.__enter__(); b.bx(0, .09, -.06, .06, .62, H, gv, 0, 9); c_.__exit__(None, None, None)
            for z_ in np.arange(3, H, 3.4): b.tube([(math.cos(t) * (r + .11), math.sin(t) * (r + .11), z_) for t in np.linspace(0, TAU, 41)], .05, gv, 5, False)
            b.lathe([(r + .35, H - .05), (r + .35, H + .05), (.9, H + 3.4), (.9, H + 3.9), (1.1, H + 3.95), (1.1, H + 4.2), (0, H + 4.5)], gv, seg=56, crease=15); [b.tube([(math.cos(a) * (r + .3), math.sin(a) * (r + .3), H + .10), (math.cos(a) * .95, math.sin(a) * .95, H + 3.45)], .05, gv, 5, False) for a in np.linspace(0, TAU, 29)[:-1]]
            for a in (.9, 2.2, 4.0, 5.3): c_ = b.at(math.cos(a) * r * .55, math.sin(a) * r * .55, H + 1.75, rz=a, ry=.5); c_.__enter__(); b.box((.7, .7, .5), (0, 0, .1), gv, .04, div=99); c_.__exit__(None, None, None)
            ladder(b, gv, 0, -r - .22, .6, H); b.bx(-.45, .45, -r - .10, -r + .1, .9, 2.2, g['steelw'], .03); c_ = b.at(r * .72, -r * .78, 0, rz=.75); c_.__enter__(); b.lathe([(0, -.35), (.55, -.35), (.55, .35), (0, .35)], g['steelb'], (0, -.4, 1.1), 18) ; b.bx(-.4, .4, -.2, 1.0, .5, 1.6, g['steelb'], .04); c_.__exit__(None, None, None)
            if i % 1 == 0: b.box((.4, .3, .2), (1.2, -r - .5, H - .8), g['steelw'], .02, div=99); b.box((.3, .2, .03), (1.2, -r - .55, H - .92), g['sod'], 0, div=99); b.lamp('POINT', (1.2, -r - 1.6, H - 1.2), 1700, SOD, .3); b.lamp('POINT', (1.2, -r - 2.4, 4), 700, SOD, .3)
    # catwalk with chain conveyor, bucket elevator tower, hopper building
    x0, x1 = -28, 32; z = H + 5.0; b.bx(x0, x1, -.35, .35, z, z + .7, g['steelb'], .02, 6); deck(b, gv, g['steely'], x0, x1, .5, 1.7, z - .1); [b.beam((x0 + k * 2.5, -.4, z - 1.3), (x0 + (k + 1) * 2.5, -.4, z), .08, .08, g['steel']) for k in range(24)]; b.beam((x0, -.4, z - 1.3), (x1, -.4, z - 1.3), .1, .1, g['steel']); b.beam((x0, 1.6, z - 1.3), (x1, 1.6, z - 1.3), .1, .1, g['steel'])
    for i in range(n): x = -26 + i * 15.2; b.tube([(x, 0, z), (x, 0, H + 4.3)], .22, g['steel'], 10)
    with b.at(34, 0, 0): frame(b, g['steel'], -2.4, 2.4, -2.4, 2.4, [6, 12, 18, 24, 29], 1, 1, .22); [b.bx(s - .35, s + .35, -.4, .4, 0, 30, g['steelb'], .02, 4) for s in (-.8, .8)]; b.bx(-1.5, 1.5, -.7, .7, 29.6, 31.6, g['steelb'], .1); b.lathe([(0, 0), (.5, 0), (.5, 1), (0, 1)], g['steely'], (0, -1.6, 30.2), 14); [deck(b, gv, g['steely'], -2.7, 2.7, -2.7, 2.7, q + .06) for q in (12, 24, 29)]; ladder(b, gv, 2.7, 0, .2, 29, True, PI / 2); b.tube([(-1.2, 0, 30), (-4, 0, z + .6)], .28, g['steelb'], 10); b.lamp('POINT', (0, -3.6, 27), 1600, SOD, .3); b.lathe([(0, 32.6), (.22, 32.62), (.22, 33), (0, 33.1)], g['redl'], (0, 0, 0), 8); b.tube([(0, 0, 31.6), (0, 0, 32.6)], .04, gv, 5)
    shed(b, g, 38, 62, -8, 9, 8, 3, g['sheet'], g['sheetb'], True, 5); b.bx(-38, 66, -13, 13, -.4, 0, g['conc'], .04, 8)
    for x in (-34, -4, 26, 58): lampmast(b, g, x, -12, 9, 2)
    finish(b, 'grain_silo')
PARTS = dict(wind_turbine=wind_turbine, cement_plant=cement_plant, sugar_mill=sugar_mill, thermal_plant=thermal_plant, dam_wall=dam_wall, grain_silo=grain_silo)
