"""12780 Goa Express, Delhi to Vasco da Gama, down the Braganza Ghat before dawn, the way back of 12779"""
from routes.parts import sheet
NAME = 'Hazrat Nizamuddin - Vasco da Gama Goa Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12780 and https://etrain.info/train/12780/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''NZM|0||15:15|1|3
MTJ|134|16:40|16:45|1|1
AGC|188|17:35|17:40|1|1
GWL|306|20:24|20:26|1|1
VGLJ|403|22:05|22:13|1|1
BPL|694|02:35|02:45|2|1
ET|786|04:25|04:30|2|3
HD|861|05:21|05:23|2|3
KNW|969|06:58|07:00|2|5
BAU|1038|07:49|07:50|2|1
BSL|1093|08:40|08:45|2|3
JL|1117|09:13|09:15|2|2
MMR|1277|11:15|11:20|2|4
KPG|1318|12:12|12:15|2|2
BAP|1363|12:58|13:00|2|2
ANG|1429|14:07|14:10|2|1
DDCC|1511|15:37|15:40|2|1
PUNE|1589|16:55|17:10|2|3
STR|1734|19:47|19:50|2|4
KRD|1793|20:42|20:45|2|3
KOV|1827|21:13|21:15|2|1
SLI|1861|21:47|21:50|2|1
MRJ|1868|22:40|22:45|2|1
KUD|1901|23:15|23:16|2|2
RBG|1918|23:29|23:30|2|4
GPB|1947|00:00|00:01|3|1
BGM|2005|00:50|01:00|3|1
LD|2056|02:05|02:15|3|2
CLR|2081|02:55|03:00|3|1
QLM|2140|04:35|04:40|3|2
SVM|2158|05:01|05:02|3|1
MAO|2174|05:40|05:45|3|2
VSG|2201|07:00||3|3''', 'ET 2, BSL 4, PUNE 1, STR 1, KRD 1, SLI 3, KUD 1, RBG 1, MAO 1', 'etrain', ())
PARTS = [('12779', 'NZM', 'VSG')]
COACHES = 'ENG PWR GN GN H1 A1 B1 M1 M2 PC S1-S6 GN GN GRD HCP HCP'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Tughlakabad (Wikipedia), WDP-4D diesel south of Pune until the line was wired'
COACH_NOTE = 'Order from etrain.info (engine, power car, two general, H1, A1, B1, M1, M2, pantry, S1 to S6, two general, guard, two parcel vans); ixigo shows the same coaches the other way round. Wikipedia: LHB coaches. Which end leads changes at Pune and Londa. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12780', 'https://etrain.info/train/12780/schedule', 'https://en.wikipedia.org/wiki/Goa_Express']
SAME = ('12779',)
NOTES['PUNE'] = 'The train changes direction here; we draw a loop past the platform. ' + NOTES['PUNE']
NOTES['LD'] = 'The train changes direction here; we draw a loop past the platform.'
NOTES['QLM'] = 'The table gives 59 km from Castle Rock; the rails measure 26.'
