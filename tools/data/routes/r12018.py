"""12018 Dehradun Shatabdi, Dehradun to New Delhi by Haridwar and Saharanpur, the way back of 12017"""
from routes.parts import sheet
NAME = 'Dehradun - New Delhi Shatabdi Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/12018 and https://etrain.info/train/12018/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''DDN|0||16:55|1|2
HW|52|18:02|18:07|1|1
RK|93|18:42|18:44|1|3
SRE|128|19:30|19:55|1|4
MOZ|186|20:38|20:40|1|2
MTC|242|21:18|21:20|1|2
GZB|289|22:02|22:04|1|3
NDLS|315|22:50||1|11''', 'NDLS 16', 'etrain', ())
PARTS = [('12017', 'DDN', 'NDLS')]
COACHES = 'ENG PWR E1 E2 C1-C12 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-5 or WAP-7'
COACH_NOTE = 'Order from etrain.info (engine, power car, E1, E2, C1 to C12, power car); ixigo lists the same seated coaches. Which end leads changes at Saharanpur. Wikipedia: LHB coaches. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12018', 'https://etrain.info/train/12018/schedule', 'https://en.wikipedia.org/wiki/Dehradun_Shatabdi_Express']
SAME = ('12017',)
NOTES['SRE'] = 'The train changes direction here; we draw a loop past the platform instead of moving the engine to the other end.'
