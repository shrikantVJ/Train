"""12016 Ajmer Shatabdi, Daurai to New Delhi by Jaipur, the way back of 12015"""
from routes.parts import sheet
NAME = 'Daurai (Ajmer) - New Delhi Shatabdi Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12016 and https://etrain.info/train/12016/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''DOZ|0||15:15|1|1
AII|8|15:40|15:50|1|1
KSG|33|16:15|16:17|1|1
JP|142|17:25|17:35|1|1
GADJ|148|17:46|17:49|1|1
BKI|233|18:47|18:49|1|1
AWR|293|19:34|19:37|1|1
RE|367|20:40|20:42|1|3
GGN|418|21:22|21:24|1|2
DEC|435|21:41|21:43|1|2
NDLS|450|22:30||1|4''', 'AII 3, RE 1, DEC 3', 'etrain', ())
PARTS = [('12015', 'DOZ', 'NDLS')]
COACHES = 'ENG PWR E2 E1 C14-C1 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-5 or WAP-7'
COACH_NOTE = 'Order from etrain.info (engine, power car, E2, E1, C14 to C1, power car); ixigo lists the same seated coaches. Wikipedia: LHB coaches, WAP-5 or WAP-7. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12016', 'https://etrain.info/train/12016/schedule', 'https://en.wikipedia.org/wiki/New_Delhi%E2%80%93Daurai_(Ajmer)_Shatabdi_Express']
SAME = ('12015',)
