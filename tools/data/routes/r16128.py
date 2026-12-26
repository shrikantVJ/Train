"""16128 Guruvayur Express, Guruvayur to Chennai (Tambaram), the way back of 16127"""
from routes.parts import sheet
NAME = 'Guruvayur - Chennai Tambaram Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/16128, and https://etrain.info/train/16128/schedule for the halts from Virudhunagar to Tiruchchirappalli, read 25 December 2026'
T, NOTES = sheet('''GUV|0||23:15|1|1
PNQ|20|23:35|23:36|1|1
TCR|23|23:40|23:43|1|1
IJK|46|00:04|00:05|2|2
CKI|53|00:11|00:12|2|1
AFK|68|00:27|00:28|2|1
AWY|77|00:38|00:40|2|1
ERN|94|01:00|01:02|2|2
ERS|97|01:15|01:20|2|1
SRTL|130|01:52|01:53|2|2
ALLP|154|02:17|02:20|2|1
AMPA|166|02:30|02:31|2|3
HAD|184|02:45|02:46|2|2
KYJ|197|03:03|03:05|2|3
QLN|238|03:52|03:55|2|1
PVU|250|04:05|04:06|2|3
VAK|261|04:16|04:17|2|2
CRY|274|04:19|04:20|2|1
TVC|302|05:10|05:15|2|1
NYY|319|05:39|05:40|2|2
KZT|340|05:58|05:59|2|2
ERL|355|06:17|06:18|2|2
NJT|368|06:30|06:33|2|3
AAY|386|07:16|07:17|2|2
VLY|405|07:32|07:33|2|1
NNN|419|07:44|07:45|2|2
TEN|447|08:55|09:00|2|3
MEJ|476|09:28|09:30|2|5
KDU|490|09:40|09:41|2|1
CVP|512|09:53|09:55|2|2
SRT|533|10:13|10:15|2|1
VPT|560|10:38|10:40|2|2
MDU|603|11:25|11:30|2|2
SDN|625|11:49|11:50|2|2
KQN|644|12:05|12:07|2|1
DG|669|12:32|12:35|2|3
MPA|727|13:14|13:15|2|2
TPJ|763|13:55|14:00|2|3
SRGM|775|14:18|14:20|2|3
ALU|833|14:59|15:00|2|3
PNDM|868|15:23|15:24|2|2
VRI|886|16:03|16:05|2|2
VM|941|17:25|17:30|2|1
TMV|978|18:03|18:05|2|2
MLMR|1008|18:28|18:30|2|1
CGL|1044|18:58|19:00|2|4
TBM|1075|19:28||2|6''', 'TPJ 1, TBM 5', 'etrain', ())
PARTS = [('16127', 'GUV', 'TBM')]
COACHES = 'ENG GRD GN GN A1 B1-B3 S1-S11 GN GN GN GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the pages read'
COACH_NOTE = 'Order from etrain.info (engine, guard, two general, A1, B1 to B3, S1 to S11, four general, guard); ixigo has the same coaches. LHB coaches in red and grey are our estimate. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/16128', 'https://etrain.info/train/16128/schedule', 'https://en.wikipedia.org/wiki/Guruvayur_Express']
SAME = ('16127',)
