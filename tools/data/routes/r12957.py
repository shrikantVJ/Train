"""12957 Swarna Jayanti Rajdhani, Ahmedabad (Sabarmati) to New Delhi by Abu Road, Ajmer and Jaipur"""
from routes.parts import sheet
NAME = 'Sabarmati (Ahmedabad) - New Delhi Swarna Jayanti Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12957, read 25 December 2026'
T, NOTES = sheet('''SBIB|0||19:20|1|1
MSH|63|20:03|20:05|1|4
PNU|128|21:05|21:07|1|2
ABR|181|21:38|21:45|1|1
FA|280|22:50|22:52|1|2
AII|486|01:05|01:10|2|1
JP|621|02:40|02:50|2|1
GGN|897|06:24|06:26|2|2
DEC|914|06:40|06:42|2|2
NDLS|929|07:30||2|1''', '', 'etrain', ())
PARTS = [('gap', 'SBI', 'DOZ', 'thar'), ('12015', 'DOZ', 'NDLS')]
COACHES = 'ENG B12-B1 BE1 PC H1 A5-A1'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Vadodara shed'
COACH_NOTE = 'Order from ixigo.com (engine, B12 to B1, BE1, pantry, H1, A5 to A1). Wikipedia: LHB coaches, WAP-7 of Vadodara. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12957', 'https://en.wikipedia.org/wiki/Swarna_Jayanti_Rajdhani_Express']
DROP = ('SBT',)
GAPVIA = ('MSH', 'PNU', 'ABR', 'FA', 'MJ', 'BER')
RELIEF = [('SBI', 'PNU', .15), ('PNU', 'BER', .25), ('BER', 'DOZ', .2)]; GRADE = [('BAR', 'BER', 90)]
BIO = [('SBI', -1, 'urban'), ('CLDY', 2, 'black_cotton'), ('PNU', 5, 'thar'), ('BAR', 0, 'seshachalam'), ('BER', 4, 'thar')]
FACTS = [(('CLDY',), 'A golden jubilee', 'Swarna Jayanti means golden jubilee: the train began on 1 January 1998, in the 50th year of independence.', 'https://en.wikipedia.org/wiki/Swarna_Jayanti_Rajdhani_Express')]
