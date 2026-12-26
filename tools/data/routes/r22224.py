"""22224 Vande Bharat, Sainagar Shirdi to Mumbai CSMT, down the Thal Ghat in the evening, the way back of 22223"""
from routes.parts import sheet
NAME = 'Sainagar Shirdi - Mumbai CSMT Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 123; DAYS_TEXT = 'every day but Tuesday'; VMAX = 110
TIMES = 'Times: https://etrain.info/train/22224/schedule, read 25 December 2026; https://www.ixigo.com/trains/22224 gives the same days and coaches but no halts'
T, NOTES = sheet('''SNSI|0||17:45|1|1
NK|156|19:33|19:35|1|3
KYN|290|21:45|21:47|1|5
TNA|310|22:06|22:08|1|6
DR|334|22:28|22:30|1|12
CSMT|343|22:50||1|12''', '', 'etrain', ())
PARTS = [('22223', 'SNSI', 'CSTM')]
COACHES = 'ENG C14-C8 E2 E1 C7-C1'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from etrain.info and ixigo.com (C14 to C8, E2, E1, C7 to C1). The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://etrain.info/train/22224/schedule']
SAME = ('22223',)
NOTES['KYN'] = 'Platform not printed; platform 5 assumed.'
