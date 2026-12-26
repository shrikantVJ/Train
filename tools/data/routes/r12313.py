"""12313 Sealdah to New Delhi Rajdhani by the Grand Chord"""
from routes.parts import sheet
NAME = 'Sealdah - New Delhi Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12313/schedule and https://www.ixigo.com/trains/12313, which agree, read 25 December 2026'
T, NOTES = sheet('''SDAH|0||16:50|1|12
DGR|165|18:38|18:40|1|3
ASN|207|19:06|19:10|1|4
DHN|266|20:20|20:25|1|3
GAYA|464|22:57|23:00|1|1
DDU|667|01:13|01:20|2|8
CNB|1015|05:15|05:20|2|2
NDLS|1455|10:50||2|14''', 'NDLS 13', 'ixigo', ())
PARTS = [('gap', 'SDAH', 'DKAE', 'urban'), ('12301', 'DKAE', 'NDLS')]
COACHES = 'ENG PWR B1-B14 PC H1 A1-A3 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Sealdah shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, B1 to B14, pantry, H1, A1 to A3, power car); ixigo has the same order with A4. Wikipedia: LHB coaches since 23 August 2006, a WAP-7 of Sealdah. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12313/schedule', 'https://www.ixigo.com/trains/12313', 'https://en.wikipedia.org/wiki/Sealdah_Rajdhani_Express']
DROP = ('NKG', 'KGK', 'CCRL', 'CCLW', 'BLYG'); GAPVIA = ('BNXR', 'DDJ', 'DAKE', 'BLYH')
FACTS = [(('DDJ',), 'Queen of Eastern Railway', 'That is the nickname of this train. The first Sealdah Rajdhani left for New Delhi on 1 July 2000.', 'https://en.wikipedia.org/wiki/Sealdah_Rajdhani_Express')]
