"""20902 Vande Bharat, Gandhinagar to Mumbai Central by Ahmedabad and Surat"""
from routes.parts import sheet
NAME = 'Gandhinagar Capital - Mumbai Central Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 119; DAYS_TEXT = 'every day but Wednesday'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/20902/schedule, read 25 December 2026'
T, NOTES = sheet('''GNC|0||14:00|1|1
ADI|30|14:40|14:50|1|5
ANND|94|15:25|15:27|1|
BRC|130|15:48|15:51|1|1
ST|259|17:05|17:08|1|2
NVS|288|17:27|17:29|1|
BL|327|17:56|17:58|1|
VAPI|351|18:18|18:20|1|
BVI|491|19:37|19:39|1|
MMCT|521|20:35||1|5''', '', 'etrain', ())
PARTS = [('20901', 'GNC', 'BCT')]
COACHES = 'ENG C14-C8 E2 E1 C7-C1'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from etrain.info (C14 to C8, E2, E1, C7 to C1). The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://etrain.info/train/20902/schedule']

