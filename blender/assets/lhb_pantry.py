"""lhb_pantry: LHB hot buffet (pantry) car. Same shell as the other LHB coaches; few windows, kitchen louvres, a wide loading door and exhaust hoods on the roof.
Which windows and louvres a real car has varies: approx."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); import icf_common as I; from lhb_common import *; import lhb_common as L
WX = [-8.1, -6.3, 5.4, 7.2, 8.7]
class Pantry(L.Coach):
    def __init__(s, C): super().__init__(C); s.ac = True
    def layout(s):
        o = [('door', x, DZ, DW, DH, .05) for x in (DX, -DX)] + [('win', x, WZ, WW, WH, .07) for x in s.C['wx']] + [('win', 3.55, WZ + .10, .70, .42, .05), ('toilet', -9.93, FL + 1.32, .36, .46, .05)]
        return o + [('ldoor', .35, DZ, 1.5, DH, .05)] + [('louvre', x, 2.44, 1.25, .62, .03) for x in (-4.45, -2.75)] + [('louvre', 2.2, 2.44, .95, .62, .03)]
    def roof(s):
        b = s.b; b.cur = 'body'
        for sx in (1, -1): s.rmpu(sx * 9.0)
        for x in (-4.6, -3.0, -1.4): # cooking hoods: square cowls with louvred sides and a rain cap
            b.box('K', (.92, .92, .20), (x, 0, 4.10), .02, 2); b.box('R', (1.08, 1.08, .05), (x, 0, 4.235), .016, 2)
            for sy in (1, -1):
                for k in range(4): b.box('AL', (.84, .02, .006), (x, sy * .468, 4.045 + k * .038), 0, 0, (sy * -.6, 0, 0)); b.box('AL', (.02, .84, .006), (x + sy * .468, 0, 4.045 + k * .038), 0, 0, (0, sy * .6, 0))
        for x in (1.4, 3.0, 4.6): s.vent(x, .42 if x < 2 else -.42, .8)
        b.cyl('ST', .06, .34, (.2, -.55, 4.12), 'Z', 14, .006); b.cyl('ST', .10, .03, (.2, -.55, 4.30), 'Z', 14, .008); b.box('K', (.35, .18, .05), (11.1, .0, TOP + .02), .012)
        for sx in (1, -1):
            for y in (-1.15, 1.15): b.box('K', (.12, .05, .06), (sx * 11.2, y, roof_z(y) + .02), .01)
    def interior(s):
        b = s.b; b.cur = 'interior_simple'; CH = FL + S['ceiling_h']; s.lamps = []
        for x in (-9.2, -5.4, 4.6): b.box('L', (.05, 1.95, 2.0), (x, .52, FL + 1.0), .004, 1); b.box('L', (.05, .30, 2.0), (x, -1.38, FL + 1.0), .004, 1)
        for sd, y in ((1, 1.12), (-1, -1.22)): # steel counters, ovens, racks with trays
            b.box('ST', (8.6, .74 if sd > 0 else .46, .06), (-.6, y, FL + .88), .008, 1); b.box('K', (8.5, .66 if sd > 0 else .40, .84), (-.6, y, FL + .43), .01, 1)
            for i in range(7): b.box('ST' if i % 3 else 'K', (.72, .56 if sd > 0 else .38, .5), (-4.2 + i * 1.2, y, FL + 1.18), .02, 1)
            b.box('ST', (8.4, .40, .03), (-.6, sd * 1.30, FL + 1.72), .006, 1); [b.cyl('ST', .13, .16, (-4.3 + i * .55, sd * 1.30, FL + 1.82), 'Z', 12, .01) for i in range(14)]
        for x in (-8.3, -7.0, 5.6, 7.0, 8.4): # staff berths and stores
            b.box('BL', (.60, 1.7, .08), (x, .66, FL + .45), .025); b.box('BL', (.60, 1.7, .08), (x, .66, FL + 1.35), .025)
        for x in s.C['wx']:
            for sd in (1, -1): w = s.rnd.uniform(.2, .5); b.grid('C', [[(x + WW / 2 - w * q, sd * (1.50 + .012 * math.sin(q * 26)), z) for q in np.linspace(0, 1, 11)] for z in np.linspace(WZ - WH / 2 - .02, WZ + WH / 2 + .03, 5)])
        for x in (-10.95, -9.8, -7.8, -5.8, -4., -2.2, -.4, 1.4, 3.2, 5., 6.8, 8.6, 10.4): z = CH - .03; b.box('L', (.66, .10, .035), (x, -.35, z), .008); b.box('E', (.60, .05, .022), (x, -.35, z - .025), .008); s.lamps.append((x, -.35, z - .07))
        b.cur = 'body'
_atlas = L.atlas
def atlas(id, C):
    p, R, b = _atlas(id, C); I.repaint(p, R, 'dest', [('रसोई यान   PANTRY CAR', 1), ('HOT MEALS   गरम भोजन', .8)], (20, 30, 90), (238, 232, 205), (20, 30, 90)).convert('RGB').save(b['dest']); return p, R, b
L.atlas = atlas; L.Coach = Pantry
C = dict(kind='pantry', num='220801', zone='ER  पूरे', code='LWCBAC', label='PC', tare='43.5', cap='KITCHEN', hi='रसोई यान', en='PANTRY', ta='', hi2='रसोई यान', en2='PANTRY CAR', ta2='', wx=WX, pitch=1.8,
    under=[('tank', -3.6, 1.6), ('tank', 3.6, 1.6), ('tank', -1.7, 1.4), ('box', .35, 1.3, 1, 'batt', .66), ('box', .35, 1.3, -1, 'fins', .66), ('res', 1.9, 1.1, -1), ('panel', 1.9, 1), ('box', 5.0, .8, 1, 'fins', .5, .6)],
    shots=[('d', (15.5, -7.5, 6.6), (6.0, 0, 2.5), 'day', 32), ('c', (-1.5, 9.5, 2.6), (-1.5, 0, 2.2), 'day', 24)])
if __name__ == '__main__':
    if '--draft' in sys.argv: sys.argv.append('--quick'); L.export = lambda *a: None
    L.build('lhb_pantry', C)
