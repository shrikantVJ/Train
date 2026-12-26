"""12840 Howrah Mail, Chennai to Howrah up the east coast, the way back of 12839"""
from routes.parts import sheet
NAME = 'Chennai Central - Howrah Mail'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12840, read 25 December 2026'
T, NOTES = sheet('''MAS|0||19:00|1|4
GDR|138|20:48|20:50|1|2
NLR|176|21:18|21:20|1|2
OGL|292|22:58|23:00|1|1
CLX|342|23:38|23:40|1|4
BPP|357|23:53|23:55|1|3
TEL|399|00:38|00:40|2|4
BZA|431|01:20|01:30|2|7
EE|490|02:19|02:20|2|2
TDD|538|02:59|03:00|2|2
NDD|557|03:34|03:35|2|1
RJY|580|04:08|04:10|2|4
SLO|630|04:49|04:50|2|1
ANV|667|05:19|05:20|2|3
TUNI|684|05:39|05:40|2|2
AKP|747|06:24|06:25|2|3
VSKP|780|07:50|08:10|2|7
VZM|841|08:55|09:00|2|4
CPP|872|09:25|09:27|2|1
CHE|910|09:58|10:00|2|2
NWP|958|10:33|10:35|2|2
PSA|983|10:58|11:00|2|3
SPT|1015|11:23|11:25|2|3
IPM|1033|11:36|11:38|2|2
BAM|1057|12:20|12:25|2|1
CAP|1079|12:38|12:40|2|1
BALU|1133|13:18|13:20|2|3
KUR|1204|14:00|14:20|2|2
BBS|1223|14:45|14:50|2|2
CTC|1250|15:25|15:30|2|1
JJKR|1322|16:43|16:45|2|2
BHC|1366|17:48|17:50|2|3
BLS|1428|18:40|18:45|2|4
KGP|1546|20:20|20:25|2|8
SRC|1654|21:58|22:00|2|7
HWH|1662|23:20||2|17''', '', 'etrain', ())
PARTS = [('12841', 'MAS', 'HWH')]
COACHES = 'ENG GN GN S1-S6 PC M1 M2 B1-B4 A1 A2 H1 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, two general, S1 to S6, pantry, M1, M2, B1 to B4, A1, A2, H1, two general). LHB coaches in red and grey are our estimate. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12840']
NOTES['VSKP'] = 'The train changes direction here; we draw a loop past the platform instead of moving the engine to the other end.'
