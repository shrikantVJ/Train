"""22691 Bengaluru Rajdhani, KSR Bengaluru to Delhi by Guntakal, Secunderabad, Nagpur and Bhopal"""
from routes.parts import sheet
NAME = 'KSR Bengaluru - Hazrat Nizamuddin Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/22691, read 25 December 2026'
T, NOTES = sheet('''SBC|0||20:00|1|1
SSPN|159|22:13|22:15|1|1
GTL|293|00:40|00:45|2|1
RC|414|02:28|02:30|2|2
YG|483|03:13|03:15|2|2
SEM|559|04:30|04:31|2|2
SC|705|07:00|07:10|2|1
KZJ|837|08:48|08:50|2|1
BPQ|1071|12:10|12:15|2|4
NGP|1282|14:55|15:00|2|1
ET|1579|19:18|19:20|2|1
BPL|1678|20:55|21:05|2|3
VGLJ|1969|00:16|00:21|3|4
GWL|2066|01:19|01:21|3|2
AGC|2184|02:55|02:57|3|2
NZM|2371|05:30||3|8''', '', 'etrain', ())
PARTS = [('gap', 'SBC', 'YNK', 'urban'), ('12627', 'YNK', 'NW'), ('gap', 'NW', 'HSP', 'deccan_limestone'), ('12621', 'HSP', 'NZM')]
COACHES = 'ENG H1 A5-A1 PC B11-B1 BE1'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 or WAP-5 of Lallaguda shed'
COACH_NOTE = 'Order from ixigo.com (engine, H1, A5 to A1, pantry, B11 to B1, BE1). Wikipedia: LHB coaches, WAP-7 or WAP-5 of Lallaguda. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/22691', 'https://en.wikipedia.org/wiki/Bangalore_Rajdhani_Express']
DROP = ('KZJT', 'SNF1', 'SJVP', 'JET')
GAPVIA = ('YPR', 'LOGH', 'SEM', 'TDU', 'VKB', 'LPI', 'BMT', 'SC', 'BN', 'KZJ')
GAPWAY = {('NW', 'HSP'): ['NW', 'SUH', 'CT', 'MQR', 'SEM', 'KQT', 'NAW', 'MVH', 'TDU', 'RMY', 'DRR', 'MWY', 'GDQ', 'VKB', 'CTF', 'GGD', 'RPK', 'SKP', 'NPL', 'LPI', 'CDNR', 'HFZ', 'HTCY', 'BRBD', 'BTNR', 'SNF', 'FNB', 'NCHS', 'BMT', 'SC', 'MLY', 'CHZ', 'GT', 'BN', 'PGDP', 'BG', 'RAG', 'WP', 'ALER', 'PBP', 'ZN', 'RGP', 'GNP', 'PQL', 'KZJ', 'HSP'], ('SBC', 'YNK'): ['SBC', 'MWM', 'YPR', 'LOGH', 'KDGH', 'YNK']}
GRADE = [('VKB', 'DRR', 95)]; RELIEF = [('NW', 'HSP', .3)]
NOTES['SBC'] = 'The page gives 159 km to Prasanthi Nilayam, which fits the way out by Yesvantpur, not the one by Bengaluru Cantt.'
BIO = [('SBC', -1, 'urban'), ('SEM', 3, 'deccan_limestone'), ('DRR', 0, 'deccan_plateau'), ('LPI', 0, 'urban'), ('GT', -2, 'raichur_boulder'), ('KZJ', -3, 'black_cotton')]
FACTS = [(('LOGH',), 'Top earner', 'The Bengaluru Rajdhani began on 1 November 1992. In 2023 it was the highest-earning express of the Indian Railways.', 'https://en.wikipedia.org/wiki/Bangalore_Rajdhani_Express')]
