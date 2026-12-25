import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from lhb_common import *
# 54 berth plan drawn as 9 windows of 1.88 m pitch (approx)
C = dict(kind='ac2', num='229018', zone='SR  दरे', code='LWACCW', label='A1', tare='41.6', cap='54 BERTHS', hi='वातानुकूलित 2 टियर', en='AC 2 TIER', ta='குளிர்சாதன 2 அடுக்கு', hi2='वातानुकूलित शयनयान', en2='AIR CONDITIONED', ta2='குளிர்சாதன பெட்டி',
    wx=bays(9, 1.88, -7.52), pitch=1.88,
    under=[('tank', -3.6, 1.6), ('tank', 3.6, 1.6), ('box', .9, 1.9, -1, 'batt', .68), ('box', .9, 1.9, 1, 'fins', .68), ('box', -1.35, 1.25, -1, 'plain', .62), ('res', -1.45, 1.25, 1), ('panel', 2.35, -1), ('res', 2.35, .7, 1, .15), ('box', -5.0, .8, -1, 'fins', .5, .6)])
if __name__ == '__main__': build('lhb_ac2', C)
