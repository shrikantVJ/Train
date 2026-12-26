"""22222 Rajdhani Express, Hazrat Nizamuddin to Mumbai CSMT by Bhopal, Bhusaval and Nashik"""
from routes.parts import sheet
NAME = 'Hazrat Nizamuddin - Mumbai CSMT Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/22222/schedule, read 25 December 2026'
T, NOTES = sheet('''NZM|0||16:55|1|5
AGC|188|18:45|18:47|1|1
GWL|306|20:08|20:10|1|1
VGLJ|403|21:28|21:33|1|2
BPL|694|00:35|00:40|2|1
BSL|1093|05:15|05:17|2|
JL|1117|05:38|05:40|2|2
NK|1350|08:08|08:10|2|3
KYN|1484|10:13|10:15|2|5
CSMT|1537|11:15||2|18''', '', 'etrain', ())
PARTS = [('22221', 'NZM', 'CSTM')]
COACHES = 'ENG GRD A5-A1 H1 PC B1-B12'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from etrain.info. LHB coaches, Rajdhani red, as on the Rajdhanis researched before. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/22222/schedule']

