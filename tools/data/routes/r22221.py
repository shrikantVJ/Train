"""22221 Rajdhani Express, Mumbai CSMT to Hazrat Nizamuddin by Nashik, Bhusaval and Bhopal"""
from routes.parts import sheet
NAME = 'Mumbai CSMT - Hazrat Nizamuddin Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/22221, read 25 December 2026'
T, NOTES = sheet('''CSMT|0||16:00|1|18
KYN|54|16:43|16:45|1|4
NK|188|18:17|18:19|1|2
JL|420|20:43|20:45|1|3
BSL|445|21:15|21:17|1|5
BPL|850|01:55|02:00|2|2
VGLJ|1141|05:06|05:11|2|4
GWL|1238|06:09|06:11|2|2
AGC|1356|07:30|07:32|2|3
NZM|1543|09:55||2|5''', '', 'etrain', ())
PARTS = [('12137', 'CSTM', 'NZM')]
COACHES = 'ENG B12-B1 PC H1 A1-A5'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from ixigo.com. LHB coaches, Rajdhani red, as on the Rajdhanis researched before. The order on a given day can change. Power cars are not listed there.'
COACH_SRC = ['https://www.ixigo.com/trains/22221']

