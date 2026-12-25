import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from emu_common import *
emu_setup()
C = dict(kind='general', num='71316', numtext='71 316', zone='', code='MC', label='M2', tare='51.5', cap='92 SEATS', hi='मोटर कोच', en='MOTOR COACH', ta='', hi2='-', en2='-', ta2='-', livery=(WHITE, VIOLET), warm=False, hv=6.4,
    doors=[-7.55, -2.55, 2.45], wx=[-9.40, -5.60, -4.50, -.60, .50, 4.20], louvres=[5.70, 7.10, 8.50], fans=[-6.2, -1.4], torp=[-9.2, -8.2, -4.6, -3.6, .2, 1.1], saloon=(-10.1, 4.95), nums=[-5.05, -.05], codes=[-9.4, 4.2], boards=[-8.62, 3.45], first=None,
    under=[('box', -2.6, 2.4, 1, 'fins', .68, .8), ('box', -2.6, 2.4, -1, 'fins', .68, .8), ('box', .3, 2.0, 1, 'batt', .62), ('box', .3, 2.0, -1, 'plain', .66), ('box', 2.9, 1.6, 1, 'plain', .66), ('res', 3.0, 1.25, -1)],
    shots=[('d', (15.5, -7.0, 5.8), (7.0, 0, 2.6), 'day', 34)])
if __name__ == '__main__': build_emu('emu_mid', C)
