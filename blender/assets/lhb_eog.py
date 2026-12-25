import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from lhb_common import *
# Generator cum luggage and brake van. Room order is approximate: guard (+X), panel room, two alternator rooms, luggage (-X)
C = dict(kind='eog', num='233205', zone='SR  दरे', code='LWLRRM', label='EOG', tare='51.3', cap='2 x 500 kVA', hi='जनरेटर यान', en='POWER CAR', ta='மின் ஆக்கி', hi2='-', en2='-', ta2='-', wx=[], pitch=1.8,
    under=[('fuel', 2.2, 2.6), ('fuel', -.9, 2.6), ('box', -3.6, 1.5, 1, 'batt', .68), ('box', -3.6, 1.5, -1, 'fins', .68), ('panel', 4.5, 1), ('res', 4.6, 1.25, -1), ('res', -5.0, .8, -1, .15)],
    shots=[('a', (17, 9.5, 2.6), (5.5, 0, 2.0), 'day', 32), ('c', (0, 10.5, 2.2), (0, 0, 2.2), 'day', 28), ('e', (-18, 8, 5.5), (-8, 0, 2.4), 'day', 34), ('n', (7, 6.5, 2.0), (6, 0, 2.2), 'night', 30)])
if __name__ == '__main__': build('lhb_eog', C)
