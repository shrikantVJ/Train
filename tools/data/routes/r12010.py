"""12010 Shatabdi, Ahmedabad to Mumbai Central, the way back of 12009"""
from routes.parts import sheet
NAME = 'Ahmedabad - Mumbai Central Shatabdi Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 420; DAYS = 126; DAYS_TEXT = 'Monday to Saturday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12010 and https://etrain.info/train/12010/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''ADI|0||15:10|1|1
ND|46|15:39|15:41|1|1
ANND|64|15:58|16:00|1|4
BRC|100|16:30|16:35|1|1
BH|170|17:22|17:24|1|4
ST|229|18:10|18:15|1|2
VAPI|322|19:18|19:20|1|2
BVI|462|20:48|20:50|1|7
MMCT|491|21:45||1|1''', 'MMCT 3', 'etrain', ())
PARTS = [('12009', 'ADI', 'BCT')]
COACHES = 'ENG EV1 PWR E3-E1 K1 C13-C1 PWR EV2'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-5 or WAP-7'
COACH_NOTE = 'Order from etrain.info (engine, glass-roofed EV1, power car, E3 to E1, K1, C13 to C1, power car, EV2); ixigo has C14 and no Vistadome. Wikipedia: LHB coaches, WAP-5 or WAP-7. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12010', 'https://etrain.info/train/12010/schedule', 'https://en.wikipedia.org/wiki/Mumbai_Central%E2%80%93Ahmedabad_Shatabdi_Express']
SAME = ('12009',)
