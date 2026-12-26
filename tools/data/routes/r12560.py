"""12560 Shiv Ganga Express, New Delhi to Banaras by Kanpur and Prayagraj"""
from routes.parts import sheet
NAME = 'New Delhi - Banaras Shiv Ganga Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12560/schedule, read 25 December 2026'
T, NOTES = sheet('''NDLS|0||20:05|1|12
CNB|441|01:00|01:05|2|6
PRYJ|636|03:45|03:55|2|5
GYN|700|05:00|05:02|2|1
BNRS|757|06:10||2|8''', '', 'etrain', ())
PARTS = [('12559', 'NDLS', 'MUV')]
COACHES = 'ENG GRD GN GN S5-S1 M2 M1 B6-B1 H1 A2 A1 GN GN PWR HCP'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the pages read'
COACH_NOTE = 'Order from etrain.info. Wikipedia: LHB coaches. The red and grey paint is our estimate. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12560/schedule', 'https://en.wikipedia.org/wiki/Shiv_Ganga_Express']

