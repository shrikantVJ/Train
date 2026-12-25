import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from emu_common import *
emu_setup()
C = dict(kind='general', num='72087', numtext='72 087', zone='', code='TC', label='T1', tare='31.8', cap='106 SEATS', hi='द्वितीय श्रेणी', en='SECOND CLASS', ta='', hi2='-', en2='-', ta2='-', livery=(WHITE, VIOLET), warm=False,
    doors=[-7.55, -2.52, 2.52, 7.55], wx=[-9.40, 9.40, -5.58, -4.48, -.55, .55, 4.48, 5.58], fans=[-6.4, 0, 6.4], torp=[-9.2, -8.2, -4.4, -3.2, -1.8, 1.8, 3.2, 4.4, 8.2, 9.2], saloon=(-10.1, 10.1), nums=[-5.03, 5.03], codes=[0, 9.4], boards=[-8.60, 8.60], first=8.60 if False else None,
    under=[('res', -1.4, 1.25, 1), ('res', -3.2, .95, 1, .15), ('panel', 1.2, 1), ('box', 1.4, 1.9, -1, 'batt', .60, .72), ('box', -1.8, 1.2, -1, 'plain', .5, .5), ('cyl', -.55, .25)],
    shots=[('d', (14.8, -7.5, 5.2), (6.6, 0, 2.4), 'day', 34), ('c', (.6, 7.8, 2.4), (0, 0, 2.1), 'day', 28)])
if __name__ == '__main__': build_emu('emu_trailer', C)
