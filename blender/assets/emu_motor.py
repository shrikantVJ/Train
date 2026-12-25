import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from emu_common import *
emu_setup()
C = dict(kind='general', num='70452', numtext='70 452', zone='', code='DMC', label='M1', tare='54.0', cap='70 SEATS', hi='मोटर कोच', en='DRIVING MOTOR', ta='', hi2='-', en2='-', ta2='-', livery=(WHITE, VIOLET), warm=False, cab=True, hv=5.9,
    doors=[-7.55, -2.95, 1.65], wx=[-9.45, -5.80, -4.70, -1.20, -.10, 3.40], louvres=[4.95, 6.35], fans=[-6.6, -2.0], torp=[-9.2, -8.2, -5.0, -3.8, -.4, .6], saloon=(-10.1, 4.2), nums=[3.4, -5.25], codes=[7.62, -9.4], boards=[8.02, -8.62], first=None,
    under=[('box', -2.6, 2.4, 1, 'fins', .68, .8), ('box', -2.6, 2.4, -1, 'fins', .68, .8), ('box', .3, 2.0, 1, 'batt', .62), ('box', .3, 2.0, -1, 'plain', .66), ('box', 2.9, 1.6, 1, 'plain', .66), ('res', 3.0, 1.25, -1)],
    shots=[('k', (7.95, .52, 2.78), (20, .5, 2.5), 'day', 20), ('d', (17.0, -6.2, 3.2), (8.3, 0, 2.2), 'day', 36), ('c', (0, 9.5, 2.6), (-2.5, 0, 2.2), 'day', 28)])
if __name__ == '__main__': build_emu('emu_motor', C)
