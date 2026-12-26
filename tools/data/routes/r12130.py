"""12130 Azad Hind Express, Howrah to Pune by Nagpur and Manmad"""
from routes.parts import sheet
NAME = 'Howrah - Pune Azad Hind Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12130, read 25 December 2026'
T, NOTES = sheet('''HWH|0||21:40|1|18
KGP|116|23:15|23:20|1|4
GTS|214|00:31|00:32|2|2
TATA|250|01:25|01:32|2|3
CKP|312|02:22|02:27|2|1
ROU|413|03:52|04:00|2|3
GP|443|04:26|04:27|2|1
JSG|515|05:45|05:47|2|1
BRJN|526|06:06|06:08|2|1
RIG|586|06:46|06:48|2|2
CPH|666|07:47|07:49|2|2
BSP|719|09:00|09:15|2|4
BYT|765|09:53|09:55|2|3
R|829|10:50|10:55|2|2
DURG|866|11:40|11:45|2|2
RJN|897|12:04|12:06|2|2
DGG|928|12:29|12:31|2|2
G|1001|13:38|13:40|2|3
TMR|1051|14:14|14:16|2|3
BRD|1069|14:30|14:32|2|1
NGP|1131|15:50|15:55|2|3
WR|1210|16:58|17:00|2|2
BD|1305|18:37|18:40|2|1
AK|1384|19:37|19:40|2|1
SEG|1421|20:09|20:10|2|1
MKU|1474|20:54|20:55|2|1
BSL|1524|21:55|22:00|2|4
JL|1548|22:30|22:32|2|2
MMR|1708|00:30|00:35|3|6
KPG|1750|01:32|01:35|3|2
BAP|1794|02:17|02:20|3|2
ANG|1861|03:27|03:30|3|1
DDCC|1942|05:17|05:20|3|1
PUNE|2015|07:00||3|1''', '', 'etrain', ())
PARTS = [('12129', 'HWH', 'PUNE')]
COACHES = 'ENG GN GN A2 A1 B6-B1 PC S7-S1 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com. LHB coaches in red and grey are our estimate. Power cars are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12130']

