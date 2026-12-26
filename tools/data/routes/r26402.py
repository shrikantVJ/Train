"""26402 Vande Bharat, Srinagar to Jammu Tawi: the Kashmir valley, the Pir Panjal tunnel, the Chenab and Anji bridges, the way back of 26401"""
from routes.parts import sheet
NAME = 'Srinagar - Jammu Tawi Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 123; DAYS_TEXT = 'every day but Tuesday'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/26402 and https://etrain.info/train/26402/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''SINA|0||14:00|1|3
BAHL|79|14:58|15:00|1|1
REAI|172|16:34|16:36|1|2
SVDK|191|16:55|17:00|1|1
MCTM|215|17:25|17:27|1|3
JAT|269|18:50||1|7''', 'SINA 1, REAI 1', 'etrain', ())
PARTS = [('26401', 'SINA', 'JAT')]
COACHES = 'ENG C18-C8 E2 E1 C7-C1'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com and etrain.info (C18 to C8, E2, E1, C7 to C1). The real train is one self-propelled unit with heated windscreens; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://www.ixigo.com/trains/26402', 'https://etrain.info/train/26402/schedule']
SAME = ('26401',)
