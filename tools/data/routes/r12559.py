"""12559 Shiv Ganga Express, Banaras to New Delhi by Prayagraj and Kanpur"""
from routes.parts import sheet
NAME = 'Banaras - New Delhi Shiv Ganga Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12559/schedule, read 25 December 2026'
T, NOTES = sheet('''BNRS|0||22:15|1|8
GYN|57|23:02|23:04|1|2
PRYJ|121|00:25|00:30|2|6
CNB|316|02:45|02:50|2|1
NDLS|757|08:30||2|7''', '', 'etrain', ())
PARTS = [('22435', 'MUV', 'NDLS')]
COACHES = 'ENG HCP PWR GN GN A1 A2 H1 B1-B6 M1 M2 S1-S5 GN GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the pages read'
COACH_NOTE = 'Order from etrain.info. Wikipedia: LHB coaches. The red and grey paint is our estimate. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12559/schedule', 'https://en.wikipedia.org/wiki/Shiv_Ganga_Express']
FACTS = [(('BHLP',), 'Shiv Ganga Express', 'It began on 1 July 2002, named after Shiva and the Ganga, the two jewels of Varanasi.', 'https://en.wikipedia.org/wiki/Shiv_Ganga_Express')]
