"""vande_tc: trailer with the pantograph and high voltage gear on its roof. See vande_common.py"""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from vande_common import *
C = dict(BASE, num='241073', numtext='24 1073', code='TC', tare='55.0', cap='78 SEATS', wx=WX9, saloon=(-8.35, 8.35), rmpu=[-7.6, 6.9], hatch=[-4.7], hv=-1.4, vent=1, cable=2.0, shots=[('r', (9.5, -7.5, 8.4), (-.2, 0, 4.0), 'day', 40), ('d', (15.5, -7.5, 5.4), (7.6, 0, 2.2), 'day', 34)])
if __name__ == '__main__': build_vande('vande_tc', C)
