"""12424 Dibrugarh Rajdhani, New Delhi to Dibrugarh, the way back of 12423"""
from routes.parts import sheet
NAME = 'New Delhi - Dibrugarh Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12424, read 25 December 2026'
T, NOTES = sheet('''NDLS|0||16:20|1|15
CNB|441|21:00|21:05|1|6
PRYJ|636|23:08|23:10|1|4
DDU|788|01:13|01:20|2|3
DNR|990|03:38|03:40|2|1
PPTA|996|04:00|04:10|2|4
BJU|1105|06:35|06:45|2|4
MNE|1169|07:38|07:40|2|2
NNA|1227|08:24|08:26|2|1
KIR|1284|09:35|09:45|2|1
KNE|1380|11:00|11:02|2|1
NJP|1468|12:30|12:40|2|3
NCB|1594|14:15|14:17|2|4
KOJ|1691|15:15|15:17|2|2
NBQ|1719|16:15|16:25|2|3
RNY|1828|17:40|17:42|2|2
GHY|1876|19:10|19:25|2|1
CPK|1967|20:43|20:45|2|2
LMG|2056|22:15|22:20|2|1
DPU|2088|22:50|22:52|2|2
DMV|2125|23:30|23:37|2|2
FKG|2195|00:58|01:00|3|1
MXN|2234|02:10|02:15|3|1
NTSK|2390|04:20|04:30|3|1
DBRG|2434|06:20||3|1''', '', 'etrain', ())
PARTS = [('12423', 'NDLS', 'DBRG')]
COACHES = 'ENG B1-B12 PC A1-A5 H1'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Ghaziabad or Tughlakabad shed'
COACH_NOTE = 'Order from ixigo.com (engine, B1 to B12, pantry, A1 to A5, H1). Wikipedia: LHB coaches, WAP-7 of Ghaziabad or Tughlakabad. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12424', 'https://en.wikipedia.org/wiki/Dibrugarh_Rajdhani_Express']
SAME = ('12423',)
