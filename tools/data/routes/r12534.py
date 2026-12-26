"""12534 Pushpak Express, Mumbai CSMT to Lucknow Gomti Nagar by Bhopal, Jhansi and Kanpur"""
from routes.parts import sheet
NAME = 'Mumbai CSMT - Lucknow Gomti Nagar Pushpak Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12534/schedule, read 25 December 2026'
T, NOTES = sheet('''CSMT|0||08:25|1|15
KYN|54|09:12|09:15|1|4
IGP|137|10:52|10:57|1|1
NK|188|11:37|11:40|1|2
MMR|261|12:33|12:35|1|2
BSL|445|15:00|15:05|1|6
KNW|568|17:02|17:05|1|4
ET|752|19:25|19:30|1|1
RKMP|844|20:58|21:00|1|3
BPL|850|21:15|21:25|1|2
LAR|1051|23:46|23:48|1|3
VGLJ|1141|00:55|01:03|2|4
ORAI|1255|02:18|02:20|2|1
CNB|1362|04:55|05:05|2|6
ON|1379|05:31|05:33|2|3
ASH|1435|07:13|07:15|2|
BNZ|1444|07:30|07:35|2|
GTNR|1448|08:00||2|''', '', 'etrain', ())
PARTS = [('12533', 'CSTM', 'GTNR')]
COACHES = 'ENG PWR GN GN H1 A2 A1 B3-B1 M5-M1 PC S4-S1 GN GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Ajni shed'
COACH_NOTE = 'Order from etrain.info. Wikipedia: LHB coaches since 30 October 2021, a WAP-7 of Ajni shed all the way. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12534/schedule', 'https://en.wikipedia.org/wiki/Pushpak_Express']

