"""12259 Duronto Express, Sealdah to Bikaner by the Grand Chord, Delhi, Loharu and Churu"""
from routes.parts import sheet
NAME = 'Sealdah - Bikaner Duronto Express'; LIVERY = 'duronto'; LEAD, TAIL = 420, 420; DAYS = 27; DAYS_TEXT = 'Sunday, Monday, Wednesday and Thursday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12259, read 25 December 2026'
T, NOTES = sheet('''SDAH|0||17:00|1|14
DHN|266|20:30|20:35|1|2
KQR|388|21:45|21:47|1|4
DDU|667|01:20|01:27|2|4
CNB|1015|05:25|05:30|2|3
NDLS|1455|11:00|11:15|2|9
LHU|1630|13:50|13:53|2|3
SDLP|1680|14:27|14:30|2|4
CUR|1738|15:15|15:20|2|2
RTGH|1780|15:52|15:55|2|2
SDGH|1845|16:37|16:39|2|2
BKN|1918|18:35||2|2''', '', 'etrain', ())
PARTS = [('12313', 'SDAH', 'NDLS'), ('12015', 'NDLS', 'RE'), ('gap', 'RE', 'BKN', 'thar')]
COACHES = 'ENG B12-B1 PC H1 A4-A1'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Howrah or Sealdah shed'
COACH_NOTE = 'Order from ixigo.com (engine, B12 to B1, pantry, H1, A4 to A1); etrain.info shows the same coaches the other way round. Wikipedia: LHB coaches, WAP-7 of Howrah or Sealdah. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12259', 'https://en.wikipedia.org/wiki/Sealdah%E2%80%93Bikaner_Duronto_Express']
GAPWAY = {('RE', 'BKN'): ['RE', 'NNU', 'DZB', 'KNNK', 'BJWS', 'MHRG', 'ZP', 'STNL', 'SAWN', 'LHU', 'PVZ', 'RMB', 'HR', 'SDLP', 'DKWA', 'HYL', 'DKX', 'ASLU', 'CUR', 'DEP', 'JOH', 'MIO', 'RTGH', 'RJR', 'BGRM', 'BIGA', 'SDGH', 'BS', 'SDF', 'NPS', 'BKN']}; GAPVIA = ('MHRG', 'LHU', 'SDLP', 'CUR', 'RTGH', 'SDGH'); RELIEF = [('RE', 'BKN', .3)]
FACTS = [(('BNXR',), 'Duronto', 'This Duronto first ran on 18 September 2009, from Sealdah to New Delhi. Since 24 February 2020 it goes on to Bikaner.', 'https://en.wikipedia.org/wiki/Sealdah%E2%80%93Bikaner_Duronto_Express')]
