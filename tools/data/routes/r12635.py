"""12635 Vaigai Express, Chennai Egmore to Madurai by day"""
from routes.parts import sheet
NAME = 'Chennai Egmore - Madurai Vaigai Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/12635 and https://etrain.info/train/12635/schedule, read 25 December 2026; they differ by 4 minutes at Melmaruvathur, where ixigo is used'
T, NOTES = sheet('''MS|0||13:15|1|4
TBM|25|13:40|13:42|1|7
CGL|56|14:08|14:10|1|6
MLMR|92|14:33|14:35|1|3
VM|159|15:30|15:35|1|5
VRI|213|16:14|16:16|1|3
ALU|267|16:49|16:50|1|2
SRGM|325|17:30|17:32|1|4
TPJ|336|18:05|18:10|1|3
MPA|373|18:39|18:40|1|2
DG|431|19:17|19:20|1|4
SDN|475|19:49|19:50|1|1
MDU|497|20:35||1|5''', 'TBM 8, VM 1, MPA 4, MDU 2', 'etrain', ())
PARTS = [('gap', 'MS', 'CGL', 'urban'), ('22102', 'CGL', 'MDU')]
COACHES = 'ENG GRD GN GN D13-D8 PC D7-D1 C3-C1 GN PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Royapuram shed'
COACH_NOTE = 'Order from etrain.info (engine, guard, two general, D13 to D8, pantry, D7 to D1, C3 to C1, general, power car); ixigo has twelve D coaches. Wikipedia: LHB coaches since 30 June 2019, WAP-7 of Royapuram. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12635', 'https://etrain.info/train/12635/schedule', 'https://en.wikipedia.org/wiki/Vaigai_Superfast_Express']
FACTS = [(('MN',), 'A metre gauge sprinter', 'The Vaigai began on 15 August 1977. It was the only metre gauge train of the Southern Railway cleared for 110 km/h.', 'https://en.wikipedia.org/wiki/Vaigai_Superfast_Express')]
