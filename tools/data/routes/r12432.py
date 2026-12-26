"""12432 Trivandrum Rajdhani, Delhi to Thiruvananthapuram along the Konkan coast (timetable outside the monsoon), the way back of 12431"""
from routes.parts import sheet
NAME = 'Hazrat Nizamuddin - Thiruvananthapuram Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 13; DAYS_TEXT = 'Tuesday, Wednesday and Sunday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12432, read 25 December 2026'
T, NOTES = sheet('''NZM|0||06:16|1|4
KOTA|458|10:45|10:55|1|2
RTM|724|14:02|14:05|1|4
BRC|986|17:27|17:37|1|1
ST|1115|19:14|19:17|1|2
BSR|1330|21:40|21:45|1|7
PNVL|1397|22:57|23:00|1|6
RN|1759|03:05|03:10|2|1
SWV|1984|05:10|05:12|2|1
MAO|2094|07:05|07:15|2|2
KAWR|2176|08:08|08:10|2|1
UD|2443|10:40|10:42|2|1
MAJN|2524|12:05|12:10|2|2
KGQ|2571|12:49|12:50|2|1
CAN|2657|13:57|14:00|2|3
CLT|2746|15:17|15:20|2|1
SRR|2832|16:55|17:00|2|7
TCR|2865|17:48|17:50|2|1
ERS|2939|19:15|19:20|2|3
ALLP|2996|20:32|20:35|2|1
QLN|3080|21:53|21:55|2|1
TVC|3144|23:35||2|1''', '', 'etrain', ())
PARTS = [('12431', 'NZM', 'TVC')]
COACHES = 'ENG B1-B12 PC A1-A5 H1 H2'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 or WAP-5 of Ghaziabad, Tughlakabad or Vadodara shed'
COACH_NOTE = 'Order from ixigo.com (engine, B1 to B12, pantry, A1 to A5, H1, H2). Wikipedia: LHB coaches, WAP-7 or WAP-5. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12432', 'https://en.wikipedia.org/wiki/Thiruvananthapuram_Rajdhani_Express']
SAME = ('12431',)
