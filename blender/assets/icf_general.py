import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from icf_common import *
setup(); BX = bays(9, 1.70, -6.80)
C = dict(kind='general', num='97431', zone='SR  दरे', code='GS', label='GS', tare='37.2', cap='90 SEATS', hi='सामान्य', en='SECOND CLASS', ta='', hi2='अनारक्षित', en2='UNRESERVED', ta2='', bg2=(150, 98, 10),
    bays=BX, pitch=1.70, wx=[x + d for x in BX for d in (-.305, .305)], seams=[-7.65 + 1.70 * i for i in range(10)] + [9.35, -9.35],
    under=[('box', 1.7, 1.9, 1, 'batt', .60, .72), ('box', 1.7, 1.9, -1, 'batt', .60, .72), ('panel', -1.3, -1), ('res', -1.5, 1.25, 1), ('res', -3.4, .95, 1, .15), ('box', -3.7, 1.0, -1, 'plain', .5, .5), ('cyl', -.75, .25)])
if __name__ == '__main__': build('icf_general', C)
