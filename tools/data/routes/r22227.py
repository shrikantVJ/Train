"""22227 Vande Bharat, New Jalpaiguri to Guwahati below the Bhutan hills and over the Brahmaputra"""
from routes.r12627 import parse
NAME = 'New Jalpaiguri - Guwahati Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 127 - 4; DAYS_TEXT = 'every day but Tuesday'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/22227', 'https://etrain.info/train/Vande-Bharat-Exp-22227/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''NJP New Jalpaiguri Junction|0||06:10|1|5
NCB New Cooch Behar Junction|127|07:30|07:31|1|4
NOQ New Alipurduar Junction|145|07:46|07:47|1|1
GOGH Gossaigaon Hat|191|08:17|08:18|1|2
KOJ Kokrajhar|224|08:39|08:40|1|2
NBQ New Bongaigaon Junction|252|09:10|09:12|1|2
BPRD Barpeta Road|296|09:44|09:46|1|2
RNY Rangiya Junction|361|10:18|10:20|1|2
KYQ Kamakhya Junction|402|11:14|11:16|1|2
GHY Guwahati|409|11:40||1|2''')
NOTES = {}
OLD_NO = '15959'; FIRST = 'NJP'; LAST = 'GHY'  # newer than the 2016 table; the Kamrup Express takes the same line
VIA = ['NJP', 'RQJ', 'JPE', 'NMX', 'DQG', 'FLK', 'NCB', 'NOQ', 'KAMG', 'SRPB', 'GOGH', 'FKM', 'KOJ', 'BSGN', 'NBQ', 'BNGN', 'BJF', 'SBE', 'BPRD', 'PBL', 'NLV', 'RNY', 'BIZ', 'CGS', 'AGT', 'KYQ', 'GHY']; RELIEF = [('NJP', 'GHY', .1)]
COACHES = 'ENG C1-C5 E1 C6 C7'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com (C1 to C5, E1, C6, C7); etrain.info shows C7 to C3, E1, C2, C1. Wikipedia: 8 coaches. The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = [IX, ET, 'https://en.wikipedia.org/wiki/New_Jalpaiguri%E2%80%93Guwahati_Vande_Bharat_Express']
BIO = [('NJP', -1, 'assam'), ('GHY', -4, 'urban')]
DROP = ('GMZ',)
