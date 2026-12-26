"""12810 Howrah Mail, Howrah to Mumbai CSMT by Nagpur, the way back of 12809"""
from routes.parts import sheet
NAME = 'Howrah - Mumbai CSMT Mail (via Nagpur)'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12810 and https://etrain.info/train/12810/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''HWH|0||19:30|1|21
KGP|116|21:05|21:10|1|3
TATA|250|23:02|23:07|1|3
CKP|312|23:55|00:02|1|1
ROU|413|01:27|01:35|2|3
JSG|515|03:20|03:25|2|1
BRJN|526|03:43|03:45|2|1
BPH|536|03:54|03:56|2|2
RIG|587|04:30|04:35|2|3
KHS|621|05:00|05:02|2|1
SKT|637|05:13|05:15|2|3
CPH|667|05:38|05:40|2|2
BSP|719|06:50|07:05|2|3
BYT|765|07:43|07:45|2|3
R|829|08:40|08:45|2|1
DURG|866|09:35|09:40|2|2
RJN|897|10:01|10:03|2|2
DGG|928|10:28|10:30|2|2
G|1001|11:38|11:40|2|3
TMR|1051|12:14|12:16|2|3
BRD|1069|12:30|12:32|2|1
NGP|1131|13:55|14:00|2|3
SEGM|1208|14:59|15:00|2|4
WR|1210|15:04|15:06|2|2
PLO|1240|15:29|15:30|2|1
DMN|1260|15:42|15:43|2|1
BD|1305|17:22|17:25|2|1
MZR|1346|17:53|17:55|2|1
AK|1384|18:25|18:30|2|1
SEG|1421|18:58|19:00|2|1
JM|1434|19:09|19:10|2|1
NN|1446|19:20|19:22|2|1
MKU|1474|19:48|19:50|2|1
BSL|1524|20:40|20:45|2|4
JL|1549|21:10|21:12|2|2
CSN|1641|22:15|22:17|2|3
MMR|1708|23:18|23:20|2|3
NK|1782|00:20|00:25|3|3
DVL|1787|00:30|00:31|3|2
KYN|1915|03:07|03:10|3|5
DR|1960|03:52|03:55|3|11
CSMT|1968|04:25||3|15''', 'DR 12', 'etrain', ())
PARTS = [('12809', 'HWH', 'CSTM')]
COACHES = 'ENG GRD GN GN S1-S6 PC B1-B4 M1 M2 A1 A2 H1 GN GN PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the pages read'
COACH_NOTE = 'Order from etrain.info (engine, guard, two general, S1 to S6, pantry, B1 to B4, M1, M2, A1, A2, H1, two general, power car); ixigo has the same coaches. LHB coaches in red and grey are our estimate. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12810', 'https://etrain.info/train/12810/schedule']

