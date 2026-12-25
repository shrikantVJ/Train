"""12859 Gitanjali Express, Mumbai CSMT to Howrah by Nagpur, Bilaspur and Tatanagar"""
from routes.r12627 import parse
NAME = 'Mumbai CSMT - Howrah Gitanjali Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/12859', 'https://etrain.info/train/Gitanjali-Exp-12859/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''CSTM Mumbai CSMT|0||06:00|1|17
DR Dadar|9|06:12|06:15|1|10
KYN Kalyan Junction|54|06:52|06:55|1|4
IGP Igatpuri|137|08:42|08:47|1|2
NK Nashik Road|188|09:25|09:30|1|2
JL Jalgaon Junction|420|11:58|12:00|1|3
BSL Bhusaval Junction|445|12:35|12:40|1|7
MKU Malkapur|495|13:24|13:25|1|2
SEG Shegaon|547|14:03|14:05|1|2
AK Akola Junction|584|14:30|14:35|1|2
BD Badnera Junction|663|15:57|16:00|1|2
WR Wardha Junction|758|17:13|17:15|1|1
NGP Nagpur Junction|837|18:55|19:00|1|6
BRD Bhandara Road|899|19:46|19:48|1|2
G Gondia Junction|967|20:38|20:40|1|4
RJN Raj Nandgaon|1072|22:03|22:05|1|1
DURG Durg Junction|1102|22:50|22:55|1|4
R Raipur Junction|1139|23:30|23:35|1|3
BSP Bilaspur Junction|1250|01:25|01:35|2|1
RIG Raigarh|1382|03:05|03:07|2|1
JSG Jharsuguda Junction|1454|04:28|04:30|2|2
ROU Rourkela Junction|1555|05:47|05:55|2|4
CKP Chakradharpur|1656|07:18|07:20|2|2
TATA Tatanagar Junction|1719|08:13|08:20|2|5
GTS Ghatsila|1755|09:44|09:45|2|3
KGP Kharagpur Junction|1853|10:18|10:23|2|8
SRC Santragachi Junction|1961|11:48|11:50|2|6
HWH Howrah Junction|1968|13:50||2|22''')
NOTES = {'CSTM': 'Station code today is CSMT; the open data uses the older CSTM, kept here so both match. etrain lists platform 18.', 'NGP': 'etrain lists platform 1.', 'HWH': 'etrain lists platform 18.'}
DROP = ('LTT', 'THS', 'OMB', 'TGR3', 'TGR2', 'PI', 'BSCN', 'GCAB', 'CCAB', 'HCAB', 'DCAB', 'CABN', 'SZB', 'WRC', 'LATI', 'JSRY', 'KCAB', 'ACAB', 'PKEO', 'KIG', 'HWHG', 'HJN')
VIA = ['CSTM', 'DR', 'CLA', 'TNA', 'KYN', 'ASO', 'KSRA', 'IGP', 'NK', 'NR', 'LS', 'MMR', 'CSN', 'PC', 'JL', 'BSL', 'MKU', 'SEG', 'AK', 'MZR', 'BD', 'PLO', 'WR', 'SEGM', 'BTBR', 'NGP', 'KP', 'BRD', 'TMR', 'G', 'DKS', 'DGG', 'RJN', 'DURG', 'R', 'BYT', 'BSP', 'CPH', 'KHS', 'RIG', 'IB', 'JSG', 'BMB', 'GP', 'ROU', 'MOU', 'MXW', 'CKP', 'SINI', 'TATA', 'RHE', 'GTS', 'CKU', 'JGM', 'KGP', 'PKU', 'MCA', 'SRC', 'HWH']
TIGHT = [('KSRA', 'IGP', 230, 3)]; GRADE = [('KSRA', 'IGP', 37), ('ASO', 'KSRA', 95), ('AGN', 'DGG', 95), ('MOU', 'GOL', 95)]
RELIEF = [('CSTM', 'ASO', .2), ('ASO', 'KSRA', .1), ('KSRA', 'IGP', 0), ('IGP', 'NK', .2), ('NK', 'MMR', .3), ('MMR', 'BSL', .15), ('BSL', 'AGN', .25), ('AGN', 'DGG', .05), ('DGG', 'ROU', .3), ('ROU', 'SINI', .05), ('SINI', 'HWH', .3)]
COACHES = 'ENG SLR1 GN1 GN2 S7-S1 PC B4-B1 M2 M1 A2 A1 GN3 GN4 GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Santragachi, Ajni or Kalyan shed'
COACH_NOTE = 'Order from etrain.info (engine, SLR, two general, S7 to S1, pantry, B4 to B1, M2, M1, A2, A1, two general, guard). ixigo shows the same coaches the other way round. Wikipedia: LHB coaches, WAP-7. The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Gitanjali_Express']
BIO = [('CSTM', -1, 'mumbai_urban'), ('TLA', 1, 'konkan'), ('KSRA', -1, 'ghats'), ('IGP', 2, 'konkan'), ('AV', 0, 'deccan_plateau'), ('NK', 6, 'bhima_sugarcane'), ('LS', 3, 'deccan_plateau'), ('CSN', 0, 'black_cotton'), ('MWD', 0, 'bhima_sugarcane'), ('BDWD', -3, 'black_cotton'), ('TGP', 0, 'malwa'), ('KP', 0, 'odisha_coast'), ('SKS', -3, 'seshachalam'), ('DKS', -2, 'ghats'), ('DGG', 3, 'odisha_coast'), ('KRL', 0, 'seshachalam'), ('BPH', 0, 'odisha_coast'), ('MOU', -4, 'seshachalam'), ('PST', -4, 'ghats'), ('GOL', 3, 'seshachalam'), ('SWR', 0, 'odisha_coast'), ('HWH', -9, 'urban')]
BORROW = [('22102', set(), [('TNA', 'KYN')])]
BORROW_FACTS = {'22102': ['Parsik tunnel', 'Kalyan']}
