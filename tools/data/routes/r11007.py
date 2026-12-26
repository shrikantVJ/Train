"""11007 Deccan Express, Mumbai CSMT to Pune with a glass-roofed coach"""
from routes.parts import sheet
NAME = 'Mumbai CSMT - Pune Deccan Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 700; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://etrain.info/train/11007/schedule and https://www.ixigo.com/trains/11007, which agree, read 25 December 2026'
T, NOTES = sheet('''CSMT|0||07:00|1|8
DR|9|07:11|07:13|1|10
TNA|34|07:33|07:35|1|5
KYN|54|07:53|07:55|1|5
NRL|87|08:24|08:25|1|1
KJT|100|08:42|08:44|1|1
LNL|128|09:38|09:40|1|1
TGN|158|10:09|10:10|1|1
KK|186|10:34|10:35|1|1
SVJR|190|10:44|10:45|1|2
PUNE|192|11:05||1|4''', 'CSMT 12, KYN 4', 'ixigo', ())
PARTS = [('12123', 'CSTM', 'PUNE')]
COACHES = 'ENG PWR GN GN GN GN GN C3-C1 D5-D1 GRD EV1'; LOCO = 'WAP-7'; LOCO_REAL = 'electric; a WDP-4D diesel of Pune since April 2025 per Wikipedia'
COACH_NOTE = 'Order from etrain.info (engine, power car, five general, C3 to C1, D5 to D1, guard, glass-roofed EV1); ixigo has D6. Wikipedia: LHB rake with a Vistadome coach. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/11007/schedule', 'https://www.ixigo.com/trains/11007', 'https://en.wikipedia.org/wiki/Deccan_Express']

