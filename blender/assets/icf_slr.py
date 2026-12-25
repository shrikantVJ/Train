import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from icf_common import *
# Second class, luggage and guard van: five bays of seats, two luggage doors a side, guard's window at the far end. Room order approximate.
setup(); BX = [6.8 - 1.70 * i for i in range(5)][::-1]
class Slr(Car):
    def layout(s): return [('door', x, L.DZ, L.DW, L.DH, .05) for x in (L.DX, -L.DX)] + [('win', x, L.WZ, L.WW, L.WH, .035) for x in s.C['wx']] + [('toilet', 8.72, L.WZ + .10, .42, .40, .03), ('ldoor', -2.55, L.DZ, 1.5, L.DH, .05), ('ldoor', -6.35, L.DZ, 1.5, L.DH, .05)]
    def interior(s):
        super().interior(); b = s.b; b.cur = 'interior_simple'; b.box('L', (.04, 2.9, 2.0), (-1.05, 0, L.FL + 1.0), .004, 1); b.box('L', (.04, 2.9, 2.0), (-7.8, 0, L.FL + 1.0), .004, 1)
        for i in range(6): b.box(['Y', 'K', 'L', 'BL', 'U', 'K'][i], (.6, .55, .4 + .09 * i), (-3.7 - .62 * i, (.8, -.9, .7, -.7, .9, -.8)[i], L.FL + .24 + .045 * i), .02)
        b.cur = 'body'
C = dict(kind='general', num='99627', zone='SR  दरे', code='GSLR', label='SLR', tare='38.6', cap='40 SEATS', hi='गार्ड यान', en='LUGGAGE  GUARD', ta='', hi2='अनारक्षित', en2='UNRESERVED', ta2='', bg2=(150, 98, 10), numx=(6.4, -4.45),
    bays=BX, pitch=1.70, wx=[x + d for x in BX for d in (-.305, .305)] + [-8.55], seams=[-.85, .85, 2.55, 4.25, 5.95, 7.65, 9.35, -1.6, -3.5, -5.4, -7.3, -9.35],
    under=[('box', 1.7, 1.9, 1, 'batt', .60, .72), ('box', 1.7, 1.9, -1, 'batt', .60, .72), ('panel', -1.3, -1), ('res', -1.5, 1.25, 1), ('res', -3.4, .95, 1, .15), ('box', -3.7, 1.0, -1, 'plain', .5, .5), ('cyl', -.75, .25)])
if __name__ == '__main__': build('icf_slr', C, Slr)
