"""12129 Azad Hind Express, Pune to Howrah by Manmad and Nagpur"""
from routes.parts import sheet
NAME = 'Pune - Howrah Azad Hind Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12129, read 25 December 2026'
T, NOTES = sheet('''PUNE|0||18:35|1|1
DDCC|73|19:53|19:58|1|2
ANG|154|21:12|21:15|1|2
BAP|221|22:17|22:20|1|1
KPG|265|23:12|23:15|1|1
MMR|307|00:25|00:30|2|1
JL|467|02:30|02:32|2|3
BSL|491|03:10|03:15|2|6
MKU|541|04:03|04:05|2|2
SEG|594|04:49|04:50|2|2
AK|631|05:20|05:25|2|2
BD|710|06:35|06:38|2|2
WR|805|08:02|08:05|2|1
NGP|884|09:50|09:55|2|3
BRD|946|10:38|10:40|2|2
TMR|964|10:53|10:55|2|2
G|1014|11:33|11:35|2|4
DGG|1087|12:28|12:30|2|3
RJN|1118|12:58|13:00|2|1
DURG|1149|13:55|14:00|2|4
R|1186|14:35|14:40|2|5
BYT|1250|15:30|15:32|2|4
BSP|1296|16:20|16:35|2|3
CPH|1349|17:20|17:22|2|1
RIG|1429|18:20|18:22|2|1
BRJN|1489|19:15|19:17|2|3
JSG|1500|19:50|19:52|2|2
GP|1572|20:44|20:45|2|2
ROU|1602|21:10|21:18|2|4
CKP|1703|22:42|22:47|2|2
TATA|1765|23:40|23:45|2|4
GTS|1801|01:07|01:08|3|3
KGP|1899|02:05|02:10|3|6
HWH|2015|05:25||3|18''', '', 'etrain', ())
PARTS = [('12779', 'PUNE', 'BSL'), ('12859', 'BSL', 'HWH')]
COACHES = 'ENG GN GN A2 A1 B6-B1 PC S7-S1 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, two general, A2, A1, B6 to B1, pantry, S7 to S1, two general). LHB coaches in red and grey are our estimate. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12129']
NOTES['DDCC'] = 'A stop on the chord that avoids changing ends at Daund; its place is estimated.'
