"""Metals, paint, plastics, wood, cloth, bark."""
from tex import *
from registry import mat


@mat
def painted_metal():
    S = 1.0; peel = noise(1, 45, 160, 1.0); fine = noise(2, 200, 900, .6); broad = noise(3, 2, 6, 2); dust = noise(4, 3, 200, 1.1, .22, 1); dust2 = noise(5, 4, 400, 1.0)
    scr = Pile(S); scr.blades(420, .02, .16, .00035, 6, lift=0, bend=.15, taper=.6); s = blur((scr.h > 0).astype(F), .6)
    d = step(-.6, 2.6, dust * .7 + dust2 * .5)
    h = peel * 1.6e-5 + fine * 1.5e-6 + broad * 2.2e-4 - s * 1.5e-5
    a = mix(rgb('f2f2f0'), rgb('cfc6b6'), d * .55); a = mix(a, rgb('fbfbfa'), s * .25); a *= (1 + noise(7, 300, 900, .3) * .006)[..., None]
    save('painted_metal', S, a, h, clamp(.33 + d * .3 + s * .12 + dust2 * .02), 0., clamp(1 - d * .08), nk=6, normal_scale=.2)


@mat
def steel_worn():
    S = 1.0; w = noise(11, 3, 300, 1.15); w2 = noise(12, 6, 700, .9); ox = step(-.1, 1.7, w); rust = step(1.35, 2.3, noise(18, 7, 300, 1.1) * .75 + w2 * .65)
    scr = Pile(S); scr.blades(2600, .01, .14, .0005, 13, lift=0, bend=.2, taper=.6); deep = Pile(S); deep.blades(160, .03, .3, .0009, 14, lift=0, bend=.1, taper=.5)
    s = blur((scr.h > 0) * scr.rand(1), .5); ds = blur((deep.h > 0) * 1., .8); pit = step(1.5, 2.6, noise(15, 90, 700, .5)) * step(-.5, 1.5, w2)
    a = mix(rgb('85868a'), rgb('4c4a49'), ox * .85); a = mix(a, rgb('a9aaae'), s * .45 * (1 - rust)); a = mix(a, rgb('c4c5c8'), ds * .4 * (1 - rust)); a = mix(a, ramp(w2 * .5 + .4, (0, '35221a'), (.5, '573525'), (1, '7a4c30')), rust * .75); a = mix(a, rgb('2c2724'), pit * .6); a *= (1 + w2 * .035)[..., None]
    h = noise(16, 2, 5, 2) * 2e-4 + w2 * 2.2e-5 + rust * (6e-5 + noise(17, 100, 800, .6) * 4e-5) - pit * 1.6e-4 - s * 3e-5 - ds * 9e-5
    save('steel_worn', S, a, h, clamp(.36 + ox * .22 + rust * .32 - s * .06 + w2 * .035 + pit * .2), clamp(.96 - rust * .8 - pit * .3), nk=3, normal_scale=.4)


@mat
def rexine():
    S = .5; wx, wy = noise(21, 4, 60, 1.4) * .0016, noise(22, 4, 60, 1.4) * .0016
    c = cells(190, seed=23, jitter=1, wx=wx, wy=wy); d = cells(70, seed=24, jitter=1, wx=wx * 2, wy=wy * 2)
    crease = step(.17, .0, c['edge']); big = step(.09, 0, d['edge']); dome = step(0, .42, c['edge'])
    pore = step(.12, .02, c['f1']) * (percell(c, 25) > .82); fold = noise(26, 2, 8, 1.8)
    h = dome * 1.3e-4 * (.7 + .6 * percell(c, 27)) - crease * 4e-5 - big * 1.1e-4 - pore * 8e-5 + fold * 3.5e-4 + noise(28, 200, 900, .4) * 3e-6
    rub = step(-.4, 1.6, noise(29, 2, 60, 1.3)); a = mix(rgb('eeeeec'), rgb('cbc9c4'), clamp(crease * .4 + big * .45 + pore * .4)); a = mix(a, rgb('e0dbd0'), rub * .3); a *= (1 + (percell(c, 30) - .5) * .035)[..., None]
    save('rexine', S, a, h, clamp(.46 - rub * .1 + crease * .16 + big * .12 + noise(31, 100, 600, .5) * .012), 0., clamp(1 - crease * .25 - big * .3))


@mat
def steel_brushed():
    S = 1.0; l = noise(41, 4, 1024, .75, 1, .012); l2 = noise(42, 4, 1024, .35, 1, .004); sm = noise(43, 4, 200, 1.3); sc = Pile(S); sc.blades(260, .02, .2, .0004, 44, lift=0, bend=.1, taper=.5); s = blur((sc.h > 0) * 1., .5)
    a = mix(rgb('b9babc'), rgb('d3d4d6'), clamp(.5 + l * .2 + l2 * .12)); a = mix(a, rgb('a8a49d'), step(.2, 2.8, sm) * .14); a = mix(a, rgb('e4e4e6'), s * .3)
    save('steel_brushed', S, a, l * 3e-6 + l2 * 3e-6 + noise(45, 2, 5, 2) * 1.5e-4 - s * 1.5e-5, clamp(.30 + l * .045 + step(-.2, 3., sm) * .09 + s * .05), .98, 1., nk=5, normal_scale=.2)


@mat
def aluminium():
    S = 1.0; l = noise(51, 6, 1024, .8, 1, .02); m = noise(52, 3, 300, 1.2); g = noise(53, 200, 1024, .2); dr = noise(54, 4, 200, 1.1, .15, 1); sc = Pile(S); sc.blades(700, .005, .1, .0006, 55, lift=0, bend=.2); s = blur((sc.h > 0) * sc.rand(2), .6); ding = clamp(1 - cells(16, seed=56, jitter=1)['f1'] / .16) ** 2 * (percell(cells(16, seed=56, jitter=1), 57) > .82); d = step(.1, 2.4, dr + m * .4)
    a = mix(rgb('c3c5c7'), rgb('cfd0d1'), clamp(.5 + l * .25)); a = mix(a, rgb('a29c91'), d * .16); a = mix(a, rgb('dfe0e2'), s * .4); a *= (1 + g * .012)[..., None]
    save('aluminium', S, a, l * 2e-6 + noise(58, 2, 5, 2) * 2e-4 - ding * 4e-4 - s * 2e-5 + g * 1e-6, clamp(.37 + d * .12 + m * .02 - s * .05 + l * .015), clamp(.97 - d * .08), clamp(1 - ding * .1), nk=4, normal_scale=.25)


@mat
def rust():
    S = 1.0; w = noise(61, 3, 600, 1.15); m = noise(62, 5, 200, 1.1); g = noise(63, 120, 1024, .5); fl = noise(64, 6, 500, 1.1); f1, f2, f3 = step(.3, .42, fl), step(1.0, 1.1, fl + m * .3), step(-.8, -.7, fl); run = noise(65, 6, 300, 1.1, .12, 1)
    a = ramp(clamp(.5 + w * .17 + g * .05), (0, '35231d'), (.3, '4d3226'), (.55, '6a4431'), (.8, '835a40'), (1, '9f7a5a')); a = mix(a, rgb('3a2822'), f1 * .55); a = mix(a, rgb('6b4a38'), f2 * .7); a = mix(a, rgb('7c4c30'), step(.4, 2, run) * .3); a *= (1 + g * .06)[..., None]
    h = w * 1.2e-4 + g * 5e-5 + f1 * 2.6e-4 + f2 * 3e-4 + f3 * 1.5e-4; save('rust', S, even(a, 300, .5), h, clamp(.90 - f1 * .14 + g * .02), f1 * .25, clamp(ao_of(h, S, (.002, .006), .8)), nk=1.6)


@mat
def cast_iron_grime():
    S = 1.0; w = noise(71, 3, 500, 1.2); g = noise(72, 90, 700, .4); d = step(-.5, 1.8, noise(73, 3, 400, 1.15)); oil = step(.6, 2.2, noise(74, 6, 260, 1.15)); lump = noise(75, 30, 120, .8); rs = step(1.1, 2., noise(76, 5, 400, 1.1))
    a = ramp(clamp(.5 + w * .15), (0, '2a2725'), (.5, '3a3633'), (1, '4b4641')); a = mix(a, rgb('75634f'), d * .55); a = mix(a, rgb('59382a'), rs * .55); a = mix(a, rgb('1a1817'), oil * .7); a *= (1 + g * .06)[..., None]
    h = lump * 7e-5 + g * 5.5e-5 + w * 1.5e-4 + d * step(0, 2, g) * 5e-5; save('cast_iron_grime', S, even(a, 300, .4), h, clamp(.70 + d * .22 - oil * .34 + g * .02 + rs * .1), clamp(.35 - d * .3 - rs * .3), nk=1.3)


@mat
def laminate():
    S = 1.0; t = noise(81, 60, 420, .7); g = noise(82, 200, 1024, .2); m = noise(83, 2, 200, 1.4); fl = noise(84, 60, 900, .5, 1, .3); hand = step(.6, 2.2, noise(85, 3, 60, 1.4))
    a = mix(rgb('efeeea'), rgb('e4e2db'), step(.6, 1.6, fl) * .6); a = mix(a, rgb('faf9f6'), step(.9, 2., -fl) * .7); a = mix(a, rgb('d5cdbd'), hand * .3 + step(.5, 2.5, m) * .15)
    save('laminate', S, a, t * 9e-6 + g * 2.5e-6 + noise(86, 2, 4, 2) * 8e-5, clamp(.38 + hand * .1 + t * .02), 0., 1., nk=5, normal_scale=.22)


@mat
def vinyl_floor():
    S = 1.0; wx, wy = noise(91, 60, 400, .9) * .0012, noise(92, 60, 400, .9) * .0012; c = cells(150, seed=93, jitter=1, wx=wx, wy=wy); c2 = cells(260, seed=94, jitter=1, wx=wx, wy=wy); r, r2 = percell(c, 95), percell(c2, 96); m = noise(97, 3, 300, 1.2); w = step(-.4, 2., noise(98, 2, 100, 1.4))
    a = np.broadcast_to(rgb('868685'), (N, N, 3)).copy(); a = mix(a, rgb('6d6e70'), step(.62, .63, r)); a = mix(a, rgb('b7b6b0'), step(.88, .89, r)); a = mix(a, rgb('4e4f53'), step(.955, .96, r)); a = mix(a, rgb('9a9a97'), step(.70, .71, r2) * .8); a = mix(a, rgb('5f6062'), step(.90, .91, r2) * .85); a = mix(a, rgb('8a7a66'), step(.97, .975, r2) * .7)
    sc = Pile(S); sc.blades(240, .02, .16, .0012, 99, lift=0, bend=.35); s = blur((sc.h > 0) * sc.rand(3), 1.2); a = mix(a, rgb('5b544a'), w * .22 + step(.5, 2.4, m) * .28); a = mix(a, rgb('a9a6a0'), s * .35)
    h = (r - .5) * 5e-6 + noise(100, 120, 700, .5) * 6e-6 - s * 1.5e-5 + noise(101, 2, 6, 2) * 2e-4; save('vinyl_floor', S, a, h, clamp(.44 + w * .16 + s * .12 + step(.5, 2.4, m) * .12), 0., 1., nk=4, normal_scale=.25)


@mat
def rubber():
    S = 1.0; m = noise(111, 3, 300, 1.2); g = noise(112, 100, 900, .4); d = step(-1.5, 3., m + noise(113, 4, 500, 1.) * .5); sc = Pile(S); sc.blades(500, .005, .06, .001, 114, lift=0); s = blur((sc.h > 0) * sc.rand(2), .8)
    a = mix(rgb('29292a'), rgb('343333'), clamp(.5 + m * .2)); a = mix(a, rgb('6f665a'), d * .22); a = mix(a, rgb('565453'), s * .4); a *= (1 + g * .04)[..., None]
    save('rubber', S, a, g * 1.2e-5 + noise(115, 3, 9, 2) * 1.5e-4 - s * 4e-5, clamp(.66 + d * .22 + s * .06 + g * .015), 0., nk=3, normal_scale=.35)


def grain(seed, u, v, rings=16., asp=9.):
    """Timber: rings (0..1 saw), fibres and pores; fibres run along u."""
    f = sample(noise(seed, 2, 40, 1.9, 1, 1 / asp), u, v); fib = sample(noise(seed + 1, 8, 1024, .7, 1, .015), u, v); t = (f * rings / 5 + 40) % 1; return step(0, .75, t) * step(1, .86, t), fib, f


@mat
def wood_planks():
    S = 1.5; n = 10; r = rng(121); T = r.random((n, 6)).astype(F); y = V * n; iy = y.astype(int); fy = y - iy; t = T[iy]; x = (U + t[..., 0]) * 1.0; end = np.abs((x % 1) - .5) * S; ex = np.minimum(end, 9); seg = (x % 1 > .5).astype(F); off = t[..., 1] + seg * .37
    wob = noise(122, 3, 60, 1.6) * .0009; e = np.minimum(np.minimum(fy, 1 - fy) * S / n + wob, ex); R, fib, f = grain(123, U + off, (V + t[..., 2] * .7 + seg * .2), 22, 10); gap = step(.0028, .0014, e); rnd = step(.010, .001, e)
    tone = (t[..., 3] + seg * .31) % 1; w = noise(126, 3, 300, 1.2); a = ramp(clamp(.52 + fib * .10 - R * .24 + (tone - .5) * .34), (0, '4c3a2a'), (.35, '6f573f'), (.65, '8c7253'), (1, 'ab9170')); a = mix(a, rgb('8c867b'), step(-.6, 1.8, w) * .5 * (.5 + tone * .5)); a = mix(a, rgb('4a4035'), rnd * .35 * step(-1.5, 1, w))
    crack = step(1.5, 2.3, sample(noise(127, 5, 700, .9, 1, .03), U + off, V)) * (tone > .3); nail = np.minimum(np.hypot((np.abs((x % 1) - .5) - .012) * S, (np.abs(fy - .5) - .27) * S / n), 1); nl = step(.0042, .003, nail); a = mix(a, rgb('2f2822'), crack * .7); a = mix(a, rgb('3a2c24'), nl * .85 + step(.012, .003, nail) * .25); a = mix(a, rgb('15110e'), gap * .92)
    h = -gap * .005 - rnd * .0012 + (fib * 6e-5 - R * 1.3e-4) - crack * 7e-4 + (tone - .5) * .0008 - nl * 4e-4 + ((fy - .5) * (t[..., 4] - .5) * .004) * (1 - gap); save('wood_planks', S, a, h, clamp(.74 + R * .06 + step(-.6, 1.8, w) * .1 - nl * .2), nl * .5)


@mat
def wood_varnished():
    S = 1.0; R, fib, f = grain(131, U, V, 26, 7); po = step(1.7, 2.6, noise(134, 30, 1024, .3, 1, .06)); m = noise(135, 4, 300, 1.2); w = step(.2, 3., m)
    a = ramp(clamp(.55 - R * .30 + fib * .085 + f * .05), (0, '3c1f12'), (.35, '5f3420'), (.65, '7f4c2d'), (1, 'a06a40')); a = mix(a, rgb('2a150c'), po * .55); a = mix(a, rgb('8d6646'), w * .12)
    save('wood_varnished', S, a, -po * 2e-5 + fib * 2e-6 - R * 4e-6 + noise(136, 20, 90, 1) * 6e-6 + noise(137, 2, 4, 2) * 1e-4, clamp(+.24 + w * .10 + po * .1 + m * .02), 0., 1., nk=4, normal_scale=.25)


@mat
def fabric():
    S = .5; n = 96; wob = noise(141, 4, 60, 1.3) * .0006; x, y = (U + wob) * n, (V + noise(142, 4, 60, 1.3) * .0006) * n; ix, iy = np.floor(x).astype(int) % n, np.floor(y).astype(int) % n; fx, fy = x - np.floor(x) - .5, y - np.floor(y) - .5; r = rng(143); wa, we = r.random(n).astype(F)[ix], r.random(n).astype(F)[iy]
    ov = (ix + iy) % 2 == 0; cu = np.sqrt(clamp(1 - (fx * 2.1) ** 2)); cv = np.sqrt(clamp(1 - (fy * 2.1) ** 2)); hw = cu * (.55 + .45 * np.cos(fy * np.pi)); hf = cv * (.55 + .45 * np.cos(fx * np.pi)); zw = hw + ov * .55; zf = hf + (~ov) * .55; top = zw > zf; z = np.maximum(zw, zf); fib = np.where(top, noise(144, 60, 1024, .4, .15, 1), noise(145, 60, 1024, .4, 1, .15)); fuzz = noise(146, 200, 1024, .1); m = noise(147, 2, 40, 1.5)
    gap = step(.75, .25, z); a = mix(rgb('ebe8e1'), rgb('f3f1ec'), np.where(top, wa, we)); a = mix(a, rgb('b5aea0'), gap * .7); a *= (1 + fib * .022 + fuzz * .012)[..., None]; a = mix(a, rgb('d9d0bf'), step(.4, 2.2, m) * .3)
    save('fabric', S, a, z * 4.5e-4 + fib * 1.6e-5 + m * 1e-4, clamp(.90 + fuzz * .01), 0., clamp(1 - gap * .5), nk=.7)


@mat
def bark_palm():
    """U round the trunk, V down it: leaf-scar rings with fine upright fissures."""
    S = 1.0; n = 15; wv = noise(151, 1, 24, 1.7) * .010 + noise(152, 8, 120, 1.2) * .0022; y = (V + wv + .012 * np.sin(V * 2 * np.pi * 3)) * n; iy = np.floor(y).astype(int) % n; fy = y - np.floor(y); r = rng(153).random((n, 3)).astype(F)[iy]
    ring = step(.0, .10, fy) * step(1., .55, fy); lip = step(.16, .03, fy); fib = noise(154, 30, 1024, .7, .09, 1); fis = step(.9, 1.9, noise(155, 9, 400, .8, .16, 1)) * step(.12, .3, fy); m = noise(156, 3, 300, 1.2); li = step(1.05, 1.3, noise(157, 6, 200, 1.1)); g = noise(158, 150, 1024, .3)
    a = ramp(clamp(.5 + m * .14 + fib * .10 + (r[..., 0] - .5) * .25), (0, '655b4f'), (.4, '84796b'), (.7, '9c9182'), (1, 'b5ab9b')); a = mix(a, rgb('564b40'), lip * .62); a = mix(a, rgb('3f362e'), fis * .7); a = mix(a, rgb('b9bbab'), li * .5); a = mix(a, rgb('6a7052'), step(1.2, 2.2, -m) * .35); a *= (1 + g * .04)[..., None]
    h = ring * .0030 * (.6 + .8 * r[..., 1]) + fib * 2.6e-4 - fis * .0022 + m * 5e-4 + g * 6e-5; save('bark_palm', S, even(a, 400, .5), h, clamp(.90 + g * .01), 0.)


@mat
def bark_tree():
    S = 1.0; wx = noise(161, 3, 120, 1.6) * .013; wy = noise(162, 3, 120, 1.6) * .02; c = cells(15, 5, 163, 1, wx, wy); d = cells(34, 15, 164, 1, wx * 1.3, wy * 1.3); fib = noise(165, 20, 1024, .8, .2, 1); m = noise(166, 3, 300, 1.2); g = noise(167, 120, 1024, .4)
    fis = step(.12 + .025 * m, .01, c['edge']); f2 = step(.13, .02, d['edge']); plate = step(0, .32, c['edge']); r = percell(c, 168); li = step(1.35, 1.6, noise(169, 8, 260, 1.05)) * (1 - fis)
    a = ramp(clamp(.5 + m * .13 + fib * .11 + (r - .5) * .26 + plate * .1), (0, '4a3d32'), (.4, '6a5a4a'), (.7, '85745f'), (1, 'a39079')); a = mix(a, rgb('3c3027'), f2 * .5); a = mix(a, rgb('231b15'), fis * .70); a = mix(a, rgb('9ea08a'), li * .55); a *= (1 + g * .05)[..., None]
    h = plate * .007 + (percell(d, 170) - .5) * .0022 + fib * 6e-4 - fis * .006 - f2 * .0018 + g * 1.4e-4; save('bark_tree', S, even(a, 400, .5), h, clamp(.91 + g * .01), 0.)
