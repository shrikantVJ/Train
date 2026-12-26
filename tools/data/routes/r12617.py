"""12617 Mangala Lakshadweep Express, Ernakulam to Hazrat Nizamuddin by the Konkan coast, the Thal Ghat and Bhopal (timetable outside the monsoon)"""
from routes.parts import sheet
NAME = 'Ernakulam - Hazrat Nizamuddin Mangala Lakshadweep Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12617, read 25 December 2026'
T, NOTES = sheet('''ERS|0||13:25|1|4
AWY|20|13:45|13:47|1|3
TCR|75|14:34|14:37|1|2
SRR|107|15:20|15:25|1|6
PTB|119|15:39|15:40|1|1
KTU|137|15:59|16:00|1|1
TIR|152|16:24|16:25|1|1
PGI|168|16:39|16:40|1|1
FK|184|16:59|17:00|1|2
CLT|193|17:12|17:15|1|4
QLD|218|17:34|17:35|1|1
BDJ|240|17:53|17:55|1|2
TLY|262|18:13|18:15|1|1
CAN|283|18:39|18:42|1|1
PAZ|304|19:03|19:05|1|1
PAY|316|19:19|19:20|1|1
NLE|336|19:39|19:40|1|1
KZE|345|19:49|19:50|1|2
KGQ|368|20:09|20:10|1|2
MAJN|415|21:25|21:30|1|1
UD|497|23:04|23:06|1|1
KUDA|546|23:34|23:36|1|1
BTJL|610|00:12|00:14|2|1
KT|691|00:54|00:56|2|1
KAWR|764|01:36|01:38|2|1
MAO|846|03:00|03:10|2|1
THVM|910|04:00|04:02|2|1
KKW|1024|05:20|05:22|2|1
RN|1180|07:40|07:45|2|2
CHI|1286|09:02|09:04|2|1
KHED|1332|09:34|09:36|2|1
PNVL|1543|12:27|12:30|2|5
KYN|1579|13:27|13:30|2|4
NK|1713|16:35|16:40|2|2
MMR|1786|17:33|17:35|2|2
BSL|1970|19:50|19:55|2|5
BAU|2025|20:43|20:45|2|2
KNW|2093|22:17|22:20|2|4
ET|2277|00:55|01:05|3|1
BPL|2375|02:50|02:55|3|2
BINA|2514|04:45|04:50|3|4
VGLJ|2666|06:30|06:38|3|4
GWL|2763|07:50|07:52|3|2
MRA|2802|08:21|08:23|3|2
AGC|2882|09:55|10:00|3|3
MTJ|2936|10:33|10:38|3|2
FDB|3048|12:50|12:52|3|1
NZM|3069|13:35||3|8''', '', 'etrain', ())
PARTS = [('16345', 'ERS', 'DTVL'), ('gap', 'DTVL', 'KYN', 'urban'), ('12137', 'KYN', 'NZM')]
COACHES = 'ENG GN GN S7-S2 PC S1 B4-B1 M2 M1 A2 A1 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, two general, S7 to S2, pantry, S1, B4 to B1, M2, M1, A2, A1, two general). LHB coaches in red and grey are our estimate. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12617']
DROP = ('DIVA', 'DWJN'); GAPVIA = ('KOPR', 'DI')
NOTES['MAO'] = 'Kilometres between Thokur and Roha are the published fare distances, about 40% more than the rails.'
