"""12434 Chennai Rajdhani, Hazrat Nizamuddin to Chennai"""
from routes.parts import sheet
NAME = 'Hazrat Nizamuddin - Chennai Central Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 40; DAYS_TEXT = 'Wednesday and Friday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12434, read 25 December 2026'
T, NOTES = sheet('''NZM|0||15:35|1|5
AGC|188|17:25|17:27|1|1
GWL|306|18:53|18:55|1|1
VGLJ|403|20:10|20:15|1|2
BPL|694|23:30|23:40|1|1
NGP|1083|05:05|05:10|2|2
BPQ|1294|08:00|08:05|2|3
WL|1536|11:14|11:15|2|1
BZA|1744|14:20|14:30|2|5
MAS|2174|20:50||2|3''', '', 'etrain', ())
PARTS = [('12621', 'NZM', 'MAS')]
COACHES = 'ENG B1-B12 PC A1-A5 H1 H2'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, B1 to B12, pantry, A1 to A5, H1, H2). Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12434']

