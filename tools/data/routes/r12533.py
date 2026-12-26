"""12533 Pushpak Express, Lucknow Gomti Nagar to Mumbai CSMT by Kanpur, Jhansi and Bhopal"""
from routes.parts import sheet
NAME = 'Lucknow Gomti Nagar - Mumbai CSMT Pushpak Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12533/schedule, read 25 December 2026'
T, NOTES = sheet('''GTNR|0||20:45|1|
BNZ|5|20:55|21:00|1|
ASH|14|21:23|21:25|1|
ON|69|22:20|22:22|1|1
CNB|87|23:05|23:10|1|4
ORAI|194|00:37|00:39|2|1
VGLJ|308|02:45|02:53|2|3
LAR|398|04:00|04:02|2|2
BPL|599|07:00|07:10|2|1
RKMP|605|07:22|07:24|2|4
ET|690|08:55|09:00|2|1
KNW|874|11:53|11:55|2|5
BSL|997|13:45|13:50|2|1
MMR|1181|16:13|16:15|2|3
NK|1254|17:18|17:23|2|3
IGP|1305|18:22|18:27|2|
KYN|1388|20:07|20:10|2|5
CSMT|1441|22:45||2|15''', '', 'etrain', ())
PARTS = [('gap', 'GTNR', 'CNB', 'gangetic'), ('gap', 'CNB', 'JHS', 'gangetic'), ('12137', 'JHS', 'CSTM')]
COACHES = 'ENG GRD GN GN S1-S4 PC M1-M5 B1-B3 A1 A2 H1 GN GN PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Ajni shed'
COACH_NOTE = 'Order from etrain.info. Wikipedia: LHB coaches since 30 October 2021, a WAP-7 of Ajni shed all the way. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12533/schedule', 'https://en.wikipedia.org/wiki/Pushpak_Express']
GAPWAY = {('GTNR', 'CNB'): ['GTNR', 'BNZ', 'DAL', 'LC', 'ASH', 'MKG', 'AMS', 'POF', 'HRN', 'JTU', 'KVX', 'AJ', 'SIC', 'ON', 'MGW', 'CPB', 'CNB']}
GAPVIA = ('DAL', 'LC', 'ASH', 'MKG', 'AJ', 'BZM', 'PHN', 'KPI', 'ORAI', 'AIT', 'MOTH', 'PIC')
FACTS = [(('ASH',), 'Pushpak Express', 'It first ran on 1 April 1987. The Pushpak was the flying chariot of Ravana.', 'https://en.wikipedia.org/wiki/Pushpak_Express')]
