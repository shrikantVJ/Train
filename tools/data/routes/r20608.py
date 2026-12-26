"""20608 Vande Bharat, Mysuru to Chennai Central by Bengaluru"""
from routes.parts import sheet
NAME = 'Mysuru - Chennai Central Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 119; DAYS_TEXT = 'every day but Wednesday'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/20608/schedule, read 25 December 2026'
T, NOTES = sheet('''MYS|0||13:05|1|1
SBC|139|14:45|14:50|1|7
KPD|371|17:33|17:35|1|2
MAS|500|19:20||1|1''', '', 'etrain', ())
PARTS = [('20607', 'MYS', 'MAS')]
COACHES = 'ENG C14-C8 E2 E1 C7-C1'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from etrain.info (C14 to C8, E2, E1, C7 to C1). The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://etrain.info/train/20608/schedule']

