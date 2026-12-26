"""12628 Karnataka Express, New Delhi to Bengaluru, the way back of 12627"""
from routes.parts import sheet
NAME = 'New Delhi - KSR Bengaluru Karnataka Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12628 and https://etrain.info/train/12628/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''NDLS|0||20:20|1|6
MTJ|141|21:50|21:55|1|1
AGC|195|22:45|22:50|1|1
GWL|313|00:46|00:48|2|1
VGLJ|410|02:20|02:28|2|3
BINA|563|04:45|04:47|2|3
BPL|701|06:25|06:30|2|1
ET|793|08:20|08:30|2|1
KNW|976|11:07|11:10|2|5
BAU|1045|11:58|12:00|2|1
BSL|1100|13:00|13:05|2|4
JL|1124|13:30|13:32|2|2
MMR|1284|15:30|15:35|2|4
KPG|1326|16:25|16:30|2|2
BAP|1370|17:03|17:05|2|2
ANG|1437|18:17|18:20|2|1
DD|1520|19:55|20:00|2|3
KWV|1630|21:13|21:15|2|3
SUR|1708|22:45|22:50|2|3
KLBG|1821|00:15|00:18|3|2
WADI|1858|01:25|01:30|3|2
YG|1897|02:03|02:05|3|1
RC|1965|03:18|03:20|3|1
MALM|1994|03:43|03:45|3|1
AD|2035|04:18|04:20|3|1
GTL|2086|05:15|05:25|3|3
ATP|2172|06:28|06:30|3|4
DMM|2205|07:25|07:30|3|1
SSPN|2238|07:59|08:00|3|1
PKD|2259|08:19|08:20|3|1
HUP|2296|08:44|08:45|3|3
YNK|2379|10:15|10:17|3|1
BNC|2402|10:54|10:55|3|1
SBC|2406|12:00||3|2''', 'VGLJ 2, ET 2, KNW 1, BSL 3, DD 2, ATP 1, DMM 2, HUP 1, YNK 2, SBC 4', 'etrain', ())
PARTS = [('12627', 'NDLS', 'SBC')]
COACHES = 'ENG PWR GN GN H1 A1 A2 B6-B1 PC S7-S1 GN GRD HCP'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7'
COACH_NOTE = 'Order from etrain.info (engine, power car, two general, H1, A1, A2, B6 to B1, pantry, S7 to S1, general, guard, parcel van); ixigo shows the rake the other way round with B1 to B5. Wikipedia: LHB coaches since November 2021. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12628', 'https://etrain.info/train/12628/schedule', 'https://en.wikipedia.org/wiki/Karnataka_Express']
SAME = ('12627',)
NOTES['DD'] = 'The train changes direction here; we draw a loop past the station. ' + NOTES['DD']
NOTES['GTL'] = 'The published kilometres go by Gooty (86 km to Anantapur); we draw the direct line by Khadarpet that the northbound train takes.'
