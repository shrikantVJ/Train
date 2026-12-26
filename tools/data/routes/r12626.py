"""12626 Kerala Express, New Delhi to Thiruvananthapuram, the way back of 12625"""
from routes.parts import sheet
NAME = 'New Delhi - Thiruvananthapuram Kerala Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12626, read 25 December 2026'
T, NOTES = sheet('''NDLS|0||20:10|1|3
MTJ|141|21:38|21:40|1|1
AGC|195|22:25|22:30|1|1
GWL|313|00:03|00:05|2|1
VGLJ|410|01:30|01:38|2|2
BINA|563|03:35|03:40|2|3
BPL|701|05:20|05:25|2|1
ET|793|07:05|07:15|2|3
NGP|1090|11:45|11:50|2|2
SEGM|1166|12:43|12:45|2|4
CD|1287|14:13|14:15|2|1
BPQ|1301|15:10|15:15|2|1
SKZR|1371|16:09|16:10|2|2
RDM|1443|16:59|17:00|2|2
WL|1544|18:28|18:30|2|2
BZA|1751|22:15|22:25|2|9
NLR|2005|01:53|01:55|3|4
GDR|2044|02:33|02:35|3|1
RU|2127|04:00|04:10|3|3
TPTY|2137|04:35|04:40|3|3
CTO|2208|05:53|05:55|3|2
KPD|2241|06:45|06:50|3|5
JTJ|2325|08:05|08:10|3|1
SA|2445|09:37|09:40|3|4
ED|2507|10:45|10:55|3|2
TUP|2557|11:38|11:40|3|1
CBE|2608|12:30|12:35|3|1
PGT|2662|13:52|13:55|3|3
OTP|2694|14:19|14:20|3|2
TCR|2739|15:21|15:23|3|1
AWY|2794|16:08|16:10|3|1
ERN|2811|16:30|16:35|3|2
VARD|2848|17:14|17:15|3|2
KTYM|2873|17:52|17:55|3|2
CGY|2891|18:13|18:14|3|3
TRVL|2899|18:23|18:24|3|3
CNGR|2908|18:35|18:37|3|1
MVLK|2920|18:49|18:50|3|3
KYJ|2928|19:18|19:20|3|4
QLN|2969|20:00|20:02|3|1
VAK|2992|20:22|20:23|3|2
TVP|3031|20:59|21:00|3|1
TVC|3033|21:50||3|3''', '', 'etrain', ())
PARTS = [('12625', 'NDLS', 'TVC')]
COACHES = 'ENG GN GN A2 A1 B4-B1 M2 M1 S6 PC S5-S1 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Royapuram or Erode shed'
COACH_NOTE = 'Order from ixigo.com (engine, two general, A2, A1, B4 to B1, M2, M1, S6, pantry, S5 to S1, two general); power cars are not listed. Wikipedia: LHB coaches since 4 November 2018, WAP-7. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12626', 'https://en.wikipedia.org/wiki/Kerala_Express']
SAME = ('12625',)
