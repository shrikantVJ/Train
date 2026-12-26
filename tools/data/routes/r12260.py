"""12260 Duronto Express, Bikaner to Sealdah, the way back of 12259"""
from routes.parts import sheet
NAME = 'Bikaner - Sealdah Duronto Express'; LIVERY = 'duronto'; LEAD, TAIL = 420, 420; DAYS = 54; DAYS_TEXT = 'Monday, Tuesday, Thursday and Friday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12260, read 25 December 2026'
T, NOTES = sheet('''BKN|0||12:10|1|4
SDGH|74|13:00|13:02|1|1
RTGH|138|13:45|13:48|1|1
CUR|181|14:28|14:33|1|1
SDLP|238|15:15|15:18|1|3
LHU|288|15:55|15:58|1|1
NDLS|463|19:30|19:45|1|9
CNB|903|00:35|00:40|2|5
DDU|1251|04:33|04:40|2|1
SDAH|1918|13:30||2|14''', '', 'etrain', ())
PARTS = [('12259', 'BKN', 'SDAH')]
COACHES = 'ENG B12-B1 PC H1 A4-A1'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Howrah or Sealdah shed'
COACH_NOTE = 'Order from ixigo.com (engine, B12 to B1, pantry, H1, A4 to A1). Wikipedia: LHB coaches, WAP-7 of Howrah or Sealdah. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12260', 'https://en.wikipedia.org/wiki/Sealdah%E2%80%93Bikaner_Duronto_Express']
SAME = ('12259',)
