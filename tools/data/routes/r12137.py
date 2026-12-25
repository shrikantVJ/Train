"""12137 Punjab Mail, Mumbai CSMT to Firozpur by the Thal Ghat, Bhopal and Delhi"""
from routes.r12627 import parse
NAME = 'Mumbai CSMT - Firozpur Cantt Punjab Mail'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 700; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
IX, ET = 'https://ixigo.com/trains/12137', 'https://etrain.info/train/Punjab-Mail-12137/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''CSTM Mumbai CSMT|0||19:35|1|17
DR Dadar|9|19:47|19:50|1|5
KYN Kalyan Junction|54|20:32|20:35|1|4
KSRA Kasara|121|21:42|21:45|1|3
NK Nashik Road|188|22:55|23:00|1|2
MMR Manmad Junction|261|00:07|00:10|2|2
CSN Chalisgaon Junction|328|00:53|00:55|2|1
JL Jalgaon Junction|420|02:03|02:05|2|3
BSL Bhusaval Junction|445|02:40|02:45|2|6
BAU Burhanpur|499|03:28|03:30|2|2
KNW Khandwa Junction|568|04:52|04:55|2|2
KKN Khirkiya|644|05:40|05:42|2|2
HD Harda|676|06:01|06:03|2|2
BPF Banapura|718|06:31|06:33|2|2
ET Itarsi Junction|752|07:30|07:40|2|1
HBD Narmadapuram|769|07:58|08:00|2|1
HBJ Rani Kamlapati|844|09:28|09:30|2|1
BPL Bhopal Junction|850|09:45|09:50|2|2
BHS Vidisha|903|10:25|10:27|2|1
BAQ Ganj Basoda|943|10:51|10:53|2|2
BINA Bina Junction|988|12:00|12:05|2|2
LAR Lalitpur Junction|1051|12:50|12:52|2|3
BAB Babina|1115|13:35|13:37|2|2
JHS V Lakshmibai Jhansi Junction|1141|14:15|14:23|2|5
DAA Datia|1165|14:44|14:46|2|1
DBA Dabra|1196|15:07|15:09|2|2
GWL Gwalior Junction|1238|15:40|15:42|2|2
MRA Morena|1276|16:15|16:17|2|2
DHO Dhaulpur Junction|1304|17:20|17:22|2|1
AGC Agra Cantt|1356|18:00|18:05|2|2
RKM Raja Ki Mandi|1360|18:13|18:15|2|1
MTJ Mathura Junction|1410|18:45|18:50|2|2
KSV Kosi Kalan|1451|19:16|19:18|2|1
FDB Faridabad|1523|20:35|20:37|2|2
NZM Hazrat Nizamuddin|1543|20:55|20:57|2|2
NDLS New Delhi|1551|21:25|21:40|2|3
DKZ Delhi Kishanganj|1555|21:54|21:56|2|1
SSB Shakurbasti|1562|22:08|22:10|2|2
BGZ Bahadurgarh|1582|22:26|22:28|2|1
ROK Rohtak Junction|1622|22:56|22:58|2|2
JIND Jind Junction|1679|23:44|23:46|2|2
NRW Narwana Junction|1713|00:11|00:13|3|3
TUN Tohana|1739|00:32|00:34|3|1
JHL Jakhal Junction|1751|00:53|00:55|3|1
BRZ Bareta|1765|01:06|01:08|3|1
BLZ Budhlada|1780|01:20|01:22|3|2
MSZ Mansa|1796|01:35|01:37|3|1
MAUR Maur|1815|01:51|01:53|3|1
BTI Bathinda Junction|1849|02:55|03:05|3|5
GNA Goneana Bhai Jagta|1861|03:17|03:19|3|1
GJUT Gangsar Jaitu|1875|03:32|03:34|3|1
KKP Kot Kapura Junction|1891|03:48|03:50|3|1
FDK Faridkot|1904|04:05|04:07|3|1
FZR Firozpur Cantt|1936|05:15||3|1''')
NOTES = {'CSTM': 'Station code today is CSMT; the open data uses the older CSTM, kept here so both match. ixigo lists platform 11.', 'DR': 'ixigo lists platform 10.', 'KSRA': 'Halt for bankers. ixigo lists platform 1.', 'HBD': 'Hoshangabad until lately; code now NDPM.', 'HBJ': 'Habibganj until 2021; code now RKMP.', 'JHS': 'Code now VGLJ. ixigo lists platform 4.'}
DROP = ('LTT',); VIA = [t[0] for t in T if t[0] not in ('NDLS',)]; VIA.insert(VIA.index('DKZ'), 'NDLS')
TIGHT = [('KSRA', 'IGP', 230, 3), ('BNI', 'BKA', 300, 4)]; GRADE = [('KSRA', 'IGP', 37), ('ASO', 'KSRA', 95), ('BNI', 'BKA', 75)]
RELIEF = [('CSTM', 'ASO', .2), ('ASO', 'KSRA', .1), ('KSRA', 'IGP', 0), ('IGP', 'NK', .2), ('NK', 'MMR', .3), ('MMR', 'BAU', .15), ('BAU', 'KNW', .1), ('KNW', 'HBD', .2), ('HBD', 'BKA', 0), ('BKA', 'NDLS', .3), ('NDLS', 'FZR', .4)]
COACHES = 'ENG RMS GS1 GS2 S6-S1 PC B6-B1 A2 A1 HA1 GS3 GS4 EOG'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Ajni shed'
COACH_NOTE = 'Order from etrain.info (engine, mail van, two general, S6 to S1, pantry, B6 to B1, A2, A1, HA1, two general, power car). ixigo shows the same coaches the other way round. Wikipedia: LHB coaches, WAP-7 of Ajni, a mail van. Which end leads on a given day can differ.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Punjab_Mail']
BIO = [('CSTM', -1, 'mumbai_urban'), ('TLA', 1, 'konkan'), ('KSRA', -1, 'ghats'), ('IGP', 2, 'konkan'), ('AV', 0, 'deccan_plateau'), ('NK', 6, 'bhima_sugarcane'), ('LS', 3, 'deccan_plateau'), ('CSN', 0, 'black_cotton'), ('MWD', 0, 'bhima_sugarcane'), ('BAU', 3, 'malwa'), ('BNI', 1.5, 'ghats'), ('BKA', 2, 'malwa'), ('BAO', -2, 'gangetic'), ('HET', -3, 'thar'), ('DHO', 2, 'gangetic'), ('FDB', -4, 'urban'), ('MQC', 0, 'gangetic')]
BORROW = [('22102', set(), [('TNA', 'KYN')]), ('12951', set(), [('MTJ', 'NDLS')])]
BORROW_FACTS = {'22102': ['Parsik tunnel', 'Kalyan'], '12951': ['Flames of the refinery', 'Gandhi was stopped here', 'Six years a capital', "Humayun's Tomb"]}
