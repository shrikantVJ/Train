import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from icf_common import *
setup(); BX = bays(9, 1.70, -6.80)
C = dict(kind='sleeper', num='04256', zone='SR  दरे', code='WGSCN', label='S3', tare='39.5', cap='72 BERTHS', hi='शयनयान श्रेणी', en='SLEEPER CLASS', ta='', hi2='आरक्षित शयनयान', en2='RESERVED SLEEPER', ta2='',
    bays=BX, pitch=1.70, wx=[x + d for x in BX for d in (-.305, .305)], seams=[-7.65 + 1.70 * i for i in range(10)] + [9.35, -9.35],
    under=[('box', -1.6, 1.9, 1, 'batt', .60, .72), ('box', -1.6, 1.9, -1, 'batt', .60, .72), ('panel', 1.4, 1), ('res', 1.5, 1.25, -1), ('res', 3.4, .95, -1, .15), ('box', 3.6, 1.0, 1, 'fins', .5, .5), ('cyl', .55, .25)])
if __name__ == '__main__': build('icf_sleeper', C)
