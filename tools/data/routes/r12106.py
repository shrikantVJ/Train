"""12106 Vidarbha Express, Gondia to Mumbai CSMT, the way back of 12105"""
from routes.parts import sheet
NAME = 'Gondia - Mumbai CSMT Vidarbha Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12106, read 25 December 2026'
T, NOTES = sheet('''G|0||14:30|1|5
TRO|30|14:53|14:55|1|2
TMR|50|15:13|15:15|1|3
BRD|68|15:28|15:30|1|1
KP|116|16:02|16:04|1|2
NGP|130|16:55|17:00|1|8
AJNI|133|17:09|17:10|1|2
WR|209|18:08|18:10|1|2
PLO|239|18:31|18:32|1|1
DMN|259|18:49|18:50|1|1
CND|275|19:03|19:04|1|2
BD|305|19:47|19:50|1|1
MZR|346|20:18|20:20|1|1
AK|383|20:50|20:55|1|1
SEG|421|21:23|21:25|1|1
NN|445|21:43|21:45|1|1
MKU|473|22:08|22:10|1|1
BSL|523|23:05|23:10|1|3
JL|547|23:38|23:40|1|2
CSN|640|00:38|00:40|2|3
MMR|707|01:33|01:35|2|3
NK|780|02:28|02:30|2|3
IGP|831|03:25|03:30|2|3
KYN|914|05:12|05:15|2|5
TNA|934|05:32|05:35|2|6
DR|958|06:04|06:07|2|12
CSMT|967|07:00||2|14''', '', 'etrain', ())
PARTS = [('12105', 'G', 'CSTM')]
COACHES = 'ENG GN GN H1 A1-A3 B1-B4 M1 M2 S1-S6 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Ajni shed'
COACH_NOTE = 'Order from ixigo.com (engine, two general, H1, A1 to A3, B1 to B4, M1, M2, S1 to S6, two general). Wikipedia: LHB coaches, WAP-7 of Ajni. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12106', 'https://en.wikipedia.org/wiki/Vidarbha_Express']
SAME = ('12105',)
