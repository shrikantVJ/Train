"""12954 August Kranti Rajdhani, Hazrat Nizamuddin to Mumbai Central"""
from routes.parts import sheet
NAME = 'Hazrat Nizamuddin - Mumbai Central August Kranti Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12954, read 25 December 2026'
T, NOTES = sheet('''NZM|0||17:15|1|2
MTJ|134|18:43|18:45|1|3
SWM|350|20:48|20:50|1|2
KOTA|458|22:00|22:10|1|2
RTM|724|01:05|01:07|2|4
DHD|838|02:31|02:33|2|2
BRC|986|04:29|04:39|2|1
BH|1056|05:26|05:28|2|4
ST|1115|06:13|06:18|2|2
BL|1183|07:03|07:05|2|3
VAPI|1207|07:23|07:25|2|2
BVI|1347|09:08|09:10|2|7
MMCT|1377|10:05||2|2''', '', 'etrain', ())
PARTS = [('12952', 'NZM', 'BCT')]
COACHES = 'ENG A5-A1 H1 PC B12-B1'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, A5 to A1, H1, pantry, B12 to B1). Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12954']

