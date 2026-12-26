"""12809 Howrah Mail, Mumbai CSMT to Howrah by Nagpur"""
from routes.parts import sheet
NAME = 'Mumbai CSMT - Howrah Mail (via Nagpur)'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12809 and https://etrain.info/train/12809/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''CSMT|0||21:10|1|18
DR|9|21:22|21:25|1|10
TNA|34|21:43|21:45|1|5
KYN|54|22:07|22:10|1|4
KSRA|121|23:12|23:15|1|1
IGP|137|23:42|23:47|1|1
DVL|182|00:19|00:20|2|1
NK|188|00:27|00:30|2|2
MMR|261|01:27|01:30|2|2
CSN|328|02:20|02:22|2|2
JL|420|03:20|03:22|2|3
BSL|445|04:05|04:10|2|6
MKU|495|04:50|04:52|2|2
NN|523|05:15|05:17|2|2
JM|535|05:29|05:30|2|2
SEG|547|05:40|05:42|2|2
AK|584|06:20|06:25|2|2
MZR|622|06:53|06:55|2|2
BD|663|08:05|08:10|2|2
DMN|709|08:43|08:45|2|2
PLO|729|09:04|09:05|2|2
WR|758|09:28|09:30|2|1
NGP|837|11:15|11:20|2|3
BRD|899|12:08|12:10|2|2
TMR|917|12:28|12:30|2|2
G|967|13:10|13:15|2|4
DGG|1040|14:18|14:20|2|3
RJN|1072|14:43|14:45|2|1
DURG|1102|15:25|15:30|2|3
R|1139|16:05|16:15|2|5
BYT|1203|17:10|17:12|2|4
BSP|1250|18:10|18:25|2|1
CPH|1303|19:13|19:15|2|1
SKT|1333|19:35|19:37|2|1
KHS|1348|19:53|19:55|2|2
RIG|1382|20:25|20:30|2|1
BPH|1433|21:05|21:07|2|3
BRJN|1442|21:18|21:20|2|3
JSG|1454|21:50|21:55|2|2
ROU|1555|23:10|23:18|2|5
CKP|1656|00:48|00:55|3|3
TATA|1719|01:45|01:50|3|4
KGP|1853|03:50|03:55|3|6
SRC|1961|05:20|05:22|3|4
HWH|1968|06:45||3|24''', 'CSMT 15, DR 11, BSL 7, PLO 1, G 3, DGG 2, ROU 4, CKP 2, TATA 5, HWH 17', 'etrain', ())
PARTS = [('12859', 'CSTM', 'HWH')]
COACHES = 'ENG PWR H1 A2 A1 B6-B1 M3-M1 PC S5-S1 GN GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the pages read'
COACH_NOTE = 'Order from etrain.info (engine, power car, H1, A2, A1, B6 to B1, M3 to M1, pantry, S5 to S1, two general, guard); ixigo lists six sleepers and four B coaches. LHB coaches in red and grey are our estimate. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12809', 'https://etrain.info/train/12809/schedule']

