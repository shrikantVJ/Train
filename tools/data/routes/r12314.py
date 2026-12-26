"""12314 Sealdah Rajdhani, New Delhi to Sealdah, the way back of 12313"""
from routes.parts import sheet
NAME = 'New Delhi - Sealdah Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12314, read 25 December 2026'
T, NOTES = sheet('''NDLS|0||16:30|1|13
CNB|440|21:10|21:15|1|5
DDU|787|01:23|01:30|2|2
GAYA|990|03:42|03:45|2|2
DHN|1189|06:18|06:23|2|1
ASN|1247|07:01|07:03|2|5
DGR|1289|07:31|07:33|2|4
SDAH|1454|10:10||2|12''', '', 'etrain', ())
PARTS = [('12313', 'NDLS', 'SDAH')]
COACHES = 'ENG A4-A1 H1 PC B14-B1'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Sealdah shed'
COACH_NOTE = 'Order from ixigo.com (engine, A4 to A1, H1, pantry, B14 to B1). Wikipedia: LHB coaches since 23 August 2006, a WAP-7 of Sealdah. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12314', 'https://en.wikipedia.org/wiki/Sealdah_Rajdhani_Express']
SAME = ('12313',)
