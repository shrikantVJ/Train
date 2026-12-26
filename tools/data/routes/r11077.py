"""11077 Jhelum Express, Pune to Jammu Tawi by Manmad, Bhopal, Delhi and Ambala"""
from routes.parts import sheet
NAME = 'Pune - Jammu Tawi Jhelum Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/11077 (read on 23 December 2026); https://etrain.info/train/11077/schedule lists the same halts, one more at Miran Sahib, and an arrival at Jammu 15 minutes earlier'
T, NOTES = sheet('''PUNE|0||17:20|1|3
URI|29|17:45|17:47|1|2
DDCC|73|18:25|18:30|1|1
ANG|154|19:42|19:45|1|1
BAP|221|20:52|20:55|1|1
KPG|265|21:37|21:40|1|1
MMR|307|23:10|23:15|1|1
CSN|375|00:01|00:03|2|2
PC|419|00:33|00:35|2|3
JL|467|01:15|01:17|2|3
BSL|491|01:45|01:50|2|5
BAU|546|02:43|02:45|2|2
KNW|615|04:07|04:10|2|4
CAER|660|04:40|04:42|2|1
HD|723|05:17|05:19|2|2
TBN|737|05:30|05:32|2|2
BPF|765|05:49|05:51|2|2
ET|798|06:45|06:55|2|1
NDPM|816|07:12|07:14|2|1
RKMP|890|08:28|08:30|2|3
BPL|896|08:45|08:50|2|2
BHS|950|09:25|09:27|2|1
BAQ|989|09:51|09:53|2|1
BINA|1035|11:10|11:15|2|4
DUA|1069|11:45|11:47|2|2
JLN|1081|12:00|12:01|2|2
LAR|1097|12:26|12:28|2|3
TBT|1137|12:57|12:59|2|4
BAB|1162|13:18|13:20|2|2
VGLJ|1187|13:50|13:58|2|4
DAA|1212|14:19|14:21|2|1
DBA|1242|14:42|14:44|2|1
GWL|1284|15:24|15:26|2|2
MRA|1323|15:58|16:00|2|2
DHO|1350|16:43|16:45|2|3
AGC|1403|17:20|17:25|2|3
RKM|1407|17:33|17:35|2|1
MTJ|1457|18:15|18:20|2|2
FDB|1569|20:28|20:30|2|2
NZM|1590|20:49|20:51|2|3
NDLS|1597|21:20|21:35|2|5
SZM|1601|21:49|21:51|2|1
NUR|1624|22:10|22:12|2|2
SNP|1642|22:25|22:27|2|2
GNU|1658|22:39|22:41|2|3
SMK|1670|22:52|22:54|2|2
PNP|1687|23:06|23:08|2|3
GRA|1704|23:18|23:20|2|2
KUN|1721|23:36|23:38|2|2
TRR|1733|23:48|23:50|2|1
KKDE|1754|00:02|00:04|3|1
UMB|1796|01:40|01:48|3|6
UBC|1803|01:58|02:00|3|1
RPJ|1823|02:15|02:17|3|1
SIR|1849|02:35|02:37|3|1
KNN|1867|03:10|03:12|3|1
LDH|1909|04:01|04:09|3|2
PGW|1945|04:38|04:40|3|2
JRC|1961|05:10|05:15|3|1
DZA|2019|06:20|06:22|3|2
MEX|2035|06:38|06:40|3|2
PTKC|2074|07:30|07:35|3|2
KTHU|2097|08:04|08:06|3|1
HRNR|2126|08:31|08:33|3|1
VJPJ|2153|09:00|09:02|3|1
JAT|2174|10:00||3|3''', 'PUNE 1, URI 2, MMR 2, KNW 2, TBN 3, BAQ 2, DBA 2, DHO 1, NZM 2, NDLS 6, GNU 2, UMB 4, UBC 3, LDH 3, JAT 1', 'etrain', ())
PARTS = [('12779', 'PUNE', 'NZM'), ('12627', 'NZM', 'NDLS'), ('22439', 'NDLS', 'JAT')]
COACHES = 'ENG GRD GN GN S10-S2 PC S1 B6-B1 A2 A1 GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Ghaziabad or WAP-4 of Bhusaval shed'
COACH_NOTE = 'Order from etrain.info (engine, guard, two general, S10 to S2, pantry, S1, B6 to B1, A2, A1, general, guard); ixigo has S1 to S7. Wikipedia: LHB coaches, WAP-7 or WAP-4. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/11077', 'https://etrain.info/train/11077/schedule', 'https://en.wikipedia.org/wiki/Jhelum_Express']
NOTES['DDCC'] = 'A stop on the chord that avoids changing ends at Daund; its place is estimated.'
FACTS = [(('HDP',), 'Named for another river', 'Jammu stands on the Tawi, but the train is called after the Jhelum. It was the first to link Pune with New Delhi.', 'https://en.wikipedia.org/wiki/Jhelum_Express')]
