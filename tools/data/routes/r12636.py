"""12636 Vaigai Express, Madurai to Chennai Egmore in the morning, the way back of 12635"""
from routes.parts import sheet
NAME = 'Madurai - Chennai Egmore Vaigai Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/12636, read 25 December 2026'
T, NOTES = sheet('''MDU|0||06:45|1|4
SDN|22|07:04|07:05|1|2
DG|66|07:40|07:45|1|3
MPA|124|08:19|08:20|1|3
TPJ|161|08:55|09:00|1|1
SRGM|173|09:20|09:22|1|3
ALU|231|09:59|10:00|1|3
VRI|284|10:36|10:38|1|2
VM|338|11:20|11:25|1|3
MLMR|406|12:18|12:20|1|1
CGL|441|12:43|12:45|1|4
TBM|472|13:13|13:15|1|5
MBM|490|13:33|13:35|1|3
MS|497|14:15||1|6''', '', 'etrain', ())
PARTS = [('12635', 'MDU', 'MS')]
COACHES = 'ENG GN GN C1-C3 D1-D8 PC D9-D12 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Royapuram shed'
COACH_NOTE = 'Order from ixigo.com (engine, two general, C1 to C3, D1 to D8, pantry, D9 to D12, two general). Wikipedia: LHB coaches since 30 June 2019, WAP-7 of Royapuram. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12636', 'https://en.wikipedia.org/wiki/Vaigai_Superfast_Express']
SAME = ('12635',)
