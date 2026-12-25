"""22223 Vande Bharat, Mumbai CSMT to Sainagar Shirdi: up the Thal Ghat by daylight"""
from routes.r12627 import parse
NAME = 'Mumbai CSMT - Sainagar Shirdi Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 127 - 4; DAYS_TEXT = 'every day but Tuesday'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/22223', 'https://etrain.info/train/Snsi-Vandebharat-22223/schedule'; TIMES = f'Times: {IX} and {ET}, read 25 December 2026; they agree, but only ixigo lists the stop at Manmad'
T = parse('''CSTM Mumbai CSMT|0||06:20|1|13
DR Dadar|9|06:30|06:32|1|10
TNA Thane|34|06:49|06:51|1|5
KYN Kalyan Junction|54|07:11|07:13|1|4
NK Nashik Road|188|08:57|08:59|1|2
MMR Manmad Junction|261|09:53|09:55|1|4
SNSI Sainagar Shirdi|343|11:30||1|2''')
NOTES = {'CSTM': 'Station code today is CSMT; the open data uses the older CSTM, kept here so both match.', 'MMR': 'Listed by ixigo, not by the older etrain page.', 'SNSI': 'etrain lists platform 1.'}
WAY = 'CSTM MSD SNRD BY CHG CRD PR DR MTN SIN CLA VVH GC VK KJMG BND NHU MLND TNA KLVA MBQ DIVA KOPR DI THK KYN SHAD ABY TLA KDV VSD ASO ATG KE KSRA IGP GO AV LT DVL NK ODHA KW KBSN NR UGN LS SUM MMR ANK YL KPG SNVR KNGN PB SNSI'.split()  # newer than the 2016 table; the Dadar - Shirdi Express (12131) takes the same line
VIA = ['CSTM', 'DR', 'CLA', 'TNA', 'KYN', 'ASO', 'KSRA', 'IGP', 'NK', 'NR', 'LS', 'MMR', 'east1', 'east2', 'ANK', 'YL', 'KPG', 'PB', 'SNSI']
PASS = {'east1': (74.45189, 20.24495), 'east2': (74.44824, 20.22471)}  # out of Manmad by the east curve, so the train need not turn round
TIGHT = [('KSRA', 'IGP', 230, 3)]; GRADE = [('KSRA', 'IGP', 37), ('ASO', 'KSRA', 95)]; RELIEF = [('CSTM', 'ASO', .2), ('ASO', 'KSRA', .1), ('KSRA', 'IGP', 0), ('IGP', 'NK', .2), ('NK', 'SNSI', .3)]
COACHES = 'ENG C1-C7 E1 E2 C8-C14'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com and etrain.info (C1 to C7, E1, E2, C8 to C14). Wikipedia: 16 coaches. The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = [IX, ET, 'https://en.wikipedia.org/wiki/Mumbai_CSMT%E2%80%93Sainagar_Shirdi_Vande_Bharat_Express']
BIO = [('CSTM', -1, 'mumbai_urban'), ('TLA', 1, 'konkan'), ('KSRA', -1, 'ghats'), ('IGP', 2, 'konkan'), ('AV', 0, 'deccan_plateau'), ('NK', 6, 'bhima_sugarcane'), ('LS', 3, 'deccan_plateau'), ('KPG', -4, 'bhima_sugarcane')]
BORROW = [('22102', set(), [('TNA', 'KYN')])]
BORROW_FACTS = {'22102': ['Parsik tunnel', 'Kalyan']}
