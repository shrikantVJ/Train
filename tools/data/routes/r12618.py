"""12618 Mangala Lakshadweep Express, Hazrat Nizamuddin to Ernakulam (timetable outside the monsoon), the way back of 12617"""
from routes.parts import sheet
NAME = 'Hazrat Nizamuddin - Ernakulam Mangala Lakshadweep Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12618, read 25 December 2026'
T, NOTES = sheet('''NZM|0||05:35|1|6
FDB|21|05:52|05:54|1|3
MTJ|134|07:40|07:45|1|1
AGC|188|08:20|08:25|1|2
MRA|268|10:03|10:05|1|3
GWL|306|10:31|10:33|1|1
VGLJ|403|12:00|12:08|1|3
BINA|556|14:25|14:30|1|3
BPL|694|16:20|16:25|1|1
ET|786|18:20|18:25|1|3
KNW|969|20:53|20:55|1|5
BAU|1038|21:43|21:45|1|1
BSL|1093|22:40|22:45|1|2
MMR|1277|01:03|01:05|2|3
NK|1350|02:05|02:08|2|4
KYN|1484|05:17|05:20|2|6
PNVL|1520|06:30|06:35|2|7
KHED|1735|09:40|09:42|2|1
CHI|1776|10:08|10:10|2|2
RN|1882|11:45|11:50|2|1
KKW|2038|13:24|13:26|2|1
THVM|2152|14:30|14:32|2|2
MAO|2217|16:00|16:10|2|3
KAWR|2299|17:08|17:10|2|1
KT|2376|18:00|18:02|2|1
BTJL|2452|18:48|18:50|2|1
KUDA|2521|19:38|19:40|2|1
UD|2566|20:20|20:22|2|1
MAJN|2647|22:35|22:40|2|2
KGQ|2695|23:18|23:20|2|1
NLE|2727|23:49|23:50|2|2
PAY|2747|00:04|00:05|3|2
CAN|2780|00:37|00:40|3|3
TLY|2801|00:58|01:00|3|2
BDJ|2823|01:19|01:20|3|1
QLD|2845|01:39|01:40|3|2
CLT|2869|02:02|02:05|3|1
TIR|2910|02:48|02:50|3|3
PTB|2944|03:19|03:20|3|2
SRR|2955|04:10|04:15|3|6
TCR|2988|05:00|05:03|3|1
AWY|3043|05:58|06:00|3|1
ERS|3062|07:30||3|4''', '', 'etrain', ())
PARTS = [('12617', 'NZM', 'ERS')]
COACHES = 'ENG GN GN A1 A2 M1 M2 B1-B4 S1 PC S2-S7 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, two general, A1, A2, M1, M2, B1 to B4, S1, pantry, S2 to S7, two general). LHB coaches in red and grey are our estimate. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12618']

