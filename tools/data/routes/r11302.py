"""11302 Udyan Express, Bengaluru to Mumbai CSMT, down the Bhor Ghat in the evening, the way back of 11301"""
from routes.parts import sheet
NAME = 'KSR Bengaluru - Mumbai CSMT Udyan Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/11302 (14 December 2026); https://etrain.info/train/11302/schedule has the same halts and end but an older start at 20:40'
T, NOTES = sheet('''SBC|0||21:05|1|2
BNC|5|21:15|21:17|1|2
YNK|27|21:55|21:57|1|1
DBU|48|22:15|22:16|1|2
GBD|87|22:45|22:46|1|3
HUP|111|23:03|23:05|1|2
PKD|148|23:31|23:32|1|1
SSPN|168|23:55|23:57|1|2
DMM|201|00:25|00:30|2|1
ATP|235|00:58|01:00|2|1
GTL|302|02:25|02:30|2|1
AD|372|03:13|03:15|2|3
MALM|413|03:48|03:50|2|2
RC|441|04:13|04:15|2|3
KSN|466|04:30|04:40|2|2
SADP|486|04:59|05:00|2|2
YG|510|05:28|05:30|2|2
NW|535|05:58|06:00|2|1
WADI|549|07:05|07:10|2|3
SDB|559|07:22|07:23|2|1
KLBG|585|07:52|07:55|2|3
GUR|612|08:20|08:22|2|1
DUD|635|08:53|08:55|2|2
AKOR|663|09:14|09:15|2|2
SUR|698|10:55|11:00|2|1
KWV|777|12:00|12:02|2|2
DD|886|14:25|14:30|2|2
URI|933|15:13|15:15|2|1
PUNE|962|16:05|16:10|2|3
LNL|1025|17:23|17:25|2|2
KYN|1100|18:52|18:55|2|7
DR|1144|19:42|19:45|2|12
CSMT|1153|20:15||2|16''', 'SBC 1, HUP 1, DMM 2, ATP 2, AD 4, RC 2, WADI 4, GUR 1, DUD 1, AKOR 1, SUR 3, DD 5, KYN 6, DR 6, CSMT 17', 'etrain', ())
PARTS = [('11301', 'SBC', 'CSTM')]
COACHES = 'ENG PWR GN S1-S8 M1 M2 A1-A3 H1 B1-B3 GN GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7'
COACH_NOTE = 'Order from etrain.info (engine, power car, general, S1 to S8, M1, M2, A1 to A3, H1, B1 to B3, two general, guard); ixigo has one M coach, two A and four B. Wikipedia: LHB coaches. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/11302', 'https://etrain.info/train/11302/schedule', 'https://en.wikipedia.org/wiki/Udyan_Express']
SAME = ('11301',)
