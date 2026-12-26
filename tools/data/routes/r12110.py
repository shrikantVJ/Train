"""12110 Panchavati Express, Manmad to Mumbai CSMT, down the Thal Ghat in the morning, the way back of 12109"""
from routes.parts import sheet
NAME = 'Manmad - Mumbai CSMT Panchavati Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/12110, read 25 December 2026'
T, NOTES = sheet('''MMR|0||06:02|1|4
LS|25|06:19|06:20|1|2
NR|42|06:31|06:32|1|3
NK|74|07:00|07:03|1|3
DVL|79|07:08|07:10|1|2
IGP|124|07:52|07:53|1|3
KSRA|140|08:29|08:30|1|2
KYN|207|09:30|09:32|1|5
DR|252|10:21|10:22|1|12
CSMT|261|10:45||1|12''', '', 'etrain', ())
PARTS = [('12109', 'MMR', 'CSTM')]
COACHES = 'ENG C1 C2 D1-D9 GN GN GN GN GN GN GN GN GN DL1'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, C1, C2, D1 to D9, nine general, DL1). LHB coaches in red and grey are our estimate. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12110']

