"""12723 Telangana Express, Hyderabad to New Delhi by Kazipet, Nagpur and Bhopal"""
from routes.parts import sheet
NAME = 'Hyderabad - New Delhi Telangana Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12723, read 25 December 2026'
T, NOTES = sheet('''HYB|0||06:00|1|5
SC|10|06:20|06:25|1|1
KZJ|142|07:53|07:55|1|1
RDM|234|09:29|09:30|1|1
MCI|248|09:45|09:46|1|1
BPA|268|10:04|10:05|1|1
SKZR|306|10:39|10:40|1|1
BPQ|376|11:55|12:00|1|4
CD|390|12:15|12:17|1|2
NGP|587|15:20|15:25|1|1
BPL|983|21:45|21:55|1|2
VGLJ|1274|01:16|01:24|2|5
GWL|1371|02:45|02:47|2|2
AGC|1489|04:25|04:27|2|2
MTJ|1543|05:05|05:10|2|2
BVH|1647|07:06|07:08|2|3
NZM|1676|07:33|07:35|2|2
NDLS|1683|08:00||2|5''', '', 'etrain', ())
PARTS = [('gap', 'HYB', 'HSP', 'raichur_boulder'), ('12621', 'HSP', 'NDLS')]
COACHES = 'ENG GN GN H1 A2 A1 B6-B1 PC S6-S1 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Lallaguda shed'
COACH_NOTE = 'Order from ixigo.com (engine, two general, H1, A2, A1, B6 to B1, pantry, S6 to S1, two general). Wikipedia: LHB coaches since 15 July 2019, WAP-7 of Lallaguda. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12723', 'https://en.wikipedia.org/wiki/Telangana_Express']
DROP = ('KZJT', 'SJVP', 'JET'); GAPVIA = ('BMT', 'SC', 'BN', 'KZJ')
RMIN = 520; RELIEF = [('HYB', 'HSP', .3)]
BIO = [('HYB', -1, 'urban'), ('GT', -2, 'raichur_boulder'), ('KZJ', -3, 'black_cotton')]
FACTS = [(('KQD',), 'The Blue Bullet', 'Born on 3 October 1976 as the Andhra Pradesh Express, it wore Oxford blue with a gold band. It took its new name in 2015.', 'https://en.wikipedia.org/wiki/Telangana_Express')]
