"""Terrain: 4 m tiles (ballast 2 m). Large-scale brightness is flattened so repeats do not show."""
from tex import *
from registry import mat


def grit(size, count, rmin, rmax, seed, h=None, **k):
    p = Pile(size, h); p.stones(count, rmin, rmax, seed, **k); return p


def straw(size, count, seed, lo=.03, hi=.14, w=.0022):
    p = Pile(size); p.blades(count, lo, hi, w, seed, lift=.002, bend=.3); return p


def turf(seed, size, n1, n2, l1, l2, wd, lift, tufts=90):
    """Layered blades leaning out of tufts, so grass reads as clumps and not as noise."""
    p = Pile(size, noise(seed, 3, 300, 1.4) * .004); p.blades(n1, l1 * .6, l1, wd, seed + 1, lift=lift * .35, bend=.25); r = rng(seed + 2); c = r.random((tufts, 2)); rad = .04 + .10 * r.random(tufts); per = n2 // tufts
    for (x, y), R in zip(c, rad):
        q = rng(int(r.integers(1 << 30)))
        for _ in range(int(per * (R / .09) ** 1.3) + 4):
            a = q.random() * 6.283; L = (l1 + (l2 - l1) * q.random()) * p.px; d = R * p.px * q.random() ** .7 / size * 4; a += q.normal(0, .55); w = max(wd * p.px * (.7 + .7 * q.random()), .8); b = .35 * (q.random() * 2 - 1); cx, cy = x * N + np.cos(a) * (d + L * .5), y * N + np.sin(a) * (d + L * .5)
            ix, X, Y = p._patch(cx, cy, L * .5 + w + abs(b) * L * .3); u = (X * np.cos(a) + Y * np.sin(a)) / L * 2; v = -X * np.sin(a) + Y * np.cos(a) - b * L * .5 * (u * u - .33); t = u * .5 + .5; k = v / (w * (1 - .85 * clamp(t) ** 2)); m = (np.abs(u) < 1) & (np.abs(k) < 1); p.put(ix, p.h[ix] * .3 + lift * (.4 + .6 * q.random()) * (1 - .8 * t * t) + (1 - k * k) * w / p.px * .5, m, t, k)
    return p


def turf_set(name, seed, cols, soil, S=4.0, n1=17000, n2=15000, l1=.09, l2=.22, wd=.0021, lift=.022, bare=.9, tufts=170):
    p = turf(seed, S, n1, n2, l1, l2, wd, lift, tufts); f = noise(seed + 5, 3, 700, 1.3); cl = noise(seed + 6, 6, 40, 1.2); q = p.rand(seed + 7); on = (p.id > 0) & (cl * .8 + noise(seed + 8, 60, 500, .7) * .3 > -bare * 1.7 + q * .8)
    a = ramp(q, *cols) * (.70 + .34 * p.t)[..., None] * (1 + cl * .05)[..., None]; base = noise(seed, 3, 300, 1.4) * .004 + noise(seed + 9, 40, 900, .9) * .0009; h = np.where(on, p.h, base); ao = ao_of(h, S, (.008, .025, .07), 1.0); a = np.where(on[..., None], a, ramp(clamp(.5 + f * .16), *soil)) * (.55 + .47 * ao)[..., None]
    save(name, S, even(a), blur(h, .9), clamp(.86 - on * .1), 0., ao, nk=.38)


@mat
def grass_dry(): turf_set('grass_dry', 300, ((0, '7e6a42'), (.25, 'a08a5a'), (.55, 'bda878'), (.8, 'd3c196'), (.93, 'e0d3ae'), (1, '8d8a52')), ((0, '6f5638'), (.5, '8c7050'), (1, 'a68c68')))


@mat
def grass_green(): turf_set('grass_green', 330, ((0, '444f2c'), (.3, '5a673a'), (.6, '727d49'), (.85, '8b935b'), (.95, 'a0a06c'), (1, 'b7a874')), ((0, '4c3f2b'), (.5, '66543a'), (1, '7d6a4b')), bare=1.6, tufts=260, n2=21000, l1=.07, l2=.17, wd=.0026)


@mat
def soil_red():
    S = 4.0; f = noise(1, 3, 1024, 1.45); m = noise(2, 4, 200, 1.2); g = noise(3, 250, 1024, .1); clod = noise(4, 16, 120, 1.1); r = noise(5, 40, 1024, 1.0); cr = step(.6, 2., clod + noise(6, 60, 400, .8) * .4)
    base = f * .0050 + cr * .0045 + r * .0007; p = Pile(S, base); p.stones(5200, .004, .017, 6, flat=.7, planes=8, power=5, soft=.5, sink=.35, tries=1); st = p.id > 0; sw = straw(S, 650, 7); k = sw.h > 0
    a = ramp(clamp(.5 + f * .11 + m * .10 + r * .05), (0, '7a4f37'), (.35, '8f6044'), (.65, 'a37552'), (1, 'b88f6a')); a = mix(a, rgb('bd9c7e'), step(.2, 2.2, -clod * .5 + m * .8) * .40); a *= (1 + g * .05)[..., None]
    t = p.rand(8); stone = ramp(t, (0, '74493a'), (.45, '936a52'), (.8, 'a08975'), (1, 'b8ac9d')); a = np.where(st[..., None], stone, a); a = np.where(k[..., None], ramp(sw.rand(9), (0, '9c8662'), (1, 'cbb98f')), a); h = p.h + k * .0015; ao = ao_of(h, S, (.008, .025, .07), 1.0); a *= (.70 + .30 * ao)[..., None]
    save('soil_red', S, even(a), h, clamp(.93 - st * .06 + g * .01), 0., ao)


@mat
def soil_black():
    S = 4.0; wx, wy = noise(11, 4, 160, 1.6) * .0085, noise(12, 4, 160, 1.6) * .0085; A = cells(13, seed=13, jitter=.72, wx=wx, wy=wy); B = cells(36, seed=14, jitter=.8, wx=wx * .7, wy=wy * .7)
    f = noise(15, 3, 1024, 1.4); r = noise(16, 40, 1024, .95); g = noise(17, 250, 1024, .1); wA = .040 + .016 * noise(18, 4, 60, 1.2); op = step(-.3, 1., noise(19, 4, 24, 1.3)); cA = step(wA * 1.35, wA * .4, A['edge']); cB = step(.075, .02, B['edge']) * op; crack = np.maximum(cA, cB * .75); lip = step(.02, .26, A['edge'])
    base = f * .0035 + lip * .010 + step(0, .3, B['edge']) * .003 + (percell(A, 20) - .5) * .008 + r * .0008 - crack * .016; p = Pile(S, base); p.stones(3600, .004, .018, 21, flat=.8, planes=8, power=4, soft=.6, sink=.2, tries=1); st = p.id > 0; sw = straw(S, 700, 22); k = (sw.h > 0) & (crack < .5)
    a = ramp(clamp(.5 + f * .12 + r * .06 + (percell(A, 23) - .5) * .26), (0, '443c35'), (.4, '5a5047'), (.7, '6c6155'), (1, '827667')); a = mix(a, rgb('8a7e6d'), lip * step(-.4, 1.8, noise(24, 6, 200, 1.2)) * .38); a *= (1 + g * .05)[..., None]; a = np.where(st[..., None], a * .5 + ramp(p.rand(25), (0, '4a423a'), (.8, '726759'), (1, '9a8e7c')) * .5, a)
    a = np.where(k[..., None], ramp(sw.rand(26), (0, '8f7d58'), (1, 'c9b98c')), a); a = mix(a, rgb('241f1b'), crack * .80); h = p.h + k * .0015; ao = ao_of(h, S, (.01, .03, .07), 1.0); a *= (.74 + .26 * ao)[..., None]; save('soil_black', S, even(a), h, clamp(.92 + g * .01), 0., ao)


@mat
def ballast():
    S = 2.0; p = Pile(S, noise(41, 3, 20, 1.6) * .0012 - .02); p.stones(4200, .018, .034, 42, flat=.62, planes=9, tries=1); p.stones(5200, .017, .034, 43, flat=.62, planes=9, tries=4); p.stones(1200, .007, .016, 44, flat=.6, planes=8, tries=6)
    t = p.rand(45); u = p.rand(46); g = noise(47, 60, 1024, .7); s = noise(48, 200, 1024, .1); dust = noise(49, 4, 300, 1.2)
    a = ramp(t, (0, '595654'), (.3, '736f6b'), (.6, '86817b'), (.85, '989086'), (1, 'ada090')); a = mix(a, rgb('80604a'), step(.66, .95, u) * .42 + step(-.4, 2., dust) * .20); a *= (1 + g * .045 + s * .05)[..., None]
    h = p.h + g * 2.0e-4 + s * 5e-5; ao = ao_of(h, S, (.006, .016, .035), 1.15); a *= (.40 + .64 * ao)[..., None]; a = mix(a, rgb('4b3a2d'), step(.5, .15, ao) * .4); save('ballast', S, even(a, 500, .6), h, clamp(.80 + step(-.6, 2, dust) * .1 + s * .02), 0., ao, nk=.75)


@mat
def gravel():
    S = 2.0; f = noise(51, 3, 700, 1.3); base = f * .0022 + noise(52, 40, 1024, .9) * .0006; p = Pile(S, base); p.stones(3200, .003, .008, 53, flat=.7, soft=.6, tries=1, sink=.45, power=1); p.stones(2600, .006, .020, 54, flat=.62, soft=.7, tries=2, sink=.5, power=2.5); p.stones(500, .010, .017, 55, flat=.55, soft=1., tries=2, sink=.35); st = p.id > 0; g = noise(56, 150, 1024, .4)
    a = ramp(clamp(.5 + f * .15), (0, '776552'), (.5, '93806a'), (1, 'ab9a83')); sc = ramp(p.rand(57), (0, '625c56'), (.3, '827a71'), (.55, '9c8c7a'), (.8, 'a99583'), (1, 'c4b8a8')); a = np.where(st[..., None], mix(sc, rgb('93806a'), .16), a) * (1 + g * .05)[..., None]; h = p.h + g * 8e-5; ao = ao_of(h, S, (.004, .012, .03), 1.1); a *= (.48 + .55 * ao)[..., None]; save('gravel', S, even(a, 450, .7), h, clamp(.88 - st * .1), 0., ao, nk=.8)


@mat
def paddy_mud():
    """Harvested paddy: smooth wet silt, stubble in planting rows, puddles in the hollows."""
    S = 4.0; f = noise(61, 3, 200, 1.7); r = noise(62, 25, 900, 1.2); g = noise(63, 250, 1024, .1); base = f * .0045 + r * .0010; n = 18; rr = rng(64); p = Pile(S, base)
    for i in range(n * n):
        cx, cy = ((i % n) + .5 + (rr.random() - .5) * .35) / n, ((i // n) + .5 + (rr.random() - .5) * .22) / n
        if rr.random() < .1: continue
        R = (.018 + .02 * rr.random()) * p.px; ix, X, Y = p._patch(cx * N, cy * N, R * 2.4); d = np.hypot(X, Y) / R; p.h[ix] += .012 * np.exp(-d * d)
        for _ in range(rr.integers(14, 30)):
            a = rr.random() * 6.283; L = (.02 + .055 * rr.random()) * p.px; w = 1.5 + rr.random() * 1.1; q = R * rr.random() * .7; ix, X, Y = p._patch(cx * N + np.cos(a) * (q + L * .5), cy * N + np.sin(a) * (q + L * .5), L * .5 + w); u = (X * np.cos(a) + Y * np.sin(a)) / L * 2; k = (-X * np.sin(a) + Y * np.cos(a)) / w; m = (np.abs(u) < 1) & (np.abs(k) < 1); p.put(ix, p.h[ix] * .4 + .010 + .012 * rr.random() + (1 - k * k) * .001, m, u * .5 + .5, k)
    s2 = straw(S, 1500, 65, .04, .2, .0024); lay = (s2.h > 0) & (p.id == 0); st = p.id > 0; pf = noise(68, 6, 120, 1.4); wet = step(.1, -1.6, pf + r * .1); pool = step(-1.42, -1.62, pf + r * .06) * (~st)
    a = ramp(clamp(.5 + f * .16 + r * .07), (0, '453a2e'), (.4, '5e5040'), (.7, '776753'), (1, '918069')); a = mix(a, a * .66, wet[..., None] * .7); a *= (1 + g * .03)[..., None]; a = np.where(st[..., None], ramp(p.rand(66), (0, '7b6d4c'), (.6, '9f9068'), (1, 'bfb083')) * (.6 + .45 * p.t[..., None]), a); a = np.where(lay[..., None], ramp(s2.rand(67), (0, '8a7750'), (1, 'c2b083')), a); a = mix(a, rgb('554d40'), pool * .7)
    h = np.where(pool > .5, blur(p.h, 40), p.h) + lay * .0015; h = mix(p.h + lay * .0015, h, pool); ao = ao_of(h, S, (.008, .025, .07), .9); a *= (.7 + .3 * ao)[..., None]; save('paddy_mud', S, even(a), h, clamp(.84 - wet * .36 - pool * .36 + st * .1), 0., ao, nk=.8)


@mat
def sand():
    S = 4.0; f = noise(71, 3, 60, 1.8); wx = noise(72, 2, 30, 1.8) * .020; rp = np.sin((V + wx + .006 * noise(73, 5, 90, 1.5)) * 2 * np.pi * 42) * step(-.6, 1.2, noise(74, 2, 16, 1.6)); g = noise(75, 200, 1024, .2); r = noise(76, 20, 900, 1.2); foot = step(1.5, 2.6, noise(77, 14, 60, .9)); base = f * .008 + rp * .0021 + r * .0010 - foot * .009; p = Pile(S, base); p.stones(900, .003, .011, 78, flat=.6, soft=.7, tries=1, power=4); st = p.id > 0; sw = straw(S, 160, 79)
    a = ramp(clamp(.5 + f * .08 + rp * .07 + r * .07), (0, '9c8566'), (.4, 'b49d7c'), (.7, 'c6b18f'), (1, 'd6c5a6')); a *= (1 + g * .055)[..., None]; a = mix(a, rgb('8b7455'), foot * .25); a = np.where(st[..., None], ramp(p.rand(80), (0, '6f655a'), (.6, 'a39482'), (1, 'd0c7b8')), a); a = np.where((sw.h > 0)[..., None], rgb('8f7c5c'), a); h = p.h + (sw.h > 0) * .001 + g * 8e-5; ao = ao_of(h, S, (.008, .03, .08), .7); a *= (.8 + .2 * ao)[..., None]; save('sand', S, even(a), h, clamp(.92 + g * .015), 0., ao)


@mat
def leaf_litter():
    S = 3.0; f = noise(81, 3, 600, 1.3); p = Pile(S, f * .004); p.leaves(2600, .05, .10, 82, .42, .003); p.blades(500, .06, .3, .003, 83, lift=.004, bend=.3); p.leaves(3200, .06, .13, 84, .40, .006); p.leaves(700, .08, .15, 85, .55, .008); on = p.id > 0; g = noise(86, 100, 1024, .5); q = p.rand(87); v = p.w
    a = ramp(q, (0, '3f2e20'), (.2, '5c432d'), (.45, '7a5a3a'), (.65, '967047'), (.82, 'b18c5c'), (.93, 'c5a878'), (1, '7f7a45')); a = mix(a, a * .72, step(.13, 0, np.abs(v)) * .6); a = mix(a, a * .8, (step(.1, .0, np.abs(((np.abs(v) * .9 + p.t * 7) * 2.2) % 1 - .5)) * .5)); a = mix(a, a * .6, step(.8, 2., noise(88, 20, 500, .9)) * .7); a = np.where(on[..., None], a, ramp(clamp(.5 + f * .2), (0, '3b2e22'), (1, '6b553e'))) * (1 + g * .05)[..., None]
    h = p.h + g * 1e-4; ao = ao_of(h, S, (.006, .02, .05), 1.1); a *= (.48 + .55 * ao)[..., None]; save('leaf_litter', S, even(a, 450), blur(h, .8), clamp(.80 + g * .02), 0., ao, nk=.7)


def facets(c, seed, k=1.5): return (percell(c, seed) - .5) + c['dx'] * (percell(c, seed + 1) - .5) * k + c['dy'] * (percell(c, seed + 2) - .5) * k


@mat
def rock_granite():
    """Weathered South Indian gneiss: rounded, exfoliating, streaked black by water, lichen spots."""
    S = 4.0; f = noise(91, 3, 60, 1.9); r = noise(92, 12, 1024, 1.15); g = noise(93, 250, 1024, .1); wx, wy = noise(94, 3, 260, 1.8) * .018, noise(95, 3, 260, 1.8) * .018; sh = noise(96, 4, 300, 1.35); s1, s2 = step(.35, .41, sh), step(1.05, 1.11, sh + r * .06); c = cells(4, seed=97, wx=wx, wy=wy); crack = step(.010, .002, c['edge']) * step(-.1, .6, noise(98, 2, 10, 1.6)); mi = cells(300, seed=99, jitter=1); q = percell(mi, 100)
    run = step(.5, 1.9, noise(101, 6, 160, 1.2, .16, 1)); li = step(1.35, 1.5, noise(102, 9, 260, 1.05)); lw = step(1.5, 1.62, noise(103, 11, 260, 1.0)); a = ramp(clamp(.5 + f * .07 + r * .11 + s1 * .10), (0, '6e645d'), (.35, '877b71'), (.65, '9b8d80'), (1, 'b1a294')); a = mix(a, rgb('a98a76'), step(.2, 1.8, noise(104, 4, 90, 1.4)) * .30); a = mix(a, rgb('4a4642'), run * .42); a = mix(a, rgb('55544c'), li * .5); a = mix(a, rgb('b9bba6'), lw * .55); a = mix(a, rgb('4c4845'), (q > .86) * .35); a = mix(a, rgb('cfc6bb'), (q < .1) * .35); a *= (1 + g * .04)[..., None]; a = mix(a, rgb('332d28'), crack * .8)
    h = f * .012 + s1 * .006 + s2 * .007 + r * .0018 + (q - .5) * .0008 + g * 2e-4 - crack * .016; ao = ao_of(h, S, (.01, .03, .08), .9); a *= (.75 + .25 * ao)[..., None]; save('rock_granite', S, even(a), h, clamp(.86 + g * .012 - run * .06), 0., ao)


@mat
def rock_basalt():
    """Deccan trap in a cutting: blocky joints, small conchoidal faces, brown weathering skins."""
    S = 4.0; wx, wy = noise(111, 3, 160, 1.7) * .006, noise(112, 3, 160, 1.7) * .006; A, B, C2 = cells(8, 10, 113, .9, wx, wy), cells(22, 26, 114, 1, wx, wy), cells(60, 64, 115, 1, wx * .7, wy * .7); r = noise(116, 12, 1024, 1.1); g = noise(117, 250, 1024, .1); m = noise(118, 3, 120, 1.3); fr = step(-.4, .8, noise(119, 4, 50, 1.4)); fa, fb, fc = facets(A, 120, 1.2), facets(B, 123, 1.4), facets(C2, 126, 1.4)
    j = step(.026, .004, A['edge'] + noise(129, 10, 200, 1) * .008); j2 = step(.05, .01, B['edge']) * fr * .7; ir = step(.0, 1.7, m + r * .3); du = step(.3, 1.8, noise(130, 5, 300, 1.2)); ves = step(.30, .16, cells(210, seed=131, jitter=1)['f1']) * (percell(cells(210, seed=131, jitter=1), 132) > .8)
    a = ramp(clamp(.5 + fb * .30 + fc * .20 + r * .07), (0, '3c3a39'), (.35, '514e4b'), (.65, '65615c'), (1, '7e7870')); a = mix(a, rgb('785c45'), ir * .45); a = mix(a, rgb('968672'), du * .30); a *= (1 + g * .045)[..., None]; a = mix(a, rgb('201d1b'), clamp(j * .7 + j2 * .35 + ves * .4)); a = mix(a, rgb('90927f'), step(1.6, 1.75, noise(133, 10, 260, 1.05)) * .4)
    h = fa * .085 + fb * .045 * (.4 + .6 * fr) + fc * .010 + r * .0014 + g * 2e-4 - j * .014 - j2 * .004 - ves * .0015; ao = ao_of(h, S, (.012, .035, .09), 1.0); a *= (.62 + .40 * ao)[..., None]; save('rock_basalt', S, even(a), blur(h, .8), clamp(.84 + g * .012), 0., ao, nk=.75)


@mat
def rock_sandstone():
    """Bedded red-buff quartzite: strata across U, blocks broken along V."""
    S = 4.0; wv = noise(141, 2, 24, 1.8, 1, 1.) * .006 + noise(142, 6, 300, 1.2, 1, .5) * .0014; v = V + wv; r = rng(143); n = 30; hs = .35 + r.random(n) ** 2 * 1.9; e = np.concatenate([[0], np.cumsum(hs) / hs.sum()]).astype(F); vv = v % 1; i = np.clip(np.searchsorted(e, vv, 'right') - 1, 0, n - 1); T = r.random((n, 5)).astype(F)[i]; th = (e[1:] - e[:-1])[i]; ev = np.minimum(vv - e[i], e[i + 1] - vv) * S
    nx = (3 + r.integers(0, 6, n))[i]; x = (U + noise(144, 4, 200, 1.3) * .006) * nx + T[..., 0] * 7; bx = np.floor(x).astype(int) % nx; fx = x - np.floor(x); bid = i * 16 + bx; Q = r.random((n * 16, 5)).astype(F)[bid]; eh = np.minimum(fx, 1 - fx) / nx * S; d = np.minimum(ev, eh + (Q[..., 4] > .6) * .05) + noise(145, 20, 400, 1) * .0025
    jt = step(.007, .001, d) * step(-1.2, .2, noise(151, 4, 40, 1.3)); rnd = step(0, .035, d); lam = noise(146, 6, 700, .95, 1, .10); rr = noise(147, 10, 1024, 1.15); g = noise(148, 250, 1024, .1); m = noise(149, 3, 100, 1.4); run = step(.5, 2., noise(150, 6, 160, 1.2, .16, 1))
    a = ramp(clamp(.12 + T[..., 1] * .5 + Q[..., 0] * .26 + lam * .06 + rr * .05), (0, '74574a'), (.3, '8b6b5a'), (.55, '9f8069'), (.8, 'b1957d'), (1, 'c3ad95')); a = mix(a, rgb('57463c'), run * .35); a = mix(a, rgb('b7a590'), step(.5, 2, m) * .3); a *= (1 + g * .04)[..., None]; a = mix(a, rgb('2f241d'), jt * .6)
    h = (T[..., 2] - .5) * .030 + (Q[..., 1] - .5) * .030 + (fx - .5) * (Q[..., 2] - .5) * .03 + rnd * .014 + lam * .0011 + rr * .0018 + g * 1.5e-4 - jt * .012; ao = ao_of(h, S, (.012, .035, .09), 1.0); a *= (.62 + .40 * ao)[..., None]; save('rock_sandstone', S, even(a), blur(h, .9), clamp(.88 + g * .012), 0., ao, nk=.75)
