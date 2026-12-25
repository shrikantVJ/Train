"""10103 Mandovi Express, Mumbai CSMT to Madgaon on the Konkan Railway (timetable outside the monsoon)"""
from routes.r12627 import parse
NAME = 'Mumbai CSMT - Madgaon Mandovi Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 700; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
IX, ET = 'https://www.ixigo.com/trains/10103', 'https://etrain.info/train/Mandovi-Express-10103/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026; the monsoon timetable (June to October) is slower'
T = parse('''CSTM Mumbai CSMT|0||07:10|1|16
DR Dadar|9|07:22|07:25|1|11
TNA Thane|34|07:51|07:55|1|5
PNVL Panvel Junction|69|08:25|08:30|1|7
MNI Mangaon|188|10:14|10:16|1|2
KHED Khed|284|11:18|11:20|1|2
CHI Chiplun|325|11:46|11:48|1|1
SGR Sangameshwar Road|384|12:22|12:24|1|1
RN Ratnagiri|431|13:30|13:35|1|1
ADVI Adavali|475|14:03|14:05|1|1
RAJP Rajapur Road|520|14:40|14:42|1|1
VBW Vaibhavwadi Road|543|14:56|14:58|1|1
KKW Kankavali|587|15:30|15:32|1|1
SNDD Sindhudurg|612|15:50|15:52|1|2
KUDL Kudal|626|16:04|16:06|1|1
SWV Sawantwadi Road|655|16:28|16:30|1|1
PERN Pernem|686|17:15|17:17|1|1
THVM Thivim|701|17:30|17:32|1|2
KRMI Karmali|725|17:54|17:56|1|1
MAO Madgaon Junction|765|19:30||1|3''')
NOTES = {'CSTM': 'Station code today is CSMT; the open data uses the older CSTM, kept here so both match. ixigo lists platform 13.', 'MNI': 'Kilometres south of Roha are the published fare distances, about 40% more than the rails.', 'MAO': 'The table allows long recovery time before Madgaon.'}
VIA = ['CSTM', 'DR', 'TNA', 'PNVL', 'APTA', 'ROHA', 'MNI', 'KHED', 'CHI', 'SGR', 'RN', 'ADVI', 'RAJP', 'VBW', 'KKW', 'SNDD', 'KUDL', 'SWV', 'PERN', 'THVM', 'KRMI', 'MAO']
GRADE = [('ROHA', 'MAO', 140)]; RELIEF = [('CSTM', 'TNA', .2), ('TNA', 'ROHA', .1), ('ROHA', 'MAO', .02)]
COACHES = 'ENG SLR1 GS1 M2 M1 B4-B1 A1 HA1 PC S7-S1 GS2 GS3 EOG'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Kalyan, WAP-4 or WAG-5 of Bhusaval'
COACH_NOTE = 'Order from etrain.info (engine, guard and luggage, general, M2, M1, B4 to B1, A1, HA1, pantry, S7 to S1, two general, power car); ixigo has the same order with one more M coach. Wikipedia: LHB coaches. The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Mandovi_Express']
BIO = [('CSTM', -1, 'mumbai_urban'), ('NIIJ', -1, 'konkan'), ('NVRD', -1, 'urban'), ('SMNE', -1, 'konkan'), ('KFD', 2, 'ghats'), ('KHED', -4, 'konkan'), ('KMAH', -2, 'ghats'), ('AVRD', 0, 'konkan'), ('SGR', 3, 'ghats'), ('BOKE', -1, 'konkan'), ('NIV', 0, 'ghats'), ('RAJP', 4, 'konkan'), ('MADR', 3, 'kerala')]
BORROW = [('22102', set(), [('TNA', 'DIVA')])]
BORROW_FACTS = {'22102': ['Parsik tunnel']}
DROP = ('KLMG',)
