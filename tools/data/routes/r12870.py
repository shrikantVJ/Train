"""12870 Howrah to Mumbai CSMT by Nagpur"""
from routes.parts import sheet
NAME = 'Howrah - Mumbai CSMT Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 32; DAYS_TEXT = 'Friday'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12870/schedule, read 25 December 2026'
T, NOTES = sheet('''HWH|0||13:55|1|13
KGP|116|15:30|15:35|1|3
TATA|250|17:23|17:28|1|3
CKP|312|18:18|18:25|1|1
ROU|413|19:52|20:00|1|1
JSG|515|22:03|22:05|1|1
BSP|719|01:15|01:25|2|5
R|829|02:55|03:00|2|1
DURG|866|03:55|04:00|2|1
G|1001|05:48|05:50|2|3
NGP|1131|08:00|08:10|2|3
BD|1305|11:12|11:15|2|1
AK|1384|12:13|12:15|2|1
BSL|1524|14:20|14:25|2|1
NK|1781|17:47|17:50|2|3
KYN|1915|21:40|21:43|2|6
DR|1959|22:29|22:32|2|6
CSMT|1968|23:45||2|2''', '', 'etrain', ())
PARTS = [('12869', 'HWH', 'CSTM')]
COACHES = 'ENG GRD GN GN S1-S7 PC B1-B5 M1-M3 A1 A2 PWR HCP'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from etrain.info. LHB coaches in red and grey are our estimate. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12870/schedule']

