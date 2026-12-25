"""12029 Swarna Shatabdi, New Delhi to Amritsar"""
from routes.r12627 import parse
NAME = 'New Delhi - Amritsar Swarna Shatabdi Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 420; DAYS = 127 - 16; DAYS_TEXT = 'every day but Thursday'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/12029', 'https://etrain.info/train/Swarna-Shtbdi-12029/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''NDLS New Delhi|0||07:20|1|1
UMB Ambala Cantt Junction|199|09:41|09:43|1|7
RPJ Rajpura Junction|227|10:02|10:04|1|1
LDH Ludhiana Junction|312|11:08|11:11|1|2
PGW Phagwara Junction|348|11:40|11:42|1|2
JUC Jalandhar City|369|12:06|12:08|1|1
BEAS Beas Junction|406|12:38|12:40|1|1
ASR Amritsar Junction|448|13:30||1|1''')
NOTES = {}; DROP = ('NDAZ', 'MLIH')
VIA = ['NDLS', 'NUR', 'SNP', 'PNP', 'KUN', 'KKDE', 'UMB', 'RPJ', 'SIR', 'LDH', 'PHR', 'PGW', 'JRC', 'JUC', 'KRE', 'BEAS', 'JNL', 'ASR']; RELIEF = [('NDLS', 'ASR', .15)]
COACHES = 'ENG EOG1 C1-C14 E1-E3 EOG2'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-5 or WAP-7 of Ghaziabad shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, C1 to C14, E1 to E3, power car); ixigo has CE1 in front, then C1 to C13. Wikipedia: 14 chair cars, 3 executive coaches, 2 generator cars. The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/New_Delhi%E2%80%93Amritsar_Swarna_Shatabdi_Express']
BIO = [('NDLS', -1, 'urban'), ('BHD', 0, 'gangetic'), ('ASR', -4, 'urban')]
