"""11013 Mumbai LTT to Coimbatore by Pune, Guntakal, Bengaluru, Hosur and Salem"""
from routes.parts import sheet
NAME = 'Mumbai LTT - Coimbatore Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://etrain.info/train/11013/schedule, read 25 December 2026'
T, NOTES = sheet('''LTT|0||22:35|1|4
TNA|18|22:53|22:55|1|7
KYN|38|23:17|23:20|1|6
PUNE|176|01:50|01:55|2|3
KWV|361|04:23|04:25|2|3
SUR|440|06:00|06:05|2|3
DUD|503|06:48|06:50|2|1
GUR|526|07:08|07:10|2|1
KLBG|553|07:37|07:40|2|2
SDB|579|08:18|08:20|2|2
WADI|589|09:08|09:10|2|2
YG|628|09:38|09:40|2|1
KSN|672|10:15|10:25|2|1
RC|697|10:53|10:55|2|1
MALM|725|11:18|11:20|2|1
AD|766|11:58|12:00|2|1
GTL|818|13:00|13:10|2|1
ATP|885|14:28|14:30|2|1
DMM|919|15:45|15:50|2|1
SSPN|952|16:30|16:32|2|1
HUP|1010|17:23|17:25|2|2
GBD|1033|17:48|17:50|2|1
YNK|1092|19:28|19:30|2|
SBC|1120|21:15|21:50|2|4
BNC|1124|22:00|22:02|2|
HSRA|1179|23:08|23:10|2|2
DPJ|1271|00:50|00:52|3|1
SA|1337|03:25|03:30|3|1
ED|1400|04:30|04:35|3|2
TUP|1450|05:18|05:20|3|1
CBE|1501|06:50||3|2''', '', 'etrain', ())
PARTS = [('22101', 'LTT', 'TNA'), ('11301', 'TNA', 'YNK'), ('22692', 'YNK', 'SBC'), ('gap', 'SBC', 'SA', 'rayalaseema'), ('12625', 'SA', 'CBE')]
COACHES = 'ENG PWR GN H1 A2 A1 B6-B1 PC S8-S1 GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from etrain.info. The LHB coaches in red and grey are our estimate. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/11013/schedule']
TURN = ('SBC',); GAPVIA = ('BNC', 'BYPL', 'HSRA', 'RYC', 'MZU', 'DPJ', 'TPP', 'OML'); GRADE = [('SBC', 'OML', 66)]; RELIEF = [('HSRA', 'OML', .3), ('SBC', 'HSRA', .2)]
