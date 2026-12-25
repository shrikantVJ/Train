"""16345 Netravati Express, Mumbai LTT to Thiruvananthapuram along the west coast (timetable outside the monsoon)"""
from routes.r12627 import parse
NAME = 'Mumbai LTT - Thiruvananthapuram Netravati Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 700; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
ET = 'https://etrain.info/train/Netravati-Exp-16345/schedule'; TIMES = f'Times: {ET}, read 25 December 2026; the monsoon timetable (June to October) is slower'
T = parse('''LTT Mumbai LTT|0||11:40|1|1
TNA Thane|18|11:57|12:00|1|7
PNVL Panvel Junction|53|12:37|12:40|1|7
ROHA Roha|130|14:00|14:05|1|3
KHED Khed|268|15:25|15:27|1|1
CHI Chiplun|309|15:50|15:52|1|2
SGR Sangameshwar Road|369|16:50|16:52|1|1
RN Ratnagiri|415|17:45|17:50|1|1
RAJP Rajapur Road|504|18:50|18:52|1|1
KUDL Kudal|610|19:40|19:42|1|1
THVM Thivim|685|20:40|20:42|1|1
KRMI Karmali|710|21:30|21:32|1|1
MAO Madgaon Junction|750|22:32|22:42|1|1
CNO Canacona|795|23:18|23:20|1|1
KAWR Karwar|832|23:40|23:42|1|1
KT Kumta|909|00:40|00:42|2|1
MRDW Murdeshwar|965|01:10|01:12|2|1
BTJL Bhatkal|985|01:30|01:32|2|1
BYNR Mookambika Road|1007|01:46|01:48|2|1
KUDA Kundapura|1054|02:20|02:22|2|1
UD Udupi|1099|03:00|03:02|2|1
SL Surathkal|1158|03:40|03:42|2|1
MAJN Mangaluru Junction|1180|04:20|04:25|2|1
KGQ Kasaragod|1227|05:03|05:05|2|1
KZE Kanhangad|1250|05:23|05:25|2|1
NLE Nileshwar|1260|05:35|05:36|2|1
CHV Charvattur|1265|05:39|05:40|2|2
PAY Payyanur|1280|05:54|05:55|2|2
KPQ Kannapuram|1299|06:09|06:10|2|2
CAN Kannur|1313|06:32|06:35|2|3
TLY Thalassery|1334|06:53|06:55|2|1
BDJ Vadakara|1356|07:18|07:20|2|1
CLT Kozhikode|1402|08:07|08:10|2|1
PGI Parappanangadi|1427|08:34|08:35|2|2
TIR Tirur|1443|08:48|08:50|2|3
KTU Kuttippuram|1458|09:09|09:10|2|2
SRR Shoranur Junction|1488|10:15|10:20|2|4
TCR Thrissur|1521|10:57|11:00|2|1
DINR Divine Nagar|1554|11:31|11:32|2|1
AWY Aluva|1576|11:50|11:52|2|1
ERS Ernakulam Junction|1595|12:20|12:25|2|3
SRTL Cherthala|1628|12:59|13:00|2|1
ALLP Alappuzha|1652|13:48|13:51|2|1
AMPA Ambalappuzha|1664|14:02|14:03|2|1
HAD Haripad|1682|14:19|14:20|2|1
KYJ Kayamkulam Junction|1695|14:38|14:40|2|1
KPY Karunagappally|1709|15:00|15:01|2|2
QLN Kollam Junction|1736|16:02|16:05|2|1
VAK Varkala Sivagiri|1759|16:39|16:40|2|2
TVC Thiruvananthapuram Central|1800|18:10||2|3''')
NOTES = {c: 'Platform not printed by the source; platform 1 assumed.' for c in ('SGR', 'RAJP', 'NLE', 'DINR', 'AWY')}; NOTES['MAO'] = 'Kilometres between Roha and Thokur are the published fare distances, about 40% more than the rails.'
VIA = [t[0] for t in T]; GRADE = [('ROHA', 'TOK', 140)]; RELIEF = [('LTT', 'TNA', .2), ('TNA', 'ROHA', .1), ('ROHA', 'TOK', .02), ('TOK', 'SRR', .05), ('SRR', 'TCR', .1), ('TCR', 'TVC', .02)]
COACHES = 'ENG EOG GS1 GS2 S1-S7 PC S8 B1-B4 M1 A1 A2 GS3 GS4 SLR1 HCP'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-5'
COACH_NOTE = 'Order from etrain.info (engine, power car, two general, S1 to S7, pantry, S8, B1 to B4, M1, A1, A2, two general, guard and luggage, parcel van). Wikipedia: LHB coaches since 26 September 2019, a WAP-5 all the way; a WAP-7 is drawn as stand-in. The order on a given day can change.'
COACH_SRC = [ET, 'https://en.wikipedia.org/wiki/Netravati_Express']
BIO = [('LTT', -1, 'mumbai_urban'), ('NIIJ', -1, 'konkan'), ('NVRD', -1, 'urban'), ('SMNE', -1, 'konkan'), ('KFD', 2, 'ghats'), ('KHED', -4, 'konkan'), ('KMAH', -2, 'ghats'), ('AVRD', 0, 'konkan'), ('SGR', 3, 'ghats'), ('BOKE', -1, 'konkan'), ('NIV', 0, 'ghats'), ('RAJP', 4, 'konkan'), ('MADR', 3, 'kerala'), ('BLLI', 3, 'ghats'), ('CNO', -2, 'konkan'), ('KAWR', 2, 'ghats'), ('ANKL', -3, 'konkan'), ('BYNR', 4, 'kerala')]
BORROW = [('22102', set(), [('LTT', 'DIVA')])]
BORROW_FACTS = {'22102': ['Parsik tunnel']}
DROP = ('KLMG', 'PUPR', 'BPZA', 'ERSC'); TIGHT = [('PRND', 'IRP', 280, 3)]
