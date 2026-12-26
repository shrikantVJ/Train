"""12638 Pandian Express, Madurai to Chennai Egmore overnight, the way back of 12637"""
from routes.parts import sheet
NAME = 'Madurai - Chennai Egmore Pandian Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/12638, read 25 December 2026'
T, NOTES = sheet('''MDU|0||21:25|1|1
KQN|41|21:53|21:55|1|3
ABI|55|22:09|22:10|1|2
DG|66|22:25|22:30|1|3
MPA|124|23:04|23:05|1|3
TPJ|161|23:40|23:45|1|3
SRGM|173|00:03|00:05|2|
VRI|284|01:14|01:16|2|2
VM|338|02:18|02:20|2|1
MLMR|406|03:13|03:15|2|1
CGL|441|03:43|03:45|2|4
TBM|472|04:13|04:15|2|7
MBM|490|04:33|04:35|2|3
MS|497|05:20||2|7''', '', 'etrain', ())
PARTS = [('12637', 'MDU', 'MS')]
COACHES = 'ENG GN GN H1 A1-A3 B1-B5 S1-S7 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Royapuram shed'
COACH_NOTE = 'Order from ixigo.com (engine, two general, H1, A1 to A3, B1 to B5, S1 to S7, two general). Wikipedia: LHB coaches since 15 August 2016, WAP-7 of Royapuram. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12638', 'https://en.wikipedia.org/wiki/Pandian_Superfast_Express']
SAME = ('12637',)
