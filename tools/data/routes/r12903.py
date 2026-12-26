"""12903 Golden Temple Mail, Mumbai Bandra Terminus to Amritsar by Kota, Meerut and Saharanpur"""
from routes.parts import sheet
NAME = 'Mumbai Bandra Terminus - Amritsar Golden Temple Mail'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12903/schedule, read 25 December 2026'
T, NOTES = sheet('''BDTS|0||18:43|1|2
BVI|19|19:15|19:18|1|6
ST|252|21:57|22:02|1|1
BRC|381|23:34|23:44|1|4
GDA|455|00:48|00:50|2|2
DHD|529|01:38|01:40|2|3
MGN|562|02:04|02:06|2|1
RTM|642|03:30|03:35|2|5
NAD|684|04:23|04:28|2|1
SGZ|775|05:23|05:25|2|2
BWM|808|05:48|05:50|2|2
RMA|836|06:08|06:10|2|2
KOTA|909|07:05|07:15|2|1
SWM|1017|08:25|08:30|2|1
GGC|1080|09:10|09:15|2|1
SMVJ|1114|09:38|09:40|2|2
HAN|1124|09:53|09:55|2|2
BXN|1157|10:23|10:25|2|1
BTE|1199|10:53|10:55|2|4
MTJ|1233|11:40|11:45|2|4
FDB|1345|13:15|13:17|2|2
NZM|1366|13:50|14:05|2|1
GZB|1389|14:43|14:45|2|1
MTC|1436|15:25|15:30|2|3
MUT|1441|15:35|15:37|2|3
SKF|1460|15:53|15:55|2|2
MOZ|1492|16:18|16:20|2|1
SRE|1550|17:32|17:40|2|6
JUD|1580|18:06|18:08|2|3
UMB|1631|19:05|19:10|2|2
LDH|1745|20:43|20:53|2|3
JUC|1802|22:10|22:15|2|1
BEAS|1838|22:45|22:47|2|1
ASR|1880|23:45||2|3''', '', 'etrain', ())
PARTS = [('gap', 'BDTS', 'ADH', 'mumbai_urban'), ('12951', 'ADH', 'NZM'), ('gap', 'NZM', 'GZB', 'urban'), ('12017', 'GZB', 'SRE'), ('gap', 'SRE', 'UMB', 'gangetic'), ('12029', 'UMB', 'ASR')]
COACHES = 'ENG PWR GN GN GN GN S6-S1 PC B6-B1 A2 A1 H1 GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Vadodara shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, four general, S6 to S1, pantry, B6 to B1, A2, A1, H1, guard). Wikipedia: LHB coaches since 29 September 2020, WAP-7 of Vadodara. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12903/schedule', 'https://en.wikipedia.org/wiki/Golden_Temple_Mail']
FACTS = [(('STC',), 'Once the Frontier Mail', 'It first left Bombay on 1 September 1928, bound for Peshawar. In 1996 it was renamed after the Golden Temple.', 'https://en.wikipedia.org/wiki/Golden_Temple_Mail')]
