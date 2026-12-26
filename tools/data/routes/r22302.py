"""22302 Vande Bharat, New Jalpaiguri to Howrah, the way back of 22301"""
from routes.parts import sheet
NAME = 'New Jalpaiguri - Howrah Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 119; DAYS_TEXT = 'every day but Wednesday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/22302, read 25 December 2026'
T, NOTES = sheet('''NJP|0||14:55|1|4
KNE|88|15:46|15:48|1|2
BOE|145|16:28|16:30|1|1
MLDT|233|17:45|17:48|1|1
BHP|415|20:03|20:05|1|2
HWH|561|22:30||1|6''', '', 'etrain', ())
PARTS = [('22301', 'NJP', 'HWH')]
COACHES = 'ENG C14-C8 E2 E1 C7-C1'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com (C14 to C8, E2, E1, C7 to C1). The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://www.ixigo.com/trains/22302', 'https://en.wikipedia.org/wiki/Howrah%E2%80%93New_Jalpaiguri_Vande_Bharat_Express']
SAME = ('22301',)
