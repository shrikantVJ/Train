"""20607 Vande Bharat, Chennai Central to Mysuru by Bengaluru"""
from routes.parts import sheet
NAME = 'Chennai Central - Mysuru Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 119; DAYS_TEXT = 'every day but Wednesday'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/20607/schedule, read 25 December 2026'
T, NOTES = sheet('''MAS|0||05:50|1|1
KPD|130|07:13|07:15|1|1
SBC|362|10:00|10:05|1|7
MYS|500|12:20||1|1''', '', 'etrain', ())
PARTS = [('12007', 'MAS', 'MYS')]
COACHES = 'ENG C1-C7 E1 E2 C8-C14'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from etrain.info (C1 to C7, E1, E2, C8 to C14). The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://etrain.info/train/20607/schedule']

