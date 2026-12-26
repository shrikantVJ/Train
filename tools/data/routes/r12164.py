"""12164 Chennai Central to Mumbai LTT by Guntakal, Wadi and Pune"""
from routes.parts import sheet
NAME = 'Chennai Central - Mumbai LTT Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12164/schedule, read 25 December 2026'
T, NOTES = sheet('''MAS|0||18:25|1|10
AJJ|69|19:23|19:25|1|1
TRT|83|19:38|19:40|1|1
PUT|115|20:08|20:10|1|1
RU|141|20:45|20:50|1|1
KOU|182|21:24|21:25|1|2
RJP|216|21:49|21:50|1|2
HX|266|22:33|22:35|1|3
YA|305|22:59|23:00|1|2
TU|375|23:54|23:55|1|2
GY|423|00:54|00:55|2|2
GTL|451|01:25|01:35|2|5
AD|503|02:19|02:20|2|4
MALM|544|02:49|02:50|2|1
RC|572|03:28|03:30|2|2
SADP|617|04:09|04:10|2|3
YG|641|04:28|04:30|2|2
WADI|679|05:30|05:32|2|2
KLBG|716|06:12|06:15|2|3
SUR|829|07:40|07:45|2|1
PUNE|1092|11:40|11:45|2|1
LNL|1156|12:40|12:42|2|2
KYN|1231|14:17|14:20|2|7
TNA|1251|14:37|14:40|2|8
LTT|1268|15:55||2|2''', '', 'etrain', ('KLBG',))
PARTS = [('12163', 'MAS', 'LTT')]
COACHES = 'ENG HCP GRD GN GN GN A1 B6-B1 PC S8-S1 GN PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from etrain.info. LHB coaches in red and grey are our estimate. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12164/schedule']

