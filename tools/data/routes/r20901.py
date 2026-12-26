"""20901 Vande Bharat, Mumbai Central to Gandhinagar by Surat and Ahmedabad"""
from routes.parts import sheet
NAME = 'Mumbai Central - Gandhinagar Capital Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 119; DAYS_TEXT = 'every day but Wednesday'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/20901/schedule, read 25 December 2026'
T, NOTES = sheet('''MMCT|0||06:00|1|5
BVI|30|06:23|06:25|1|6
VAPI|170|07:53|07:55|1|1
BL|194|08:18|08:20|1|
NVS|233|08:43|08:45|1|
ST|263|09:05|09:08|1|1
BRC|392|10:23|10:26|1|2
ANND|427|10:48|10:50|1|
ADI|491|11:35|11:40|1|1
GNC|521|12:30||1|1''', '', 'etrain', ())
PARTS = [('12009', 'BCT', 'ADI'), ('gap', 'ADI', 'GNC', 'gangetic')]
COACHES = 'ENG C1-C7 E1 E2 C8-C14'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from etrain.info (C1 to C7, E1, E2, C8 to C14). The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://etrain.info/train/20901/schedule']
GAPWAY = {('ADI', 'GNC'): ['ADI', 'SBI', 'KHD', 'GNC']}
