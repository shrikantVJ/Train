"""stn_stalls: platform stalls and tea-vendor props. Part file; geometry helpers in stn_stalls_lib.py, labels in stn_stalls_atlas.py.
Run: tools/slot.sh python3 blender/assets/stn_stalls.py [part ...] [--prev] [--draft]   (also writes the LODs with tools/asset.mjs, 2048 px labels)
Origin: ground centre, customer side -Y (three.js +Z). Tea sizes 150 ml and prices follow the CR static-unit tariff; dimensions are approximate."""
import sys; sys.path[:0] = ['/home/user/work/khidki/blender/assets']
from stn_stalls_lib import *
import subprocess, time
pi = math.pi; PARTS = {}; LAMPS = {}; HERO = set()
def part(hero=False, lamps=()):
    def d(f): PARTS[f.__name__] = f; LAMPS[f.__name__] = lamps; (HERO.add(f.__name__) if hero else 0); return f
    return d
WARM, COOL = (1, .72, .42), (.93, .97, 1)

# ---------- hero props ----------
def tea_disc(p, r, z, seg=96, rings=9):
    """Tea surface with a meniscus climbing the wall."""
    v = [(0, 0, z)]; R = [r * q for q in np.linspace(.12, .93, rings)] + [r * .97, r * .99, r]; H = [0] * rings + [.0003, .0008, .0016]
    for q, h in zip(R, H):
        for k in range(seg): a = T * k / seg; v.append((q * math.cos(a), q * math.sin(a), z + h + .00012 * math.sin(a * 3 + q * 200)))
    f = [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)] + [(1 + i * seg + k, 1 + (i + 1) * seg + k, 1 + (i + 1) * seg + (k + 1) % seg, 1 + i * seg + (k + 1) % seg) for i in range(len(R) - 1) for k in range(seg)]; g = lambda k: (.5 + v[k][0] / r * .485, .5 + v[k][1] / r * .485); p.add(v, f, '&tea', [[g(k) for k in q] for q in f])
@part(hero=True, lamps=((0, -.3, 1.3, 14, (1, .9, .78)),))
def chai_cup(p):
    S = 128; seam = lambda a, i, r, z: .00035 * max(0, 1 - abs(a - .5) / .04) + .00022 * math.sin(a * 2 + 1) + .00012 * math.sin(a * 5 + z * 60)
    p.lathe([(.0236 + (.0352 - .0236) * t, .0012 + .0738 * t) for t in np.linspace(0, 1, 15)], '@cup', seg=S, disp=seam)
    p.lathe([(.0352, .0750), (.0361, .0747), (.0370, .0750), (.03755, .0758), (.0376, .0768), (.0371, .0777), (.0362, .0781), (.0353, .0778), (.0347, .0771), (.0343, .0760)] + [(.0343 - (.0343 - .0233) * t, .076 - .0705 * t) for t in np.linspace(.05, 1, 16)] + [(.0225, .0051), (.012, .0051), (0, .0051)], '@white', seg=S, disp=lambda a, i, r, z: seam(a + .1, i, r, z) if r > .023 else 0)
    p.lathe([(0, .0042), (.0215, .0042), (.0222, .0036), (.0224, .0006), (.0229, .0001), (.0235, .0004), (.0237, .0012)], '@white', seg=S)
    k = p.kid('chai_cup_tea'); tea_disc(k, .0331, .0645, S); p.empty('chai_cup_steam', (0, 0, .066))
@part(hero=True, lamps=((0, -.3, 1.3, 14, (1, .9, .78)),))
def kulhad(p):
    S = 128; nz = lambda a, i, r, z: .00028 * math.sin(z * 2600 + a * .9) + .0006 * math.sin(a * 2 + 1.1) + .00035 * math.sin(a * 3 + z * 90) + .00016 * math.sin(a * 17 + z * 700)
    out = [(.0225 + .0035 * t + .0085 * t * t, .003 + .067 * t) for t in np.linspace(0, 1, 34)]; out = [(r + .0016 * math.exp(-((z - .008) / .004) ** 2) + .0010 * math.exp(-((z - .058) / .003) ** 2), z) for r, z in out]
    p.lathe([(0, .0025), (.012, .0022), (.0195, .0008), (.0215, 0), (.0228, .0008)] + out, '%clay', seg=S, disp=lambda a, i, r, z: nz(a, i, r, z) if r > .019 else 0)
    inn = [(.0302 - .0085 * (1 - t) - .0025 * (1 - t) ** 2, .009 + .059 * t) for t in np.linspace(1, 0, 14)]
    p.lathe([(.0345, .070), (.0349, .0716), (.0345, .0731), (.0335, .0741), (.0322, .0738), (.0311, .0726), (.0305, .0705)] + inn + [(.015, .0065), (0, .0062)], '%clay', seg=S, disp=lambda a, i, r, z: nz(a, i, r, z) * .8 if r > .016 else 0)
    k = p.kid('kulhad_tea'); tea_disc(k, .0294, .0585, S); p.empty('kulhad_steam', (0, 0, .06))
def kettle_body(p, S=80, dent=.0011, cap=True, mat='alu', soot=True):
    """Classic vendor's kettle, base at z=0, about 2.5 L."""
    dn = lambda a, i, r, z: dent * (math.sin(a * 2 + z * 30) * .5 + math.sin(a * 5 - z * 44 + 1) * .35 + math.sin(a * 9 + z * 70) * .15) * min(1, r / .05)
    bot = [(0, .004), (.075, .003), (.088, 0), (.094, .003), (.098, .010)]; side = [(.098 + .016 * math.sin(min(1, t / .33) * pi / 2) if t < .33 else .114 - .058 * ((t - .33) / .67) ** 2.1, .010 + .122 * t) for t in np.linspace(0, 1, 26)]
    p.lathe(bot + side[:4], 'iron' if soot else mat, seg=S, disp=dn); p.lathe(side[3:] + [(.055, .1335), (.0575, .1365), (.0585, .139), (.0575, .1415), (.055, .142), (.052, .1405), (.050, .134), (.052, .11)], mat, seg=S, disp=dn)
    for z in (.052, .056): r = np.interp(z, [q[1] for q in side], [q[0] for q in side]); p.lathe([(r - .001, z - .0016), (r + .0008, z - .0008), (r + .001, z), (r + .0008, z + .0008), (r - .001, z + .0016)], mat, seg=S, disp=dn)
    if cap:
        p.lathe([(.049, .139), (.0535, .1415), (.060, .1425), (.0612, .1437), (.060, .145), (.052, .1475), (.046, .153), (.036, .1595), (.022, .164), (.0125, .1655), (.0095, .167), (.0085, .170), (.0095, .1725)], mat, seg=S); p.lathe([(.0095, .1725), (.013, .1735), (.0165, .177), (.0172, .1815), (.015, .186), (.009, .1885), (0, .189)], '!black', seg=max(16, S // 2)); p.ell((0, 0, .1892), (.004, .004, .0018), 'chrome', 10, 5)
    pts = spl([(.090, 0, .040), (.122, 0, .046), (.146, 0, .070), (.158, 0, .104), (.178, 0, .134), (.196, 0, .142)], 7); p.tube(pts, lambda t: .0225 - .0125 * t ** .75, mat, max(12, S // 3), cap=False); e, q = pts[-1], (pts[-1] - pts[-2]).normalized(); p.tube([e - q * .001, e + q * .0012, e + q * .0012], .0115, mat, max(12, S // 3)); p.tube([pts[0] - Vector((.006, 0, 0)), pts[0] + Vector((.004, 0, .0005)), pts[0] + Vector((.007, 0, .001))], lambda t: .031 - .008 * t, mat, max(12, S // 3)); p.tube([e + q * .0012, e + q * .0016], .0085, '!black', 12)
    for x in (-1, 1): p.box((.004, .024, .034), (x * .083, 0, .128), mat, .0015, (0, x * -.55, 0)); p.cyl(.004, .008, (x * .089, 0, .136), 'steelw', (pi / 2, 0, 0) if 0 else (0, pi / 2 - x * .3, 0), 10); p.ell((x * .0885, 0, .137), .0052, 'chrome', 10, 6)
    hd = spl([(-.088, 0, .137), (-.104, 0, .175), (-.088, 0, .232), (-.045, 0, .262), (.045, 0, .262), (.088, 0, .232), (.104, 0, .175), (.088, 0, .137)], 8); p.tube(hd, .0036, 'steelw', 12); g = lambda t: .0105 + .0018 * math.sin(pi * t) + .0007 * math.cos(t * 30); p.tube([Vector((x, 0, .262 + .0035 * (1 - (x / .045) ** 2))) for x in np.linspace(-.048, .048, 20)], g, 'wood', 18)
    for x in (-.0495, .0495): p.tube([(x - .003, 0, .2612), (x + .003, 0, .2612)], .0092, 'brass', 18)
@part(hero=True, lamps=((-.4, -.5, 1.4, 16, (1, .9, .78)), (.5, -.2, 1.0, 3, WARM)))
def tea_kettle(p):
    with p.at((0, 0, .209)): kettle_body(p, 96)
    S = 72; dn = lambda a, i, r, z: .0012 * math.sin(a * 3 + z * 20) + .0006 * math.sin(a * 7 + 1)
    # charcoal stove carried under the kettle
    p.lathe([(0, .014), (.078, .014), (.086, .012), (.09, .016), (.094, .05), (.1, .13), (.106, .178), (.111, .182), (.113, .187), (.110, .191), (.104, .190), (.101, .182), (.094, .13), (.088, .10), (0, .10)], 'copper', seg=S, disp=dn)
    for z in (.05, .13): r = .0945 if z < .1 else .1005; p.lathe([(r - .001, z - .004), (r + .0025, z - .002), (r + .0025, z + .002), (r - .001, z + .004)], 'copper', seg=S, disp=dn)
    for i in range(3): a = i * T / 3 + .5; c, s = math.cos(a), math.sin(a); p.box((.012, .02, .03), (.082 * c, .082 * s, .008), 'iron', .003, (0, 0, a)); p.box((.034, .006, .036), (.088 * c, .088 * s, .191), 'iron', .002, (0, 0, a)); p.bolt((.107 * c, .107 * s, .165), .005, 'steelw', (0, pi / 2, 0) if 0 else (pi / 2, 0, a + pi / 2))
    with p.at((0, 0, .062), (0, 0, -pi / 2)): # fire door: hinged flap ajar over glowing opening
        p.box((.004, .062, .04), (.0962, 0, 0), '!black', .001); p.box((.003, .05, .03), (.0978, 0, 0), 'ember', .001)
        for y in (-.017, 0, .017): p.box((.004, .005, .036), (.0995, y, 0), 'iron', .001)
        p.box((.066, .003, .044), (.122, -.052, 0), 'copper', .001, (0, 0, -.75)); p.tube([(.1, -.034, -.024), (.1, -.034, .024)], .003, 'steelw', 8)
    for i in range(34): a, r = rnd.uniform(0, T), .08 * math.sqrt(rnd.random()); p.ell((r * math.cos(a), r * math.sin(a), .108 + rnd.uniform(0, .02)), (.014, .011, .010), 'ember' if i % 3 == 0 else '@black', 7, 5, (rnd.uniform(0, 3), rnd.uniform(0, 3), 0), .22)
    # wire carrier with a sleeve of paper cups
    ring = arc3((0, 0, .150), .118, 0, T, 48, 'XY')[:-1]; p.tube(ring, .0028, 'steelw', 8, True); p.tube(arc3((-.178, 0, .150), .046, 0, T, 32, 'XY')[:-1], .0026, 'steelw', 8, True); p.tube(arc3((-.178, 0, .03), .046, 0, T, 32, 'XY')[:-1], .0026, 'steelw', 8, True)
    for a in (.8, 2.3, 3.9, 5.4): c, s = math.cos(a) * .046, math.sin(a) * .046; p.tube([(-.178 + c, s, .15), (-.178 + c, s, .03), (-.178 + c * .3, s * .3, .026)], .0022, 'steelw', 8)
    p.tube([(-.132, 0, .150), (-.118, 0, .150)], .004, 'steelw', 8); p.tube([(-.132, 0, .03), (-.112, 0, .05), (-.098, 0, .05)], .0028, 'steelw', 8); p.cupstack((-.178, 0, .03), 24, 40)
    # tea cloth tucked round the handle
    p.quad((.0, -.0165, .438), .05, .098, '@red', (0, 0, 0), 14, 22, lambda u, v: (.006 * math.sin(v * 5), .0175 * (1 if v < .72 else math.cos((v - .72) / .28 * pi)) * -1 + .018 + .005 * math.sin(u * 14 + v * 4) * (1.1 - v), -.0 if v < .72 else -.036 * (v - .72) / .28), '@red')
    p.empty('tea_kettle_steam', (.20, 0, .356))
@part(hero=True, lamps=((0, -.4, 1.5, 18, (1, .9, .78)),))
def tiffin(p):
    S = 72; h = .058; R = .066
    for i in range(3):
        z = .004 + i * (h + .003); p.lathe(([(0, .003), (R * .8, .003), (R * .86, 0)] if 1 else []) + [(R * .93, .003), (R * .975, .010), (R, .018), (R, h * .55), (R + .0008, h * .58), (R, h * .61), (R, h - .008), (R + .0022, h - .006), (R + .0032, h - .003), (R + .0022, h), (R - .002, h + .001), (R - .004, h - .004)], 'steel', (0, 0, z), seg=S)
    z = .004 + 3 * (h + .003); p.lathe([(R - .003, -.003), (R + .003, -.001), (R + .004, .003), (R + .002, .007), (R - .006, .010), (R * .7, .014), (R * .66, .018), (R * .4, .0205), (0, .021)], 'steel', (0, 0, z), seg=S)
    for x in (-1, 1): X = x * (R + .0075); p.box((.0035, .017, z + .03), (X, 0, (z + .03) / 2 - .002), 'steel', .001); p.box((.012, .019, .012), (X - x * .004, 0, .004), 'steel', .001); p.tube([(X + x * .001, -.013, z + .022), (X + x * .001, .013, z + .022)], .0035, 'chrome', 12); p.tube(spl([(X + x * .002, 0, z + .022), (X + x * .011, 0, z - .002), (X + x * .008, 0, z - .03), (X + x * .012, 0, z - .042)], 6), .0026, 'chrome', 10); [p.box((.0045, .022, .005), (X, 0, .032 + i * (h + .003)), 'steel', .001) for i in range(3)]
    H = spl([(-R - .0075, 0, z + .024), (-R - .006, 0, z + .05), (-R + .018, 0, z + .072), (0, 0, z + .076), (R - .018, 0, z + .072), (R + .006, 0, z + .05), (R + .0075, 0, z + .024)], 8); p.tube(H, .0042, 'steel', 14); p.tube([Vector((x, 0, z + .0758 - 9 * abs(x) ** 3 * 6)) for x in np.linspace(-.033, .033, 18)], lambda t: .008 + .001 * math.sin(pi * t), '!black', 18); 0
    p.lathe([(R + .0004, 0), (R + .0004, .012)], '@blue', (0, 0, .004 + h + .003 + .030), seg=S)
@part(hero=True, lamps=((0, -.4, 1.4, 16, (1, .9, .78)),))
def newspaper(p):
    # half-folded broadsheet: nested leaves, soft fold, lifted corner
    W, H = .29, .40
    for l in range(7):
        z = .0012 + l * .0021; top = l == 6; k = rnd.uniform(-.0015, .0015); lift = (lambda u, v: .030 * max(0, (u * .8 + (1 - v) - 1.18) / .62) ** 2) if top else (lambda u, v: .004 * max(0, u + (1 - v) - 1.4) ** 2)
        fn = lambda u, v, z=z, k=k, lift=lift: (k, 0, .0016 * math.sin(u * 5 + v * 3 + l) + .0011 * math.sin(v * 9 + u * 2) + lift(u, v) - .0052 * (l / 6) * math.exp(-u * 24)); v = []; nx, ny = 26, 34
        for j in range(ny + 1):
            for i in range(nx + 1): a, b = i / nx, j / ny; d = fn(a, b); v.append(((a - .5) * W + d[0], (b - .5) * H + k, z + max(0, d[2] + .0028)))
        f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; g = lambda q: (q % (nx + 1) / nx, q // (nx + 1) / ny)
        if top or l == 0: p.add(v, f, '@news', [[g(q) for q in w] for w in f]); p.add([(a, b, c - .0004) for a, b, c in v], [w[::-1] for w in f], '@news', [[(1 - g(q)[0], g(q)[1]) for q in w][::-1] for w in f])
        else: e = [w for n, w in enumerate(f) if n % nx > nx - 5 or n % nx < 2 or n // nx < 3 or n // nx > ny - 4]; p.add(v, e, '@cream')
    p.tube([(-W / 2 + .0015, y, .0085) for y in np.linspace(-H / 2 + .002, H / 2 - .002, 14)], .0072, '@cream', 14)
@part(hero=True, lamps=((-.4, -.6, 1.5, 20, (1, .9, .78)),))
def chai_bucket(p):
    # vendor's outfit: steel bucket holding an insulated tea can with a tap, cups, sugar tin and cloth
    S = 72; p.lathe([(0, .012), (.108, .012), (.112, .004), (.116, 0), (.120, .004), (.122, .016), (.1255, .05), (.127, .053), (.1262, .056), (.139, .19), (.1405, .193), (.1398, .196), (.146, .245), (.150, .247), (.1515, .251), (.150, .255), (.146, .256), (.143, .252), (.120, .02), (0, .018)], 'steel', seg=S)
    for y in (-1, 1): p.box((.036, .004, .03), (0, y * .1475, .225), 'steel', .002, (y * -.13, 0, 0)); [p.bolt((x, y * .1485, .225), .0035, 'chrome', (pi / 2 * (1 if y < 0 else -1), 0, 0)) for x in (-.012, .012)]; p.tube(arc3((0, y * .152, .243), .009, 0, T, 14, 'XZ')[:-1], .003, 'steelw', 8, True)
    p.tube(spl([(0, -.152, .245), (0, -.156, .30), (0, -.12, .41), (0, -.05, .455), (0, .05, .455), (0, .12, .41), (0, .156, .30), (0, .152, .245)], 8), .0038, 'steelw', 10); p.tube([(0, y, .4565) for y in np.linspace(-.045, .045, 12)], .011, '!red', 14)
    with p.at((-.028, .02, .02)):
        p.lathe([(0, 0), (.078, 0), (.08, .004), (.08, .30), (.082, .304), (.082, .312), (.079, .316)], 'steel', seg=S); p.lathe([(.083, .310), (.0845, .314), (.0845, .332), (.080, .338), (.06, .346), (.03, .350), (0, .351)], 'steel', seg=S); p.lathe([(.010, .348), (.0085, .356), (.013, .362), (.0155, .368), (.012, .374), (0, .376)], '!black', seg=24); p.lathe([(.0806, .19), (.0806, .27)], '@cup', (0, 0, 0), (0, 0, -pi / 2 - .5), S, rep=2)
        for z in (.18, .28): p.lathe([(.0795, z - .003), (.0818, z), (.0795, z + .003)], 'steel', seg=S)
    for i, (x, y) in enumerate(((.082, .052), (.092, -.03), (.045, .098))): p.cupstack((x, y, .10 + .02 * i), 16 - i * 3, 32)
    p.lathe([(0, 0), (.03, 0), (.031, .002), (.031, .1), (0, .1)], '!x4' if 0 else 'brass', (.03, -.095, .17), seg=28); p.lathe([(.0315, .02), (.0315, .078)], '!x4', (.03, -.095, .17), (0, 0, -pi / 2 - 1.2), 14, arc=2.4); p.lathe([(.0325, .092), (.0325, .108), (.029, .111), (0, .112)], 'brass', (.03, -.095, .17), seg=28)
    p.quad((-.085, -.128, .20), .12, .19, '@yellow', (.10, 0, -.42), 18, 20, lambda u, v: (.004 * math.sin(v * 8), -.006 * math.sin(u * 16 + v * 2) * (1.2 - v) - (.0 if v < .75 else -.03 * (v - .75) / .25), 0), '@yellow'); [p.quad((-.0855, -.1290, .125 + z), .121, .008, '@red', (.10, 0, -.42), 18, 1, lambda u, v, z=z: (0, -.006 * math.sin(u * 16 + (.1 + z / .19) * 2) * (1.1 - z / .19) - .001, 0)) for z in (0, .016)]
    p.empty('chai_bucket_steam', (-.028, .02, .38))

# ---------- shared stall pieces ----------
def counter(p, w, d, h, at=(0, 0), col='steel', band='red', n=4, top='granite', logo=None, side=True):
    x, y = at; p.box((w - .06, d - .05, .1), (x, y + .015, .05), 'dark', .004); p.box((w - .02, d - .02, h - .14), (x, y, .1 + (h - .14) / 2), '@black', 0); pw = w / n
    for i in range(n):
        cx = x - w / 2 + (i + .5) * pw; p.box((pw - .008, .014, h - .15), (cx, y - d / 2, .1 + (h - .14) / 2), col, .004); p.box((pw - .09, .008, h - .36), (cx, y - d / 2 - .009, .1 + (h - .14) / 2 - .03), col, .004)
        for sx in (-1, 1): [p.bolt((cx + sx * (pw / 2 - .022), y - d / 2 - .007, z), .0055) for z in (.125, h - .075)]
    if side:
        for s in (-1, 1): p.box((.014, d - .012, h - .15), (x + s * (w / 2 - .004), y, .1 + (h - .14) / 2), col, .004); p.box((.008, d - .14, h - .36), (x + s * (w / 2 + .005), y, .07 + (h - .14) / 2), col, .004)
    if band: p.box((w + .004, .006, .055), (x, y - d / 2 - .009, h - .085), band, .001); p.box((w + .004, .007, .008), (x, y - d / 2 - .009, h - .122), 'yellow', .001)
    p.box((w + .05, d + .06, .038), (x, y - .005, h - .019), top, .009); return h
def roofbox(p, w, d, z, sign, ratio, h=.36, col='red', lip=.05, y=0, side=None):
    """Fascia box with a lit sign, sides, roof sheet and lip."""
    f = -d / 2 + y; p.box((w, .05, h), (0, f, z + h / 2), col, .006); sw = min(w - .1, (h - .06) * ratio); sh = sw / ratio; p.box((sw + .036, .02, sh + .036), (0, f - .03, z + h / 2), 'steel', .004); p.quad((0, f - .0412, z + h / 2), sw, sh, '~' + sign, nx=6)
    for s in (-1, 1): p.box((.04, d - .06, h), (s * (w / 2 - .02), y, z + h / 2), col, .006); p.box((.008, d - .3, h - .14), (s * (w / 2 + .002), y, z + h / 2), side or 'yellow', .003); [p.bolt((s * (w / 2 - .06), f - .026, z + q), .008) for q in (.05, h - .05)]
    p.box((w, .04, h), (0, y + d / 2 - .02, z + h / 2), col, .005); p.box((w + lip * 2, d + lip * 2, .03), (0, y, z + h + .015), 'grey', .006); p.box((w - .08, d - .08, .012), (0, y, z + .03), 'white', 0); p.box((w + lip, .02, .02), (0, f - .02, z - .004), 'steel', .003)
    for i in range(int(w / .11)): p.box((.03, d + lip * 2 - .02, .014), (-w / 2 + .055 + i * .11, y, z + h + .034), 'grey', .004)
def tubelight(p, at, L=1.1, rot=0):
    with p.at(at, (0, 0, rot)): p.box((L + .06, .05, .03), (0, 0, .02), 'white', .006); p.tube([(-L / 2, 0, -.008), (L / 2, 0, -.008)], .013, 'tube', 10); [p.box((.02, .035, .04), (s * L / 2, 0, -.002), 'white', .004) for s in (-1, 1)]
def mcb(p, at, rot=0):
    with p.at(at, (0, 0, rot)): p.box((.16, .06, .22), (0, 0, 0), 'grey', .008); p.box((.12, .01, .1), (0, -.033, .02), '!black', .003); [p.box((.018, .014, .03), (-.036 + i * .024, -.041, .02 + (.006 if i != 2 else -.006)), '!white' if i else '!red', .002) for i in range(4)]; p.tube([(0, .01, .11), (0, .01, .75)], .01, 'white', 8); p.label((0, -.0315, -.065), .1, .03, '!sw_red'[0] + 'x5')
def extinguisher(p, at): p.lathe([(0, 0), (.055, 0), (.06, .01), (.06, .30), (.05, .34), (.022, .36), (.02, .38), (0, .38)], '!red', at, seg=20); x, y, z = at; p.box((.02, .05, .03), (x, y - .01, z + .395), '!black', .004); p.box((.014, .09, .01), (x, y - .035, z + .425), '!black', .003, (.25, 0, 0)); p.tube(spl([(x, y + .02, z + .39), (x + .06, y + .01, z + .37), (x + .075, y, z + .24), (x + .066, y, z + .12)], 5), .007, '!black', 7); p.lathe([(.0608, .1), (.0608, .24)], '@white', at, (0, 0, -pi / 2 - .8), 8, arc=1.6)
def bin_(p, at, col='green', r=.15, h=.42): p.lathe([(0, .01), (r * .8, .01), (r * .82, 0), (r * .85, .01), (r, h), (r * 1.06, h + .005), (r * 1.06, h + .02), (r * .98, h + .02), (r * .82, .03), (0, .03)], '!' + col, at, seg=22); [p.ell((at[0] + rnd.uniform(-.07, .07), at[1] + rnd.uniform(-.07, .07), at[2] + h * .92 + rnd.uniform(0, .05)), (.04, .034, .03), '@' + c, 7, 5, (rnd.uniform(0, 3),) * 3, .25) for c in ('white', 'cream', 'red', 'white')]
def lpg(p, at): p.lathe([(0, .02), (.13, .02), (.15, .05), (.158, .1), (.158, .38), (.145, .45), (.09, .50), (.03, .51), (.028, .56), (0, .56)], 'red', at, seg=24); p.lathe([(.125, 0), (.13, 0), (.13, .05), (.125, .05)], 'red', at, seg=24); p.lathe([(.11, .47), (.115, .47), (.115, .60), (.119, .605), (.11, .61), (.105, .60)], 'red', at, seg=24, arc=4.6); x, y, z = at; p.cyl(.03, .035, (x, y, z + .58), 'brass', seg=12); p.tube(spl([(x, y, z + .58), (x + .08, y - .02, z + .60), (x + .12, y - .12, z + .5), (x + .05, y - .24, z + .7)], 6), .008, '!orange', 7)
def pot(p, at, r=.15, h=.17, fill='&tea', ladle=True, seg=36, m='alu'):
    p.lathe([(0, .002), (r * .9, .002), (r * .96, .008), (r, .025), (r, h - .008), (r * 1.09, h), (r * 1.1, h + .003), (r * 1.08, h + .005), (r * .975, h - .002), (r * .97, .03)], m, at, seg=seg, disp=lambda a, i, q, z: .0014 * math.sin(a * 3 + z * 30) + .0007 * math.sin(a * 8))
    if fill:
        with p.at((at[0], at[1], at[2])): (tea_disc(p, r * .965, h * .78, 28, 3) if fill == '&tea' else p.lathe([(0, h * .75), (r * .97, h * .75)][::-1], fill, seg=24, disp=None))
    if ladle: x, y, z = at; p.tube(spl([(x + r * .3, y, z + h * .82), (x + r * .75, y + .02, z + h * 1.25), (x + r * 1.5, y + .04, z + h * 1.95), (x + r * 1.66, y + .04, z + h * 1.93)], 5), .0045, 'steel', 7)
def stove(p, at, w=.72, d=.38, n=2):
    x, y, z = at; p.box((w, d, .085), (x, y, z + .06), 'steel', .006); [p.box((.03, .03, .02), (x + sx * (w / 2 - .04), y + sy * (d / 2 - .04), z + .01), 'rubber', .003) for sx in (-1, 1) for sy in (-1, 1)]; o = []
    for i in range(n):
        cx = x + (i - (n - 1) / 2) * w / n; p.lathe([(.12, .003), (.125, 0), (.13, .003), (.13, .006)][::-1], 'steel', (cx, y, z + .1), seg=24); p.lathe([(0, .02), (.03, .02), (.038, .014), (.04, 0)][::-1], 'brass', (cx, y, z + .103), seg=16); p.lathe([(.047, .004), (.05, .011), (.053, .013), (.05, .015)], 'ember' if 0 else 'iron', (cx, y, z + .1), seg=16)
        for k in range(4): a = k * pi / 2 + pi / 4; p.box((.1, .008, .012), (cx + .085 * math.cos(a), y + .085 * math.sin(a), z + .128), 'iron', .002, (0, 0, a)); p.box((.01, .008, .03), (cx + .13 * math.cos(a), y + .13 * math.sin(a), z + .115), 'iron', .002, (0, 0, a))
        p.lathe([(0, .024), (.016, .024), (.019, .02), (.021, 0)][::-1], '!black', (cx, y - d / 2, z + .06), (pi / 2, 0, 0), 14); p.box((.004, .008, .03), (cx, y - d / 2 - .025, z + .06), '!white', .001); o.append((cx, y, z + .135))
    return o
def hang_strip(p, x, y, z, keys, w=.085, h=.115, tilt=.12):
    p.tube([(x, y + .012, z), (x, y + .012, z - len(keys) * h * .92)], .0018, '@white', 4, cap=False); [p.packet((x + rnd.uniform(-.004, .004), y - .006 * (i % 2), z - .06 - i * h * .92), w, h, '!' + k, (rnd.uniform(-.05, .12), rnd.uniform(-.06, .06), rnd.uniform(-tilt, tilt)), .014, 3, 5) for i, k in enumerate(keys)]
def boxrow(p, x0, x1, y, z, keys, w=.16, h=.064, d=.10, lv=2):
    x = x0 + w / 2; i = 0
    while x + w / 2 <= x1 + .001:
        for l in range(rnd.randint(1, lv)): p.box((w - .004, d, h - .002), (x + rnd.uniform(-.003, .003), y + rnd.uniform(-.006, .006), z + h * (l + .5)), '@' + rnd.choice(('cream', 'yellow', 'brown')), .002, (0, 0, rnd.uniform(-.03, .03)), '!' + keys[i % len(keys)])
        x += w + .006; i += rnd.randint(1, 2)
def paystand(p, at, rot=.15):
    with p.at(at, (-.22, 0, rot)): p.box((.12, .012, .155), (0, 0, .085), '!white', .004); p.quad((0, -.0068, .087), .11, .139, '!qr')
    p.box((.12, .07, .012), (at[0], at[1] + .015, at[2] + .006), '!white', .004)

# ---------- stalls ----------
@part(lamps=((-.6, .05, 2.2, 20, COOL), (.7, .05, 2.2, 20, COOL), (0, -1.35, 2.35, 16, WARM), (-.78, -.6, 1.5, 1.2, COOL)))
def tea_stall(p):
    W, D = 2.6, 1.7; f = -D / 2; H = counter(p, W, .52, .98, (0, f + .28), n=5); p.box((.5, D - .62, .82), (-W / 2 + .27, .25, .51), 'steel', .005); p.box((.54, D - .6, .036), (-W / 2 + .27, .26, .942), 'steel', .006)
    p.box((W, D, .06), (0, 0, .03), 'granite', .008); p.box((W - .05, .03, 2.2), (0, D / 2 - .06, 1.2), 'cream', .004); [p.box((.02, .012, 2.15), (x, D / 2 - .08, 1.2), 'grey', .002) for x in np.linspace(-1.05, 1.05, 5)]
    for x in (-1, 1):
        for y in (f + .06, D / 2 - .06): p.box((.05, .05, 1.42 if y < 0 else 2.25), (x * (W / 2 - .045), y, 1.69 if y < 0 else 1.2), 'steel', .005); (p.box((.09, .09, .01), (x * (W / 2 - .045), y, H + .005), 'steelw', .002) if y < 0 else 0)
    roofbox(p, W + .14, D + .12, 2.36, 's_tea', 1024 / 150, .42, 'red'); p.valance(-W / 2 - .05, W / 2 + .05, f - .075, 2.365, .13, 15); tubelight(p, (-.62, .1, 2.33)); tubelight(p, (.7, .1, 2.33))
    # glass showcase with fried snacks
    z = p.case(-1.22, -.36, f + .07, f + .43, H, H + .56, 1); p.tray((-1.0, f + .25, z[0]), .36, .28); p.tray((-.58, f + .25, z[0]), .36, .28); p.tray((-1.0, f + .25, z[1]), .36, .26); p.tray((-.58, f + .25, z[1]), .36, .26)
    p.pile((-1.0, f + .25, z[0]), lambda q: p.samosa((q[0], q[1], q[2] - .034)), .036, 4, 3, 2, .05); p.pile((-.58, f + .25, z[0] + .002), p.vada, .028, 5, 4, 2); p.pav((-1.0, f + .25, z[1] + .003), 5, 3, .064); p.pav((-1.0, f + .24, z[1] + .046), 3, 2, .064); boxrow(p, -.74, -.42, f + .22, z[1] + .004, ['x0', 'x1', 'x2'], .15, .06, .1, 3)
    for i, (c, l, k) in enumerate((('bis', 'red', 'x0'), (('red', 'orange', 'yellow', 'lime'), 'blue', 'x3'), ('bis', 'green', 'x2'), (('pink', 'white', 'purple', 'skyblue'), 'yellow', 'x3'))): p.jar((-.24 + i * .15, f + .12, H), .064, .2, c, l, k)
    for i in range(3): p.jar((-.165 + i * .15, f + .27, H), .064, .2, ('bis', ('orange', 'gold'), 'bis')[i], ('red', 'green', 'red')[i])
    b = stove(p, (.72, f + .30, H)); pot(p, b[0], .125, .16); 
    with p.at(b[1], (0, 0, -.5)): kettle_body(p, 24, .001, True, 'alu')
    p.empty('tea_stall_steam1', (b[0][0], b[0][1], b[0][2] + .15)); p.empty('tea_stall_steam2', (b[1][0] + .17, b[1][1] - .09, b[1][2] + .15))
    for i in range(3): p.cupstack((1.13 + (i % 2) * .08, f + .08 + i * .085, H), 12 + i * 3, 12)
    for l in range(3):
        for i in range(4 - l): p.kulhads((.30 + l * .037 + i * .074, f + .05, H + l * .066), 12)
    paystand(p, (.22, f + .22, H)); p.label((W / 2 - .19, f - .0, 1.86), .29, .403, '@menu', (.0, 0, 0), 'wood', .016); p.tube([(W / 2 - .19, f + .02, 2.08), (W / 2 - .19, f + .03, 2.36)], .003, 'wire', 4)
    # side counter: milk urn, tumblers, basin
    x = -W / 2 + .27; p.lathe([(0, 0), (.13, 0), (.135, .01), (.135, .40), (.14, .405), (.14, .42), (.13, .43), (.07, .465), (.02, .475), (.018, .49), (.026, .50), (.02, .515), (0, .52)], 'steel', (x, .45, .96), seg=32); p.tube([(x + .13, .45, 1.02), (x + .19, .45, 1.02), (x + .19, .45, .985)], .011, 'brass', 8); p.box((.012, .05, .008), (x + .175, .45, 1.045), '!red', .002); [p.cyl(.026, .085, (x - .12 + (i % 4) * .06, -.02 + (i // 4) * .062, 1.003), 'steel', seg=12, r2=.032) for i in range(12)]
    pot(p, (x + .02, .20, .96), .1, .1, '!milk', True, 24, 'steel')
    for i, zz in enumerate((1.12, 1.46, 1.80)):
        p.box((W - .7, .24, .018), (.3, D / 2 - .19, zz), 'steel', .003); [p.box((.018, .2, .06), (q, D / 2 - .18, zz - .035), 'steel', .003) for q in (-.55, .3, 1.15)]
    for i in range(13): p.bottle((-.58 + i * .078, D / 2 - .2, 1.13), 'b3', 'blue', .25, .034, seg=10)
    for i in range(9): p.bottle((.50 + i * .076, D / 2 - .2, 1.13), ['b0', 'b2', 'b1', 'b4'][i // 3], ['red', 'orange', 'green'][i // 3], .23, .033, ['brown', 'orange', 'lime'][i // 3], 10)
    boxrow(p, -.62, 1.2, D / 2 - .17, 1.47, ['x0', 'x1', 'x2', 'x3', 'x4'], lv=4); boxrow(p, -.62, .4, D / 2 - .17, 1.81, ['x4', 'x3', 'x0'], lv=4); [p.packet((.5 + i * .1, D / 2 - .22 + (i % 2) * .02, 1.81 + .085), .115, .165, f'!p{i % 12}', (-.12, 0, rnd.uniform(-.1, .1)), .024) for i in range(7)]
    for i, x in enumerate((-1.18, -1.05, -.92, -.79)): hang_strip(p, x, f - .035, 2.27, [f'p{(i * 2 + 1) % 12}'] * 5, .1, .125)
    p.label((-1.02, D / 2 - .078, 1.95), .22, .286, '@calendar', frame='wood'); p.garland((-1.32, f - .115, 2.76), (1.32, f - .115, 2.76), 74, .09); p.garland((-1.32, f - .11, 2.76), (-1.32, f - .11, 2.2), 14, 0); p.garland((1.32, f - .11, 2.76), (1.32, f - .11, 2.2), 14, 0); p.strings((-1.33, f - .09, 2.34), (0, f - .09, 2.34), 8, .07); p.strings((0, f - .09, 2.34), (1.33, f - .09, 2.34), 8, .07)
    lpg(p, (.95, .35, .06)); extinguisher(p, (W / 2 + .06, D / 2 - .10, .62)); p.box((.03, .1, .05), (W / 2 - .01, D / 2 - .08, .86), 'steelw', .003); p.box((.03, .1, .05), (W / 2 - .01, D / 2 - .08, .64), 'steelw', .003); bin_(p, (-W / 2 - .24, f + .2, 0)); mcb(p, (W / 2 + .01, D / 2 - .1, 1.55), pi / 2); p.quad((W / 2 - .045, f + .034, 1.2), .001, .001, '@red')
    p.box((.5, .3, .035), (.45, .3, .078), 'plank', .004)
    p.quad((.05, f + .17, H + .003), .30, .20, '@red', (-pi / 2, 0, .2), 10, 8, lambda u, v: (0, -.008 - .006 * math.sin(u * 9) * math.sin(v * 7), 0))
@part(lamps=((-.7, -.15, 2.25, 20, COOL), (.7, -.15, 2.25, 20, COOL), (0, -1.2, 2.3, 14, WARM)))
def book_stall(p):
    W, D = 3.0, 1.15; f = -D / 2; p.box((W, D, .08), (0, 0, .04), 'granite', .008)
    # panelled base
    p.box((W - .04, D - .08, .72), (0, .02, .44), 'wood', .004); n = 6
    for i in range(n): x = -W / 2 + (i + .5) * W / n; p.box((W / n - .012, .03, .7), (x, f + .055, .44), 'wood', .006); p.box((W / n - .14, .016, .5), (x, f + .035, .44), 'wood', .012); p.box((W / n - .2, .012, .44), (x, f + .027, .44), 'wood', .006)
    p.box((W + .06, .34, .04), (0, f + .15, .82), 'wood', .01)
    # back wall, posts, shelves with books
    p.box((W - .04, .04, 1.9), (0, D / 2 - .05, 1.4), 'wood', .004)
    for x in (-1, 1): p.box((.07, .07, 1.62), (x * (W / 2 - .04), f + .06, 1.61), 'wood', .008); p.box((.05, D - .12, 1.56), (x * (W / 2 - .04), .03, 1.6), 'wood', .004)
    for z in (1.06, 1.36, 1.66, 1.96):
        p.box((W - .16, .24, .024), (0, D / 2 - .19, z), 'wood', .004); p.box((W - .16, .014, .035), (0, D / 2 - .315, z + .004), 'wood', .003)
        x = -W / 2 + .1
        while x < W / 2 - .3:
            w = rnd.uniform(.3, .62); w = min(w, W / 2 - .1 - x); h = rnd.uniform(.18, .22); u0 = rnd.uniform(0, .3)
            if rnd.random() < .72:
                nn = 7; [p.box((w / nn - .002, .16, h * rnd.uniform(.86, 1.04)), (x + (i + .5) * w / nn, D / 2 - .2 + rnd.uniform(-.01, .01), z + .012 + h * .48), '@cream', .002) for i in range(nn)]; p.quad((x + w / 2, D / 2 - .294, z + .014 + h * .47), w, h * .92, '@spines')
            else: [p.box((.15, .2, .02), (x + .09 + rnd.uniform(-.01, .01), D / 2 - .2, z + .023 + k * .021), '@' + rnd.choice(('maroon', 'blue', 'cream', 'green', 'orange')), .002, (0, 0, rnd.uniform(-.08, .08))) for k in range(rnd.randint(4, 8))]; w = .19
            x += w + .02
    # sloping front rack of magazines, three tiers
    for t in range(3):
        y, z = f + .02 + t * .13, .86 + t * .155; p.box((W - .14, .012, .24), (0, y + .075, z + .10), 'wood', .003, (-.5, 0, 0)); p.box((W - .12, .03, .03), (0, y - .005, z + .002), 'wood', .005)
        for i in range(15): x = -W / 2 + .17 + i * .19; a = rnd.uniform(-.03, .03); k = (i * 5 + t * 7) % 12; [p.box((.155, .004, .205), (x + q * .003, y + .056 + q * .006, z + .115 + q * .004), '@cream', 0, (-.5, a, 0), f'!m{k}' if q == 0 else None) for q in range(3)]
    # hanging rows under the canopy: magazines clipped on a wire, packets of toys
    for y, z, o in ((f - .02, 2.22, 0), ):
        p.tube([(-W / 2 + .05, y, z), (0, y, z - .02), (W / 2 - .05, y, z)], .002, 'wire', 4)
        for i in range(15): x = -W / 2 + .16 + i * .191; a = rnd.uniform(-.05, .05); p.quad((x, y - .006, z - .125), .15, .20, f'!m{(i * 7 + 3) % 12}', (rnd.uniform(-.06, .06), a, rnd.uniform(-.1, .1)), 4, 5, lambda u, v: (0, .01 * math.sin(u * 3) * (1 - v), 0), '@white'); p.box((.012, .016, .03), (x, y - .004, z - .01), '!' + rnd.choice(('red', 'yellow', 'blue', 'green')), .002)
    # newspapers on the ledge
    for i in range(4):
        x = -1.15 + i * .36
        for k in range(5 + i * 2): p.box((.29, .19, .007), (x + rnd.uniform(-.006, .006), f - .10 + rnd.uniform(-.006, .006), .845 + k * .0074), '@cream', .001, (0, 0, rnd.uniform(-.03, .03)))
        p.add([(x - .14, f - .19, .8495 + k * .0074), (x + .14, f - .19, .8495 + k * .0074), (x + .14, f - .012, .8495 + k * .0074), (x - .14, f - .012, .8495 + k * .0074)], [(0, 1, 2, 3)], '@news', [[(0, .5), (1, .5), (1, 1), (0, 1)]])
    p.box((W + .06, .20, .03), (0, f - .08, .825), 'wood', .008); [p.ext([(0, 0), (.02, -.16), (.02, .0)], .03, 'wood', (x, f - .12, .81)) for x in ()]
    for x in np.linspace(-1.3, 1.3, 5): p.ext([(-.15, 0), (0, -.17), (.0, 0)][::1], .03, 'wood', (x, f + .01, .81))
    # open shutters
    for s in (-1, 1):
        with p.at((s * (W / 2 - .02), f + .03, 1.6), (0, 0, s * (pi / 2 + .5) - pi / 2 if s > 0 else -(pi / 2 + .5) + pi / 2)):
            with p.at((s * .32, 0, 0)):
                p.box((.62, .03, 1.42), (0, 0, 0), 'wood', .005); [p.box((.5, .012, .62), (0, q * .018, z), 'wood', .01) for q in (-1, 1) for z in (-.35, .35)]
                for r in range(4):
                    p.tube([(-.28, -.035, .52 - r * .32), (.28, -.035, .52 - r * .32)], .003, 'steelw', 5)
                    for c in range(3): p.quad((-.19 + c * .19, -.034 - .002 * c, .53 - r * .32), .15, .20, f'!m{(r * 3 + c + (6 if s > 0 else 0)) % 12}', (0, rnd.uniform(-.03, .03), 0), 2, 3, lambda u, v: (0, -.01 * (1 - v) * u, 0))
                [p.cyl(.008, .08, (-s * .32, 0, z), 'brass', seg=8) for z in (-.55, 0, .55)]
    roofbox(p, W + .16, D + .34, 2.34, 's_book', 1024 / 140, .44, 'wood', y=-.1, side='cream'); tubelight(p, (-.7, -.1, 2.33)); tubelight(p, (.7, -.1, 2.33)); p.strings((-W / 2, f - .28, 2.33), (W / 2, f - .28, 2.33), 14, .06)
    p.lathe([(0, 0), (.11, 0), (.11, .5), (.115, .505), (.107, .505), (.105, .03), (0, .03)], 'steel', (W / 2 + .25, f + .1, 0), seg=20); [p.tube([(W / 2 + .25 + .05 * math.cos(a), f + .1 + .05 * math.sin(a), .1), (W / 2 + .25 + .09 * math.cos(a), f + .1 + .09 * math.sin(a), .72)], .019, '@news' if a < 2 else '@m3', 8) for a in (0, 1.3, 2.6, 3.9, 5.2)]
    p.box((.32, .30, .03), (-W / 2 - .35, f + .15, .45), 'wood', .008); [p.box((.03, .03, .44), (-W / 2 - .35 + a * .13, f + .15 + b * .12, .22), 'wood', .004) for a in (-1, 1) for b in (-1, 1)]
def wheel(p, at, r=.28, rim='steelw'):
    x, y, z = at; R = (pi / 2, 0, 0); p.lathe([(r - .035, -.012), (r - .012, -.02), (r - .002, -.013), (r, 0), (r - .002, .013), (r - .012, .02), (r - .035, .012)], 'rubber', at, R, 40); p.lathe([(r - .03, .013), (r - .044, .011), (r - .046, 0), (r - .044, -.011), (r - .03, -.013)], rim, at, R, 40); p.lathe([(0, -.05), (.018, -.05), (.02, -.03), (.03, -.025), (.03, .025), (.02, .03), (.018, .05), (0, .05)], 'steelw', at, R, 14)
    for k in range(18): a = k * T / 18; o = .5 * (1 if k % 2 else -1); p.tube([(x + .027 * math.cos(a + o), y + (.022 if k % 4 < 2 else -.022), z + .027 * math.sin(a + o)), (x + (r - .04) * math.cos(a), y, z + (r - .04) * math.sin(a))], .0018, 'chrome', 3, cap=False)
@part(lamps=((0, .1, 1.75, 16, WARM), (-.75, -.2, 1.8, 9, WARM), (.75, -.2, 1.8, 9, WARM)))
def fruit_cart(p):
    W, D, z = 2.0, 1.05, .80; [wheel(p, (x, y, .28)) for x in (-.66, .66) for y in (-.43, .43)]; [p.tube([(x, -.45, .28), (x, .45, .28)], .014, 'steelw', 8) for x in (-.66, .66)]
    for x in (-.66, .66): [p.tube([(x, y, .30), (x - .12 * s, y, z - .1)], .013, 'green', 7) for y in (-.33, .33) for s in (-1, 1)]
    for y in (-.38, .38): p.box((W, .06, .09), (0, y, z - .07), 'plank', .006)
    for i in range(9): p.box((W / 9 - .008, D, .028), (-W / 2 + (i + .5) * W / 9, 0, z - .012), 'plank', .004)
    for y in (-1, 1): p.box((W + .04, .025, .11), (0, y * D / 2, z + .03), 'green', .005); [p.bolt((x, y * (D / 2 + .013), z + .03), .009, rot=(pi / 2 * -y * -1 if y < 0 else -pi / 2, 0, 0)) for x in (-.9, -.3, .3, .9)]
    for x in (-1, 1): p.box((.025, D, .11), (x * W / 2, 0, z + .03), 'green', .005)
    [p.tube(spl([(W / 2, y, z - .04), (W / 2 + .2, y, z + .02), (W / 2 + .32, y, z + .1)], 5), .016, 'steelw', 8) for y in (-.33, .33)]; p.tube([(W / 2 + .32, -.40, z + .1), (W / 2 + .32, .40, z + .1)], .017, 'wood', 10)
    p.quad((0, -D / 2 - .014, z + .03), W * .98, .075, '@red'); [p.quad((x, -D / 2 - .0155, z + .03), .34, .066, '@' + t) for x, t in ((-.7, 'x3'), (.7, 'x3'))] if 0 else 0
    p.valance(-W / 2, W / 2, -D / 2 - .02, z - .01, .12, 14, ('green', 'yellow'))
    # sloped green cloth bed
    p.quad((0, .02, z + .08), W - .06, D - .05, '@green', (-pi / 2 + .12, 0, 0), 24, 12, lambda u, v: (0, -.006 * math.sin(u * 40) * math.sin(v * 13), 0)); h = lambda y: z + .085 + (y) * .12
    rn = lambda: (rnd.uniform(0, 3), rnd.uniform(0, 3), 0)
    ap = lambda pr, k, r: (lambda q: (p.ell(q, (r, r, r * .93), k, 10, 6, (rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), 0), .025, lambda t: 1 - .0 * t), p.tube([(q[0], q[1], q[2] + r * .8), (q[0] + .004, q[1], q[2] + r * 1.15)], .0015, '@brown', 3)) if pr else p.ell(q, (r, r, r * .95), k, 10, 6, rn(), .02))
    p.pile((-.66, -.24, h(-.24)), ap(0, '!f_orange', .036), .036, 7, 5, 4); p.pile((-.10, -.26, h(-.26)), ap(1, '!f_apple', .037), .037, 6, 4, 3); p.pile((.38, -.27, h(-.27)), ap(1, '@f_guava', .036), .036, 6, 4, 3); p.pile((-.10, .10, h(.1) + .01), ap(1, '!f_pome', .042), .042, 5, 3, 3)
    for i in range(5): p.ell((.44 + (i % 3) * .15 - .12, .06 + (i // 3) * .15, h(.1) + .06), (.065, .065, .125), '@f_papaya', 14, 9, (pi / 2 + .2, 0, rnd.uniform(-.4, .4) + pi / 2 * (i > 2)), .03, lambda t: 1 - .28 * t)
    def bananas(at, rz, n=6):
        with p.at(at, (0, 0, rz)):
            for l in range(2):
                for i in range(n - l):
                    a = (i - (n - l - 1) / 2) * .40; c = Vector((math.sin(a), -math.cos(a), 0)); k = 1 - .22 * l; u = lambda r, z: c * (r * k) + Vector((0, 0, z + .012 * (1 - l) + rnd.uniform(-.003, .003))); p.tube(spl([u(.008, .155), u(.045, .158), u(.088, .122), u(.104, .070), u(.094, .022), u(.086, .006)], 2), lambda t: .0045 + .0135 * max(0, math.sin(pi * min(1, .08 + t * .94))) ** .55, '!f_banana', 7)
            p.cyl(.013, .05, (0, .006, .175), '@brown', (.3, 0, 0), 7)
    for i in range(6): bananas((-.86 + (i % 3) * .235 + (i // 3) * .06, .24 + (i // 3) * .17, h(.3 + (i // 3) * .15)), rnd.uniform(-.25, .25), 7)
    for q in range(3): cx, cy = .16 + q * .13, .36; [p.ell((cx + rnd.uniform(-.045, .045), cy + rnd.uniform(-.06, .06), h(.36) + rnd.uniform(.01, .06)), .0125, '!' + ('purple' if q != 1 else 'lime'), 6, 4) for _ in range(30)]; p.tube([(cx, cy, h(.36) + .05), (cx + .01, cy + .02, h(.36) + .1)], .003, '@leaf', 4)
    [p.ell((.80 + x, y, h(y) + z), (.078, .078, .088), '!f_green', 14, 9, (rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), 0), .02, lambda t: 1 - .1 * t) for x, y, z in ((-.08, -.36, .07), (.09, -.35, .07), (-.08, -.19, .07), (.09, -.18, .07), (0, -.27, .19))]
    # cut papaya and price cards
    for x, t in ((-.66, 0), (-.1, 1), (.38, 2)): p.box((.13, .004, .06), (x, -.46, h(-.46) + .065), '@white', .001, (-.2, 0, rnd.uniform(-.1, .1)), f'@pr{t}'); p.tube([(x, -.455, h(-.46)), (x, -.455, h(-.46) + .06)], .003, '@tan', 4)
    # canopy: four poles and a sagging striped cloth
    for x in (-1, 1):
        for y in (-1, 1): p.tube([(x * .95, y * .49, z), (x * .95, y * .49, 1.98 + (.12 if y > 0 else 0))], .014, 'steelw', 8)
    for y in (-1, 1): p.tube([(-1.02, y * .49, 1.98 + (.12 if y > 0 else 0)), (1.02, y * .49, 1.98 + (.12 if y > 0 else 0))], .012, 'steelw', 8)
    n = 12
    for i in range(n): p.quad((-1.08 + (i + .5) * 2.16 / n, 0, 2.05), 2.16 / n, 1.12, '@' + ('blue' if i % 2 else 'cream'), (-pi / 2 + .12, 0, 0), 4, 12, lambda u, v, i=i: (0, .05 * math.sin(pi * v) * (.6 + .4 * abs(math.sin(pi * 1 * (i + u) / n * 2))), 0), '@' + ('blue' if i % 2 else 'cream'))
    p.valance(-1.08, 1.08, -.555, 1.985, .12, 12, ('cream', 'blue')); p.strings((-1, -.50, 1.93), (1, -.50, 1.93), 9, .05)
    p.tube([(0, .1, 2.02), (0, .1, 1.86)], .003, 'wire', 4); p.lathe([(.013, -.05), (.016, 0), (.012, .03), (0, .03)], '!black', (0, .1, 1.86), seg=10); p.ell((0, .1, 1.785), (.034, .034, .042), 'bulb', 14, 9)
    # beam scale hung from the canopy
    x, y = .80, -.34; p.tube([(x, y, 1.97), (x, y, 1.62)], .002, 'wire', 4); p.box((.40, .008, .014), (x, y, 1.60), 'brass', .002, (0, .05, 0)); p.lathe([(0, 0), (.012, 0), (.012, .05), (0, .055)], 'brass', (x, y, 1.6), seg=10)
    for s in (-1, 1):
        px, pz = x + s * .19, 1.60 - s * .01; [p.tube([(px, y, pz), (px + .09 * math.cos(a), y + .09 * math.sin(a), pz - .30)], .0012, 'steelw', 3, cap=False) for a in (.5, 2.6, 4.7)]; p.lathe([(0, .0), (.05, .003), (.085, .017), (.098, .03), (.1, .03), (.086, .012), (.05, -.003), (0, -.006)][::-1], 'brass', (px, y, pz - .33), seg=24)
        if s < 0: [p.ell((px + a, y + b, pz - .29), .034, '!f_orange', 9, 6) for a, b in ((-.035, 0), (.03, .03), (.02, -.035))]
        else: p.cyl(.028, .045, (px, y, pz - .30), 'iron', seg=8); p.cyl(.02, .03, (px + .05, y + .01, pz - .305), 'iron', seg=8)
    p.lathe([(0, 0), (.13, 0), (.19, .16), (.2, .165), (.19, .17), (.13, .02), (0, .015)], '@tan', (.45, .15, .30), seg=20, disp=lambda a, i, r, z: .004 * math.sin(a * 24 + i * pi)); p.box((1.2, .7, .02), (0, 0, .29), 'plank', .004); [p.box((.36, .3, .22), (-.36 + i * .02, .05, .41), '@carton', .004, (0, 0, .08), '@carton') for i in (0,)]
@part(lamps=((-.55, -.1, 2.2, 16, COOL), (.6, -.1, 2.2, 16, COOL), (0, -1.2, 2.2, 10, WARM), (-.55, -.35, 1.35, 1.5, COOL)))
def snack_counter(p):
    W, D = 2.7, .95; f = -D / 2; H = counter(p, 1.75, .62, .92, (-.45, f + .32), 'white', 'green', 3); p.box((W, D, .05), (0, 0, .025), 'granite', .006); p.box((W - .04, .035, 2.2), (0, D / 2 - .02, 1.15), 'white', .004)
    for x in (-W / 2 + .03, W / 2 - .03): p.box((.045, .045, 2.25), (x, D / 2 - .06, 1.17), 'steel', .005); p.box((.045, .045, 1.3 if x < 0 else 2.2), (x, f + .06, 1.62 if x < 0 else 1.17), 'steel', .005)
    roofbox(p, W + .1, D + .22, 2.28, 's_snack', 1024 / 140, .40, 'green', y=-.05); tubelight(p, (-.6, 0, 2.27)); tubelight(p, (.65, 0, 2.27)); p.strings((-W / 2, f - .13, 2.27), (W / 2, f - .13, 2.27), 13, .06)
    # curved-glass display
    x0, x1, y0 = -1.28, .02, f + .06; cw = x1 - x0; cx = (x0 + x1) / 2; prof = spl([(y0, H), (y0 - .015, H + .16), (y0 + .03, H + .34), (y0 + .14, H + .44), (y0 + .26, H + .46)], 4); v = [(x, q[0], q[1]) for x in (x0, x1) for q in [(a.x, a.y) for a in [Vector(k) for k in prof]]]; n = len(prof); p.add(v, [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], 'glass')
    p.box((cw + .04, .03, .03), (cx, y0, H + .012), 'steel', .005); p.box((cw + .04, .27, .02), (cx, y0 + .38, H + .465), 'steel', .005); p.box((cw, .012, .012), (cx, y0 + .27, H + .448), 'tube', .003); p.box((cw, .46, .02), (cx, y0 + .27, H + .01), 'steel', .003)
    for x in (x0, x1): p.add([(x, a[0], a[1]) for a in prof] + [(x, y0 + .5, H + .46), (x, y0 + .5, H)], [tuple(range(n + 2))[::(1 if x > 0 else -1)]], 'glass'); p.tube([(x, a[0], a[1]) for a in prof] + [(x, y0 + .5, H + .46), (x, y0 + .5, H)], .008, 'steel', 6)
    p.shelf(cx, y0 + .31, H + .24, cw - .02, .3); Z = (H + .02, H + .245)
    for i in range(4): p.tray((x0 + .17 + i * .32, y0 + .25, Z[0]), .29, .38)
    p.pile((x0 + .17, y0 + .25, Z[0]), lambda q: p.samosa((q[0], q[1], q[2] - .034)), .036, 3, 4, 2, .05); p.pile((x0 + .49, y0 + .25, Z[0] + .002), p.vada, .029, 4, 5, 2); p.pav((x0 + .81, y0 + .25, Z[0] + .003), 4, 5, .064); [p.box((.075, .05, .035), (x0 + 1.03 + (i % 3) * .085, y0 + .11 + (i // 3) * .065, Z[0] + .02), '@' + ('garlic', 'yellow', 'pink', 'cream')[(i // 3) % 4], .006) for i in range(15)]
    boxrow(p, x0 + .03, x1 - .03, y0 + .27, Z[1], ['x0', 'x1', 'x2', 'x3'], .15, .06, .1, 3); boxrow(p, x0 + .1, x1 - .1, y0 + .4, H + .476, ['x2', 'x0', 'x1'], lv=3)
    for i in range(4): p.jar((.12 + i * .1 if i < 3 else .17, f + .12 + (i == 3) * .13, H), .046, .15, (('red', 'yellow', 'lime'), 'bis', ('pink', 'orange', 'white'), 'bis')[i], ('blue', 'red', 'green', 'yellow')[i])
    paystand(p, (.33, f + .32, H), -.2)
    # visi cooler
    kx, kw, kd, kh = .92, .72, .62, 1.96; p.box((kw, kd - .06, kh), (kx, f + .38, .06 + kh / 2), 'red', .012) if 0 else None; p.box((kw, .03, kh), (kx, f + .66, .06 + kh / 2), 'dark', .005); [p.box((.035, kd - .06, kh), (kx + s * (kw / 2 - .018), f + .38, .06 + kh / 2), 'white', .008) for s in (-1, 1)]; p.box((kw, kd - .05, .30), (kx, f + .38, .06 + .15), 'white', .008); p.box((kw, kd - .05, .24), (kx, f + .38, .06 + kh - .12), 'white', .01); p.louvre((kx, f + .098, .2), kw - .12, .2, 7, 'dark'); p.box((kw - .03, .012, .20), (kx, f + .091, .06 + kh - .12), 'blue', .004); p.quad((kx, f + .0842, .06 + kh - .12), kw - .07, .178, '~b3', nx=3)
    p.box((kw - .07, .01, 1.38), (kx, f + .64, 1.05), '@white', 0); dz0, dz1 = .37, .06 + kh - .25; p.frame(kx - kw / 2 + .02, kx + kw / 2 - .02, f + .085, f + .105, dz0, dz1, 'dark', .034); p.quad((kx, f + .09, (dz0 + dz1) / 2), kw - .1, dz1 - dz0 - .06, 'glass'); p.tube([(kx - kw / 2 + .05, f + .06, .85), (kx - kw / 2 + .05, f + .045, .88), (kx - kw / 2 + .05, f + .045, 1.27), (kx - kw / 2 + .05, f + .06, 1.3)], .009, 'chrome', 8); [p.tube([(kx + s * (kw / 2 - .045), f + .13, .42), (kx + s * (kw / 2 - .045), f + .13, 1.7)], .008, 'tube', 6) for s in (-1, 1)]
    for r in range(5):
        zz = .40 + r * .272; [p.box((kw - .1, .006, .006), (kx, f + .15 + k * .045, zz), 'chrome', 0) for k in range(9)]; p.box((kw - .1, .006, .022), (kx, f + .135, zz + .006), 'white', .001)
        for i in range(8):
            for k in range(2):
                q = (kx - .265 + i * .0755, f + .19 + k * .085, zz + .004); lab = ('b0', 'b2', 'b1', 'b4', 'b3')[(r + i // 3) % 5]
                if r in (0, 3): p.bottle(q, 'b3' if r == 0 else lab, 'blue' if r == 0 else 'red', .235, .033, None if lab == 'b3' or r == 0 else {'b0': 'brown', 'b2': 'orange', 'b1': 'lime', 'b4': 'yellow'}[lab], 10)
                elif r == 4: p.box((.062, .05, .11), (q[0], q[1], q[2] + .055), '@yellow', .004, (0, 0, 0), '!b4' if i % 2 else '!b5')
                else: p.can(q, lab, seg=10); (p.can((q[0], q[1], q[2] + .115), lab, seg=10) if k == 0 else 0)
    for i in range(3): p.box((W * .5, .2, .016), (-.5, D / 2 - .13, 1.5 + i * .27), 'steel', .003)
    [p.packet((-1.1 + i * .108, D / 2 - .16 + (i % 2) * .025, 1.5 + r * .27 + .1), .12, .175, f'!p{(i // 2 + r * 4) % 12}', (-.12, 0, rnd.uniform(-.08, .08)), .026) for r in range(3) for i in range(12)]
    for i, x in enumerate((-1.27, -1.15, -1.03)): hang_strip(p, x, f - .02, 2.24, [f'p{(i * 3 + 2) % 12}'] * 4, .1, .125)
    p.label((-.72, f - .02, 2.05), .001, .001, '@red'); p.label((.33, f + .01, 1.98), .25, .347, '@menu', frame='wood', t=.014); p.tube([(.33, f + .02, 2.16), (.33, f + .02, 2.28)], .003, 'wire', 4); bin_(p, (-W / 2 - .22, f + .22, 0), 'blue'); mcb(p, (-W / 2 - .0, .1, 1.5), -pi / 2)
@part(lamps=((-.3, -.42, 2.0, 7, COOL), (.25, -.75, 2.15, 10, COOL)))
def water_atm(p):
    W, D, H = 1.15, .75, 2.15; f = -D / 2; p.box((W + .1, D + .1, .1), (0, 0, .05), 'granite', .01); p.box((W, D - .05, .79), (0, .025, .495), 'steel', .010); p.box((W, D - .05, H - 1.44), (0, .025, (H + 1.44) / 2), 'steel', .010); p.box((W, D - .33, .60), (0, .165, 1.17), 'steel', .004); p.box((W / 2 - .19, D - .05, .60), (.383, .025, 1.17), 'steel', .004); p.box((.05, D - .05, .60), (-.549, .025, 1.17), 'steel', .004)
    # front: lower door, alcove, upper panel
    p.box((W - .03, .02, .72), (0, f + .005, .49), 'steel', .006); [p.box((W / 2 - .045, .014, .64), (s * (W / 4 - .006), f - .01, .49), 'steel', .008) for s in (-1, 1)]; [p.louvre((s * W / 4, f - .019, .36), .3, .16, 6) for s in (-1, 1)]; [p.lathe([(0, .012), (.012, .012), (.016, .006), (.018, 0)][::-1], 'chrome', (s * .06, f - .018, .56), (pi / 2, 0, 0), 14) for s in (-1, 1)]
    ax0, ax1, az0, az1 = -.52, .18, .90, 1.42; [p.box((a, .06, b), (x, f + .02, z), 'steel', .006) for a, b, x, z in ((.05, .62, -.548, 1.16), (W / 2 - .19, .62, .385, 1.16), (W, .06, 0, .88), (W, .06, 0, 1.45))]
    p.box((ax1 - ax0, .012, az1 - az0), ((ax0 + ax1) / 2, f + .28, (az0 + az1) / 2), 'steel', 0); [p.box((.012, .28, az1 - az0), (x, f + .14, (az0 + az1) / 2), 'steel', 0) for x in (ax0, ax1)]; p.box((ax1 - ax0, .28, .012), (-.17, f + .14, az1), 'steel', 0); p.box((ax1 - ax0, .30, .03), (-.17, f + .12, az0 - .0), 'steel', .004); [p.box((ax1 - ax0 - .06, .008, .008), (-.17, f + .02 + i * .022, az0 + .021), 'chrome', .001) for i in range(11)]
    for x in (-.35, .02): p.cyl(.022, .02, (x, f + .268, 1.28), 'chrome', (pi / 2, 0, 0), 16); p.tube(spl([(x, f + .26, 1.28), (x, f + .18, 1.285), (x, f + .13, 1.27), (x, f + .125, 1.22)], 6), .011, 'chrome', 12); p.cyl(.015, .02, (x, f + .125, 1.215), 'chrome', seg=12); p.box((.018, .05, .01), (x, f + .2, 1.315), '!blue', .003)
    p.bottle((-.35, f + .125, az0 + .026), 'b3', 'blue', .245, .035); p.box((ax1 - ax0 - .1, .02, .012), (-.17, f + .05, az1 - .012), 'tube', .003); p.lathe([(.024, .001), (.034, .09), (.0352, .0905), (.033, .09), (.023, .004), (0, .004)], '@white', (.02, f + .125, az0 + .026), seg=18)
    # control column
    p.box((.27, .014, .5), (.385, f - .014, 1.16), '!dgrey', .006); p.box((.22, .008, .056), (.385, f - .022, 1.345), '!black', .003); p.quad((.385, f - .0265, 1.345), .205, .038, '^led_w')
    for i in range(5): p.box((.05, .012, .034), (.325, f - .024, 1.27 - i * .052), '!skyblue', .006); p.box((.05, .012, .034), (.445, f - .024, 1.27 - i * .052), '!white' if i < 4 else '!red', .006); p.cyl(.004, .006, (.385, f - .023, 1.27 - i * .052), 'ledg' if i == 2 else '@dgrey', (pi / 2, 0, 0), 8)
    p.box((.09, .02, .014), (.385, f - .024, .975), 'chrome', .003); p.box((.05, .002, .004), (.385, f - .0345, .975), '@black', 0); p.lathe([(0, .008), (.024, .008), (.027, .003), (.028, 0)][::-1], '!red', (.472, f - .02, .975), (pi / 2, 0, 0), 16) if 0 else None
    # upper graphics
    p.box((W - .03, .016, .60), (0, f - .0, 1.79), 'blue', .006); p.quad((-.155, f - .0095, 1.70), .76, .38, '@w_side', crop=(0, .42, 1, .92)); p.label((.41, f - .012, 1.70), .26, .325, '!w_rates', frame='steel'); p.box((W + .06, .16, .30), (0, f - .02, H + .12), 'white', .014); p.quad((0, f - .1012, H + .12), 1.06, .265, '~s_water', nx=3); p.box((W + .1, D + .1, .03), (0, 0, H + .02), 'white', .008); p.box((W + .12, .34, .025), (0, f - .1, H - .035), 'blue', .006)
    [p.quad((s * (W / 2 + .0015), .03, 1.25), D - .16, D - .16, '@w_side', (0, 0, s * pi / 2)) for s in (-1, 1)]; p.louvre((W / 2 + .004, .03, .45), .45, .4, 12, 'steel', (0, 0, pi / 2)); p.louvre((-W / 2 - .004, .03, .45), .45, .4, 12, 'steel', (0, 0, -pi / 2))
    p.tube(spl([(W / 2 - .1, D / 2 + .03, .16), (W / 2 - .1, D / 2 + .05, .5), (W / 2 - .1, D / 2 + .05, 1.6), (W / 2 - .1, D / 2 + .05, 2.3)], 3), .016, 'blue', 8); p.tube([(W / 2 - .18, D / 2 + .05, .1), (W / 2 - .18, D / 2 + .05, 2.4)], .013, 'white', 8); p.lathe([(0, 0), (.24, 0), (.25, .02), (.25, .34), (.23, .37), (.10, .40), (.1, .44), (0, .45)], '!black', (0, .06, H + .03), seg=28, disp=lambda a, i, r, z: 0); [p.lathe([(.248, z), (.256, z + .012), (.248, z + .024)], '!black', (0, .06, H + .03), seg=28) for z in (.08, .16, .24)]
    [p.bolt((sx * (W / 2 - .03), f - .006 - .0, z), .007) for sx in (-1, 1) for z in (.16, .82, 1.52, 2.06)]; bin_(p, (-W / 2 - .24, f + .18, 0), 'blue'); p.box((.34, .3, .02), (.36, f - .2, .012), '!dgrey', .004) if 0 else None
@part(lamps=((0, -.1, 2.05, 18, WARM), (-.5, -.9, 2.05, 7, WARM), (.5, -.9, 2.05, 7, WARM)))
def vada_pav_stall(p):
    W, D = 1.7, .85; f = -D / 2; z0 = .14; [(p.lathe([(.035, -.014), (.055, -.014), (.06, -.008), (.06, .008), (.055, .014), (.035, .014)], 'rubber', (x, y, .06), (pi / 2, 0, 0), 20), p.cyl(.036, .02, (x, y, .06), 'steelw', (pi / 2, 0, 0), 14), p.box((.05, .05, .02), (x, y, .13), 'steelw', .003), [p.box((.04, .004, .09), (x, y + s * .02, .09), 'steelw', .002) for s in (-1, 1)]) for x in (-.72, .72) for y in (-.33, .33)]
    with p.at((0, 0, .04)): H = counter(p, W, D, .90, (0, 0), 'steel', 'yellow', 3, 'steel') + .04
    p.quad((0, f - .0195, .50), 1.0, 1.0 * 170 / 900, '!s_vada'); roofbox(p, W + .16, D + .2, 2.12, 's_vada', 900 / 170, .36, 'yellow', side='red')
    for x in (-1, 1): [p.box((.034, .034, 1.24), (x * (W / 2 - .03), y, H + .6), 'steel', .004) for y in (f + .03, D / 2 - .03)]
    # striped awning out front
    n = 14
    for i in range(n): p.quad((-.93 + (i + .5) * 1.86 / n, f - .36, 2.03), 1.86 / n, .55, '@' + ('red' if i % 2 else 'white'), (-pi / 2 + .42, 0, 0), 2, 6, lambda u, v: (0, .018 * math.sin(pi * v), 0), '@' + ('red' if i % 2 else 'white'))
    p.valance(-.93, .93, f - .615, 1.925, .10, 14, ('white', 'red')); [p.tube([(x * .9, f - .02, 2.12), (x * .9, f - .61, 1.925), (x * .9, f - .03, 1.72)], .009, 'steelw', 7) for x in (-1, 1)]; p.tube([(-.93, f - .61, 1.925), (.93, f - .61, 1.925)], .009, 'steelw', 7); p.strings((-.9, f - .58, 1.88), (.9, f - .58, 1.88), 9, .06)
    # kadhai on a burner
    b = stove(p, (.50, .08, H), .5, .5, 1)[0]; kx, ky, kz = b; dn = lambda a, i, r, z: .0015 * math.sin(a * 5 + i); p.lathe([(0, .004), (.06, 0), (.13, .03), (.18, .075), (.205, .12), (.215, .123), (.215, .128), (.203, .127), (.176, .08), (.125, .036), (.06, .008), (0, .01)], 'iron', b, seg=40, disp=dn); p.lathe([(0, .078), (.09, .0785), (.171, .078)][::-1], '!f_oil', b, seg=36); [p.tube(arc3((kx + s * .222, ky, kz + .125), .035, 0, T, 14, 'YZ')[:-1], .006, 'iron', 7, True) for s in (-1, 1)]
    for i in range(9): a = i * 2.4; r = .02 + .013 * i; p.vada((kx + r * math.cos(a), ky + r * math.sin(a), kz + .082), .026)
    [p.ell((kx + r * math.cos(a), ky + r * math.sin(a), kz + .078), (.006, .006, .003), '!gold', 6, 4) for r, a in ((rnd.uniform(.03, .165), rnd.uniform(0, T)) for _ in range(40))]
    jh = b[0] - .06, b[1] - .11, b[2] + .10; p.lathe([(0, 0), (.055, .002), (.066, .012), (.068, .012), (.056, -.002), (0, -.004)][::-1], 'steel', jh, (.3, .25, 0), 20); p.tube(spl([(jh[0], jh[1] - .06, jh[2] + .02), (jh[0] - .03, jh[1] - .15, jh[2] + .09), (jh[0] - .06, jh[1] - .27, jh[2] + .2)], 5), .006, 'steel', 7); p.empty('vada_pav_stall_steam', (kx, ky, kz + .15))
    # vadas, bread slabs, chutneys, chillies
    p.tray((-.02, -.14, H), .42, .36, h=.03); p.pile((-.02, -.14, H + .003), p.vada, .029, 7, 6, 4); p.quad((-.02, -.14, H + .004), .5, .42, '@news', (-pi / 2, 0, .1), 4, 4, lambda u, v: (0, -.03 * max(0, abs(u - .5) * 2 - .8) * 4, 0))
    for l in range(4): p.pav((-.62, .14, H + .006 + l * .046), 4, 3, .066); p.pav((-.36, .24, H + .006 + l * .046), 3, 2, .066) if l < 3 else None
    p.tray((-.42, .16, H), .78, .36, 'alu', .02)
    for i, (c, k) in enumerate((('chutney_g', 1), ('garlic', 0), ('chutney_r', 1))): q = (-.68 + i * .135, -.23, H); p.lathe([(0, 0), (.045, 0), (.056, .02), (.06, .075), (.064, .078), (.06, .08), (.056, .072), (.054, .06)], 'steel', q, seg=24); p.lathe([(0, .062), (.02, .064), (.055, .058)][::-1], ('!' if k else '@') + c, q, seg=20, disp=lambda a, i, r, z: .002 * math.sin(a * 5)); p.tube([(q[0] + .01, q[1], q[2] + .06), (q[0] + .05, q[1] + .03, q[2] + .15)], .003, 'steel', 6)
    p.tray((-.33, -.26, H), .16, .16, h=.018); [p.tube(spl([(x, y, H + .012 + h), (x + .025 * c, y + .025 * s, H + .02 + h), (x + .055 * c, y + .055 * s, H + .012 + h)], 3), lambda t: .0055 * (1 - t) ** .5 + .001, '!f_green', 6) for x, y, h, c, s in ((-.33 + rnd.uniform(-.05, .03), -.26 + rnd.uniform(-.05, .03), rnd.uniform(0, .02), math.cos(q), math.sin(q)) for q in (rnd.uniform(-.5, 2) for _ in range(22)))]
    # glass sneeze guard, paper squares, till, bulb
    p.quad((-.12, f + .05, H + .17), 1.42, .34, 'glass'); p.box((1.44, .018, .018), (-.12, f + .05, H + .345), 'steel', .003); [p.box((.016, .016, .35), (x, f + .05, H + .175), 'steel', .002) for x in (-.83, .59)]; p.box((1.44, .12, .008), (-.12, f + .08, H + .355), 'steel', .002)
    for i in range(16): p.box((.16, .13, .0012), (.40 + rnd.uniform(-.005, .005), -.33, H + .002 + i * .0016), '@news', 0, (0, 0, rnd.uniform(-.08, .08)))
    p.jar((.58, f + .08, H + .0), .04, .13, ('garlic', 'maroon')); paystand(p, (.73, f + .10, H)); p.tube([(0, 0, 2.13), (0, 0, 1.93)], .003, 'wire', 4); p.lathe([(.014, -.03), (.017, .02), (.012, .04), (0, .04)], '!black', (0, 0, 1.92), seg=10); p.ell((0, 0, 1.86), (.032, .032, .04), 'bulb', 14, 9); p.lathe([(.02, .05), (.05, .035), (.12, 0), (.122, -.002)][::-1], '!green', (0, 0, 1.92), seg=24)
    p.garland((-.9, f - .11, 2.46), (.9, f - .11, 2.46), 50, .08); hang_strip(p, -W / 2 + .1, f + .0, 2.05, ['p4'] * 3); hang_strip(p, W / 2 - .1, f + .0, 2.05, ['p5'] * 3); lpg(p, (W / 2 + .24, .12, 0)); p.quad((W / 2 + .003, 0, .5), .28, .28, '@w_side', (0, 0, pi / 2)) if 0 else None; bin_(p, (-W / 2 - .22, -.1, 0), 'green')
@part(lamps=((-.4, -1.2, 2.6, 34, COOL),))
def parcel_stack(p):
    for y in (-.5, 0, .5): p.box((1.9, .1, .09), (0, y, .062), 'plank', .005); 
    for i in range(9): p.box((.17, 1.2, .022), (-.86 + i * .215, 0, .118), 'plank', .003); p.box((.17, 1.2, .018), (-.86 + i * .215, 0, .009), 'plank', .003) if i % 4 == 0 else 0
    Z = .13
    def bale(at, s, col, rz=0., seed=0, lab=True):
        """Stitched cloth bale: superellipsoid with sag, seam stitches, rope and stencilled tag."""
        nu, nv = 40, 22; v = []; e = .32; sg = lambda q, k: math.copysign(abs(q) ** k, q)
        for j in range(nv + 1):
            b = -pi / 2 + pi * j / nv
            for i in range(nu): a = T * i / nu; x, y, z = sg(math.cos(b), e) * sg(math.cos(a), e), sg(math.cos(b), e) * sg(math.sin(a), e), sg(math.sin(b), e); w = 1 + .016 * math.sin(a * 6 + j * .7 + seed) + .012 * math.sin(a * 11 - j * 1.3 + seed * 2); v.append((x * s[0] / 2 * w, y * s[1] / 2 * w, z * s[2] / 2 * (1 + .02 * math.sin(a * 3 + seed)) - .02 * (z > 0) * (1 - abs(x))))
        f = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]
        with p.at((at[0], at[1], at[2] + s[2] / 2), (0, 0, rz)):
            p.add(v, f, col)
            for x in (-.28, .28):
                p.tube([(x * s[0] + .004 * math.sin(k), 1.02 * s[1] / 2 * sg(math.cos(k * T / 36), .32), 1.02 * s[2] / 2 * sg(math.sin(k * T / 36), .32)) for k in range(36)], .006, '@rope', 5, True)
            p.tube([(1.02 * s[0] / 2 * sg(math.cos(k * T / 40), .32), 1.02 * s[1] / 2 * sg(math.sin(k * T / 40), .32), .02) for k in range(40)], .006, '@rope', 5, True); p.ell((-.28 * s[0], -s[1] / 2 * 1.02, .02), (.018, .012, .016), '@rope', 8, 6)
            for k in range(14): p.box((.004, .004, .022), (-s[0] * .42 + k * s[0] * .065, -s[1] / 2 * 1.012, s[2] * .33), '@brown', 0, (0, .4, 0))
            if lab: p.quad((.02 * s[0], -s[1] / 2 * 1.035, -.05), .2, .133, '@tag', (0, .04, 0), 3, 3)
    def carton(at, s, rz=0., tape=True):
        with p.at((at[0], at[1], at[2] + s[2] / 2), (0, 0, rz)):
            p.box(s, (0, 0, 0), '@tan', .006, (0, 0, 0), '@carton'); [p.quad((q * (s[0] / 2 + .001), 0, 0), s[1] - .014, s[2] - .014, '@carton', (0, 0, q * pi / 2)) for q in (-1, 1)]; p.box((s[0] - .01, .055, .002), (0, 0, s[2] / 2 + .0005), '!tan', 0); p.box((s[0] - .01, .003, .001), (0, 0, s[2] / 2 + .002), '@brown', 0)
            for x in (-.25, .25): p.box((.013, s[1] + .006, s[2] + .006), (x * s[0], 0, 0), '!blue', .001); p.box((.026, .008, .018), (x * s[0], -s[1] / 2 - .004, .05), 'steelw', .001)
            p.quad((s[0] * .02, -s[1] / 2 - .0062, .01), .15, .1, '@tag')
    bale((-.5, -.22, Z), (.82, .62, .46), 'fabric', .03, 1); bale((.42, -.24, Z), (.86, .6, .5), 'fabw', -.02, 2); carton((-.62, .34, Z), (.6, .44, .46)); carton((.06, .36, Z), (.62, .42, .5), .04); carton((.66, .34, Z), (.5, .44, .42), -.05)
    bale((-.48, -.2, Z + .45), (.72, .52, .38), 'fabw', -.06, 4); carton((.24, -.2, Z + .49), (.46, .4, .34), .08); carton((.7, -.18, Z + .49), (.36, .36, .28), -.1); carton((-.5, .34, Z + .46), (.52, .4, .36), -.05); bale((.3, .34, Z + .5), (.8, .46, .34), 'fabric', .05, 7, False)
    # thermocol fish box and steel trunk on top
    with p.at((-.45, -.18, Z + .83), (0, 0, .1)): p.box((.56, .36, .2), (0, 0, .1), 'blue', .012); p.box((.57, .37, .05), (0, 0, .225), 'blue', .012); [p.box((.03, .372, .012), (x, 0, .2), 'steelw', .003) for x in (-.18, .18)]; [p.box((.045, .012, .055), (x, -.19, .195), 'brass', .003) for x in (-.18, .18)]; p.tube(spl([(-.05, -.19, .13), (-.04, -.215, .125), (.04, -.215, .125), (.05, -.19, .13)], 4), .005, 'steelw', 7); [p.ell((x, y, z), .012, 'steelw', 8, 5) for x in (-.275, .275) for y in (-.175, .175) for z in (.012, .24)]; p.quad((.0, -.1812, .07), .15, .1, '@tag')
    with p.at((.32, -.16, Z + .83), (0, 0, -.12)): p.box((.42, .32, .16), (0, 0, .08), '@white', .014); p.box((.43, .33, .05), (0, 0, .188), '@white', .014); [p.box((.05, .336, .22), (x, 0, .105), '!tan', .002) for x in (-.1, .1)]; p.quad((0, -.1612, .08), .14, .09, '@tag')
    p.empty('parcel_stack_top', (0, 0, Z + 1.05))
@part(lamps=((-.0, -.55, 2.55, 16, WARM), (.9, -.6, 2.4, 9, COOL)))
def station_master_door(p):
    # wall slice 2.6 m wide with door, lamp, bell, boards. Back at y=+.12
    W, H, dw, dh = 2.6, 3.0, 1.0, 2.15; f = 0
    for a, b, x, z in (((W - dw - .12) / 2, H, -(W + dw + .12) / 4, H / 2), ((W - dw - .12) / 2, H, (W + dw + .12) / 4, H / 2), (dw + .12, H - dh - .55, 0, (H + dh + .55) / 2)):
        p.box((a, .14, b), (x, .05, z), 'plaster', 0)
    for x in (-(W + dw + .12) / 4, (W + dw + .12) / 4): p.box(((W - dw - .12) / 2, .012, 1.0), (x, -.022, .62), 'dado', .002); p.box(((W - dw - .12) / 2, .018, .03), (x, -.026, 1.13), 'cream', .004); p.box(((W - dw - .12) / 2, .03, .14), (x, -.03, .07), 'granite', .005)
    p.box((dw + .3, .42, .05), (0, -.05, .025), 'tile', .008)
    for s in (-1, 1): p.box((.09, .18, dh + .5), (s * (dw / 2 + .045), .03, (dh + .5) / 2 + .05), 'wood', .008); p.box((.03, .02, dh + .5), (s * (dw / 2 + .075), -.068, (dh + .5) / 2 + .05), 'wood', .006)
    p.box((dw + .24, .19, .09), (0, .025, dh + .56), 'wood', .008); p.box((dw, .12, .06), (0, .03, dh + .08), 'wood', .006); p.quad((0, .03, dh + .315), dw, .40, 'glass'); p.box((dw, .01, .42), (0, .08, dh + .31), '@cream', 0); [p.box((.016, .03, .42), (x, .01, dh + .31), 'wood', .003) for x in (-.25, 0, .25)]; [p.tube([(-dw / 2, -.012, z), (dw / 2, -.012, z)], .006, 'iron', 6) for z in (dh + .2, dh + .3, dh + .4)]
    for s in (-1, 1): # double leaf, right leaf slightly ajar
        with p.at((s * dw / 2, .03, .05), (0, 0, 0 if s < 0 else -.22)):
            with p.at((-s * dw / 4, 0, 0)):
                w = dw / 2 - .006; [p.box((.085, .042, dh), (q * (w / 2 - .0425), 0, dh / 2), 'wood', .005) for q in (-1, 1)]; [p.box((w - .16, .040, h), (0, 0, z), 'wood', .005) for z, h in ((.09, .18), (.86, .14), (dh - .055, .11), (1.5, .05))]
                for z, h in ((.485, .6),): p.box((w - .16, .018, h), (0, 0, z), 'wood', 0); p.box((w - .24, .034, h - .09), (0, 0, z), 'wood', .014)
                for z, h in ((1.2, .56), (1.79, .52)): p.quad((0, -.004, z), w - .16, h, 'glass'); p.box((w - .16, .003, h), (0, .012, z), '@cream', 0)
                p.box((w - .02, .004, .15), (0, -.0225, .10), 'brass', .002); [p.box((.02, .012, .09), (s * (w / 2), -.018, z), 'brass', .002) for z in (.3, 1.1, 1.9)]
                hx = -s * (w / 2 - .04); p.box((.036, .008, .2), (hx, -.025, 1.02), 'brass', .003); p.tube(spl([(hx, -.028, .95), (hx, -.062, .965), (hx, -.066, 1.02), (hx, -.062, 1.075), (hx, -.028, 1.09)], 5), .008, 'brass', 10)
    # hanging sign on brackets, visible from the platform
    p.box((.86, .03, .315), (0, -.13, dh + .33 + .45), 'steel', .005); p.quad((0, -.1462, dh + .78), .83, .83 * 150 / 420, '~s_sm'); [p.tube([(x, -.13, dh + .92), (x, -.13, H + .0)], .007, 'steelw', 7) for x in (-.3, .3)]; p.box((.8, .16, .03), (0, -.07, H - .012), 'steelw', .003)
    p.tube(spl([(0, -.02, dh + .62), (0, -.2, dh + .72), (0, -.3, dh + .70), (0, -.32, dh + .6)], 5), .009, 'iron', 8) if 0 else None
    # wall lantern
    x = -.82; p.box((.09, .02, .16), (x, -.03, 2.42), 'iron', .006); p.tube(spl([(x, -.035, 2.42), (x, -.12, 2.52), (x, -.2, 2.5), (x, -.21, 2.42)], 5), .008, 'iron', 8); p.lathe([(.0, .1), (.03, .09), (.11, .02), (.115, .01), (.1, .012), (.02, .075)][::-1], '!green', (x, -.21, 2.34), seg=24); p.ell((x, -.21, 2.33), (.034, .034, .042), 'bulb', 14, 9)
    # brass station bell
    x = .82; p.box((.1, .02, .14), (x, -.03, 2.2), 'iron', .005); p.box((.03, .24, .03), (x, -.14, 2.25), 'iron', .005); p.tube([(x, -.03, 2.08), (x, -.2, 2.24)], .009, 'iron', 7); p.tube([(x, -.22, 2.235), (x, -.22, 2.2)], .006, 'iron', 7); p.lathe([(0, .0), (.03, 0), (.045, -.012), (.052, -.05), (.06, -.10), (.082, -.14), (.09, -.152), (.088, -.16), (.078, -.158), (.055, -.11), (.045, -.04)][::-1], 'brass', (x, -.22, 2.2), seg=36); p.ell((x, -.22, 2.035), (.016, .016, .02), 'iron', 10, 7); p.tube([(x, -.22, 2.02), (x + .004, -.22, 1.9), (x, -.222, 1.72)], .006, '@rope', 6); p.ell((x, -.222, 1.70), (.013, .013, .025), '@rope', 8, 5)
    for x, sc in ((-1.02, 1.), (.80, .82)):
        with p.at((x, -.24, 0), (0, 0, x), sc):
            p.lathe([(0, 0), (.085, 0), (.09, .006), (.125, .19), (.138, .192), (.142, .2), (.142, .235), (.136, .24), (.124, .236), (.12, .21), (0, .205)], '%clay', seg=32); p.lathe([(0, .205), (.12, .212)][::-1], '@brown', seg=20); p.lathe([(0, -.0), (.13, .0), (.15, .02), (.146, .02), (.12, .006)], '%clay', seg=28)
            for i in range(46):
                a, L, e = i * 2.4, rnd.uniform(.26, .46), rnd.uniform(.35, 1.25); c, q = math.cos(a), math.sin(a); mid = Vector((c * L * .45 * math.cos(e), q * L * .45 * math.cos(e), .21 + L * .75 * math.sin(e))); end = Vector((c * L * math.cos(e) * 1.15, q * L * math.cos(e) * 1.15, .21 + L * math.sin(e) * .82)); pts = spl([(c * .02, q * .02, .2), mid, end], 5); v = []; f2 = []; n = len(pts) - 1; w = rnd.uniform(.016, .028)
                for k, o in enumerate(pts): t = k / n; h = w * math.sin(pi * min(1, .12 + t * .88)) ** .8; v += [(o.x - q * h, o.y + c * h, o.z + h * .35), tuple(o), (o.x + q * h, o.y - c * h, o.z + h * .35)]
                for k in range(n): f2 += [(3 * k, 3 * k + 1, 3 * k + 4, 3 * k + 3), (3 * k + 1, 3 * k + 2, 3 * k + 5, 3 * k + 4)]
                p.add(v, f2, '!f_green', [[(.2 + .5 * ((b % 3) / 2), .1 + .8 * (b // 3) / n) for b in o] for o in f2])
    # name plate, notice board, extinguisher bucket, switch
    p.box((.34, .012, .13), (.83, -.028, 1.52), 'brass', .003); p.quad((.83, -.0352, 1.52), .29, .29 * 150 / 420, '!s_sm'); p.box((.62, .03, .5), (-.92, -.035, 1.68), 'wood', .006); p.box((.56, .008, .44), (-.92, -.051, 1.68), '@green', 0); [p.quad((-1.09 + i * .17, -.0575, 1.69 + .02 * (i % 2)), .145, .193, '@' + k, (0, rnd.uniform(-.05, .05), 0), 3, 4, lambda u, v: (0, -.012 * (1 - v) ** 2 * u, 0)) for i, k in enumerate(('n1', 'n2', 'n3'))]; [p.ell((-1.09 + i * .17, -.06, 1.775 + .02 * (i % 2)), .005, '!red', 7, 5) for i in range(3)]
    p.box((.12, .03, .08), (.62, -.035, 1.28), '!white', .006); [p.box((.022, .012, .034), (.59 + i * .03, -.052, 1.28), '!cream', .003, (.15 * (-1) ** i, 0, 0)) for i in range(3)]; p.tube([(.62, -.03, 1.32), (.62, -.03, 2.95)], .009, 'cream', 7)
    for i in range(2): bx = 1.02 + i * .0 - .32 * i; 
    for x in (1.0,): p.tube(arc3((x, -.17, .80), .1, 0, pi, 12, 'XZ'), .005, 'steelw', 6); p.lathe([(0, -.22), (.075, -.21), (.10, 0), (.106, .003), (.098, 0), (.09, -.03), (0, -.03)], 'red', (x, -.17, .80), seg=24); p.box((.02, .16, .02), (x, -.09, .905), 'iron', .003); p.lathe([(0, -.028), (.095, -.032)][::-1], '@tan', (x, -.17, .80), seg=20)
@part(lamps=((-.65, -.55, 2.6, 13, COOL), (.65, -.55, 2.6, 13, COOL), (-.65, .35, 2.0, 9, COOL), (.65, .35, 2.0, 9, COOL)))
def ticket_window(p):
    W, H = 2.7, 2.95; n = 2; cw = 1.02; z0, z1 = 1.06, 1.98
    p.box((W, .14, z0), (0, .05, z0 / 2), 'plaster', 0); p.box((W, .14, H - z1), (0, .05, (H + z1) / 2), 'plaster', 0); [p.box((a, .14, z1 - z0), (x, .05, (z0 + z1) / 2), 'plaster', 0) for a, x in ((.2, -1.25), (.2, 1.25), (W - .4 - 2 * cw, 0))]
    p.box((W, .02, .9), (0, -.03, .55), 'tile', .003); [p.box((.004, .0215, .9), (x, -.0305, .55), '@dgrey', 0) for x in np.linspace(-.9, .9, 4)]; p.box((W, .03, .12), (0, -.035, .06), 'granite', .005); p.box((W + .02, .36, .045), (0, -.14, z0 - .0), 'granite', .012); [p.ext([(-.2, 0), (0, -.2), (0, 0)], .03, 'steelw', (x, -.03, z0 - .022)) for x in (-1.2, -.42, .42, 1.2)]
    for i, x in enumerate((-.65, .65)):
        p.frame(x - cw / 2, x + cw / 2, -.03, .1, z0 + .02, z1, 'steel', .032); p.quad((x, .02, z1 - .32), cw - .04, .60, 'glass'); [p.quad((x + s * .33, .02, z0 + .165), .34, .29, 'glass') for s in (-1, 1)]; p.box((cw, .02, .022), (x, .02, z1 - .625), 'steel', .003); [p.box((.018, .02, .3), (x + s * .155, .02, z0 + .165), 'steel', .003) for s in (-1, 1)]
        p.lathe([(.062, -.012), (.075, -.008), (.078, 0), (.075, .008), (.062, .012), (.06, 0)], 'chrome', (x, .02, z1 - .40), (pi / 2, 0, 0), 32); [p.lathe([(0, .004), (.006, .003), (.007, 0)][::-1], '@black', (x + r * math.cos(a), .012, z1 - .40 + r * math.sin(a)), (pi / 2, 0, 0), 8) for r, k in ((0, 1), (.022, 6), (.043, 11)) for a in [T * q / k for q in range(k)]]
        for q in range(8): p.tube([(x - cw / 2 + .07 + q * .126, -.02, z1 - .02), (x - cw / 2 + .07 + q * .126, -.02, z1 - .60)], .006, 'steel', 7)
        p.tube([(x - cw / 2, -.02, z1 - .30), (x + cw / 2, -.02, z1 - .30)], .006, 'steel', 7); p.lathe([(0, 0), (.09, .001), (.15, .02), (.155, .024), (.15, .025), (.09, .006), (0, .005)][::-1] if 0 else [(.156, .003), (.15, .005), (.10, -.012), (0, -.016)], 'steel', (x, -.09, z0 + .022), seg=28)
        p.box((.9, .07, .13), (x, -.05, z1 + .12), '!black', .008); p.quad((x, -.0862, z1 + .12), .84, .1575 * .62, '^led_t%d' % (i + 1)); p.box((.05, .05, .05), (x + .38, -.06, z0 + .05), '!black', .008); p.tube(spl([(x + .38, -.06, z0 + .07), (x + .37, -.07, z0 + .16), (x + .33, -.09, z0 + .2)], 4), .005, '!black', 7); p.ell((x + .325, -.092, z0 + .203), .012, '!black', 9, 6)
        # office behind the glass: desk, monitor, printer, chair back, shelves
        p.box((cw, .5, .03), (x, .38, z0 - .08), 'wood', .004); p.box((.36, .02, .25), (x + .2, .46, z0 + .16), '!dgrey', .006, (0, 0, -.5)); p.box((.05, .03, .08), (x + .2, .48, z0 - .02), '!dgrey', .004); p.box((.24, .22, .13), (x - .27, .34, z0 + .0), '@cream', .012); p.quad((x - .27, .25, z0 + .06), .1, .08, '@white', (.5, 0, 0)); p.box((.44, .06, .5), (x - .02, .82, z0 + .06), 'blue', .025)
    p.box((W, .02, 1.6), (0, 1.0, 1.7), 'cream', 0); p.box((W, 1.0, .02), (0, .5, 2.42), 'white', 0); [p.box((.02, 1.0, 1.6), (s * W / 2, .5, 1.7), 'cream', 0) for s in (-1, 1)]; [(p.box((.052, .2, .27), (-1.2 + i * .057, .9, z + .137), '@' + ('blue', 'dgrey', 'maroon', 'green', 'cream', 'tan')[(i * 7 + int(z * 9) + i // 5) % 6], .003, (0, .05 * (i % 6 == 5), 0)), p.box((.034, .002, .09), (-1.2 + i * .057, .798, z + .17), '@white', 0)) for z in (1.62, 1.95) for i in range(43) if (i * 11 + int(z * 7)) % 9]; [p.box((2.5, .2, .02), (0, .9, z - .01), 'steelw', .002) for z in (1.62, 1.95)]; tubelight(p, (-.65, .35, 2.4), .9); tubelight(p, (.65, .35, 2.4), .9)
    p.box((2.0, .05, .34), (0, -.06, 2.52), 'blue', .008); p.quad((0, -.0862, 2.52), 1.94, 1.94 * 96 / 640, '~s_ticket', nx=4); p.box((W + .06, .5, .03), (0, -.24, 2.86), 'grey', .006); [p.box((.03, .5, .05), (x, -.24, 2.83), 'grey', .004) for x in (-1.2, 0, 1.2)]; tubelight(p, (0, -.3, 2.84), 1.1)
    p.quad((0, -.0212, 1.62), .17, .226, '@n2'); p.quad((0, -.0212, 1.36), .17, .215, '!qr'); p.quad((-1.25, -.0212, 1.5), .16, .213, '@n1'); p.quad((1.25, -.0212, 1.5), .16, .213, '@n3')
    # queue rails
    for x in (-1.3, 0, 1.3):
        p.tube([(x, -.40, 0), (x, -.40, .92)] + arc3((x, -.48, .92), .08, 0, pi / 2, 5, 'YZ')[1:-1] + [(x, -.48, 1.0), (x, -1.32, 1.0)] + arc3((x, -1.32, .92), .08, pi / 2, pi, 5, 'YZ')[1:-1] + [(x, -1.40, .92), (x, -1.40, 0)], .021, 'steel', 12); p.tube([(x, -.40, .52), (x, -1.40, .52)], .015, 'steel', 9)
        for y in (-.4, -1.4): p.lathe([(.055, 0), (.055, .008), (.026, .014), (.022, .03)], 'steel', (x, y, 0), seg=18); [p.bolt((x + .04 * math.cos(a), y + .04 * math.sin(a), .008), .005, rot=(0, 0, 0)) for a in (.8, 2.4, 3.9, 5.5)]
@part(lamps=((0, -.5, 1.95, 9, COOL),))
def charging_point(p):
    W = .74; p.box((.5, .34, .02), (0, .0, .01), 'steelw', .004); [p.bolt((x, y, .02), .011, rot=(0, 0, 0)) for x in (-.2, .2) for y in (-.12, .12)]; [p.box((.07, .07, .78), (x, .04, .40), 'steel', .006) for x in (-.18, .18)]; p.box((.3, .05, .05), (0, .04, .3), 'steel', .005)
    p.box((W, .20, .92), (0, .04, 1.22), 'steel', .012); p.box((W - .06, .014, .80), (0, -.066, 1.22), 'cream', .006); p.box((W + .06, .30, .028), (0, -.09, .86), 'steel', .008); p.box((W + .06, .014, .05), (0, -.235, .88), 'steel', .004); [p.ext([(-.18, 0), (0, -.13), (0, 0)], .012, 'steel', (x, -.06, .848)) for x in (-.3, .3)]
    p.box((W + .04, .16, .27), (0, .0, 1.80), 'yellow', .012); p.quad((0, -.0812, 1.80), .72, .234, '~s_charge', nx=2); p.box((W + .16, .42, .022), (0, -.06, 1.96), 'steel', .006); p.box((.5, .03, .014), (0, -.12, 1.945), 'tube', .003)
    # rows of Indian 5-pin sockets with switches
    def sock(x, z, on=True):
        p.box((.135, .012, .09), (x, -.078, z), '!white', .007); p.box((.022, .010, .036), (x + .046, -.086, z), '!white', .003, (.18 if on else -.18, 0, 0)); p.cyl(.003, .004, (x + .046, -.085, z + .03), 'ledr' if on else '@maroon', (pi / 2, 0, 0), 8); [p.cyl(r, .003, (x - .022 + a, -.0835, z + b), '@black', (pi / 2, 0, 0), 10) for r, a, b in ((.0042, 0, .022), (.0034, -.012, .002), (.0034, .012, .002), (.0028, -.0095, -.02), (.0028, .0095, -.02))]
        [p.bolt((x + s * .06, -.084, z + q * .036), .0028, 'chrome') for s in (-1, 1) for q in (-1, 1)]
    P5 = [(x, z) for z in (1.47, 1.35) for x in (-.24, -.08, .08, .24)]; [sock(x, z, i % 3 != 1) for i, (x, z) in enumerate(P5)]
    for i, x in enumerate((-.24, -.08, .08, .24)): p.box((.10, .012, .05), (x, -.078, 1.25), '!white', .006); [p.box((.016, .003, .007), (x + q * .024, -.0845, 1.25), '@black', 0) for q in (-1, 1)]
    def phone(x, z, tilt, col, scr, rz=0.):
        with p.at((x, -.165, z), (-tilt, 0, rz)): p.box((.074, .0085, .155), (0, 0, .0775), '!' + col, .004); p.box((.069, .001, .148), (0, -.0045, .0775), '!black', .0); p.quad((0, -.0055, .0775), .064, .135, scr)
    phone(-.24, .885, .30, 'black', '!m5'); phone(.05, .885, .32, 'blue', '!m6'); phone(.27, .885, .28, 'white', '!black', .12)
    for (sx, sz), (tx, col) in zip(((-.262, 1.352), (.058, 1.352), (.218, 1.472)), ((-.24, 'white'), (.05, 'black'), (.27, 'white'))): p.box((.042, .034, .05), (sx, -.105, sz), '!' + col, .007); p.tube(spl([(sx, -.112, sz - .025), (sx + .02, -.15, sz - .10), (sx - .03, -.20, sz - .27), ((sx + tx) / 2 + .04, -.215, .93), (tx + .05, -.20, .885), (tx, -.185, .882), (tx, -.170, .888)], 7), .0024, '!' + col, 6)
    p.quad((0, -.0735, 1.08), .10, .127, '!qr'); p.quad((-.22, -.0735, 1.09), .10, .133, '@n3'); p.quad((.22, -.0735, 1.09), .10, .133, '@n1'); p.tube([(.30, .16, 1.5), (.30, .16, 2.6)], .013, 'grey', 8); mcb(p, (W / 2 + .035, .05, 1.3), pi / 2); [p.bolt((s * (W / 2 - .022), -.062, z), .006) for s in (-1, 1) for z in (.80, 1.63)]; p.louvre((-W / 2 - .003, .05, 1.2), .12, .24, 7, 'steel', (0, 0, -pi / 2))

# ---------- build ----------
def main():
    a = sys.argv[1:]; fl = {x for x in a if x.startswith('--')}; want = [x for x in a if not x.startswith('--')] or list(PARTS); reset(); init(); all_ = []; base = []; roots = {}; X = 0.; failed = []
    for name in PARTS:
        big = name not in HERO
        if name not in want: continue
        rnd.seed(name); p = P(name)
        try: PARTS[name](p); ms = p.mesh(name in HERO)
        except Exception:
            import traceback; traceback.print_exc(); print('FAILED', name, flush=True); want = [w for w in want if w != name]; failed.append(name); continue
        X += 5. if big else 3.; loc = Vector((X, 0, 0)); e = link(bpy.data.objects.new(name, None)); e.location = loc; roots[name] = e; n = 0
        for k in p.kids: q = k.mesh(True); ms += q; [setattr(o, 'name', k.name + ('' if i == 0 else '_glass')) for i, o in enumerate(q)]
        for o in ms: o.location = loc; o['part'] = name; n += tris([o])
        for en, at in p.empt: q = link(bpy.data.objects.new(en, None)); q.location = loc + Vector(at); q.empty_display_size = .05; base.append((q, e))
        for x, y, z, w, c in LAMPS[name]: lamp('AREA', (X + x, y, z), w, c, .5 if big else .8)
        all_ += [(o, e) for o in ms]; print(f'PART {name}: {n} tris, mats {len({m.name for o in ms for m in o.data.materials})}', flush=True)
        if big: X += 1.
    ground = box('ground', (X + 20, 30, .02), (X / 2, 0, -.0105), mat('GROUND', (.42, .39, .34), .9)); bpy.context.view_layer.update()
    if '--prev' in fl:
        for name in want: x = roots[name].location.x; k = 1. if name not in HERO else .11; preview('stn_' + name, (x + 1.5 * k, -4.2 * k, 1.75 * k if k == 1 else .38), (x, 0, 1.25 if k == 1 else .1), res=(640, 460), samples=10, lens=35)
    if '--draft' not in fl:
        solid = [o for o, _ in all_ if not o.name.endswith('_glass')]; gl = [o for o, _ in all_ if o.name.endswith('_glass')]
        for o in gl: o.hide_render = True
        print('BAKE', time.strftime('%X'), flush=True); bake_light(solid, samples=44); print('BAKED', time.strftime('%X'), flush=True)
        for o in gl: o.hide_render = False
    bpy.data.objects.remove(ground)
    for o, e in all_ + base: o.parent = e; o.location = o.location - e.location
    if failed: print('NOT EXPORTED, failed:', failed); return
    if want == list(PARTS):
        export('stn_stalls'); subprocess.run(['node', 'tools/asset.mjs', 'stn_stalls', '0.35', '0.08', '--tex', '2048'], cwd=ROOT)
    else: export('stn_stalls_wip')
main()
