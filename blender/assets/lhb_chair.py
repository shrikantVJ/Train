"""lhb_chair: LHB air conditioned chair car. Same shell as the other LHB coaches with wide sealed windows and rows of 3 + 2 reclining seats (78 seats, LHB coach article, Wikipedia). Window pitch and seat colours are approximate."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); import icf_common as I; from lhb_common import *; import lhb_common as L
L.WW, L.WH = 1.40, .72; L.WZ = L.FL + .74 + L.WH / 2; P = 1.84; WX = bays(10, P, -8.28)
class Chair(L.Coach):
    def __init__(s, C): super().__init__(C); s.ac = True
    def interior(s):
        b = s.b; b.cur = 'interior_simple'; FL = L.FL; CH = FL + S['ceiling_h']; n = 17; p = 1.0; x0 = -8.35
        for i in range(n):
            x = x0 + i * p; sg = 1 if i < n // 2 else -1 # seats face the middle
            for ys in ((1.36, .88, .40), (-.88, -1.36)):
                for y in ys:
                    b.box('BL', (.46, .44, .12), (x, y, FL + .44), .035, 2); b.box('BL', (.13, .44, .66), (x - sg * .25, y, FL + .80), .045, 2, (0, -sg * .20, 0)); b.box('CURT', (.10, .30, .17), (x - sg * .325, y, FL + 1.12), .04, 2, (0, -sg * .20, 0))
                for y in [ys[0] + .235] + [q - .235 for q in ys]: b.box('K', (.40, .045, .05), (x, y, FL + .64), .015, 1); b.box('K', (.05, .035, .26), (x + .12, y, FL + .51), .008, 1)
                b.box('K', (.10, abs(ys[0] - ys[-1]) + .3, .22), (x, sum(ys) / len(ys), FL + .16), .02, 1)
        for sd in (1, -1): # luggage racks
            b.box('AL', (17.6, .06, .03), (0, sd * 1.02, FL + 1.76), .008, 1)
            for i in range(7): b.tube('ST', [(-8.8, sd * (1.10 + .07 * i), FL + 1.76), (8.8, sd * (1.10 + .07 * i), FL + 1.76)], .008, 4, False)
            for x in np.linspace(-8.8, 8.8, 11): b.box('AL', (.04, .56, .05), (x, sd * 1.28, FL + 1.74), .008, 1)
        for x in (-9.12, 9.12): b.box('L', (.04, 1.05, 2.05), (x, 1.02, FL + 1.02), .004, 1); b.box('L', (.04, 1.05, 2.05), (x, -1.02, FL + 1.02), .004, 1)
        for sx in (1, -1):
            for sd in (1, -1): b.box('L', (1.38, .035, 2.2), (sx * 9.84, sd * .52, FL + 1.1), .004, 1); b.box('L', (.035, .98, 1.98), (sx * 10.53, sd * 1.01, FL + .99), .004, 1); b.box('AL', (.62, .02, 1.8), (sx * 9.82, sd * .495, FL + .92), .006)
        for x in WX: # curtains gathered at the window posts
            for sd in (1, -1):
                for sg in (-1, 1): w = s.rnd.uniform(.10, .30); b.grid('C', [[(x + sg * (L.WW / 2 - w * q), sd * (1.50 + .012 * math.sin(q * 26)), z) for q in np.linspace(0, 1, 11)] for z in np.linspace(L.WZ - L.WH / 2 - .02, L.WZ + L.WH / 2 + .03, 5)])
        s.lamps = []
        for x in np.linspace(-8.2, 8.2, 9):
            for y in (.36, -.36): z = CH - .03; b.box('L', (1.5, .12, .03), (x, y, z), .008, 1); b.box('E', (1.42, .06, .02), (x, y, z - .022), .006, 1); s.lamps.append((x, y, z - .07))
        for x in (10.0, 10.95, -10.0, -10.95): b.box('E', (.5, .06, .02), (x, 0, CH - .05), .006, 1); s.lamps.append((x, 0, CH - .10))
        b.cur = 'body'
    def finish(s):
        base = L.materials
        def more(): M = base(); M['CURT'] = mat('SEAT_cover', '#d9d6cb', .9); M['BL'] = mat('T_rexine__seat', '#2b4f86', .6); return M
        L.materials = more; O = super().finish(); L.materials = base; return O
_atlas = L.atlas
def atlas(id, C):
    p, R, b = _atlas(id, C); I.repaint(p, R, 'dest', [('दिन की गाड़ी   DAY EXPRESS', 1), ('AIR CONDITIONED CHAIR CAR', .8)], (20, 30, 90), (238, 232, 205), (20, 30, 90)).convert('RGB').save(b['dest']); return p, R, b
L.atlas = atlas; L.Coach = Chair; L.RED, L.GREY = '#2f6fae', '#c4c8c9'
C = dict(kind='chair', num='230614', zone='NR  उरे', code='LWSCZAC', label='C4', tare='43.0', cap='78 SEATS', hi='वातानुकूलित कुर्सी यान', en='AC CHAIR CAR', ta='', hi2='कुर्सी यान', en2='AIR CONDITIONED', ta2='', wx=WX, pitch=P,
    under=[('tank', -3.6, 1.6), ('tank', 3.6, 1.6), ('box', -.9, 1.9, 1, 'batt', .68), ('box', -.9, 1.9, -1, 'fins', .68), ('box', 1.35, 1.25, 1, 'plain', .62), ('res', 1.45, 1.25, -1), ('panel', -2.35, 1), ('res', -2.35, .7, -1, .15), ('box', 5.0, .8, 1, 'fins', .5, .6)],
    shots=[('d', (15.5, -7.5, 6.0), (8.0, 0, 2.5), 'day', 34), ('c', (.6, 7.8, 2.6), (0, 0, 2.2), 'day', 28)])
if __name__ == '__main__':
    if '--draft' in sys.argv: sys.argv.append('--quick'); L.export = lambda *a: None
    L.build('lhb_chair', C)
