import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from icf_common import *
# Air conditioned three tier (also stands for two tier): one extra wide sealed window a bay (irfca.org FAQ), roof mounted units over the ends.
setup(win=(1.02, .62)); BX = bays(9, 1.70, -6.80)
class Ac(Car):
    def __init__(s, C): super().__init__(C); s.ac = True
    def roof(s):
        b = s.b; b.cur = 'body'
        for sx in (1, -1): s.rmpu(sx * 8.5); [b.box('K', (.12, .05, .06), (sx * 10.2, y, L.roof_z(y) + .02), .01) for y in (-1.15, 1.15)]
        for i in range(6): s.torpedo(-5.5 + 2.2 * i, 0)
    def interior(s):
        super().interior(); b = s.b; b.cur = 'interior_simple'
        for x in s.C['bays']:
            for sd in (1, -1):
                for sg in (-1, 1): w = s.rnd.uniform(.10, .38); b.grid('C', [[(x + sg * (L.WW / 2 - w * q), sd * (1.50 + .012 * math.sin(q * 26)), z) for q in np.linspace(0, 1, 11)] for z in np.linspace(L.WZ - L.WH / 2 - .02, L.WZ + L.WH / 2 + .03, 5)])
        b.cur = 'body'
C = dict(kind='ac3', num='08117', zone='SR  दरे', code='WGACCN', label='B1', tare='47.6', cap='64 BERTHS', hi='वातानुकूलित 3 टियर', en='AC 3 TIER', ta='', hi2='वातानुकूलित शयनयान', en2='AIR CONDITIONED', ta2='', warm=False,
    bays=BX, pitch=1.70, wx=BX, seams=[-7.65 + 1.70 * i for i in range(10)] + [9.35, -9.35],
    under=[('box', -1.6, 2.2, 1, 'batt', .66, .8), ('box', -1.6, 2.2, -1, 'fins', .66, .8), ('panel', 1.4, 1), ('res', 1.5, 1.25, -1), ('res', 3.4, .95, -1, .15), ('box', 3.7, 1.3, 1, 'fins', .6, .6), ('cyl', .75, .25)])
if __name__ == '__main__': build('icf_ac3', C, Ac)
