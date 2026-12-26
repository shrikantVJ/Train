"""12724 Telangana Express, New Delhi to Hyderabad, the way back of 12723"""
from routes.parts import sheet
NAME = 'New Delhi - Hyderabad Telangana Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12724, read 25 December 2026'
T, NOTES = sheet('''NDLS|0||16:00|1|5
MTJ|141|17:26|17:31|1|1
AGC|195|18:05|18:07|1|1
GWL|313|19:58|20:00|1|1
VGLJ|410|21:45|21:53|1|2
BPL|701|01:20|01:30|2|1
NGP|1090|07:10|07:15|2|3
CD|1287|09:36|09:38|2|1
BPQ|1301|10:40|10:45|2|1
SKZR|1371|11:38|11:39|2|2
BPA|1409|12:04|12:05|2|2
MCI|1429|12:20|12:21|2|2
RDM|1443|12:31|12:32|2|2
KZJ|1536|13:54|13:55|2|3
SC|1667|15:55|16:00|2|7
HYB|1677|17:10||2|5''', '', 'etrain', ())
PARTS = [('12723', 'NDLS', 'HYB')]
COACHES = 'ENG GN GN H1 A2 A1 B6-B1 PC S6-S1 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Lallaguda shed'
COACH_NOTE = 'Order from ixigo.com (engine, two general, H1, A2, A1, B6 to B1, pantry, S6 to S1, two general). Wikipedia: LHB coaches since 15 July 2019, WAP-7 of Lallaguda. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12724', 'https://en.wikipedia.org/wiki/Telangana_Express']
SAME = ('12723',)
