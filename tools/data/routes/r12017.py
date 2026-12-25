"""12017 Dehradun Shatabdi: across the Doab to Haridwar, then through the forest of Rajaji"""
from routes.r12627 import parse
NAME = 'New Delhi - Dehradun Shatabdi Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
IX, ET = 'https://www.ixigo.com/trains/12017', 'https://etrain.info/train/Dehradun-Shatabdi-12017/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''NDLS New Delhi|0||06:45|1|16
GZB Ghaziabad Junction|26|07:21|07:23|1|1
MTC Meerut City Junction|73|08:01|08:03|1|3
MOZ Muzaffarnagar|129|08:41|08:43|1|1
SRE Saharanpur Junction|187|09:50|10:15|1|4
RK Roorkee|222|10:49|10:51|1|1
HW Haridwar Junction|263|11:35|11:40|1|1
DDN Dehradun|315|12:55||1|2''')
NOTES = {'SRE': 'The train changes direction here; we draw a loop that does not exist.'}
VIA = ['NDLS', 'TKJ', 'ANVT', 'GZB', 'MDNR', 'MTC', 'MOZ', 'DBD', 'TPZ', 'SRE', 'BAE', 'RK', 'DSNI', 'ATMO', 'JWP', 'HW', 'RWL', 'QSR', 'DWO', 'DDN']
TURN = ('SRE',); DROP = ('LRJ',)  # by the Laksar bypass: the published kilometres leave no room for the station
TIGHT = [('HW', 'MOTC', 300, 3)]; GRADE = [('RWL', 'DDN', 60)]; RELIEF = [('NDLS', 'HW', .15), ('HW', 'DDN', 0)]
COACHES = 'ENG EOG1 E1 E2 C1-C12 EOG2'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Ghaziabad shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, E1, E2, C1 to C12, power car); ixigo lists the same seated coaches. Wikipedia: LHB coaches, WAP-7 of Ghaziabad. The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Dehradun_Shatabdi_Express']
BIO = [('NDLS', -1, 'urban'), ('GUH', 0, 'gangetic'), ('HW', -1, 'konkan'), ('DWO', -3, 'himalaya_foot'), ('DWO', 2, 'gangetic'), ('DDN', -4, 'urban')]
