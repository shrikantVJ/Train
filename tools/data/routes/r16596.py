"""16596 Panchaganga Express, Karwar to Bengaluru, up the Sakleshpur ghat at night, the way back of 16595"""
from routes.parts import sheet
NAME = 'Karwar - KSR Bengaluru Panchaganga Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/16596, read 25 December 2026'
T, NOTES = sheet('''KAWR|0||18:00|1|1
ANKL|28|18:20|18:22|1|1
GOK|36|18:33|18:35|1|1
KT|55|18:50|18:52|1|1
HNA|69|19:05|19:07|1|1
MRDW|95|19:30|19:32|1|1
BTJL|110|19:44|19:46|1|1
BYNR|125|20:00|20:02|1|1
KUDA|159|20:28|20:30|1|1
BKJ|175|20:45|20:47|1|1
UD|190|21:02|21:04|1|1
MULK|224|21:38|21:40|1|1
SL|233|21:54|21:56|1|1
BNTL|271|22:54|22:55|1|1
KBPR|296|23:19|23:20|1|1
SBHR|338|00:50|01:00|2|1
SKLR|393|03:00|03:05|2|2
HAS|435|04:13|04:15|2|2
CNPA|468|04:23|04:24|2|2
YPR|610|06:48|06:50|2|3
SBC|615|07:15||2|9''', '', 'etrain', ())
PARTS = [('16595', 'KAWR', 'SBC')]
COACHES = 'ENG GN GN H1 A1 B1 ME2 ME1 SE1 S7-S1 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'WDP-4D diesel of Krishnarajapuram shed all the way, per Wikipedia'
COACH_NOTE = 'Order from ixigo.com (engine, two general, H1, A1, B1, ME2, ME1, SE1, S7 to S1, two general). An electric engine is drawn; Wikipedia names a WDP-4D diesel. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/16596', 'https://en.wikipedia.org/wiki/Panchaganga_Express']
SAME = ('16595',)
