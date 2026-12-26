"""22440 Vande Bharat, Shri Mata Vaishno Devi Katra to New Delhi, the way back of 22439"""
from routes.parts import sheet
NAME = 'Katra - New Delhi Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 119; DAYS_TEXT = 'every day but Wednesday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/22440, read 25 December 2026'
T, NOTES = sheet('''SVDK|0||14:55|1|2
JAT|78|16:10|16:12|1|1
PTKC|178|17:29|17:31|1|1
JRC|291|18:51|18:53|1|2
LDH|343|19:34|19:36|1|1
UMB|456|20:54|20:56|1|1
NDLS|655|23:10||1|14''', '', 'etrain', ())
PARTS = [('22439', 'SVDK', 'NDLS')]
COACHES = 'ENG C18-C8 E2 E1 C7-C1'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com (C18 to C8, E2, E1, C7 to C1). Wikipedia: 20 coaches, third generation trainset since 6 January 2025. The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://www.ixigo.com/trains/22440', 'https://en.wikipedia.org/wiki/New_Delhi%E2%80%93Shri_Mata_Vaishno_Devi_Katra_Vande_Bharat_Express']
SAME = ('22439',)
