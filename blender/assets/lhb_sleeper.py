import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from lhb_common import *
C = dict(kind='sleeper', num='224618', zone='SR  दरे', code='LWSCN', label='S5', tare='38.8', cap='80 BERTHS', hi='शयनयान श्रेणी', en='SLEEPER CLASS', ta='படுக்கை வகுப்பு', hi2='आरक्षित शयनयान', en2='RESERVED SLEEPER', ta2='முன்பதிவு பெட்டி',
    wx=bays(S['bays'], S['bay_pitch'], S['first_bay_x']), pitch=S['bay_pitch'],
    under=[('tank', -3.55, 1.7), ('tank', -1.45, 1.7), ('box', .75, 1.9, 1, 'batt'), ('box', .75, 1.3, -1, 'fins', .55, .6), ('panel', 2.6, -1), ('res', 2.75, 1.25, 1), ('res', 4.2, .95, 1, .15), ('box', 4.2, 1.0, -1, 'plain', .5, .5)])
if __name__ == '__main__': build('lhb_sleeper', C)
