"""12640 Brindavan Express, Bengaluru to Chennai in the afternoon, the way back of 12639"""
from routes.parts import sheet
NAME = 'KSR Bengaluru - Chennai Central Brindavan Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/12640, read 25 December 2026'
T, NOTES = sheet('''SBC|0||15:15|1|1
BNC|5|15:25|15:26|1|2
KJM|15|15:38|15:40|1|2
BWT|71|16:18|16:19|1|4
KPN|105|16:43|16:44|1|1
JTJ|149|17:33|17:35|1|5
VN|164|17:50|17:52|1|2
AB|180|18:05|18:07|1|2
KPD|232|18:48|18:50|1|2
WJR|257|19:08|19:10|1|2
SHU|272|19:23|19:25|1|2
AJJ|293|19:43|19:45|1|5
PER|356|20:33|20:35|1|1
MAS|362|21:15||1|3''', '', 'etrain', ())
PARTS = [('12639', 'SBC', 'MAS')]
COACHES = 'ENG GN GN C1 C2 D1-D3 PC D4-D12 GN GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 or WAP-4 of Royapuram or Arakkonam shed'
COACH_NOTE = 'Order from ixigo.com (engine, two general, C1, C2, D1 to D3, pantry, D4 to D12, three general). Wikipedia: LHB coaches, WAP-7 or WAP-4 of Royapuram or Arakkonam. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12640', 'https://en.wikipedia.org/wiki/Brindavan_Express']
SAME = ('12639',)
