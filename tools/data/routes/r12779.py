"""12779 Goa Express, Vasco da Gama to Delhi up the Braganza Ghat past Dudhsagar, then Belagavi, Pune and Manmad"""
from routes.r12627 import parse, BIO as BK
NAME = 'Vasco da Gama - Hazrat Nizamuddin Goa Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 700; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/12779', 'https://etrain.info/train/Goa-Express-12779/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''VSG Vasco da Gama|0||15:10|1|1
MAO Madgaon Junction|28|15:30|15:40|1|3
SVM Sanvordem Curchorem|44|15:59|16:00|1|2
QLM Kulem|62|16:25|16:30|1|2
CLR Castle Rock|121|17:45|17:50|1|1
LD Londa Junction|146|18:40|18:50|1|1
BGM Belagavi|197|19:35|19:45|1|1
GPB Ghataprabha|255|20:34|20:35|1|2
RBG Raybag|284|21:01|21:02|1|1
KUD Kudachi|301|21:19|21:20|1|1
MRJ Miraj Junction|334|22:40|22:45|1|3
SLI Sangli|341|22:57|23:00|1|1
KOV Kirloskarvadi|374|23:25|23:27|1|2
KRD Karad|409|23:55|23:58|1|1
STR Satara|468|00:55|01:00|2|1
PUNE Pune Junction|613|04:15|04:30|2|2
DDCC Daund Chord Line|686|06:03|06:05|2|1
ANG Ahilyanagar|767|07:17|07:20|2|1
BAP Belapur|834|08:23|08:25|2|1
KPG Kopargaon|878|09:07|09:10|2|1
MMR Manmad Junction|920|10:10|10:15|2|1
JL Jalgaon Junction|1080|12:03|12:05|2|3
BSL Bhusaval Junction|1104|12:40|12:45|2|6
BAU Burhanpur|1159|13:29|13:30|2|2
KNW Khandwa Junction|1227|14:52|14:55|2|4
HD Harda|1335|15:58|16:00|2|2
ET Itarsi Junction|1411|17:15|17:20|2|1
BPL Bhopal Junction|1509|19:10|19:20|2|3
JHS V Lakshmibai Jhansi Junction|1800|23:15|23:20|2|4
GWL Gwalior Junction|1897|00:18|00:20|3|2
AGC Agra Cantt|2016|03:15|03:20|3|3
MTJ Mathura Junction|2070|04:00|04:05|3|3
NZM Hazrat Nizamuddin|2203|06:25||3|3''')
NOTES = {'LD': 'The train changes direction here; we draw a loop past the platform instead of moving the engine to the other end.', 'PUNE': 'The train changes direction here; we draw a loop past the platform.', 'CLR': 'The table gives 59 km from Kulem; the rails measure 26. Fares on the ghat are charged on a longer distance.', 'DDCC': 'A stop on the chord that avoids changing ends at Daund; its place is estimated.', 'ANG': 'Ahmednagar until lately.', 'JHS': 'Code now VGLJ.', 'BGM': 'Belgaum until 2014.'}
VIA = ['VSG', 'MAO', 'SVM', 'QLM', 'CRZ', 'CLR', 'LD', 'BGM', 'GPB', 'KUD', 'MRJ', 'SLI', 'KRD', 'STR', 'LNN', 'JJR', 'PUNE', 'DDCC', 'ANG', 'BAP', 'KPG', 'MMR', 'CSN', 'JL', 'BSL', 'BAU', 'KNW', 'KKN', 'HD', 'ET', 'HBD', 'BPL', 'BHS', 'BINA', 'LAR', 'JHS', 'GWL', 'DHO', 'AGC', 'MTJ', 'PWL', 'NZM']
TURN = ('LD', 'PUNE'); DROP = ('DD', 'DDAM', 'DDJA', 'PAA', 'GPRW', 'GIT', 'AIT', 'GPR', 'DDAP', 'SXA', 'BRGJ', 'TLV', 'ITKL', 'RKDI', 'CLHT', 'DLA', 'SLV', 'GHER', 'BNCR', 'RKRI'); ADD = [('KDTN', 'DDCC', 18.4720, 74.5590)]
TIGHT = [('QLM', 'CLR', 175, 2), ('AKI', 'SLP', 250, 3), ('WLH', 'JJR', 250, 3), ('RJW', 'SHIV', 250, 3), ('BNI', 'BKA', 300, 4)]; GRADE = [('QLM', 'CLR', 37), ('CLR', 'TGT', 70), ('BNI', 'BKA', 75), ('WTR', 'LNN', 90), ('RJW', 'SHIV', 95), ('ANK', 'MMR', 80)]
RELIEF = [('VSG', 'QLM', .1), ('QLM', 'CLR', 0), ('CLR', 'LD', .1), ('LD', 'MRJ', .25), ('MRJ', 'STR', .25), ('STR', 'ALN', .03), ('ALN', 'MMR', .25), ('MMR', 'BAU', .15), ('BAU', 'KNW', .1), ('KNW', 'HBD', .2), ('HBD', 'BKA', 0), ('BKA', 'NZM', .3)]
COACHES = 'ENG SLR1 GS1 GS2 S6-S1 PC M2 M1 B1 A1 H1 GS3 GS4 EOG HCP1 HCP2'; LOCO = 'WAP-7'; LOCO_REAL = 'WDP-4D diesel to Pune, then WAP-7 of Tughlakabad (Wikipedia); the whole line has been wired since 30 November 2025'
COACH_NOTE = 'Order from etrain.info (engine, guard and luggage, two general, S6 to S1, pantry, M2, M1, B1, A1, H1, two general, power car, two parcel vans); ixigo lists the same seated and sleeping coaches. Wikipedia: LHB coaches. Which end leads changes at Londa and Pune.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Goa_Express']
_k = [c for c, *_ in BK].index('BWD')
BIO = [('VSG', -1, 'konkan'), ('CSM', 0, 'kerala'), ('SVM', 6, 'konkan'), ('QLM', -2, 'ghats'), ('LD', 4, 'malwa'), ('KNP', 8, 'black_cotton'), ('GKK', -8, 'deccan_plateau'), ('RBG', 0, 'bhima_sugarcane'), ('RMP', 0, 'deccan_plateau'), ('NIRA', -3, 'bhima_sugarcane'), ('WLH', 3, 'deccan_plateau'), ('SSV', 0, 'urban'), ('LONI', -3, 'bhima_sugarcane')] + BK[_k:]
BORROW = [('12951', set(), [('MTJ', 'NZM')])]
BORROW_FACTS = {'12951': ['Flames of the refinery', 'Gandhi was stopped here', 'Six years a capital']}
