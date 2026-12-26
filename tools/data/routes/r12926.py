"""12926 Paschim Express, Amritsar to Mumbai Bandra Terminus by Chandigarh and New Delhi"""
from routes.parts import sheet
NAME = 'Amritsar - Mumbai Bandra Terminus Paschim Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12926/schedule, read 25 December 2026'
T, NOTES = sheet('''ASR|0||07:20|1|4
BEAS|43|07:48|07:50|1|2
JUC|79|08:27|08:32|1|2
JRC|84|08:40|08:42|1|2
PGW|100|08:54|08:56|1|1
LDH|136|09:30|09:40|1|1
SASN|237|11:41|11:43|1|1
CDG|248|12:10|12:20|1|3
UMB|316|13:00|13:10|1|2
KKDE|357|13:39|13:41|1|2
KUN|390|14:04|14:06|1|1
PNP|425|14:28|14:30|1|2
SNP|470|14:58|15:00|1|1
SZM|510|15:29|15:31|1|2
NDLS|514|16:20|16:35|1|5
FDB|542|17:02|17:04|1|3
MTJ|655|19:10|19:15|1|3
BTE|688|19:38|19:40|1|3
BXN|730|20:13|20:15|1|2
HAN|763|20:38|20:40|1|1
GGC|807|21:10|21:15|1|2
SWM|871|21:58|22:00|1|2
KOTA|979|23:30|23:40|1|2
RMA|1051|00:33|00:35|2|1
SGZ|1112|01:23|01:25|2|1
NAD|1204|03:38|03:40|2|3
KUH|1217|03:53|03:55|2|1
RTM|1245|04:25|04:35|2|4
MGN|1325|05:38|05:40|2|2
DHD|1358|06:04|06:06|2|2
GDA|1433|07:15|07:17|2|1
BRC|1507|08:17|08:27|2|1
BH|1577|09:20|09:22|2|4
ST|1636|10:29|10:34|2|4
NVS|1665|10:53|10:55|2|2
BL|1704|11:28|11:30|2|3
VAPI|1728|11:48|11:50|2|2
DRD|1779|12:18|12:20|2|2
BVI|1868|13:38|13:40|2|7
BDTS|1887|14:40||2|''', '', 'etrain', ())
PARTS = [('12925', 'ASR', 'BDTS')]
COACHES = 'ENG HCP PWR H1 A1 A2 B1-B6 PC S1-S6 GN GN GN GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Vadodara shed'
COACH_NOTE = 'Order from etrain.info. LHB coaches in red and grey are our estimate; WAP-7 of Vadodara shed per Wikipedia. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12926/schedule', 'https://en.wikipedia.org/wiki/Paschim_Express']

