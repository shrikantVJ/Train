"""22226 Vande Bharat, Solapur to Mumbai CSMT: past Ujani in the morning, down the Bhor Ghat before noon"""
from routes.r12627 import parse
NAME = 'Solapur - Mumbai CSMT Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 700, 420; DAYS = 127 - 16; DAYS_TEXT = 'every day but Thursday'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/22226', 'https://etrain.info/train/Csmt-Vandebharat-22226/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''SUR Solapur Junction|0||06:05|1|2
KWV Kurduvadi Junction|79|06:53|06:55|1|2
DD Daund Junction|188|08:08|08:10|1|2
PUNE Pune Junction|264|09:15|09:20|1|2
KYN Kalyan Junction|402|11:33|11:35|1|7
TNA Thane|422|11:50|11:52|1|6
DR Dadar|447|12:12|12:14|1|12
CSTM Mumbai CSMT|455|12:35||1|12''')
NOTES = {'CSTM': 'Station code today is CSMT; the open data uses the older CSTM, kept here so both match. etrain lists platform 17.'}
OLD_NO = '11042'; FIRST = 'SUR'; LAST = 'CSTM'  # newer than the 2016 table; the Mumbai Express from Chennai takes the same line
VIA = ['SUR', 'MO', 'KWV', 'JEUR', 'DD', 'URI', 'PUNE', 'SVJR', 'LNL', 'KJT', 'KYN', 'TNA', 'CLA', 'DR', 'CSTM']; TIGHT = [('KJT', 'LNL', 230, 3)]; GRADE = [('KJT', 'LNL', 37)]; RELIEF = [('KJT', 'LNL', 0), ('SVJR', 'LNL', .15), ('KYN', 'KJT', .3)]; DROP = ('LTT',)
COACHES = 'ENG C1-C7 E1 E2 C8-C18'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com and etrain.info (C1 to C7, E1, E2, C8 to C18). Wikipedia: 20 coaches since 28 August 2025. The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = [IX, ET, 'https://en.wikipedia.org/wiki/Mumbai_CSMT%E2%80%93Solapur_Vande_Bharat_Express']
BIO = [('SUR', -1, 'urban'), ('SUR', 4, 'deccan_plateau'), ('PRWD', -4, 'bhima_sugarcane'), ('PAA', 0, 'deccan_plateau'), ('HDP', 0, 'urban'), ('DEHR', 1, 'deccan_plateau'), ('LNL', -3, 'ghats'), ('KJT', 2, 'konkan'), ('ABH', -1, 'mumbai_urban')]
BORROW = [('22102', {'TKW', 'MHLC'}, [('SUR', 'TNA')])]
BORROW_FACTS = {'22102': ['Little railway', 'Ujani backwater', 'Look for flamingos', 'Chikki halt', 'Tunnel 26', 'Brake test', 'Bhor Ghat', 'Two forts, one hill', '1 in 37', 'The toy train', 'Kalyan', 'Parsik tunnel']}
ADD = [('KAD', 'MHLC', 18.76916, 73.36375), ('MHLC', 'TKW', 18.85287, 73.35333)]
