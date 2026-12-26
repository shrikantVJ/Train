"""12127 Intercity Express, Mumbai CSMT to Pune in the morning"""
from routes.parts import sheet
NAME = 'Mumbai CSMT - Pune Intercity Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 700; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://etrain.info/train/12127/schedule and https://www.ixigo.com/trains/12127, which agree, read 25 December 2026'
T, NOTES = sheet('''CSMT|0||06:40|1|8
DR|9|06:46|06:48|1|4
TNA|34|07:08|07:10|1|5
LNL|128|08:48|08:50|1|1
SVJR|190|09:39|09:40|1|1
PUNE|192|10:00||1|4''', 'DR 10, SVJR 2', 'ixigo', ())
PARTS = [('12123', 'CSTM', 'PUNE')]
COACHES = 'ENG GRD D1-D6 C1 C2 D7-D9 GN GN GN PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the pages read'
COACH_NOTE = 'Order from etrain.info (engine, guard, D1 to D6, C1, C2, D7 to D9, three general, power car); ixigo has D10 and two general. LHB coaches in red and grey are our estimate. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12127/schedule', 'https://www.ixigo.com/trains/12127']

