"""12163 Chennai Superfast Express, Mumbai LTT to Chennai by Pune, Guntakal and Renigunta"""
from routes.parts import sheet
NAME = 'Mumbai LTT - Chennai Central Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12163, read 25 December 2026'
T, NOTES = sheet('''LTT|0||18:30|1|1
TNA|18|18:42|18:45|1|7
KYN|38|19:07|19:10|1|6
LNL|112|20:56|20:58|1|1
PUNE|176|22:05|22:10|1|3
SUR|440|01:45|01:50|2|1
KLBG|553|03:10|03:13|2|2
WADI|589|04:13|04:15|2|2
YG|628|04:38|04:40|2|1
SADP|651|04:59|05:00|2|1
RC|697|05:53|05:55|2|1
MALM|725|06:18|06:20|2|1
AD|766|06:53|06:55|2|1
GTL|818|08:00|08:10|2|7
GY|846|08:33|08:35|2|1
TU|894|09:18|09:20|2|1
YA|963|10:03|10:05|2|1
HX|1002|10:43|10:45|2|3
RJP|1053|11:23|11:25|2|1
KOU|1087|11:53|11:55|2|1
RU|1127|12:55|13:00|2|5
PUT|1153|13:28|13:30|2|3
TRT|1185|13:58|14:00|2|3
AJJ|1200|14:18|14:20|2|2
PER|1263|14:58|15:00|2|1
MAS|1268|16:10||2|10''', '', 'etrain', ('KLBG',))
PARTS = [('22101', 'LTT', 'TRT'), ('gap', 'TRT', 'AJJ', 'tn_dry_plain'), ('12007', 'AJJ', 'MAS')]
COACHES = 'ENG GN GN A1 B6-B1 S8 PC S7-S1 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, two general, A1, B6 to B1, S8, pantry, S7 to S1, two general). LHB coaches in red and grey are our estimate. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12163']
DROP = ('AJJN',)
