"""11014 Coimbatore to Mumbai LTT by Salem, Hosur, Bengaluru, Guntakal and Pune"""
from routes.parts import sheet
NAME = 'Coimbatore - Mumbai LTT Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://etrain.info/train/11014/schedule, read 25 December 2026'
T, NOTES = sheet('''CBE|0||08:50|1|4
TUP|51|09:30|09:35|1|2
ED|101|10:20|10:25|1|1
SA|164|11:15|11:20|1|1
DPJ|230|12:38|12:40|1|1
HSRA|322|14:03|14:05|1|2
BNC|377|15:14|15:15|1|
SBC|381|15:45|16:00|1|4
YNK|408|16:41|16:43|1|
GBD|468|17:29|17:30|1|1
HUP|491|17:52|17:53|1|1
SSPN|549|18:58|19:00|1|2
DMM|582|20:10|20:15|1|2
ATP|616|20:43|20:45|1|1
GTL|683|21:45|21:50|1|4
AD|735|22:38|22:40|1|2
MALM|776|23:13|23:15|1|1
RC|804|23:50|23:52|1|2
KSN|829|00:15|00:25|2|
YG|873|00:58|01:00|2|2
WADI|912|02:35|02:40|2|3
SDB|922|02:51|02:53|2|1
KLBG|948|03:12|03:15|2|3
GUR|975|03:38|03:40|2|1
DUD|998|03:58|04:00|2|2
SUR|1061|05:30|05:35|2|4
KWV|1140|06:33|06:35|2|2
DD|1249|08:45|08:50|2|1
PUNE|1325|10:15|10:20|2|1
KYN|1463|12:47|12:50|2|7
TNA|1483|13:08|13:10|2|8
LTT|1501|13:55||2|2''', '', 'etrain', ())
PARTS = [('11013', 'CBE', 'LTT')]
COACHES = 'ENG PWR GN H1 A2 A1 B6-B1 PC S8-S1 GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from etrain.info. The LHB coaches in red and grey are our estimate. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/11014/schedule']

