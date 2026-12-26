"""12869 CSMT Howrah Superfast Express, Mumbai to Howrah on Sundays"""
from routes.parts import sheet
NAME = 'Mumbai CSMT - Howrah Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 1; DAYS_TEXT = 'Sunday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12869, read 25 December 2026'
T, NOTES = sheet('''CSMT|0||11:05|1|18
DR|9|11:17|11:20|1|10
KYN|54|11:57|12:00|1|4
NK|188|14:37|14:40|1|2
BSL|445|17:55|18:00|1|7
AK|584|19:55|20:00|1|2
BD|663|21:40|21:45|1|2
NGP|837|01:10|01:15|2|6
G|967|03:08|03:10|2|4
DURG|1102|05:20|05:25|2|3
R|1139|06:00|06:05|2|5
BSP|1250|07:45|08:00|2|2
JSG|1454|11:03|11:05|2|2
ROU|1555|12:17|12:25|2|4
CKP|1656|13:53|14:00|2|2
TATA|1719|15:05|15:10|2|4
KGP|1853|17:30|17:35|2|6
SRC|1961|19:13|19:15|2|6
HWH|1968|20:50||2|23''', '', 'etrain', ())
PARTS = [('12859', 'CSTM', 'HWH')]
COACHES = 'ENG GN GN S6-S1 PC B4-B1 M2 M1 A2 A1 H1 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, two general, S6 to S1, pantry, B4 to B1, M2, M1, A2, A1, H1, two general). LHB coaches in red and grey are our estimate. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12869']

