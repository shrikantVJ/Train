import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from lhb_common import *
# 9 bays (72 berths); same pitch as the interior brief: 1.80 m, first bay centre -7.2
C = dict(kind='ac3', num='231472', zone='SR  दरे', code='LWACCN', label='B2', tare='42.1', cap='72 BERTHS', hi='वातानुकूलित 3 टियर', en='AC 3 TIER', ta='குளிர்சாதன 3 அடுக்கு', hi2='वातानुकूलित शयनयान', en2='AIR CONDITIONED', ta2='குளிர்சாதன பெட்டி',
    wx=bays(9, 1.80, -7.2), pitch=1.80,
    under=[('tank', -3.6, 1.6), ('tank', 3.6, 1.6), ('box', -.9, 1.9, 1, 'batt', .68), ('box', -.9, 1.9, -1, 'fins', .68), ('box', 1.35, 1.25, 1, 'plain', .62), ('res', 1.45, 1.25, -1), ('panel', -2.35, 1), ('res', -2.35, .7, -1, .15), ('box', 5.0, .8, 1, 'fins', .5, .6)])
if __name__ == '__main__': build('lhb_ac3', C)
