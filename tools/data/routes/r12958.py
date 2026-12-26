"""12958 Swarna Jayanti Rajdhani, New Delhi to Ahmedabad (Sabarmati), the way back of 12957"""
from routes.parts import sheet
NAME = 'New Delhi - Sabarmati (Ahmedabad) Swarna Jayanti Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12958, read 25 December 2026'
T, NOTES = sheet('''NDLS|0||19:55|1|1
DEC|16|20:23|20:25|1|1
GGN|32|20:41|20:43|1|1
JP|309|23:45|23:55|1|2
AII|443|01:35|01:40|2|5
FA|650|03:48|03:50|2|1
ABR|748|04:53|05:00|2|2
PNU|801|05:50|05:52|2|1
MSH|866|06:38|06:40|2|5
SBIB|929|08:05||2|5''', '', 'etrain', ())
PARTS = [('12957', 'NDLS', 'SBI')]
COACHES = 'ENG B12-B1 BE1 PC H1 A5-A1'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Vadodara shed'
COACH_NOTE = 'Order from ixigo.com (engine, B12 to B1, BE1, pantry, H1, A5 to A1). Wikipedia: LHB coaches, WAP-7 of Vadodara. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12958', 'https://en.wikipedia.org/wiki/Swarna_Jayanti_Rajdhani_Express']
SAME = ('12957',)
