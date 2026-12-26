"""12615 Grand Trunk Express, Chennai to New Delhi"""
from routes.parts import sheet
NAME = 'Chennai Central - New Delhi Grand Trunk Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12615, read 25 December 2026; its kilometres start at 5, taken off here'
T, NOTES = sheet('''MAS|0||18:15|1|3
GDR|137|20:28|20:30|1|2
NLR|176|20:58|21:00|1|2
OGL|292|22:28|22:30|1|1
CLX|341|23:13|23:15|1|4
TEL|398|00:08|00:10|2|4
BZA|430|00:45|00:55|2|8
KMT|530|02:29|02:30|2|2
WL|637|03:58|04:00|2|2
RDM|738|05:29|05:30|2|1
MCI|752|05:49|05:50|2|1
SKZR|810|06:44|06:45|2|1
BPQ|880|08:05|08:10|2|4
CD|893|08:25|08:27|2|2
HGT|978|09:29|09:30|2|1
SEGM|1015|10:03|10:05|2|3
NGP|1091|11:25|11:30|2|1
NRKR|1176|12:33|12:34|2|1
PAR|1195|12:49|12:50|2|3
AMLA|1258|13:48|13:50|2|3
BZU|1281|14:08|14:10|2|2
GDYA|1318|14:49|14:50|2|1
ET|1388|16:40|16:50|2|3
NDPM|1406|17:08|17:10|2|1
RKMP|1480|18:18|18:20|2|3
BPL|1486|18:40|18:45|2|2
BHS|1539|19:20|19:22|2|1
BAQ|1579|19:53|19:55|2|1
BINA|1625|20:50|20:55|2|4
VGLJ|1777|22:50|22:55|2|5
GWL|1874|23:55|23:57|2|2
MRA|1913|00:26|00:28|3|2
DHO|1940|01:13|01:15|3|3
AGC|1993|01:48|01:53|3|2
BFP|1998|02:05|02:07|3|1
MTJ|2046|02:35|02:40|3|2
FDB|2159|04:16|04:18|3|2
NZM|2180|04:40|04:42|3|3
NDLS|2187|05:10||3|4''', '', 'etrain', ())
PARTS = [('12621', 'MAS', 'NDLS')]
COACHES = 'ENG GN GN S6-S3 PC S2 S1 B6-B1 A2 A1 H1 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, two general, S6 to S3, pantry, S2, S1, B6 to B1, A2, A1, H1, two general). LHB coaches in red and grey are our estimate. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12615']

