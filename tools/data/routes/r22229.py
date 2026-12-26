"""22229 Vande Bharat, Mumbai CSMT to Madgaon down the Konkan"""
from routes.parts import sheet
NAME = 'Mumbai CSMT - Madgaon Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 95; DAYS_TEXT = 'every day but Friday'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/22229, read 25 December 2026'
T, NOTES = sheet('''CSMT|0||05:25|1|8
DR|9|05:32|05:34|1|10
TNA|34|05:52|05:54|1|5
PNVL|69|06:25|06:27|1|7
KHED|284|08:24|08:26|1|1
RN|431|09:45|09:50|1|2
KKW|587|11:02|11:04|1|2
THVM|701|12:03|12:05|1|2
MAO|765|13:10||1|4''', '', 'etrain', ())
PARTS = [('22119', 'CSTM', 'MAO')]
COACHES = 'ENG C7 C6 E1 C5-C1'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com (C7, C6, E1, C5 to C1). The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://www.ixigo.com/trains/22229']

