"""vande_mc: plain saloon car of the Vande Bharat trainset (motor cars and non-driving trailers look alike outside). See vande_common.py"""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from vande_common import *
C = dict(BASE, num='241072', numtext='24 1072', code='MC', tare='56.6', cap='78 SEATS', wx=WX9, saloon=(-8.35, 8.35), shots=[('d', (15.5, -7.5, 5.4), (7.6, 0, 2.2), 'day', 34), ('c', (2.5, 8.6, 2.4), (.8, 0, 2.0), 'day', 28)])
if __name__ == '__main__': build_vande('vande_mc', C)
