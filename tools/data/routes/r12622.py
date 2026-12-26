"""12622 Tamil Nadu Express, New Delhi to Chennai, the way back of 12621"""
from routes.parts import sheet
NAME = 'New Delhi - Chennai Tamil Nadu Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12622 and https://etrain.info/train/12622/schedule, read 25 December 2026; they differ by 5 minutes at Jhansi, where ixigo is used'
T, NOTES = sheet('''NDLS|0||21:05|1|3
AGC|195|23:25|23:27|1|2
GWL|313|01:13|01:15|2|1
VGLJ|410|02:30|02:38|2|3
BPL|701|06:45|06:50|2|1
ET|793|08:35|08:40|2|3
NGP|1090|13:05|13:10|2|2
BPQ|1301|16:20|16:25|2|1
WL|1544|19:48|19:50|2|1
KMT|1651|20:59|21:00|2|1
BZA|1751|23:00|23:10|2|9
MAS|2181|06:35||3|6''', 'AGC 1, VGLJ 2, ET 2, BZA 1, MAS 3', 'etrain', ())
PARTS = [('12621', 'NDLS', 'MAS')]
COACHES = 'ENG PWR GN GN HA1 A1 A2 B1-B4 M1-M3 S1 S2 PC S3-S5 GN GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7'
COACH_NOTE = 'Order from etrain.info (engine, power car, two general, HA1, A1, A2, B1 to B4, M1 to M3, S1, S2, pantry, S3 to S5, two general, guard); ixigo has B1 to B7 where etrain has B and M. Wikipedia: LHB coaches, WAP-7. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12622', 'https://etrain.info/train/12622/schedule', 'https://en.wikipedia.org/wiki/Tamil_Nadu_Express']
SAME = ('12621',)
