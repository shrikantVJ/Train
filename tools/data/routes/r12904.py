"""12904 Golden Temple Mail, Amritsar to Mumbai Bandra Terminus, the way back of 12903"""
from routes.parts import sheet
NAME = 'Amritsar - Mumbai Bandra Terminus Golden Temple Mail'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12904/schedule, read 25 December 2026'
T, NOTES = sheet('''ASR|0||18:55|1|1
BEAS|43|19:23|19:25|1|2
JUC|79|20:00|20:05|1|2
LDH|136|21:00|21:10|1|1
UMB|250|22:50|22:55|1|3
YJUD|301|23:33|23:35|1|2
SRE|331|00:15|00:20|2|4
MOZ|389|01:04|01:06|2|2
SKF|420|01:27|01:29|2|1
MUT|440|01:45|01:47|2|1
MTC|444|01:55|02:00|2|1
GZB|492|02:50|02:52|2|4
NZM|515|03:45|04:00|2|1
FDB|535|04:16|04:18|2|3
MTJ|648|05:45|05:50|2|2
BTE|681|06:13|06:15|2|3
BXN|723|06:40|06:42|2|2
HAN|756|07:03|07:05|2|1
SMVJ|766|07:13|07:15|2|1
GGC|801|07:45|07:50|2|2
SWM|864|08:30|08:35|2|2
KOTA|972|10:10|10:20|2|2
RMA|1044|11:18|11:20|2|1
BWM|1072|11:38|11:40|2|1
SGZ|1105|12:03|12:05|2|1
NAD|1197|13:38|13:40|2|2
RTM|1238|14:15|14:25|2|4
MGN|1319|15:26|15:28|2|2
DHD|1352|15:52|15:54|2|1
GDA|1426|17:05|17:07|2|1
BRC|1500|18:01|18:11|2|1
ST|1629|19:41|19:46|2|4
BVI|1861|22:46|22:48|2|7
BDTS|1880|23:55||2|2''', '', 'etrain', ())
PARTS = [('12903', 'ASR', 'BDTS')]
COACHES = 'ENG GRD H1 A1 A2 B1-B6 PC S1-S6 GN GN GN GN PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Vadodara shed'
COACH_NOTE = 'Order from etrain.info (engine, guard, H1, A1, A2, B1 to B6, pantry, S1 to S6, four general, power car), the mirror image of 12903. Wikipedia: LHB coaches since 29 September 2020, WAP-7 of Vadodara. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12904/schedule', 'https://en.wikipedia.org/wiki/Golden_Temple_Mail']
SAME = ('12903',)
