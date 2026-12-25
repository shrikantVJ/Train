"""Masonry, concrete, tiles, plaster, roofs, roads."""
from tex import *
from registry import mat


def pores(n, seed, keep, rmax=.45):
    """Round air holes: mask 0..1, a fraction `keep` of cells hold one."""
    c = cells(n, seed=seed, jitter=1); r = percell(c, seed + 1) ** 2.2 * rmax + .05; return step(r, r * .55, c['f1']) * (percell(c, seed + 2) < keep)


@mat
def concrete():
    S = 2.0; w = noise(1, 2, 400, 1.2); m = noise(2, 5, 60, 1.3); g = noise(3, 250, 1024, .1); p = clamp(pores(80, 4, .10, .3) + pores(190, 7, .14, .36)); wx = noise(10, 3, 200, 1.7) * .007
    c = cells(4, seed=11, wx=wx, wy=noise(12, 3, 200, 1.7) * .007); crack = step(.0035, .0008, c['edge']) * step(.1, .9, noise(13, 2, 12, 1.5))
    a = ramp(clamp(.5 + w * .13 + m * .05), (0, '857f76'), (.5, 'a19c92'), (1, 'b9b4a9')); a = mix(a, rgb('8d8578'), step(.5, 2.2, m) * .28); a *= (1 + g * .035)[..., None]; a = mix(a, rgb('55504a'), p * .6 + crack * .55); a = even(a, 400, .55)
    h = w * 5e-4 + noise(14, 60, 700, .8) * 1.1e-4 + g * 5e-5 - p * 1.8e-3 - crack * 1.5e-3
    save('concrete', S, a, h, clamp(.82 + w * .035 + g * .015 + p * .08), 0., None)


@mat
def platform_tile():
    S = 2.4; n = 4; x, y = U * n, V * n; ix, iy = x.astype(int), y.astype(int); r = rng(31); T = r.random((n, n, 6)).astype(F)[iy, ix]
    fx, fy = x - ix, y - iy; e = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * S / n + noise(32, 30, 300, .8) * .0004      # metres from the joint
    su, sv = U + T[..., 0], V + T[..., 1]; swap = T[..., 2] > .5; su, sv = np.where(swap, sv, su), np.where(swap, su, sv)
    cloud = sample(noise(33, 3, 200, 1.5, 1, 2.2), su, sv); vein = sample(noise(34, 3, 120, 1.5, .6, 2.5), su, sv); cleft = sample(noise(35, 6, 300, 1.4, 1, 1.6), su, sv); spec = noise(36, 250, 1024, .05)
    v = step(.10, 0, np.abs(vein)) * step(-.3, 1.2, cloud); tone = T[..., 3] - .5
    a = ramp(clamp(.5 + cloud * .15 + tone * .26), (0, '6d6e66'), (.35, '838377'), (.65, '969487'), (1, 'a8a294')); a = mix(a, rgb('8f8064'), (T[..., 4] > .68) * .22 * step(-1, 1, cloud)); a = mix(a, rgb('b9b8aa'), v * .22); a *= (1 + spec * .03)[..., None]
    grout = step(.0042, .0026, e); near = step(.05, .003, e); dirt = noise(37, 3, 300, 1.2); d = clamp(step(.2, 2.2, dirt) * .45 + near * step(-1.2, 1.4, dirt) * .55)
    a = mix(a, rgb('5f584c'), d * .5); a = mix(a, mix(rgb('6e675b'), rgb('4a443b'), step(-1, 1, dirt)), grout)
    spots = pores(26, 38, .10, .3); a = mix(a, rgb('54332a'), spots * .28 * (1 - grout)); a = mix(a, rgb('3f3c38'), pores(34, 45, .12, .22) * .35)          # old paan and gum marks, faint
    chip = step(.0065 + noise(41, 20, 200, .9) * .0022, .004, e) * step(1., 1.6, noise(42, 8, 80, 1.)); lip = (T[..., 5] - .5) * .0012; tilt = ((fx - .5) * (T[..., 0] - .5) + (fy - .5) * (T[..., 1] - .5)) * .0022
    h = np.where(grout > .5, -.0022, lip + tilt) + cleft * 1.7e-4 * (1 - grout) + grout * noise(43, 60, 500, .8) * 2e-4 - chip * .001 - step(.007, .0035, e) * .0006
    rough = clamp(.40 + tone * .1 + d * .32 + grout * .45 + noise(44, 4, 200, 1.1) * .05 + v * -.03)
    save('platform_tile', S, a, blur(h, 1.0), rough, 0., clamp(1 - grout * .45 - near * .07))


@mat
def plaster():
    S = 2.0; w = noise(51, 2, 500, 1.3); trowel = noise(52, 5, 70, 1.5, 1.8, 1); g = noise(53, 200, 1024, .2); st = noise(54, 5, 160, 1.2, .10, 1); st2 = noise(55, 2, 200, 1.3)
    streak = step(.3, 2.4, st * .8 + st2 * .5); damp = step(.9, 1.35, st2) * .6 + step(.9, 1.0, st2) * step(1.12, 1.0, st2) * .5; wx, wy = noise(56, 4, 200, 1.7) * .008, noise(57, 4, 200, 1.7) * .008
    c = cells(5, seed=58, wx=wx, wy=wy); crack = step(.006, .001, c['edge']) * step(.0, .8, noise(59, 2, 10, 1.5)); flake = step(1.75, 1.85, noise(60, 4, 250, 1.15))
    a = ramp(clamp(.55 + w * .14), (0, 'd8d2c6'), (.5, 'e8e4da'), (1, 'f2efe7')); a = mix(a, rgb('a89d8a'), streak * .38); a = mix(a, rgb('b9ac94'), damp * .28); a = mix(a, rgb('b3a792'), flake * .75); a = mix(a, rgb('6d6557'), crack * .6); a *= (1 + g * .018)[..., None]; a = even(a, 450, .4)
    h = trowel * 6e-4 + noise(61, 40, 600, .9) * 1.3e-4 + g * 3e-5 - flake * 9e-4 - crack * 1.2e-3
    save('plaster', S, a, h, clamp(.86 + w * .02 + streak * .05 + flake * .05), 0.)


@mat
def concrete_worn():
    S = 2.0; w = noise(71, 3, 500, 1.15); m = noise(72, 3, 90, 1.4); g = noise(73, 250, 1024, .1); wear = step(-.2, .5, noise(74, 4, 500, 1.15)); wx, wy = noise(75, 3, 260, 1.65) * .011, noise(76, 3, 260, 1.65) * .011; c = cells(105, seed=77, jitter=1, wx=wx * .15, wy=wy * .15); r = percell(c, 78); agg = step(.14, .26, c['edge']) * (r > .42) * wear
    k = cells(4, seed=79, wx=wx, wy=wy); crack = step(.011, .002, k['edge'] - .006 * noise(80, 20, 200, 1)) * step(-.2, .5, noise(81, 2, 12, 1.5)); k2 = cells(11, seed=82, wx=wx, wy=wy); hair = step(.016, .002, k2['edge']) * step(.5, 1.1, noise(83, 2, 12, 1.5)); stain = step(.5, 1.7, m); run = step(.6, 2.4, noise(84, 5, 200, 1.1, .12, 1))
    a = ramp(clamp(.5 + w * .15), (0, '6d675e'), (.5, '8c867b'), (1, 'a69f92')); a = np.where((agg > .5)[..., None], mix(a, ramp(percell(c, 85), (0, '5a5753'), (.4, '7d766d'), (.75, '95897a'), (1, 'b3a99b')), .8), a); a = mix(a, rgb('524b42'), stain * .4 + run * .18); a = mix(a, rgb('312c27'), clamp(crack * .85 + hair * .55)); a *= (1 + g * .045)[..., None]
    h = -wear * .0012 + agg * .0011 * (.5 + r) * step(.0, .5, c['edge']) + w * 4e-4 + g * 6e-5 - crack * .004 - hair * .001 + noise(86, 60, 700, .8) * 1.5e-4; save('concrete_worn', S, even(a, 400, .55), h, clamp(.86 - agg * .1 - stain * .08 + g * .015), 0.)


@mat
def tactile_yellow():
    S = 1.2; n = 4; b = 6; x, y = U * n, V * n; ix, iy = x.astype(int), y.astype(int); T = rng(91).random((n, n, 3)).astype(F)[iy, ix]; fx, fy = x - ix, y - iy; e = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)) * S / n + noise(92, 30, 300, .8) * .0003; q = np.hypot((fx * b) % 1 - .5, (fy * b) % 1 - .5) * .05; dome = step(.0165, .0105, q); w = noise(93, 3, 400, 1.15); m = noise(94, 4, 150, 1.2); g = noise(95, 200, 1024, .2)
    grout = step(.0036, .002, e); foot = step(.024, .0155, q) * (1 - step(.0165, .013, q)); worn = dome * step(-.4, 1.2, w + m * .5); d = clamp(step(-.3, 2.2, m) * .55 + foot * .45 * step(-1.5, 1, w))
    a = mix(rgb('c9992b'), rgb('dcb24a'), clamp(.5 + w * .2 + (T[..., 0] - .5) * .6)); a = mix(a, rgb('d9c48c'), worn * .55); a = mix(a, rgb('6f6048'), d * .62); a = mix(a, rgb('5b5042'), grout * .9); a *= (1 + g * .025)[..., None]
    h = dome * .0048 - grout * .002 + (T[..., 1] - .5) * .001 + w * 1e-4 + g * 2e-5; save('tactile_yellow', S, a, h, clamp(.62 + d * .25 - worn * .16 + grout * .2), 0., clamp(1 - foot * .35 - grout * .4))


@mat
def granite():
    S = 1.0; wx, wy = noise(101, 30, 500, 1.) * .0022, noise(102, 30, 500, 1.) * .0022; c = cells(110, seed=103, jitter=1, wx=wx, wy=wy); d = cells(210, seed=104, jitter=1, wx=wx, wy=wy); r, q = percell(c, 105), percell(d, 106); w = noise(107, 3, 200, 1.2); g = noise(108, 150, 1024, .5); b = percell(c, 109)
    a = ramp(r, (0, '8b8886'), (.35, 'a7a4a0'), (.6, 'b5a69c'), (.8, 'c2bcb4'), (1, 'd4d0c9')); a = mix(a, rgb('38383a'), step(.80, .81, q + w * .03) * .88); a = mix(a, rgb('6a6765'), step(.62, .63, q) * step(.80, .79, q) * .5); a *= (1 + g * .03 + (b - .5) * .06)[..., None]; dirt = step(.5, 2.4, w); a = mix(a, rgb('8d8374'), dirt * .25)
    save('granite', S, a, noise(110, 3, 9, 2) * 8e-5 + (b - .5) * 4e-6 + g * 2e-6, clamp(.20 + dirt * .3 + g * .015 + step(.80, .81, q) * .04), 0., 1., nk=4, normal_scale=.25)


def bond(nx, ny, seed, S, wob=.0008, shift=.5):
    """Running bond; returns distance to joint in metres, ids and per-unit randoms."""
    wx, wy = noise(seed, 20, 400, 1.1) * wob / S, noise(seed + 1, 20, 400, 1.1) * wob / S; y = (V + wy) * ny; iy = np.floor(y).astype(int); r = rng(seed + 2); jit = (r.random(ny) - .5).astype(F)[iy % ny] * .10; x = (U + wx) * nx + (iy % 2) * shift + jit; ix = np.floor(x).astype(int); fx, fy = x - ix, y - iy
    T = r.random((ny, nx, 8)).astype(F)[iy % ny, ix % nx]; return np.minimum(np.minimum(fx, 1 - fx) * S / nx, np.minimum(fy, 1 - fy) * S / ny), T, fx, fy


@mat
def brick_red():
    S = 1.44; e, T, fx, fy = bond(6, 18, 111, S, .0011); w = noise(114, 4, 500, 1.1); g = noise(115, 150, 1024, .4); m = noise(116, 2, 60, 1.4); su, sv = U + T[..., 0], V + T[..., 1]; sp = sample(noise(117, 8, 500, 1.0), su, sv); j = step(.0072, .0045, e + noise(118, 60, 400, .8) * .0006); edge = step(.014, .005, e); pit = step(1.4, 2.2, sample(noise(119, 40, 500, .6), su, sv)); chip = step(.016 + .006 * sp, .010, e) * (T[..., 5] > .6) * step(.4, 1, sp)
    a = ramp(clamp(T[..., 2] * .7 + .15 + sp * .07), (0, '6a3a2d'), (.3, '824938'), (.6, '935643'), (.85, 'a26a54'), (1, 'ad7f68')); a = mix(a, rgb('4b302a'), (T[..., 3] > .86) * .32); a = mix(a, rgb('c9a890'), step(.7, 2.2, w) * .30); a *= (1 + g * .05 + sp * .03)[..., None]; a = mix(a, rgb('4a251b'), pit * .5); mo = mix(rgb('9c9283'), rgb('b3a999'), clamp(.5 + w * .25)); a = mix(a, mo, j); a = mix(a, rgb('575045'), step(.6, 2., m) * .35)
    tilt = ((fx - .5) * (T[..., 6] - .5) + (fy - .5) * (T[..., 7] - .5)) * .004; h = np.where(j > .5, -.0042 + w * .0004, 0) * step(.3, .7, j) + (1 - j) * (tilt + (T[..., 4] - .5) * .002 + sp * 2.5e-4 - pit * .001 - chip * .003 - edge * .0009) + g * 8e-5; save('brick_red', S, even(a, 420, .5), blur(h, .8), clamp(.88 + g * .01 + j * .04), 0.)


@mat
def corrugated_metal():
    """Ridges run down V, 76 mm pitch."""
    S = 1.216; n = 16; x = U + noise(121, 1, 5, 2) * .0010; ph = np.cos(x * 2 * np.pi * n); w = noise(122, 3, 400, 1.15); run = noise(123, 5, 400, 1.05, .07, 1); sg = cells(80, seed=124, jitter=1); r = percell(sg, 125); g = noise(126, 200, 1024, .2); valley = step(.2, -1, ph); rust = step(1.0, 1.75, w * .65 + run * .65 + valley * .35); wash = step(-.2, 2., run) * (.4 + .6 * valley)
    lap = step(.004, .001, np.abs(V - .5 + noise(127, 3, 40, 1.5) * .0006) * S); nail = np.hypot(((x * 8) % 1 - .5) * S / 8, ((V * 2) % 1 - .75 + .0) * S / 2 + .0); nl = step(.0085, .006, nail); nr = step(.05, .006, nail) * step(-1, 1, run)
    a = mix(rgb('9fa2a3'), rgb('b8babb'), r * .55 + .2); a = mix(a, rgb('857d72'), wash * .5); rc = ramp(clamp(.5 + w * .2 + g * .05), (0, '4d2d20'), (.5, '74432a'), (1, '996241')); a = mix(a, rc, clamp(rust * .92 + nr * .45)); a = mix(a, rgb('3b352f'), lap * .75); a = mix(a, rgb('6e6a66'), nl * .8); a *= (1 + g * .02)[..., None]
    h = ph * .0088 + step(.5, .497, V) * .0012 * step(.0, .02, V) + rust * 1.5e-4 * noise(128, 100, 800, .6) + nl * .003; save('corrugated_metal', S, a, h, clamp(.42 + wash * .25 + rust * .4 + r * .05), clamp(.92 - wash * .45 - rust * .85), clamp(.80 + .2 * ph - lap * .4))


@mat
def roof_tile_clay():
    """Mangalore tiles; V runs down the slope."""
    S = 1.44; nx, ny = 6, 4; wy = noise(131, 3, 60, 1.6) * .0014; y = (V + wy) * ny; iy = np.floor(y).astype(int); fy = y - iy; r = rng(132); x = U * nx + (r.random(ny) - .5).astype(F)[iy % ny] * .06 + noise(133, 3, 40, 1.6) * .004; ix = np.floor(x).astype(int); fx = x - ix; T = r.random((ny, nx, 7)).astype(F)[iy % ny, ix % nx]
    bar = lambda c, w: np.sqrt(clamp(1 - ((fx - c) / w) ** 2)); roll = bar(.89, .10); rib = bar(.40, .075) * .6; ch = clamp(np.sin(clamp((fx - .02) / .31) * np.pi)) + clamp(np.sin(clamp((fx - .475) / .315) * np.pi)); lipb = step(.90, .985, fy); gapx = step(.012, .003, np.minimum(fx, 1 - fx)) * .7; shade = step(.0, .05, fy)
    w = noise(134, 4, 500, 1.1); g = noise(135, 120, 1024, .4); m = noise(136, 3, 200, 1.3); al = step(.1, 1.6, m + (fy - .5) * .9 + noise(137, 20, 400, .9) * .4); run = noise(138, 6, 300, 1.1, .12, 1)
    a = ramp(clamp(T[..., 0] * .5 + .25 + w * .08 - ch * .10), (0, '6d4030'), (.3, '875340'), (.6, '9b644c'), (.85, 'ab775c'), (1, 'b88f75')); a = mix(a, rgb('3f3831'), al * .60 * (.35 + .65 * T[..., 1])); a = mix(a, rgb('8f8a77'), step(1.5, 1.8, noise(139, 8, 250, 1.05)) * .5); a = mix(a, rgb('d1a687'), step(.8, 2.2, run) * .25); a *= (1 + g * .045)[..., None]; a = mix(a, rgb('1f1713'), clamp(gapx * .7 + step(.035, .0, fy) * .8))
    h = roll * .017 + rib * .017 - ch * .007 + fy * .020 + lipb * .003 + (T[..., 2] - .5) * .003 + ((fx - .5) * (T[..., 3] - .5)) * .006 - gapx * .006 + w * 2.5e-4 + g * 1e-4; save('roof_tile_clay', S, even(a, 500, .4), blur(h, 1.2), clamp(.84 + al * .08 + g * .01), 0., ao_of(h, S, (.006, .016, .04), 1.0))


@mat
def asphalt():
    S = 2.0; wx, wy = noise(141, 40, 500, 1) * .0009, noise(142, 40, 500, 1) * .0009; c = cells(170, seed=143, jitter=1, wx=wx, wy=wy); d = cells(330, seed=144, jitter=1, wx=wx, wy=wy); r, q = percell(c, 145), percell(d, 146); w = noise(147, 3, 400, 1.15); g = noise(148, 200, 1024, .1); m = noise(149, 5, 200, 1.2)
    s1 = step(.10, .26, c['edge']) * (r > .35); s2 = step(.12, .3, d['edge']) * (q > .5) * (1 - s1); st = clamp(s1 + s2 * .8); expo = step(-1.2, .8, w); k = cells(5, seed=150, wx=noise(151, 3, 200, 1.3) * .01, wy=noise(152, 3, 200, 1.3) * .01); crack = step(.010, .002, k['edge']) * step(.2, .9, noise(153, 2, 12, 1.5))
    a = mix(rgb('3b3937'), rgb('4b4845'), clamp(.5 + w * .25)); sc = ramp(percell(c, 154) * s1 + percell(d, 155) * (1 - s1), (0, '57534f'), (.5, '726d66'), (.85, '8c857b'), (1, 'a59d92')); a = mix(a, sc, st * (.35 + .5 * expo)); a = mix(a, rgb('7d6f5d'), step(-1., 3., m + w * .4) * .30); a = mix(a, rgb('1f1c1a'), crack * .8); a *= (1 + g * .05)[..., None]
    h = s1 * step(0, .45, c['edge']) * .0020 * (.6 + r * .6) + s2 * .0010 + w * 4e-4 + g * 5e-5 - crack * .004; save('asphalt', S, even(a, 400, .6), h, clamp(.86 - st * .08 + g * .015), 0.)


@mat
def stone_masonry():
    """Coursed rubble: uneven courses, pitched faces, recessed mortar."""
    S = 2.0; r = rng(161); ny = 8; hs = .7 + .6 * r.random(ny); ye = np.concatenate([[0], np.cumsum(hs) / hs.sum()]).astype(F); wx, wy = noise(162, 4, 300, 1.25) * .0034, noise(163, 4, 300, 1.25) * .0030; v = (V + wy) % 1; u = (U + wx) % 1; iy = np.clip(np.searchsorted(ye, v, 'right') - 1, 0, ny - 1); e = np.minimum(v - ye[iy], ye[iy + 1] - v); idm = np.zeros((N, N), int); cx = np.zeros((N, N), F); ex = np.zeros((N, N), F); wd = np.ones((N, N), F); nid = 0
    for j in range(ny):
        nx = r.integers(5, 8); q = .6 + .8 * r.random(nx); xe = np.concatenate([[0], np.cumsum(q) / q.sum()]).astype(F); o = r.random(); s = iy == j; uu = (u[s] + o) % 1; k = np.clip(np.searchsorted(xe, uu, 'right') - 1, 0, nx - 1); ex[s] = np.minimum(uu - xe[k], xe[k + 1] - uu); wd[s] = xe[k + 1] - xe[k]; cx[s] = (uu - xe[k]) / wd[s] - .5; idm[s] = nid + k; nid += nx
    e2 = np.minimum(e, ex); rc = .012; qx, qy = clamp(rc - ex, 0, rc), clamp(rc - e, 0, rc); D = np.where((ex < rc) & (e < rc), rc - np.hypot(qx, qy), e2) * S + noise(164, 25, 400, 1) * .0012; T = r.random((nid, 8)).astype(F)[idm]; su, sv = U + T[..., 0], V + T[..., 1]; rk = sample(noise(165, 5, 500, 1.35), su, sv); fc = cells(26, seed=166, jitter=1, wx=wx * 2, wy=wy * 2); fac = (percell(fc, 167) - .5) + fc['dx'] * (percell(fc, 168) - .5) * 1.5 + fc['dy'] * (percell(fc, 169) - .5) * 1.5; g = noise(170, 150, 1024, .4); w = noise(171, 3, 400, 1.2)
    j = step(.0095, .0055, D); a = ramp(clamp(T[..., 2] * .6 + .2 + rk * .08), (0, '5b5650'), (.3, '726b63'), (.6, '877e73'), (.85, '998e7f'), (1, 'aa9e8c')); a = mix(a, rgb('8f6b50'), (T[..., 3] > .72) * .25); a = mix(a, rgb('4f463d'), step(.5, 2., w) * .35); a = mix(a, rgb('a4a08e'), step(1.5, 1.8, noise(172, 8, 250, 1.05)) * .4); a *= (1 + g * .05 + fac * .10)[..., None]; a = mix(a, mix(rgb('8d8375'), rgb('a69c8c'), clamp(.5 + w * .25)), j)
    h = (1 - j) * (step(.004, .035, D) * .012 + rk * .0014 + fac * .0045 + (T[..., 4] - .5) * .006 + cx * (T[..., 5] - .5) * .012) + j * w * .0006 + g * 1.4e-4; save('stone_masonry', S, even(a, 450, .5), blur(h, .8), clamp(.86 + g * .012 + j * .06), 0.)


@mat
def thatch():
    """Palm and straw thatch; V runs down the slope. Butts tuck under, tips lie over the next course."""
    S = 1.6; n = 4; p = Pile(S); r = rng(181); wob = noise(182, 2, 40, 1.4)[0] * .012
    for i in range(15000):
        c = r.integers(n); x = r.random() * N; L = (.42 + .26 * r.random()) * p.px * (1 if i < 14300 else .8); w = .0030 * p.px * (.6 + 1.1 * r.random() ** 2); a = 1.5708 + r.normal(0, .07 if i < 11000 else .17); b = .10 * (r.random() * 2 - 1)
        tip = ((c + 1) / n + wob[int(x)] + r.normal(0, .020)) * N; ix, X, Y = p._patch(x - np.cos(a) * L * .5, tip - np.sin(a) * L * .5, L * .52 + w); u = (X * np.cos(a) + Y * np.sin(a)) / L * 2; v = -X * np.sin(a) + Y * np.cos(a) - b * L * .5 * (u * u - .33); t = u * .5 + .5; q = v / (w * (1 - .5 * t * t)); m = (np.abs(u) < 1) & (np.abs(q) < 1); p.put(ix, .050 * t + .014 * r.random() + (1 - q * q) * w / p.px * .6, m, t, q)
    q = p.rand(185); w = noise(186, 3, 200, 1.2); a = ramp(q, (0, '54483a'), (.3, '776951'), (.6, '95866b'), (.85, 'ae9e80'), (1, 'c4b591')) * (.80 + .26 * (1 - p.w ** 2))[..., None] * (.72 + .32 * p.t)[..., None]; a = mix(a, rgb('5b564e'), step(-.2, 2.4, w) * .4); h = p.h; ao = ao_of(h, S, (.006, .018, .05), 1.1); a = np.where((p.id == 0)[..., None], rgb('3a3126'), a) * (.40 + .64 * ao)[..., None]
    save('thatch', S, a, blur(h, .7), .93, 0., ao, nk=.55)
