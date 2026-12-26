"""12616 Grand Trunk Express, New Delhi to Chennai, the way back of 12615"""
from routes.parts import sheet
NAME = 'New Delhi - Chennai Central Grand Trunk Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12616, read 25 December 2026'
T, NOTES = sheet('''NDLS|0||16:10|1|4
MTJ|141|17:40|17:45|1|1
BFP|190|18:18|18:20|1|2
AGC|195|18:30|18:35|1|1
DHO|247|19:30|19:32|1|4
MRA|275|20:21|20:23|1|1
GWL|313|20:53|20:55|1|1
VGLJ|410|22:55|23:03|1|2
BINA|563|01:20|01:25|2|3
BAQ|609|01:56|01:58|2|3
BHS|648|02:23|02:25|2|3
BPL|701|03:15|03:20|2|1
RKMP|707|03:33|03:35|2|4
NDPM|775|04:28|04:30|2|2
ET|793|05:15|05:25|2|2
GDYA|863|06:35|06:36|2|2
BZU|900|07:08|07:10|2|1
AMLA|923|07:38|07:40|2|2
PAR|986|08:40|08:41|2|2
NRKR|1004|08:54|08:55|2|2
NGP|1090|10:15|10:20|2|2
SEGM|1166|11:16|11:18|2|4
HGT|1203|11:44|11:45|2|2
CD|1287|13:08|13:10|2|1
BPQ|1301|14:20|14:25|2|1
SKZR|1371|15:19|15:20|2|2
BPA|1409|15:44|15:45|2|2
MCI|1429|15:59|16:00|2|2
RDM|1443|16:09|16:10|2|2
WL|1544|17:48|17:50|2|1
KMT|1651|19:19|19:20|2|1
BZA|1751|21:25|21:35|2|8
TEL|1782|22:04|22:05|2|3
CLX|1840|22:59|23:00|2|3
OGL|1889|23:44|23:45|2|3
NLR|2005|01:14|01:15|3|3
GDR|2044|02:03|02:05|3|1
MAS|2181|04:40||3|3''', '', 'etrain', ())
PARTS = [('12621', 'NDLS', 'MAS')]
COACHES = 'ENG GN GN H1 A1 A2 B1-B6 S1 S2 PC S3-S6 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com (engine, two general, H1, A1, A2, B1 to B6, S1, S2, pantry, S3 to S6, two general). LHB coaches in red and grey are our estimate. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12616']

