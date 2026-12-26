"""12433 Chennai Rajdhani, Chennai to Hazrat Nizamuddin"""
from routes.parts import sheet
NAME = 'Chennai Central - Hazrat Nizamuddin Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 33; DAYS_TEXT = 'Friday and Sunday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12433, read 25 December 2026'
T, NOTES = sheet('''MAS|0||06:05|1|6
BZA|431|11:30|11:40|1|6
WL|638|14:18|14:20|1|2
BPQ|880|17:40|17:45|1|4
NGP|1091|20:25|20:30|1|1
BPL|1487|02:05|02:15|2|3
VGLJ|1778|05:20|05:25|2|5
GWL|1875|06:23|06:25|2|2
AGC|1993|07:50|07:52|2|3
NZM|2180|10:30||2|7''', '', 'etrain', ())
PARTS = [('12621', 'MAS', 'NZM')]
COACHES = 'ENG H2 H1 A5-A1 PC B12-B1'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, H2, H1, A5 to A1, pantry, B12 to B1). Power cars are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12433']

