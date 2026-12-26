"""12953 August Kranti Rajdhani, Mumbai Central to Hazrat Nizamuddin"""
from routes.parts import sheet
NAME = 'Mumbai Central - Hazrat Nizamuddin August Kranti Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12953, read 25 December 2026'
T, NOTES = sheet('''MMCT|0||17:10|1|4
BVI|30|17:38|17:40|1|6
VAPI|170|18:53|18:55|1|1
BL|194|19:13|19:15|1|2
ST|263|20:10|20:15|1|1
BH|322|20:53|20:55|1|3
BRC|392|21:44|21:54|1|2
DHD|540|23:38|23:40|1|3
RTM|653|01:13|01:15|2|5
KOTA|920|04:05|04:15|2|1
SWM|1027|05:23|05:25|2|1
MTJ|1244|07:53|07:55|2|4
NZM|1377|09:43||2|8''', '', 'etrain', ())
PARTS = [('12951', 'BCT', 'NZM')]
COACHES = 'ENG B1-B12 PC H1 A1-A5'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, B1 to B12, pantry, H1, A1 to A5). Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12953']

