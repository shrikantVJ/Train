"""12839 Chennai Mail, Howrah to Chennai down the east coast, a night, a day and a night"""
from routes.parts import sheet
NAME = 'Howrah - Chennai Central Mail'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12839, read 25 December 2026'
T, NOTES = sheet('''HWH|0||23:45|1|22
KGP|116|01:20|01:25|2|3
BLS|234|02:45|02:50|2|2
BHC|296|03:50|03:52|2|2
JJKR|340|04:23|04:25|2|3
CTC|412|05:20|05:25|2|3
BBS|439|05:55|06:00|2|5
KUR|458|06:30|06:50|2|4
BALU|529|07:28|07:30|2|2
CAP|584|08:08|08:10|2|2
BAM|605|08:20|08:25|2|2
IPM|629|08:53|08:55|2|1
SPT|647|09:13|09:15|2|2
PSA|679|10:22|10:24|2|2
NWP|705|10:53|10:55|2|1
CHE|752|11:30|11:32|2|3
CPP|791|11:58|12:00|2|2
VZM|821|12:35|12:40|2|1
VSKP|882|13:50|14:10|2|4
AKP|915|14:59|15:00|2|2
TUNI|979|15:44|15:45|2|1
ANV|995|16:09|16:10|2|1
SLO|1032|16:44|16:45|2|3
RJY|1083|17:28|17:30|2|2
NDD|1105|17:58|18:00|2|2
TDD|1125|18:29|18:30|2|3
EE|1172|18:59|19:00|2|3
BZA|1232|20:10|20:20|2|5
TEL|1263|20:49|20:50|2|3
BPP|1306|21:24|21:25|2|2
CLX|1321|21:44|21:45|2|3
OGL|1370|22:24|22:25|2|3
NLR|1486|00:04|00:05|3|3
GDR|1524|00:48|00:50|3|1
MAS|1662|03:20||3|5''', '', 'etrain', ())
PARTS = [('12841', 'HWH', 'MAS')]
COACHES = 'ENG GN GN H1 A1 A2 M1 M2 B1-B4 PC S1-S6 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, two general, H1, A1, A2, M1, M2, B1 to B4, pantry, S1 to S6, two general). LHB coaches in red and grey are our estimate. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12839']
NOTES['VSKP'] = 'The train changes direction here; we draw a loop past the platform instead of moving the engine to the other end.'
