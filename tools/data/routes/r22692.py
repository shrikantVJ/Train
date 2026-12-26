"""22692 Bengaluru Rajdhani, Delhi to KSR Bengaluru, the way back of 22691"""
from routes.parts import sheet
NAME = 'Hazrat Nizamuddin - KSR Bengaluru Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/22692, read 25 December 2026'
T, NOTES = sheet('''NZM|0||19:50|1|5
AGC|188|21:45|21:47|1|1
GWL|306|23:08|23:10|1|1
VGLJ|403|00:25|00:30|2|2
BPL|694|03:45|03:55|2|1
ET|786|05:23|05:25|2|4
NGP|1083|09:25|09:30|2|2
BPQ|1294|12:15|12:20|2|1
KZJ|1528|15:08|15:10|2|3
SC|1660|17:15|17:25|2|10
SEM|1806|19:29|19:30|2|1
YG|1882|20:43|20:45|2|1
RC|1951|21:38|21:40|2|1
GTL|2072|23:35|23:40|2|1
SSPN|2206|01:58|02:00|3|2
SBC|2365|05:20||3|4''', '', 'etrain', ())
PARTS = [('22691', 'NZM', 'SBC')]
COACHES = 'ENG BE1 B1-B11 PC A1-A5 H1'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 or WAP-5 of Lallaguda shed'
COACH_NOTE = 'Order from ixigo.com (engine, BE1, B1 to B11, pantry, A1 to A5, H1). Wikipedia: LHB coaches, WAP-7 or WAP-5 of Lallaguda. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/22692', 'https://en.wikipedia.org/wiki/Bangalore_Rajdhani_Express']
SAME = ('22691',)
