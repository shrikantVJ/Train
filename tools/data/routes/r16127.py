"""16127 Guruvayur Express, Chennai (Tambaram) to Guruvayur by Madurai, Tirunelveli, Thiruvananthapuram and Ernakulam"""
from routes.parts import sheet
NAME = 'Chennai Tambaram - Guruvayur Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://etrain.info/train/16127/schedule, read 25 December 2026; it starts at Tambaram, not at Egmore'
T, NOTES = sheet('''TBM|0||11:07|1|8
CGL|31|11:33|11:35|1|6
MLMR|67|11:58|12:00|1|3
TMV|97|12:23|12:25|1|1
VM|134|13:23|13:25|1|5
VRI|189|14:08|14:10|1|3
PNDM|207|14:23|14:24|1|1
ALU|242|14:49|14:50|1|2
SRGM|300|15:33|15:35|1|4
TPJ|312|16:15|16:20|1|6
MPA|349|16:44|16:45|1|2
DG|406|17:22|17:25|1|2
KQN|429|17:42|17:43|1|1
SDN|448|17:57|17:58|1|1
KON|465|18:14|18:15|1|2
MDU|469|18:40|18:45|1|2
VPT|512|19:23|19:25|1|2
SRT|539|19:43|19:45|1|1
CVP|561|20:01|20:03|1|1
KDU|583|20:19|20:20|1|1
MEJ|597|20:38|20:40|1|2
TEN|626|21:10|21:15|1|3
NNN|654|21:35|21:36|1|1
VLY|668|21:47|21:48|1|1
AAY|686|22:03|22:04|1|1
NJT|702|22:47|22:50|1|1
ERL|716|23:03|23:04|1|1
KZT|731|23:18|23:19|1|2
NYY|751|23:39|23:40|1|2
TVC|769|00:20|00:25|2|3
CRY|797|00:49|00:50|2|2
KVU|800|00:53|00:54|2|2
VAK|809|01:06|01:07|2|1
PVU|821|01:18|01:19|2|1
QLN|833|01:32|01:35|2|2
KYJ|874|02:05|02:07|2|1
HAD|887|02:20|02:21|2|1
AMPA|905|02:39|02:40|2|1
ALLP|917|02:57|03:00|2|1
SRTL|941|03:24|03:25|2|1
ERS|974|04:45|04:50|2|1
ERN|977|04:58|05:00|2|1
AWY|994|05:20|05:22|2|3
AFK|1003|05:32|05:33|2|2
CKI|1019|05:47|05:48|2|2
IJK|1025|05:57|05:58|2|1
TCR|1048|06:57|07:00|2|2
PNQ|1051|07:03|07:04|2|2
GUV|1072|07:40||2|2''', '', 'etrain', ())
PARTS = [('12637', 'TBM', 'MDU'), ('gap', 'MDU', 'TVC', 'tn_dry_plain'), ('16345', 'TVC', 'TCR'), ('gap', 'TCR', 'GUV', 'kerala')]
COACHES = 'ENG GRD GN GN GN GN GN S11-S1 B3-B1 A1 GN GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the pages read'
COACH_NOTE = 'Order from etrain.info (engine, guard, five general, S11 to S1, B3 to B1, A1, two general, guard). LHB coaches in red and grey are our estimate. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/16127/schedule', 'https://en.wikipedia.org/wiki/Guruvayur_Express']
GAPVIA = ('VPT', 'CVP', 'MEJ', 'TEN', 'VLY', 'AAY', 'NJT', 'KZT', 'NYY'); DROP = ('NCJ',)
RELIEF = [('MDU', 'TEN', .2), ('TEN', 'TVC', .1), ('TCR', 'GUV', .05)]
BIO = [('TBM', -1, 'urban'), ('MDU', 5, 'black_cotton'), ('KDU', 0, 'tn_dry_plain'), ('TEN', -4, 'tn_delta_paddy'), ('SGLM', 0, 'tn_dry_plain'), ('AAY', 2, 'kerala')]
FACTS = [(('PRGL',), 'Two states, two temples', 'The Guruvayur Express has run since 2003, from the city of Chennai to the temple of Krishna at Guruvayur.', 'https://en.wikipedia.org/wiki/Guruvayur_Express')]
