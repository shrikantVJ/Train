"""12925 Paschim Express, Mumbai Bandra Terminus to Amritsar by New Delhi and Chandigarh"""
from routes.parts import sheet
NAME = 'Mumbai Bandra Terminus - Amritsar Paschim Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12925/schedule, read 25 December 2026'
T, NOTES = sheet('''BDTS|0||11:30|1|3
BVI|19|11:55|11:58|1|6
DRD|109|13:08|13:10|1|1
VAPI|159|13:40|13:45|1|1
BL|183|14:06|14:09|1|2
NVS|223|14:45|14:47|1|1
ST|252|15:47|15:52|1|1
BH|311|16:38|16:40|1|3
BRC|381|17:40|17:50|1|2
GDA|455|19:03|19:05|1|2
DHD|529|19:55|19:57|1|3
MGN|562|20:22|20:24|1|1
RTM|642|21:40|21:45|1|5
KUH|670|22:14|22:16|1|2
NAD|684|22:55|23:00|1|1
SGZ|775|00:01|00:03|2|2
RMA|836|00:43|00:45|2|2
KOTA|909|01:45|01:55|2|1
SWM|1017|03:08|03:10|2|1
GGC|1080|04:15|04:20|2|1
HAN|1124|04:53|04:55|2|2
BXN|1157|05:23|05:25|2|1
BTE|1199|06:08|06:10|2|4
MTJ|1233|07:30|07:35|2|3
FDB|1345|09:27|09:29|2|2
NZM|1366|09:59|10:01|2|3
NDLS|1373|10:40|11:05|2|5
SZM|1377|11:19|11:21|2|1
SNP|1418|11:50|11:52|2|2
PNP|1463|12:23|12:25|2|3
KUN|1497|12:49|12:51|2|2
KKDE|1530|13:14|13:16|2|1
UMB|1572|14:30|14:40|2|7
CDG|1640|15:23|15:32|2|1
SASN|1651|15:42|15:44|2|1
LDH|1752|17:39|17:47|2|2
PGW|1788|18:16|18:18|2|2
JRC|1804|18:35|18:37|2|1
JUC|1809|18:47|18:52|2|1
BEAS|1845|19:23|19:25|2|1
ASR|1887|20:10||2|2''', '', 'etrain', ())
PARTS = [('12903', 'BDTS', 'NZM'), ('11057', 'NZM', 'UMB'), ('gap', 'UMB', 'LDH', 'gangetic'), ('12029', 'LDH', 'ASR')]
COACHES = 'ENG PWR GN GN GN GN S6-S1 PC B6-B1 A2 A1 H1 GRD HCP'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Vadodara shed'
COACH_NOTE = 'Order from etrain.info. LHB coaches in red and grey are our estimate; WAP-7 of Vadodara shed per Wikipedia. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12925/schedule', 'https://en.wikipedia.org/wiki/Paschim_Express']
GAPWAY = {('UMB', 'LDH'): ['UMB', 'DKT', 'LLU', 'DHPR', 'GHG', 'CDG', 'SASN', 'KRHR', 'SMRL', 'LDH']}; GAPVIA = ('GHG', 'CDG', 'SASN', 'KRHR', 'SMRL')
