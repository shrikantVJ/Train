"""12637 Pandian Express, Chennai Egmore to Madurai overnight"""
from routes.parts import sheet
NAME = 'Chennai Egmore - Madurai Pandian Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/12637 and https://etrain.info/train/12637/schedule, read 25 December 2026; they differ by 6 minutes at Melmaruvathur, where ixigo is used'
T, NOTES = sheet('''MS|0||21:40|1|4
TBM|25|22:05|22:07|1|7
CGL|56|22:33|22:35|1|6
MLMR|92|22:58|23:00|1|3
VM|159|00:03|00:05|2|5
VRI|213|00:50|00:52|2|3
TPJ|336|02:45|02:50|2|4
MPA|373|03:14|03:15|2|2
DG|431|03:52|03:55|2|4
ABI|442|04:04|04:05|2|3
KQN|456|04:13|04:15|2|1
MDU|497|05:25||2|1''', 'TBM 8, VM 1, TPJ 3, MPA 1, ABI 2, MDU 3', 'etrain', ())
PARTS = [('gap', 'MS', 'CGL', 'urban'), ('22102', 'CGL', 'MDU')]
COACHES = 'ENG GRD GN GN S7-S1 B6-B1 A3-A1 H1 GN PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Royapuram shed'
COACH_NOTE = 'Order from etrain.info (engine, guard, two general, S7 to S1, B6 to B1, A3 to A1, H1, general, power car); ixigo has the same order with B5. Wikipedia: LHB coaches since 15 August 2016, WAP-7 of Royapuram. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12637', 'https://etrain.info/train/12637/schedule', 'https://en.wikipedia.org/wiki/Pandian_Superfast_Express']
FACTS = [(('MN',), 'Named for a dynasty', 'The Pandian Express has run since 1 October 1969. Its name honours the Pandya kings, whose capital was Madurai.', 'https://en.wikipedia.org/wiki/Pandian_Superfast_Express')]
