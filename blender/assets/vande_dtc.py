"""vande_dtc: driving car with the pointed nose, cab at +X. See vande_common.py"""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from vande_common import *
C = dict(BASE, num='241071', numtext='24 1071', code='DTC', tare='50.1', cap='44 SEATS', cab=True, wx=[x for x in WX9 if x < 5], saloon=(-8.35, 5.0), rmpu=[-5.4, 4.0], hatch=[-1.0], dome=[7.0], cable=2.2,
    shots=[('d', (17.4, -5.6, 2.9), (10.0, .2, 1.95), 'day', 38), ('s', (9.6, -10.5, 2.2), (8.6, 0, 1.95), 'day', 34), ('f', (21.5, .0, 2.0), (11, 0, 1.95), 'day', 55), ('k', (7.95, .52, 2.78), (20, .3, 2.0), 'day', 16)])
if __name__ == '__main__': build_vande('vande_dtc', C)
