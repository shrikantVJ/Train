"""22225 Vande Bharat, Mumbai CSMT to Solapur, up the Bhor Ghat in the afternoon, the way back of 22226"""
from routes.parts import sheet
NAME = 'Mumbai CSMT - Solapur Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 119; DAYS_TEXT = 'every day but Wednesday'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/22225 and https://etrain.info/train/22225/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''CSMT|0||16:05|1|12
DR|9|16:15|16:17|1|10
TNA|34|16:33|16:35|1|5
KYN|54|16:48|16:50|1|4
PUNE|192|19:10|19:15|1|2
DD|267|20:13|20:15|1|3
KWV|376|21:28|21:30|1|3
SUR|455|22:40||1|5''', 'CSMT 9, KYN 5, SUR 2', 'etrain', ())
PARTS = [('22226', 'CSTM', 'SUR')]
COACHES = 'ENG C18-C12 E2 E1 C11-C1'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com (C18 to C12, E2, E1, C11 to C1); etrain.info has E2 and E1 between C8 and C7. The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://www.ixigo.com/trains/22225', 'https://etrain.info/train/22225/schedule']
SAME = ('22226',)
