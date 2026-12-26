"""11008 Deccan Express, Pune to Mumbai CSMT, down the Bhor Ghat by day, the way back of 11007"""
from routes.parts import sheet
NAME = 'Pune - Mumbai CSMT Deccan Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/11008, read 25 December 2026'
T, NOTES = sheet('''PUNE|0||15:27|1|5
SVJR|3|15:33|15:35|1|1
KK|7|15:40|15:42|1|2
TGN|35|16:05|16:07|1|2
LNL|64|16:30|16:32|1|2
KJT|92|17:14|17:15|1|2
KYN|139|17:58|18:00|1|6
TNA|159|18:20|18:22|1|6
DR|183|18:46|18:48|1|12
CSMT|192|19:15||1|9''', '', 'etrain', ())
PARTS = [('12124', 'PUNE', 'CSTM')]
COACHES = 'ENG DL1 C1-C3 D1-D10'; LOCO = 'WAP-7'; LOCO_REAL = 'electric; a WDP-4D diesel of Pune since April 2025 per Wikipedia'
COACH_NOTE = 'Order from ixigo.com (engine, DL1, C1 to C3, D1 to D10). Wikipedia: LHB rake with a Vistadome coach, which that list does not show. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/11008', 'https://en.wikipedia.org/wiki/Deccan_Express']

