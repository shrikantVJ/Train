"""22301 Vande Bharat, Howrah to New Jalpaiguri by Bolpur, the Farakka Barrage and Malda, all in daylight"""
from routes.r12627 import parse
NAME = 'Howrah - New Jalpaiguri Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 127 - 8; DAYS_TEXT = 'every day but Wednesday'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/22301', 'https://etrain.info/train/22301/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''HWH Howrah Junction|0||05:55|1|6
BHP Bolpur Shantiniketan|146|07:25|07:27|1|1
MLDT Malda Town|328|10:22|10:25|1|1
BOE Barsoi Junction|416|11:28|11:30|1|2
KNE Kishanganj|473|12:15|12:17|1|1
NJP New Jalpaiguri Junction|561|13:30||1|4''')
NOTES = {'HWH': 'etrain lists platform 11.', 'MLDT': 'etrain lists platform 4.', 'KNE': 'ixigo lists platform 1.', 'NJP': 'etrain lists platform 1.'}
OLD_NO = '12345'; LAST = 'NJP'  # newer than the 2016 table; the Saraighat Express takes the same line
VIA = ['HWH', 'DKAE', 'KQU', 'BWN', 'KAN', 'GKH', 'BHP', 'SNT', 'RPH', 'NHT', 'PKR', 'KLP', 'GMAN', 'BDBS', 'TDLE', 'NFK', 'CMX', 'MLDT', 'OMLF', 'SM', 'KDPR', 'BOE', 'DLK', 'KNE', 'AUB', 'RNI', 'NJP']; RELIEF = [('HWH', 'NJP', .15)]
COACHES = 'ENG C1-C7 E1 E2 C8-C14'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com and etrain.info (C1 to C7, E1, E2, C8 to C14). The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = [IX, ET, 'https://en.wikipedia.org/wiki/Howrah%E2%80%93New_Jalpaiguri_Vande_Bharat_Express']
BIO = [('HWH', -1, 'urban'), ('DKAE', 2, 'odisha_coast'), ('GKH', 0, 'gangetic'), ('BHP', -4, 'konkan'), ('SNT', 2, 'gangetic'), ('CMX', 0, 'odisha_coast'), ('BOE', 0, 'gangetic'), ('AUB', 0, 'assam')]
DROP = ('BLYC', 'BZL', 'KQLS', 'CRAE', 'RPMY', 'BAHN', 'THED')
TIGHT = [('MFA', 'SUD', 260, 3)]
