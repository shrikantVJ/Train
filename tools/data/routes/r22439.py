"""22439 Vande Bharat, New Delhi to Shri Mata Vaishno Devi Katra by Ambala, Ludhiana, Pathankot and Jammu"""
from routes.r12627 import parse
from routes.r26401 import NEWLINE
NAME = 'New Delhi - Katra Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 127 - 8; DAYS_TEXT = 'every day but Wednesday'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/22439', 'https://etrain.info/train/Svdk-Vande-Bharat-22439/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''NDLS New Delhi|0||06:00|1|14
UMB Ambala Cantt Junction|199|08:10|08:12|1|7
LDH Ludhiana Junction|312|09:19|09:21|1|2
JRC Jalandhar Cantt|365|10:00|10:02|1|1
CHKB Pathankot Cantt|478|11:15|11:17|1|2
JAT Jammu Tawi|577|12:43|12:45|1|1
SVDK Shri Mata Vaishno Devi Katra|655|14:20||1|1''')
NOTES = {'UMB': 'etrain lists platform 6.', 'CHKB': 'Chakki Bank until 2013; code now PTKC, the older CHKB is kept.'}
OLD_NO = '12445'  # the train is newer than the 2016 table; this one ran the same way as far as Udhampur
ADD = [q for q in NEWLINE if q[1] == 'SVDK']; DROP = ('NDAZ', 'MLIH')
VIA = ['NDLS', 'NUR', 'SNP', 'PNP', 'KUN', 'KKDE', 'UMB', 'RPJ', 'SIR', 'LDH', 'PHR', 'PGW', 'JRC', 'TDO', 'MEX', 'CHKB', 'KTHU', 'SMBX', 'JAT', 'BLA', 'SGRR', 'MNWL', 'RMJK', 'UHP', 'SVDK']
GRADE = [('JAT', 'SVDK', 75)]; RELIEF = [('NDLS', 'CHKB', .15), ('CHKB', 'JAT', .1), ('JAT', 'SVDK', 0)]; TIGHT = [('JAT', 'UHP', 330, 3)]
COACHES = 'ENG C1-C7 E1 E2 C8-C18'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com (C1 to C7, E1, E2, C8 to C18); etrain.info still shows 16 coaches. Wikipedia: 20 coaches, third generation trainset since 6 January 2025. The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = [IX, ET, 'https://en.wikipedia.org/wiki/New_Delhi%E2%80%93Shri_Mata_Vaishno_Devi_Katra_Vande_Bharat_Express']
BIO = [('NDLS', -1, 'urban'), ('BHD', 0, 'gangetic'), ('KNDI', 0, 'himalaya_foot'), ('KTHU', 0, 'gangetic'), ('JAT', 4, 'himalaya_foot')]
