"""12138 Punjab Mail, Firozpur to Mumbai CSMT, the way back of 12137"""
from routes.parts import sheet
NAME = 'Firozpur Cantt - Mumbai CSMT Punjab Mail'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12138 and https://etrain.info/train/12138/schedule, read 25 December 2026; they differ by 2 minutes at Faridabad, where ixigo is used'
T, NOTES = sheet('''FZR|0||21:50|1|1
FDK|33|22:26|22:28|1|1
KKP|45|22:44|22:46|1|1
GJUT|61|23:01|23:03|1|2
GNA|76|23:15|23:17|1|1
BTI|88|23:45|23:55|1|4
MAUR|122|00:19|00:21|2|1
MSZ|141|00:35|00:37|2|2
BLZ|157|00:50|00:52|2|1
BRZ|172|01:04|01:06|2|1
JHL|186|01:24|01:26|2|2
TUN|198|01:37|01:39|2|2
NRW|224|01:58|02:00|2|2
JIND|258|02:30|02:32|2|1
ROK|315|03:15|03:17|2|1
BGZ|355|03:45|03:47|2|2
SSB|375|04:18|04:20|2|4
DKZ|382|04:32|04:34|2|1
NDLS|386|04:55|05:10|2|3
FDB|414|05:42|05:44|2|3
KSV|486|06:28|06:30|2|4
MTJ|527|07:23|07:28|2|1
RKM|577|07:50|07:52|2|2
AGC|580|08:10|08:15|2|1
DHO|633|09:15|09:17|2|4
MRA|660|09:51|09:53|2|1
GWL|699|10:19|10:21|2|1
DBA|741|10:56|10:58|2|2
DAA|771|11:20|11:22|2|2
VGLJ|796|12:15|12:23|2|3
BAB|821|12:46|12:48|2|1
LAR|886|13:25|13:27|2|2
BINA|949|14:35|14:40|2|3
BAQ|994|15:12|15:14|2|3
BHS|1034|15:38|15:40|2|3
BPL|1087|16:35|16:40|2|1
RKMP|1093|16:53|16:55|2|4
NDPM|1161|17:58|18:00|2|2
ET|1179|18:35|18:45|2|2
BPF|1212|19:08|19:10|2|1
HD|1254|19:36|19:38|2|3
KKN|1286|19:58|20:00|2|2
KNW|1362|21:37|21:40|2|5
BAU|1431|22:28|22:30|2|1
BSL|1485|23:25|23:30|2|4
JL|1510|00:01|00:03|3|2
CSN|1602|01:00|01:02|3|3
MMR|1669|01:55|02:00|3|3
NK|1743|03:00|03:05|3|3
KYN|1876|06:12|06:15|3|6
DR|1921|07:02|07:05|3|12
CSMT|1930|07:35||3|17''', 'FDK 2, GJUT 1, SSB 1, DKZ 2, KSV 2, DHO 2, DBA 1, LAR 1, BINA 2, BAQ 2, BHS 2, KKN 1, KNW 1, BSL 3, KYN 5, DR 6, CSMT 16', 'etrain', ())
PARTS = [('12137', 'FZR', 'CSTM')]
COACHES = 'ENG PWR GN HA1 A1 A2 B1-B6 PC S1-S6 GN GN RMS'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Ajni shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, general, HA1, A1, A2, B1 to B6, pantry, S1 to S6, two general, mail van), the mirror image of 12137; ixigo shows the same coaches the other way round. Wikipedia: LHB coaches, WAP-7 of Ajni, a mail van. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12138', 'https://etrain.info/train/12138/schedule', 'https://en.wikipedia.org/wiki/Punjab_Mail']
SAME = ('12137',)
