"""12841 Coromandel Express, Howrah to Chennai down the east coast"""
from routes.r12627 import parse
NAME = 'Howrah - Chennai Central Coromandel Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/12841', 'https://etrain.info/train/Coromandal-Exp-12841/schedule'; TIMES = f'Times: {IX} and {ET}, read 25 December 2026; they differ by 10 to 16 minutes at Bhadrak and Jajpur, where etrain is used'
T = parse('''HWH Howrah Junction|0||15:10|1|21
SRC Santragachi Junction|8|15:30|15:32|1|3
KGP Kharagpur Junction|116|16:55|17:00|1|3
BLS Balasore|234|18:15|18:20|1|2
BHC Bhadrak|296|19:28|19:30|1|2
JJKR Jajpur Keonjhar Road|340|20:11|20:13|1|3
CTC Cuttack Junction|412|21:08|21:13|1|3
BBS Bhubaneswar|439|21:50|21:55|1|5
KUR Khurda Road Junction|458|22:00|22:10|1|4
BAM Brahmapur|605|00:03|00:05|2|2
VSKP Visakhapatnam Junction|882|04:20|04:40|2|4
RJY Rajahmundry|1083|07:13|07:15|2|1
TDD Tadepalligudem|1125|08:04|08:05|2|3
EE Eluru|1172|08:44|08:45|2|3
BZA Vijayawada Junction|1232|10:10|10:20|2|1
MAS Chennai Central|1662|17:00||2|4''')
NOTES = {'BHC': 'ixigo prints 19:18 to 19:20.', 'JJKR': 'ixigo prints 19:55 to 19:57.', 'SRC': 'etrain lists platform 1.', 'KGP': 'etrain lists platform 1.', 'CTC': 'etrain lists platform 2.', 'BBS': 'etrain lists platform 4.', 'KUR': 'etrain lists platform 3.', 'VSKP': 'The train changes direction here; we draw a loop past the platform instead of moving the engine to the other end. etrain lists platform 1.'}
VIA = ['HWH', 'SRC', 'ULB', 'BZN', 'MCA', 'PKU', 'KGP', 'BLDA', 'JER', 'BLS', 'BHC', 'JJKR', 'KIS', 'CTC', 'BBS', 'KUR', 'BALU', 'CAP', 'BAM', 'PSA', 'CHE', 'VZM', 'KTV', 'SCM', 'VSKP', 'DVD', 'AKP', 'TUNI', 'SLO', 'RJY', 'GVN', 'KVR', 'NDD', 'TDD', 'EE', 'BZA', 'TEL', 'OGL', 'NLR', 'GDR', 'MAS']
TURN = ('VSKP',); DROP = ('MIPM', 'DGB', 'IPPM'); RELIEF = [('HWH', 'KGP', .1), ('KGP', 'BZA', .2), ('BZA', 'MAS', .15)]
COACHES = 'ENG HCP EOG GS1 GS2 H1 A1 A2 B1-B4 M1 M2 PC S1-S6 GS3 GS4 SLR1'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 or WAP-4'
COACH_NOTE = 'Order from etrain.info (engine, parcel van, power car, two general, H1, A1, A2, B1 to B4, M1, M2, pantry, S1 to S6, two general, guard and luggage). ixigo shows the same coaches the other way round. Wikipedia: LHB coaches, WAP-7 or WAP-4. Order on a given day can differ, and the train leaves Visakhapatnam with its other end in front.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Coromandel_Express']
BIO = [('HWH', -1, 'urban'), ('ADL', 1, 'gangetic'), ('KGP', -4, 'odisha_coast'), ('TUNI', 4, 'tn_coast_plain'), ('PAP', 3, 'tn_delta_paddy'), ('NZD', 0, 'tn_coast_plain'), ('TEL', -18, 'tn_delta_paddy'), ('CLX', 0, 'odisha_coast'), ('GDR', 0, 'tn_coast_plain'), ('AIP', 0, 'urban')]
