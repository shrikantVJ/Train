"""12625 Kerala Express, Thiruvananthapuram to New Delhi by Kottayam, Coimbatore, Tirupati and Vijayawada"""
from routes.parts import sheet
NAME = 'Thiruvananthapuram - New Delhi Kerala Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12625 (24 December 2026); https://etrain.info/train/12625/schedule lists the same halts, start and end'
T, NOTES = sheet('''TVC|0||12:15|1|3
VAK|41|12:51|12:52|1|1
QLN|65|13:15|13:18|1|2
KYJ|106|13:51|13:53|1|2
MVLK|114|14:02|14:03|1|2
CNGR|126|14:15|14:17|1|3
TRVL|135|14:26|14:27|1|2
CGY|143|14:35|14:36|1|2
KTYM|161|14:55|15:00|1|1
VARD|186|15:23|15:24|1|3
ERN|223|16:05|16:10|1|1
AWY|240|16:30|16:32|1|3
TCR|295|17:27|17:30|1|2
OTP|340|18:44|18:45|1|1
PGT|372|19:12|19:15|1|4
CBE|426|20:50|20:55|1|3
TUP|476|21:40|21:45|1|2
ED|527|22:30|22:40|1|1
SA|589|23:30|23:35|1|5
JTJ|709|01:30|01:35|2|2
KPD|793|02:50|02:55|2|5
CTO|826|03:28|03:30|2|1
TPTY|897|04:45|04:50|2|1
RU|907|05:10|05:20|2|2
GDR|990|06:40|06:42|2|4
NLR|1029|07:13|07:15|2|2
BZA|1283|10:45|10:55|2|8
WL|1490|13:40|13:45|2|2
RDM|1591|15:14|15:15|2|1
SKZR|1663|17:14|17:15|2|1
BPQ|1733|18:10|18:15|2|5
CD|1747|18:30|18:32|2|2
SEGM|1868|20:03|20:05|2|3
NGP|1944|21:10|21:15|2|1
ET|2241|02:05|02:10|3|3
BPL|2339|03:45|03:55|3|2
BINA|2478|05:40|05:45|3|4
VGLJ|2630|07:25|07:30|3|4
GWL|2727|08:40|08:42|3|2
AGC|2846|10:10|10:15|3|3
MTJ|2900|10:50|10:52|3|3
FDB|3012|12:30|12:32|3|2
NZM|3033|12:50|12:52|3|2
NDLS|3040|13:30||3|7''', 'QLN 1, VARD 1, JTJ 4, KPD 3, GDR 1, BZA 7, WL 3, BPQ 4, BINA 3, VGLJ 5, AGC 2, MTJ 2, NZM 3, NDLS 4', 'etrain', ())
PARTS = [('16345', 'TVC', 'KYJ'), ('gap', 'KYJ', 'ERN', 'kerala'), ('gap', 'ERN', 'AWY', 'kerala'), ('16345', 'AWY', 'VTK'), ('gap', 'VTK', 'JTJ', 'tn_dry_plain'), ('12007', 'JTJ', 'KPD'), ('gap', 'KPD', 'GDR', 'rayalaseema'), ('12621', 'GDR', 'NDLS')]
COACHES = 'ENG GRD HCP GN S1-S6 PC M1 B1-B6 A1 A2 GN GN PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Royapuram or Erode shed'
COACH_NOTE = 'Order from etrain.info (engine, guard, parcel van, general, S1 to S6, pantry, M1, B1 to B6, A1, A2, two general, power car); ixigo has M1, M2 and B1 to B4. Wikipedia: LHB coaches since 4 November 2018, WAP-7. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12625', 'https://etrain.info/train/12625/schedule', 'https://en.wikipedia.org/wiki/Kerala_Express']
GAPVIA = ('CBF', 'PLMD', 'SHI', 'IGU', 'CNGR', 'KTYM', 'VARD', 'TRTR', 'ERN', 'OTP', 'PGT', 'WRA', 'PTJ', 'CBE', 'TUP', 'ED', 'SA', 'BQI', 'CTO', 'PAK', 'TPTY', 'RU', 'KHT')
BIO = [('TVC', -1, 'kerala'), ('KJKD', 0, 'ghats'), ('MDKI', -2, 'tn_dry_plain'), ('CV', -4, 'tn_delta_paddy'), ('ANU', 3, 'tn_dry_plain'), ('KPPR', 0, 'raichur_boulder'), ('MAP', 0, 'tn_dry_plain'), ('KPD', 3, 'raichur_boulder'), ('CGI', -4, 'seshachalam'), ('TPTY', -2, 'rayalaseema'), ('KHT', 0, 'tn_coast_plain')]
GRADE = [('SA', 'BQI', 95), ('CTO', 'CGI', 95)]; RELIEF = [('KYJ', 'ERN', .05), ('VTK', 'PGT', .1), ('PGT', 'CBE', .15), ('CBE', 'SA', .2), ('SA', 'JTJ', .15), ('KPD', 'RU', .15), ('RU', 'GDR', .15)]
FACTS = [(('KZK',), 'Forty-odd stops to Delhi', 'The Kerala Express grew out of the KK Express of 1977. Only the Vivek Express runs farther every day.', 'https://en.wikipedia.org/wiki/Kerala_Express')]
