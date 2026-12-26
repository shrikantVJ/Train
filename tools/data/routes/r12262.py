"""12262 Duronto Express, Howrah to Mumbai CSMT, the way back of 12261"""
from routes.parts import sheet
NAME = 'Howrah - Mumbai CSMT Duronto Express'; LIVERY = 'duronto'; LEAD, TAIL = 420, 420; DAYS = 46; DAYS_TEXT = 'Monday, Tuesday, Wednesday and Friday'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12262/schedule and https://www.ixigo.com/trains/12262, which agree, read 25 December 2026'
T, NOTES = sheet('''HWH|0||05:35|1|22
TATA|250|08:38|08:48|1|3
BSP|719|14:55|15:05|1|3
R|829|16:35|16:37|1|1
NGP|1131|20:50|20:55|1|3
AK|1384|23:53|23:55|1|1
BSL|1524|01:25|01:30|2|3
KYN|1915|07:00|07:02|2|5
CSMT|1968|08:15||2|18''', 'HWH 24, NGP 4, BSL 4', 'ixigo', ())
PARTS = [('12261', 'HWH', 'CSTM')]
COACHES = 'ENG PWR B1-B12 PC H1 A1-A4 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Santragachi shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, B1 to B12, pantry, H1, A1 to A4, power car); ixigo has the same order. Wikipedia: LHB coaches, mostly a WAP-7 of Santragachi. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12262/schedule', 'https://www.ixigo.com/trains/12262', 'https://en.wikipedia.org/wiki/Mumbai_CSMT%E2%80%93Howrah_Duronto_Express']
SAME = ('12261',)
