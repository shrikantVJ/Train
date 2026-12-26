"""12860 Gitanjali Express, Howrah to Mumbai CSMT, the way back of 12859"""
from routes.parts import sheet
NAME = 'Howrah - Mumbai CSMT Gitanjali Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12860, read 25 December 2026'
T, NOTES = sheet('''HWH|0||13:40|1|21
KGP|116|15:15|15:20|1|3
GTS|214|16:31|16:32|1|2
TATA|250|17:03|17:10|1|3
CKP|312|18:03|18:05|1|1
ROU|413|19:32|19:40|1|2
JSG|515|21:48|21:50|1|1
RIG|587|22:48|22:50|1|2
BSP|719|01:00|01:10|2|2
R|829|02:40|02:45|2|1
DURG|867|03:40|03:45|2|2
RJN|897|04:06|04:08|2|2
G|1002|05:33|05:35|2|3
BRD|1070|06:20|06:22|2|1
NGP|1132|07:40|07:45|2|8
WR|1211|08:48|08:50|2|2
BD|1306|10:27|10:30|2|1
AK|1385|11:25|11:30|2|1
SEG|1422|11:58|12:00|2|1
MKU|1475|12:38|12:40|2|1
BSL|1525|13:40|13:45|2|3
JL|1550|14:10|14:12|2|2
NK|1782|17:05|17:10|2|3
KYN|1916|20:02|20:05|2|5
DR|1961|20:47|20:50|2|12
CSMT|1969|22:45||2|14''', '', 'etrain', ())
PARTS = [('12859', 'HWH', 'CSTM')]
COACHES = 'ENG GN GN A1 A2 B1-B4 M1 M2 PC S1-S7 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Santragachi, Ajni or Kalyan shed'
COACH_NOTE = 'Order from ixigo.com (engine, two general, A1, A2, B1 to B4, M1, M2, pantry, S1 to S7, two general); power cars are not listed. Wikipedia: LHB coaches, WAP-7. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12860', 'https://en.wikipedia.org/wiki/Gitanjali_Express']
SAME = ('12859',)
