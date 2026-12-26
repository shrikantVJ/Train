"""12382 Poorva Express, New Delhi to Howrah by Varanasi and Gaya"""
from routes.parts import sheet
NAME = 'New Delhi - Howrah Poorva Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 38; DAYS_TEXT = 'Mon, Tue, Fri'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12382/schedule, read 25 December 2026'
T, NOTES = sheet('''NDLS|0||17:40|1|15
ALJN|132|19:13|19:15|1|3
TDL|210|20:13|20:15|1|5
ETW|302|21:08|21:10|1|3
CNB|440|22:55|23:05|1|4
PRYJ|634|01:40|01:45|2|4
PRG|642|02:13|02:15|2|
JNH|694|02:58|03:00|2|2
BSB|769|04:35|04:45|2|4
DDU|785|06:20|06:25|2|2
BBU|838|07:04|07:06|2|3
SSM|885|07:34|07:36|2|3
DOS|903|07:52|07:54|2|4
AUBR|920|08:08|08:10|2|3
RFJ|951|08:31|08:33|2|3
GAYA|988|09:05|09:10|2|3
KQR|1065|10:25|10:27|2|3
PNME|1140|11:11|11:13|2|2
DHN|1187|12:00|12:05|2|1
ASN|1246|13:16|13:26|2|5
DGR|1288|13:54|13:56|2|4
BWN|1351|15:03|15:05|2|5
HWH|1446|17:00||2|14''', '', 'etrain', ())
PARTS = [('12381', 'NDLS', 'HWH')]
COACHES = 'ENG PWR B5-B1 A2 A1 HA1 PC S9-S1 GN GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Howrah shed'
COACH_NOTE = 'Order from etrain.info. Wikipedia: LHB coaches since April 2013, WAP-7, WAP-5 or WAP-4 of Howrah shed. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12382/schedule', 'https://en.wikipedia.org/wiki/Poorva_Express']

