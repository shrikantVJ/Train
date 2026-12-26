"""22230 Vande Bharat, Madgaon to Mumbai CSMT up the Konkan"""
from routes.parts import sheet
NAME = 'Madgaon - Mumbai CSMT Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 95; DAYS_TEXT = 'every day but Friday'; VMAX = 110
TIMES = 'Times: https://etrain.info/train/22230/schedule, read 25 December 2026'
T, NOTES = sheet('''MAO|0||14:40|1|
THVM|65|15:20|15:22|1|
KKW|179|16:18|16:20|1|
RN|335|17:35|17:40|1|
KHED|482|18:55|18:57|1|
PNVL|697|20:48|20:50|1|
TNA|732|21:35|21:37|1|
DR|757|22:05|22:07|1|
CSMT|765|22:30||1|''', '', 'etrain', ())
PARTS = [('22229', 'MAO', 'CSTM')]
COACHES = 'ENG C1-C5 E1 C6 C7'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from etrain.info (C1 to C5, E1, C6, C7). The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://etrain.info/train/22230/schedule']

