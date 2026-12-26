"""15960 Kamrup Express, Dibrugarh to Howrah by Rangiya, Azimganj and Nabadwip"""
from routes.parts import sheet
NAME = 'Dibrugarh - Howrah Kamrup Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 110; DAYS_TEXT = 'Mon, Tue, Wed, Fri, Sat'; VMAX = 110
TIMES = 'Times: https://etrain.info/train/15960/schedule, read 25 December 2026'
T, NOTES = sheet('''DBRG|0||20:00|1|1
NTSK|42|20:45|20:55|1|1
DJG|58|21:17|21:19|1|1
NHK|67|21:31|21:33|1|1
NAM|79|21:45|21:47|1|1
BOJ|111|22:13|22:15|1|1
SLGR|145|22:45|22:47|1|1
AGI|171|23:10|23:12|1|1
MXN|199|00:15|00:25|2|1
FKG|237|02:01|02:03|2|1
BXP|261|02:28|02:30|2|1
SZR|271|02:41|02:43|2|2
DMV|307|03:22|03:32|2|1
DPU|344|04:08|04:10|2|1
LMG|376|04:50|05:00|2|2
LKA|406|05:37|05:39|2|1
HJI|421|05:53|05:55|2|1
CPK|465|06:27|06:29|2|1
GHY|557|08:15|08:30|2|1
KYQ|563|08:45|08:50|2|1
RNY|604|09:35|09:40|2|1
NLV|621|10:00|10:02|2|1
TIHU|638|10:13|10:15|2|1
PBL|648|10:23|10:25|2|1
BPRD|669|10:40|10:45|2|1
SBE|677|10:55|10:57|2|1
BNGN|711|11:30|11:32|2|1
NBQ|713|12:15|12:25|2|1
KOJ|741|12:58|13:00|2|1
FKM|751|13:10|13:12|2|1
GOGH|774|13:33|13:35|2|
KAMG|800|13:53|13:55|2|1
NOQ|820|14:15|14:20|2|2
NCB|839|14:40|14:45|2|1
FLK|877|15:18|15:20|2|1
DQG|899|15:45|15:50|2|2
NMX|920|16:03|16:05|2|1
JPE|931|16:20|16:22|2|1
NJP|965|17:15|17:25|2|3
AUB|1021|18:07|18:09|2|2
KNE|1052|18:40|18:45|2|2
BOE|1109|19:30|19:32|2|
HCR|1142|20:18|20:20|2|1
SM|1163|20:40|20:42|2|
MLDT|1197|21:50|22:00|2|3
NFK|1232|22:32|22:37|2|1
DGLE|1247|22:56|22:58|2|1
NILE|1257|23:08|23:10|2|2
JRLE|1277|23:27|23:29|2|2
AZ|1312|00:15|00:20|3|3
KGLE|1326|00:33|00:35|3|1
SALE|1368|01:01|01:03|3|1
KWAE|1385|01:23|01:28|3|2
NDAE|1424|01:56|02:01|3|2
ABKA|1447|02:18|02:20|3|1
BDC|1489|03:05|03:10|3|3
HWH|1529|04:40||3|9''', '', 'etrain', ())
PARTS = [('15959', 'DBRG', 'HWH')]
COACHES = 'ENG GRD GN GN S1-S7 PC A1 A2 B1-B6 GN GN SLR'; LOCO = 'WAP-7'; LOCO_REAL = 'WDP-4D of Siliguri shed to Guwahati, WAP-7 of Howrah shed beyond'
COACH_NOTE = 'Order from etrain.info. Wikipedia: LHB coaches; a WDP-4D diesel of Siliguri to Guwahati and a WAP-7 of Howrah beyond, drawn as one electric engine all the way. The red and grey paint is our estimate. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/15960/schedule', 'https://en.wikipedia.org/wiki/Kamrup_Express']

