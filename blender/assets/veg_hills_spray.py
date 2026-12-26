"""Branch sprays for the hill and valley trees (veg_hills): deodar, blue pine, chir pine, evergreen forest, sal, and the bare winter twigs of poplar, willow, chinar and apple; plus a creeper.
Same method and rules as veg_spray.py, own atlas (4 x 4). Usage: tools/slot.sh python3 blender/assets/veg_hills_spray.py"""
import sys, os, shutil; sys.argv = ['x', '--quick'] if '--quick' in sys.argv else ['x']; sys.path[:0] = ['/home/user/work/khidki/blender/lib', '/home/user/work/khidki/blender/assets']
import veg_spray as V, veg_spray_tone as T, numpy as np, math; X = V.X; OLD = V.TEX; NEW = f'{X.OUT}/veg_hills_tex'; os.makedirs(NEW, exist_ok=True); os.makedirs('/tmp/w', exist_ok=True)
V.TEX = T.TEX = NEW; V.GRID = T.GRID = 4; V.R = X.R = np.random.default_rng(77); R = X.R; UP, O, Z, arc, stem, leaf, rot, lerp = X.UP, X.O, X.Z, X.arc, X.stem, X.leaf, X.rot, X.lerp
for b in ('bark_fissure_a', 'bark_fissure_n', 'bark_plate_a', 'bark_plate_n', 'bark_smooth_a', 'bark_smooth_n'): shutil.copy(f'{OLD}/{b}.png', NEW)
def tuft(p, d, n, L, w, g, open_=.9, sag=0.):
    """A brush of needles round a shoot end."""
    d = d / np.linalg.norm(d)
    for i in range(n): a = 2.4 * i; s = np.cross(d, Z + .01); s /= np.linalg.norm(s); u = np.cross(s, d); q = open_ * R.uniform(.35, 1.1); leaf(p, d + (s * math.cos(a) + u * math.sin(a)) * q - UP * sag * R.uniform(.5, 1.2), L * R.uniform(.7, 1.15), w, g[R.integers(len(g))], n=2, shape=(.6, .5), fold=0, curl=.1)
def needles(g, L, w, gap, n, open_, sag, wood):
    def f(cluster):
        def tw(p, d, ln):
            pts, dirs = arc(p, d, ln, 5, R.normal(0, .3), .06); stem(pts, .006, .003, wood, 4); m = max(2, int(ln / gap))
            for i in range(m): t = .15 + .85 * (i + .6) / m; tuft(lerp(pts, t), rot(dirs[3], (1 if i % 2 else -1) * R.uniform(.3, .9)), n, L, w, g, open_, sag)
            tuft(pts[-1], dirs[-1], n + 4, L, w, g, open_, sag)
        tw(O, UP, .42); tw(UP * .1, rot(UP, .75), .3); tw(UP * .16, rot(UP, -.75), .3)
    return f
def broadleaf(g, L, W, n, shape, curl=.18, fold=.18, wood=(.2, .16, .11), rib=1.5):
    def f(cluster):
        def tw(p, d, ln, k):
            pts, dirs = arc(p, d, ln, 5, R.normal(0, .5), .1); stem(pts, .006, .003, wood)
            for i in range(k): t = .2 + .8 * (i + .5) / k; s = 1 if i % 2 else -1; leaf(lerp(pts, t), rot(dirs[3], s * R.uniform(.25, 1.5)) - UP * .12 + Z * R.uniform(-.3, .4), L * R.uniform(.75, 1.2), W * R.uniform(.8, 1.15), g[R.integers(len(g))], n=7, shape=shape, curl=curl, fold=fold, rib=rib)
        tw(O, UP, .42, n); tw(UP * .1, rot(UP, .75), .3, n - 3); tw(UP * .14, rot(UP, -.7), .3, n - 3)
    return f
def twigs(col, ang, L, lv, leaves=0., lg=None, sag=0., n=5):
    def f(cluster):
        def br(p, d, ln, k):
            pts, dirs = arc(p, d - UP * sag * (2 - k) * .35, ln, 5, R.normal(0, .35), .08); stem(pts, .0032 * (k + 1), .0018 * (k + .7), np.array(col) * R.uniform(.8, 1.2), 4)
            if k:
                for i in range(n): t = .2 + .78 * (i + R.uniform(.2, .8)) / n; br(lerp(pts, t), rot(dirs[3], (1 if i % 2 else -1) * ang * R.uniform(.6, 1.3)) + Z * R.uniform(-.35, .35), ln * R.uniform(.4, .65), k - 1)
            if leaves and R.random() < leaves: leaf(pts[-1], dirs[-1] - UP * .8, .15, .16, lg[R.integers(len(lg))], n=6, shape=(.5, .6), curl=.5, fold=.35, serr=.25)
        br(O, UP, L, lv)
    return f
blue = [(.050, .092, .070), (.064, .112, .080), (.040, .076, .058), (.082, .125, .078)]; pine = [(.078, .118, .040), (.095, .138, .046), (.062, .098, .036), (.13, .13, .05)]; bp = [(.070, .108, .062), (.088, .128, .070), (.056, .090, .054)]
dark = [(.052, .098, .026), (.068, .118, .030), (.042, .082, .024), (.09, .14, .034)]; mid = [(.075, .128, .032), (.098, .155, .038), (.06, .105, .029), (.16, .165, .045)]; sal = [(.072, .118, .032), (.09, .138, .037), (.06, .1, .028), (.13, .135, .042)]; vine = [(.07, .13, .032), (.09, .155, .04), (.055, .105, .03)]
wood = (.13, .1, .075); V.S.clear(); sp = V.sp
sp('deodar1', needles(blue, .085, .0068, .036, 17, 1.05, .05, wood), 2.3, 14, .5, 1.05, .12, .155, depth=.14, bark=(.12, .095, .075)); sp('deodar2', needles(blue, .085, .0068, .036, 17, 1.05, .15, wood), 2.7, 16, .4, .85, .55, .155, depth=.2, bark=(.12, .095, .075))
sp('bluepine1', needles(bp, .17, .0056, .075, 19, .6, .35, wood), 1.9, 9, .58, .85, .1, .21, bark=(.15, .125, .1)); sp('bluepine2', needles(bp, .18, .0056, .075, 19, .55, .5, wood), 2.1, 10, .48, .7, .35, .21, bark=(.15, .125, .1))
sp('chir1', needles(pine, .24, .0062, .10, 24, .8, .15, (.19, .11, .065)), 1.8, 8, .52, .8, -.15, .27, bark=(.21, .125, .075)); sp('ever1', broadleaf(dark, .15, .055, 15, (.85, .75)), 1.7, 9, .6, .95, .2, .22, bark=(.2, .17, .12)); sp('ever2', broadleaf(mid, .13, .058, 15, (.8, .7)), 1.6, 9, .62, .95, .1, .22, bark=(.2, .17, .12))
sp('sal1', broadleaf(sal, .21, .12, 10, (.68, .62)), 1.8, 8, .55, .85, .3, .27, bark=(.17, .13, .09)); sp('sal2', broadleaf(sal, .19, .11, 10, (.68, .62)), 2.0, 9, .45, .75, .6, .28, bark=(.17, .13, .09))
sp('barepoplar', twigs((.26, .22, .165), .42, .5, 2, n=5), 2.0, 11, .45, .42, -.5, .3, bark=(.27, .235, .185)); sp('barewillow', twigs((.27, .2, .095), .3, .75, 1, sag=.35, n=6), 1.9, 12, .55, .5, .7, .2, bark=(.21, .165, .11)); sp('barechinar', twigs((.21, .17, .13), .8, .5, 2, .10, [(.27, .115, .035), (.33, .155, .05), (.2, .085, .03)], n=5), 2.0, 9, .6, .85, .1, .3, bark=(.29, .26, .21)); sp('bareapple', twigs((.16, .125, .1), .9, .42, 2, n=5), 1.6, 9, .6, .95, -.1, .26, bark=(.15, .12, .1))
sp('creeper1', broadleaf(vine, .085, .08, 14, (.45, .7), .15, .12, (.12, .13, .05)), 1.4, 8, .75, 1.1, .35, .17, bark=(.14, .13, .07)); sp('drythorn', twigs((.3, .235, .165), 1.05, .55, 2, n=6), 1.5, 9, .8, 1.1, .0, .3, bark=(.24, .18, .125))
if __name__ == '__main__': V.main(); T.finish()
