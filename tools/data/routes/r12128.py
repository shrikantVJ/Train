"""12128 Intercity Express, Pune to Mumbai CSMT in the evening, the way back of 12127"""
from routes.parts import sheet
NAME = 'Pune - Mumbai CSMT Intercity Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/12128, read 25 December 2026'
T, NOTES = sheet('''PUNE|0||17:50|1|5
LNL|64|18:38|18:40|1|2
TNA|159|20:19|20:20|1|6
DR|183|20:38|20:40|1|12
CSMT|192|21:15||1|9''', '', 'etrain', ())
PARTS = [('12124', 'PUNE', 'CSTM')]
COACHES = 'ENG GN GN GN GN D8 D7 C2 C1 D6-D1'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, four general, D8, D7, C2, C1, D6 to D1). LHB coaches in red and grey are our estimate. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12128']

