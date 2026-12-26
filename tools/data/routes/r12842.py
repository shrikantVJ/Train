"""12842 Coromandel Express, Chennai to Howrah up the east coast, the way back of 12841"""
from routes.parts import sheet
NAME = 'Chennai Central - Howrah Coromandel Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12842 and https://etrain.info/train/12842/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''MAS|0||07:00|1|5
OGL|292|10:58|11:00|1|1
BZA|431|13:05|13:15|1|1
EE|490|14:09|14:10|1|2
TDD|538|14:49|14:50|1|2
RJY|580|15:38|15:40|1|4
VSKP|780|19:25|19:45|1|1
BAM|1057|23:48|23:50|1|1
KUR|1204|01:20|01:30|2|1
BBS|1223|01:55|02:00|2|1
CTC|1250|02:30|02:35|2|2
JJKR|1322|03:23|03:25|2|2
BHC|1366|05:10|05:12|2|3
BLS|1428|05:48|05:53|2|3
KGP|1546|07:35|07:40|2|6
SRC|1654|09:48|09:50|2|6
HWH|1662|11:00||2|18''', 'RJY 3, KUR 3, CTC 1, KGP 5, SRC 1, HWH 21', 'etrain', ())
PARTS = [('12841', 'MAS', 'HWH')]
COACHES = 'ENG HCP PWR GN GN S1-S6 PC B1-B4 M1 M2 A1 A2 H1 GN GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 or WAP-4'
COACH_NOTE = 'Order from etrain.info (engine, parcel van, power car, two general, S1 to S6, pantry, B1 to B4, M1, M2, A1, A2, H1, two general, guard); ixigo shows the same coaches the other way round. Wikipedia: LHB coaches, WAP-7 or WAP-4. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12842', 'https://etrain.info/train/12842/schedule', 'https://en.wikipedia.org/wiki/Coromandel_Express']
SAME = ('12841',)
NOTES['VSKP'] = 'The train changes direction here; we draw a loop past the platform instead of moving the engine to the other end.'
