"""22436 Vande Bharat, New Delhi to Varanasi by Kanpur and Prayagraj, all in daylight"""
from routes.r12627 import parse
NAME = 'New Delhi - Varanasi Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 700; DAYS = 127 - 16; DAYS_TEXT = 'every day but Thursday'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/22436', 'https://etrain.info/train/Vande-Bharat-Exp-22436/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''NDLS New Delhi|0||06:00|1|16
CNB Kanpur Central|441|10:08|10:10|1|4
ALD Prayagraj Junction|636|12:08|12:10|1|6
BSB Varanasi Junction|771|14:00||1|1''')
NOTES = {'CNB': 'etrain lists platform 5.', 'ALD': 'Allahabad until 2020, code now PRYJ.'}
OLD_NO = '12560'  # the train is newer than the 2016 table; the Shiv Ganga Express takes the same line
VIA = ['NDLS', 'TKJ', 'ANVT', 'GZB', 'ALJN', 'TDL', 'ETW', 'CNB', 'FTP', 'ALD', 'ALY', 'DRGJ', 'JI', 'GYN', 'MBS', 'MUV', 'BSB']; RELIEF = [('NDLS', 'BSB', .3)]
COACHES = 'ENG C1-C11 E1 E2 C12-C18'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com (C1 to C11, E1, E2, C12 to C18). Wikipedia: 20 coaches since the third generation trainset came on 16 September 2024. The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = [IX, ET, 'https://en.wikipedia.org/wiki/New_Delhi_%E2%80%93_Varanasi_Vande_Bharat_Express']
BIO = [('NDLS', -1, 'urban'), ('GZB', 6, 'gangetic'), ('BHLP', 0, 'urban')]
