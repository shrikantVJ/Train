"""22228 Vande Bharat, Guwahati to New Jalpaiguri, the way back of 22227"""
from routes.parts import sheet
NAME = 'Guwahati - New Jalpaiguri Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 123; DAYS_TEXT = 'every day but Tuesday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/22228, read 25 December 2026'
T, NOTES = sheet('''GHY|0||16:30|1|2
KYQ|7|16:40|16:42|1|1
RNY|48|17:05|17:07|1|1
BPRD|113|17:50|17:52|1|1
NBQ|157|18:25|18:27|1|5
KOJ|185|18:50|18:51|1|1
GOGH|218|19:14|19:15|1|1
NOQ|264|19:46|19:47|1|2
NCB|283|20:00|20:01|1|3
NJP|409|22:00||1|5''', '', 'etrain', ())
PARTS = [('22227', 'GHY', 'NJP')]
COACHES = 'ENG C7 C6 E1 C5-C1'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com (C7, C6, E1, C5 to C1). Wikipedia: 8 coaches. The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://www.ixigo.com/trains/22228', 'https://en.wikipedia.org/wiki/New_Jalpaiguri%E2%80%93Guwahati_Vande_Bharat_Express']
SAME = ('22227',)
