"""12302 New Delhi to Howrah Rajdhani, the way back of 12301"""
from routes.parts import sheet
NAME = 'New Delhi - Howrah Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 95; DAYS_TEXT = 'every day but Friday'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12302/schedule and https://www.ixigo.com/trains/12302, read 25 December 2026; they differ by 2 to 5 minutes at Kanpur and Pt Deen Dayal Upadhyaya, where etrain is used'
T, NOTES = sheet('''NDLS|0||16:50|1|15
CNB|441|21:32|21:37|1|5
PRYJ|636|23:41|23:43|1|4
DDU|788|01:35|01:45|2|1
GAYA|991|03:57|04:00|2|2
PNME|1143|05:43|05:45|2|2
DHN|1190|06:33|06:38|2|2
ASN|1249|07:18|07:20|2|5
HWH|1449|09:55||2|8''', 'NDLS 14, CNB 6, GAYA 3, DHN 1, HWH 9', 'ixigo', ())
PARTS = [('12301', 'NDLS', 'HWH')]
COACHES = 'ENG HCP PWR A6-A1 H2 H1 PC B10-B1 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Howrah shed'
COACH_NOTE = 'Order from etrain.info (engine, parcel van, power car, A6 to A1, H2, H1, pantry, B10 to B1, power car); ixigo has the same order with B11. Wikipedia: LHB coaches, WAP-7 of Howrah. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12302/schedule', 'https://www.ixigo.com/trains/12302', 'https://en.wikipedia.org/wiki/Howrah%E2%80%93New_Delhi_Rajdhani_Express_(via_Gaya)']
SAME = ('12301',)
