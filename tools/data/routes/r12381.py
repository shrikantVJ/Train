"""12381 Poorva Express, Howrah to New Delhi by Gaya and Varanasi"""
from routes.parts import sheet
NAME = 'Howrah - New Delhi Poorva Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 25; DAYS_TEXT = 'Sun, Wed, Thu'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12381/schedule, read 25 December 2026'
T, NOTES = sheet('''HWH|0||08:15|1|9
BWN|95|09:07|09:09|1|1
DGR|158|10:01|10:03|1|3
ASN|200|10:33|10:38|1|4
DHN|259|11:55|12:00|1|3
PNME|306|12:34|12:36|1|3
KQR|382|13:19|13:21|1|4
GAYA|458|14:40|14:45|1|1
RFJ|495|15:14|15:16|1|2
AUBR|526|15:36|15:38|1|2
DOS|543|15:52|15:54|1|2
SSM|561|16:08|16:10|1|2
BBU|608|16:36|16:38|1|2
DDU|661|17:50|17:55|1|7
BSB|678|18:45|18:55|1|5
JNH|753|19:58|20:00|1|1
PRYJ|812|21:30|21:35|1|7
CNB|1007|00:02|00:07|2|2
ETW|1146|01:29|01:31|2|2
TDL|1238|02:48|02:50|2|4
ALJN|1316|03:38|03:40|2|4
NDLS|1448|06:05||2|5''', '', 'etrain', ())
PARTS = [('12301', 'HWH', 'MGS'), ('gap', 'MGS', 'ALD', 'gangetic'), ('12301', 'ALD', 'NDLS')]
COACHES = 'ENG GRD GN GN S1-S9 PC HA1 A1 A2 B1-B5 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Howrah shed'
COACH_NOTE = 'Order from etrain.info. Wikipedia: LHB coaches since April 2013, WAP-7, WAP-5 or WAP-4 of Howrah shed. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12381/schedule', 'https://en.wikipedia.org/wiki/Poorva_Express']
GAPWAY = {('MGS', 'ALD'): ['MGS', 'VYN', 'KEI', 'BSB', 'LOT', 'CHH', 'SWPR', 'KEH', 'PRF', 'BOY', 'MOF', 'SAW', 'SQN', 'JNH', 'BYHA', 'URPR', 'PLP', 'SYC', 'THW', 'PFM', 'PRG', 'ALD']}
GAPVIA = ('KEI', 'BOY', 'JNH', 'PLP', 'PFM', 'PRG')
FACTS = [(('BEQ',), 'Poorva Express', 'It began on 2 October 1956 as the successor of the Deluxe Express. LHB coaches came in April 2013.', 'https://en.wikipedia.org/wiki/Poorva_Express')]
