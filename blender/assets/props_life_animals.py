"""Animals for props_life."""
from props_life_lib import *

def hoof(x, y, r, z=0., c=None): o = lathe('hoof', [(0, z), (r * 1.12, z), (r * 1.05, z + .02), (r * .9, z + .065), (r * .55, z + .075), (0, z + .075)], c, (x + .012, y, 0), 14); return o
def cattle(name, coat, horn_kind, buffalo=False, s=1., graze=False, rope=None, horn_paint=None, bell=False, h=.017, stride=0., dust_name=None):
    f = S(); B = buffalo; w = 1.12 if B else 1.
    body = [(-.74, 0, 1.03), (-.56, 0, 1.0), (-.25, 0, .92), (.1, 0, .87), (.4, 0, .92), (.6, 0, .97)]
    f.add(chain(body, np.array([.13, .2, .25, .265, .205, .13]) * w, np.array([.15, .215, .285, .31, .285, .2]) * (1.05 if B else 1)), .05)
    for sy in (1, -1):
        f.add(ell((-.44, sy * .19 * w, 1.13), (.07, .045, .05)), .07)                       # hook bones
        f.add(ell((-.77, sy * .075, 1.10), (.05, .04, .045)), .06)
        f.add(chain([(-.56, sy * .13, .98), (-.45, sy * .165, .72)], [.15, .105], [.19, .13]), .06)
        dx = stride * sy; f.add(chain([(-.45, sy * .165, .74), (-.60 - dx * .5, sy * .15, .47), (-.66 - dx * .8, sy * .14, .42)], [.085, .052, .05], [.12, .06, .058]), .05)
        f.add(chain([(-.67 - dx * .8, sy * .14, .43), (-.62 - dx, sy * .135, .15), (-.60 - dx, sy * .135, .08), (-.585 - dx, sy * .135, .03)], [.044, .031, .039, .044], [.05, .034, .042, .05]), .03)
        f.add(chain([(.42, sy * .13, .98), (.50, sy * .15, .76), (.43, sy * .15, .64)], [.09, .085, .07], [.17, .13, .09]), .06)
        f.add(chain([(.43, sy * .15, .66), (.45 + dx * .5, sy * .135, .42), (.45 + dx * .6, sy * .13, .36), (.45 + dx, sy * .125, .15), (.455 + dx, sy * .125, .08), (.47 + dx, sy * .125, .03)], [.058, .046, .048, .031, .039, .044], [.066, .05, .052, .034, .041, .05]), .035)
    if not B: f.add(ell((.44, 0, 1.24), (.17, .075, .14), (0, -.25, 0)), .07)                 # zebu hump
    if graze: nk = [(.5, 0, 1.02), (.80, 0, .86), (1.02, 0, .58)]; hd = [(1.03, 0, .60), (1.12, 0, .40), (1.17, 0, .17)]
    elif B: nk = [(.5, 0, 1.03), (.82, 0, 1.12), (1.05, 0, 1.15)]; hd = [(1.03, 0, 1.20), (1.26, 0, 1.08), (1.46, 0, .95)]
    else: nk = [(.5, 0, 1.02), (.80, 0, 1.17), (.99, 0, 1.33)]; hd = [(.98, 0, 1.40), (1.17, 0, 1.25), (1.33, 0, 1.08)]
    f.add(chain(nk, [.11, .085, .075], [.235, .165, .115]), .07); hd = np.array(hd, float); dirh = nrm(hd[2] - hd[0]); up = np.array([-dirh[2], 0, dirh[0]]); up = up if up[2] > -.2 else -up
    if graze: up = np.array([dirh[2] * -1, 0, dirh[0]]) if dirh[0] > 0 else up
    f.add(chain(hd, [.095, .075, .062], [.115, .09, .066]), .03).add(ell(hd[2] + dirh * .02, (.05, .062, .05)), .03)
    for sy in (1, -1):
        eye = hd[0] * .62 + hd[1] * .38 + up * .045 + np.array([0, sy * .082, 0]); f.add(ell(eye, (.028, .016, .022)), .02)
        f.sub(ell(hd[2] + dirh * .055 + up * .02 + np.array([0, sy * .03, 0]), (.014, .010, .012)), .012)
        e0 = hd[0] + up * .02 + np.array([0, sy * .09, 0]); drop = -.09 if B else -.03; f.add(chain([e0, e0 + [-.02, sy * .09, drop * .4], e0 + [-.01, sy * .185, drop]], [.02, .05, .012], [.012, .012, .006], side=(.25, 0, 1)), .012)
    if not B:                                                                                 # dewlap
        a = nk[1]; f.add(chain([hd[1] * .45 + np.array(nk[2]) * .55 - up * .09, (np.array(nk[2]) + nk[1]) / 2 - [0, 0, .19], (.62, 0, .74), (.42, 0, .60)], [.012, .012, .014, .02], [.05, .10, .13, .07]), .05); f.disp(lambda P: .006 * np.sin(P[:, 0] * 70 + P[:, 2] * 30) * np.exp(-((P[:, 0] - .66) / .16) ** 2 - ((P[:, 2] - .82) / .2) ** 2) * (np.abs(P[:, 1]) < .09))
    f.add(ell((-.36, 0, .66), (.13, .10, .085)), .05)                                          # udder / belly
    f.disp(lambda P: .0045 * np.maximum(0, np.sin((P[:, 0] - P[:, 2] * .22) * 74)) * np.exp(-((P[:, 0] - .12) / .22) ** 2 - ((P[:, 2] - .92) / .17) ** 2))   # ribs
    f.disp(lambda P: .004 * noise3(P, 3, 11, 2))
    P0 = (-1.0, -.4, 0); P1 = (1.6, .4, 1.62); b = sculpt('body', f, P0, P1, h, 9000); side_uv(b, -1, 1.6, 0, 1.6); b.data.materials.append(side_tex('hide_' + (dust_name or name), coat, -1, 1.6, 0, 1.6, 512, 256, .62 if B else .85)); O = [b]
    tail = S().add(chain([(-.78, 0, 1.12), (-.86, .01, .98), (-.86, .03, .66), (-.85, .05, .46)], [.026, .018, .013, .012]), .02).add(chain([(-.85, .05, .50), (-.845, .055, .38), (-.84, .06, .24)], [.014, .032, .008]), .02).disp(lambda P: .004 * np.sin(np.arctan2(P[:, 1] - .05, P[:, 0] + .85) * 7) * (P[:, 2] < .45)); O.append(sculpt('tail', tail, (-.95, -.06, .2), (-.7, .14, 1.16), .012, 700, col('#1b1613' if B else '#5b5048', .9)))
    for sy in (1, -1): dx = stride * sy; O += [hoof(-.585 - dx, sy * .135, .05, 0, col('#241e1a', .6)), hoof(.47 + dx, sy * .125, .05, 0, col('#241e1a', .6))]
    for sy in (1, -1):
        r = hd[0] + up * .075 + np.array([-.01, sy * .055, 0]); Y = np.array([0, sy, 0.])
        if horn_kind == 'lyre': pts = [r, r + Y * .06 + [-.05, 0, .10], r + Y * .13 + [-.11, 0, .27], r + Y * .10 + [-.09, 0, .46], r + Y * .05 + [-.03, 0, .60]]; rr = [.034, .031, .025, .016, .004]
        elif horn_kind == 'short': pts = [r, r + Y * .07 + [0, 0, .06], r + Y * .13 + [.02, 0, .15], r + Y * .12 + [.05, 0, .22]]; rr = [.030, .026, .017, .004]
        else: pts = [r - up * .02, r + Y * .10 + [-.06, 0, -.01], r + Y * .21 + [-.20, 0, -.01], r + Y * .22 + [-.38, 0, .07], r + Y * .15 + [-.47, 0, .17]]; rr = [.038, .040, .035, .022, .005]
        q = np.column_stack([np.array(pts), rr]); q = spline(q, 9); fx = q[:, :3]; T = np.gradient(fx, axis=0); R_ = []
        for i, (p, t) in enumerate(zip(fx, T)): t = nrm(t); a = nrm(np.cross(t, (.3, .2, 1))); b_ = np.cross(t, a); rad = q[i, 3] * (1 + .05 * (i % 2)); R_.append([p + rad * ((1.25 if B else 1) * a * math.cos(g) + b_ * math.sin(g)) for g in np.linspace(0, 2 * math.pi, 12, endpoint=False)])
        hc = col('#2a2624', .4) if B else col('#6b6256', .45); o = grid('horn', np.array(R_), True, c=hc); recalc(o); zt = fx[-1][2]
        if horn_paint: mid = r[2] + .2; repaint(o, col(horn_paint[0], .35), lambda x, y, z: z < mid + .12); repaint(o, col(horn_paint[1], .35), lambda x, y, z: z >= mid + .12); O.append(lathe('hb', [(.0, -.02), (.012, -.012), (.014, 0), (.012, .012), (0, .02)], col('#c79a3a', .3, 1), tuple(fx[-1]), 10))
        O.append(o); e = hd[0] * .62 + hd[1] * .38 + up * .045 + np.array([0, sy * .092, 0]); O.append(lathe('eye', [(0, -.017), (.012, -.012), (.017, 0), (.012, .012), (0, .017)], col('#0c0908', .08), tuple(e), 10))
    if rope:
        c = np.array(nk[1]) * .6 + np.array(nk[2]) * .4; ax = nrm(np.array(nk[2]) - nk[1]); a = np.array([0, 1., 0]); b_ = np.cross(ax, a); pts = []
        for g in np.linspace(0, 2 * math.pi, 40, endpoint=False):
            d = a * math.cos(g) + b_ * math.sin(g); lo_, hi_ = .02, .4
            for _ in range(12): m = (lo_ + hi_) / 2; (lo_, hi_) = (m, hi_) if f(np.array([c + d * m]))[0] < 0 else (lo_, m)
            pts.append(c + d * (hi_ + .006))
        O.append(paint(tube('rope', pts, .009, seg=8, closed=True), col(rope, .8)))
        if bell: k = min(pts, key=lambda p: p[2]); O.append(lathe('bell', [(0, .0), (.012, -.002), (.02, -.02), (.026, -.05), (.034, -.066), (.030, -.066), (0, -.05)], col('#b58a35', .3, 1), tuple(k), 16))
    if s != 1:
        for o in O: o.scale = Vector(o.scale) * s; o.location = Vector(o.location) * s
    return O

def coat_white(X, Z, sd, P):
    n = noise3(P, 2.2, 1).reshape(X.shape); g = lin('#b8ae9d'); d = lin('#766d62'); k = np.clip(.45 * np.exp(-((X - .5) / .22) ** 2 - ((Z - 1.15) / .3) ** 2) + .35 * np.exp(-((X + .5) / .3) ** 2 - ((Z - .75) / .3) ** 2) + .55 * np.clip((X - .8) / .4, 0, 1) + .22 * n, 0, .95)
    c = g + (d - g) * k[..., None]; return dirt(c, X, Z, n, muzzle=(1.28, 1.10))
def coat_graze(X, Z, sd, P): c = coat_white(X, Z, sd, P); k = np.clip(1.6 - np.hypot(X - 1.19, Z - .15) / .075, 0, 1)[..., None]; return c * (1 - k) + lin('#1d1816') * k
def dirt(c, X, Z, n, muzzle=None, m='#1d1816', amt=.65):
    if muzzle: k = np.clip(1.5 - np.hypot(X - muzzle[0] - .05, Z - muzzle[1] + .05) / .085, 0, 1)[..., None]; c = c * (1 - k) + lin(m) * k
    k = np.clip(amt * np.exp(-Z / .28) + .18 * np.clip(n, 0, 1) * (Z < .9), 0, .8)[..., None]; return c * (1 - k) + DUST * k
def coat_brown(X, Z, sd, P):
    n = noise3(P * [1, 1.6, 1] + 3, 1.15, 8, 2).reshape(X.shape); m = noise3(P, 7, 4).reshape(X.shape); t = np.clip((n + .05 * m - .12) * 14, 0, 1)[..., None]; br = lin('#7a4423') * (1 + .2 * m[..., None]); br = br * (1 - .35 * np.clip((X - .8) / .3, 0, 1))[..., None]
    return dirt(br * (1 - t) + lin('#cdbfa8') * t, X, Z, m, (1.28, 1.10), '#2a1d18')
def coat_buff(X, Z, sd, P):
    n = noise3(P, 2.4, 6).reshape(X.shape); c = lin('#2a2523') * (1 + .35 * n[..., None]) + lin('#4a3d33') * np.clip(.35 * np.exp(-((Z - 1.05) / .12) ** 2), 0, 1)[..., None]
    mud = np.clip((noise3(P, 1.3, 9).reshape(X.shape) - .15) * 3, 0, 1) * np.clip(1.2 - Z, 0, 1) * .6; c = c * (1 - mud[..., None]) + lin('#6e6052') * mud[..., None]; return dirt(c, X, Z, n, None, amt=.75)

def goat():
    f = S(); f.add(chain([(-.33, 0, .56), (-.18, 0, .52), (.05, 0, .49), (.22, 0, .53), (.30, 0, .57)], [.075, .105, .125, .095, .06], [.09, .12, .145, .13, .09]), .03)
    for sy in (1, -1):
        f.add(chain([(-.25, sy * .06, .53), (-.20, sy * .075, .40)], [.06, .045], [.09, .06]), .03).add(chain([(-.2, sy * .075, .40), (-.30, sy * .07, .25), (-.275, sy * .068, .09), (-.265, sy * .068, .02)], [.034, .020, .014, .018], [.045, .023, .015, .02]), .02)
        f.add(chain([(.21, sy * .06, .54), (.22, sy * .07, .38), (.22, sy * .065, .23), (.22, sy * .062, .09), (.23, sy * .062, .02)], [.05, .032, .021, .014, .018], [.08, .038, .022, .015, .02]), .025)
    f.add(chain([(.24, 0, .56), (.37, 0, .67), (.43, 0, .77)], [.05, .038, .034], [.09, .06, .045]), .03).add(chain([(.42, 0, .79), (.50, 0, .74), (.58, 0, .66)], [.042, .036, .026], [.046, .040, .026]), .015).add(chain([(.53, 0, .66), (.52, 0, .56)], [.010, .004]), .01)
    for sy in (1, -1): f.add(chain([(.43, sy * .04, .79), (.42, sy * .085, .75), (.44, sy * .10, .66)], [.012, .026, .010], [.007, .007, .004], side=(1, 0, 0)), .008).add(ell((.475, sy * .038, .775), (.012, .007, .010)), .008)
    f.add(chain([(-.36, 0, .60), (-.42, 0, .66), (-.41, 0, .70)], [.022, .02, .006]), .02).disp(lambda P: .0035 * noise3(P * [1, 1, .45], 16, 2, 2))
    def coat(X, Z, sd, P): n = noise3(P, 2.6, 21, 2).reshape(X.shape); m = noise3(P, 12, 4).reshape(X.shape); t = np.clip((n + .08 * m) * 12, 0, 1)[..., None]; return dirt(lin('#2b1b13') * (1 + .3 * m[..., None]) * (1 - t) + lin('#b9a68c') * t, X, Z * 1.6, m)
    b = sculpt('g', f, (-.48, -.2, 0), (.64, .2, .86), .0095, 7000); side_uv(b, -.5, .66, 0, .9); b.data.materials.append(side_tex('hide_goat', coat, -.5, .66, 0, .9, 256, 256, .9)); O = [b]
    for sy in (1, -1):
        O.append(sculpt('h', S().add(chain([(.42, sy * .022, .82), (.38, sy * .035, .90), (.31, sy * .055, .94), (.25, sy * .075, .93)], [.013, .011, .008, .002])), (.22, -.1, .8), (.45, .1, .97), .006, 300, col('#3a322b', .5))); O.append(lathe('e', [(0, -.009), (.009, 0), (0, .009)], col('#0c0908', .1), (.482, sy * .045, .776), 8))
        for x in (-.262, .232): O.append(lathe('hf', [(0, 0), (.021, 0), (.018, .03), (0, .034)], col('#191512', .6), (x, sy * (.068 if x < 0 else .062), 0), 10))
    return O

def dog():
    f = S(); a = np.linspace(-2.5, .95, 9); R = .235; pts = [(R * math.cos(t), R * math.sin(t) * .92, .105 + .01 * math.sin(i)) for i, t in enumerate(a)]
    f.add(chain(pts, [.065, .098, .105, .096, .092, .10, .105, .085, .062], [.075, .10, .108, .10, .098, .11, .115, .09, .07], side=(0, 0, 1)), .04)
    f.add(chain([(.13, .20, .12), (.05, .22, .11), (-.02, .16, .09)], [.058, .05, .046]), .03).add(chain([(.01, .175, .095), (-.055, .10, .075), (-.095, .03, .052)], [.056, .044, .024], [.052, .040, .022]), .02)
    f.add(chain([(-.14, -.17, .13), (-.03, -.12, .12), (.05, -.02, .07)], [.085, .07, .035]), .03).add(chain([(.05, -.02, .05), (-.05, .02, .03), (-.13, .03, .022)], [.026, .018, .02]), .02).add(chain([(.20, .08, .08), (.08, .05, .04), (-.03, .07, .025), (-.12, .08, .02)], [.045, .024, .018, .021]), .02)
    f.add(chain([(-.19, -.13, .08), (-.29, -.02, .035), (-.27, .12, .03), (-.17, .19, .028)], [.032, .022, .018, .008]), .02)
    for p, q in (((.03, .215, .14), (.06, .235, .175)), ((.0, .14, .14), (.035, .135, .185))): f.add(chain([p, q], [.022, .006], [.01, .004], side=(.6, -.6, 0)), .01)
    f.disp(lambda P: .002 * noise3(P, 14, 2, 2))
    def coat(X, Z, sd, P): n = noise3(P, 3, 31).reshape(X.shape); c = lin('#a06f41') * (1 + .25 * n[..., None]); k = np.clip(1 - Z / .07, 0, 1)[..., None] * .55; c = c * (1 - k) + lin('#cdb593') * k; return c
    b = sculpt('d', f, (-.4, -.4, 0), (.4, .4, .25), .0085, 6500); side_uv(b, -.4, .4, 0, .3); b.data.materials.append(side_tex('hide_dog', coat, -.4, .4, 0, .3, 256, 64, .9))
    return [b, lathe('n', [(0, -.012), (.013, 0), (0, .012)], col('#120e0c', .3), (-.115, .012, .055), 10)]

def egret():
    f = S(); f.add(chain([(-.20, 0, .27), (-.09, 0, .30), (.03, 0, .335), (.10, 0, .36)], [.012, .052, .060, .032], [.016, .062, .072, .042]), .02).add(chain([(-.12, 0, .285), (-.24, 0, .235)], [.028, .012], [.014, .006]), .02)
    for sy in (1, -1): f.add(chain([(.07, sy * .045, .35), (-.05, sy * .056, .325), (-.20, sy * .02, .255)], [.012, .018, .004], [.035, .05, .012]), .012)
    f.add(chain([(.09, 0, .36), (.135, 0, .41), (.115, 0, .475), (.085, 0, .53), (.10, 0, .59), (.125, 0, .605)], [.032, .022, .016, .014, .017, .016], [.04, .026, .018, .015, .018, .016]), .015).add(ell((.128, 0, .60), (.03, .019, .02)), .01).disp(lambda P: .0022 * np.sin(P[:, 0] * 90 + P[:, 2] * 160) * (P[:, 0] < .02) * (np.abs(P[:, 1]) > .03))
    O = [sculpt('e', f, (-.27, -.09, .2), (.19, .09, .64), .0062, 5200, col('#e6e1d6', .8))]
    O.append(sculpt('bk', S().add(chain([(.15, 0, .60), (.225, 0, .582)], [.0075, .0016], [.009, .0016])), (.14, -.02, .57), (.24, .02, .62), .004, 260, col('#d99a22', .4)))
    for sy in (1, -1):
        O.append(paint(tube('l', [(-.01, sy * .024, .30), (-.012, sy * .024, .21), (.02, sy * .024, .13), (.012, sy * .024, .012)], .0052, seg=8), col('#1e1b17', .6))); O.append(lathe('ey', [(0, -.004), (.004, 0), (0, .004)], col('#d8b02a', .2), (.142, sy * .0165, .604), 8)); O.append(lathe('th', [(0, .20), (.012, .22), (.02, .27), (0, .30)], col('#e6e1d6', .8), (-.011, sy * .024, 0), 10))
        for t in (-.5, 0, .5, math.pi): O.append(paint(tube('t', [(.012, sy * .024, .006), (.012 + .05 * math.cos(t), sy * .024 + .05 * math.sin(t), .004)], .0032, seg=4), col('#1e1b17', .6)))
    return O

def build_animals(want):
    if want('cow'): pack('cow', cattle('cow', coat_brown, 'short', rope='#b4452c', bell=True), .02, .1)
    if want('cow_graze'): pack('cow_graze', cattle('cow_graze', coat_graze, 'short', graze=True), .02, .1)
    if want('buffalo'): pack('buffalo', cattle('buffalo', coat_buff, 'swept', buffalo=True, rope='#7d6a4a', s=1.04), .02, .1)
    if want('goat'): pack('goat', goat(), .02, .1)
    if want('dog_sleeping'): pack('dog_sleeping', dog(), .02, .1)
    if want('egret_stand'): pack('egret_stand', egret(), .02, .08)
