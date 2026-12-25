import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from lhb_common import *
C = dict(kind='general', num='227306', zone='SR  दरे', code='LWS', label='GS', tare='37.9', cap='100 SEATS', hi='सामान्य', en='GENERAL', ta='பொது', hi2='अनारक्षित', en2='UNRESERVED', ta2='முன்பதிவு இல்லாதது', bg2=(150, 98, 10),
    wx=bays(S['bays'], S['bay_pitch'], S['first_bay_x']), pitch=S['bay_pitch'],
    under=[('tank', 3.55, 1.7), ('tank', 1.45, 1.7), ('box', -.75, 1.9, -1, 'batt'), ('box', -.75, 1.3, 1, 'fins', .55, .6), ('panel', -2.6, 1), ('res', -2.75, 1.25, -1), ('res', -4.2, .95, -1, .15), ('box', -4.2, 1.0, 1, 'plain', .5, .5)])
if __name__ == '__main__': build('lhb_general', C)
