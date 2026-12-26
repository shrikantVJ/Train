"""12639 Brindavan Express, Chennai to Bengaluru, a morning in daylight"""
from routes.parts import sheet
NAME = 'Chennai Central - KSR Bengaluru Brindavan Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://etrain.info/train/12639/schedule, read 25 December 2026; https://www.ixigo.com/trains/12639 gives the same start and end but no halts'
T, NOTES = sheet('''MAS|0||07:40|1|3
AJJ|69|08:33|08:35|1|1
SHU|90|08:48|08:50|1|1
WJR|105|09:06|09:08|1|1
KPD|130|09:33|09:35|1|1
AB|182|10:10|10:12|1|3
VN|198|10:25|10:27|1|3
JTJ|214|10:53|10:55|1|1
KPN|257|11:32|11:33|1|2
BWT|292|12:04|12:05|1|3
KJM|348|12:48|12:50|1|4
BNC|358|13:09|13:10|1|2
SBC|362|14:00||1|1''', '', 'etrain', ())
PARTS = [('12007', 'MAS', 'SBC')]
COACHES = 'ENG GRD GN GN D13-D9 PC D8-D1 C2 C1 GN GN PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 or WAP-4 of Royapuram or Arakkonam shed'
COACH_NOTE = 'Order from etrain.info (engine, guard, two general, D13 to D9, pantry, D8 to D1, C2, C1, two general, power car); ixigo has the pantry between D3 and D2. Wikipedia: LHB coaches, WAP-7 or WAP-4 of Royapuram or Arakkonam. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12639/schedule', 'https://www.ixigo.com/trains/12639', 'https://en.wikipedia.org/wiki/Brindavan_Express']
NOTES['BNC'] = 'Platform not printed; platform 2 assumed.'
FACTS = [(('PER',), 'Named for a garden', 'Since 1 October 1964 this train has carried the name of the Brindavan Gardens near Mysuru. It was the first intercity in the south.', 'https://en.wikipedia.org/wiki/Brindavan_Express')]
