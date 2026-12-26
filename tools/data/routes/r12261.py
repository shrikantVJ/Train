"""12261 Duronto Express, Mumbai CSMT to Howrah with seven halts on 1,968 km"""
from routes.parts import sheet
NAME = 'Mumbai CSMT - Howrah Duronto Express'; LIVERY = 'duronto'; LEAD, TAIL = 420, 420; DAYS = 29; DAYS_TEXT = 'Sunday, Tuesday, Wednesday and Thursday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12261 and https://etrain.info/train/12261/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''CSMT|0||17:15|1|16
KYN|54|17:59|18:01|1|4
BSL|445|22:55|23:00|1|6
AK|584|00:38|00:40|2|2
NGP|837|04:10|04:15|2|3
R|1139|08:13|08:15|2|6
BSP|1250|09:50|10:00|2|2
TATA|1719|16:10|16:20|2|4
HWH|1968|20:40||2|24''', 'CSMT 18, BSL 5, BSP 3, HWH 20', 'etrain', ())
PARTS = [('12859', 'CSTM', 'HWH')]
COACHES = 'ENG PWR A4-A1 H1 PC B12-B1 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Santragachi shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, A4 to A1, H1, pantry, B12 to B1, power car); ixigo has the same order. Wikipedia: LHB coaches, mostly a WAP-7 of Santragachi. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12261', 'https://etrain.info/train/12261/schedule', 'https://en.wikipedia.org/wiki/Mumbai_CSMT%E2%80%93Howrah_Duronto_Express']
FACTS = [(('BY', 'DR', .5), 'Hardly ever stops', 'This Duronto has run since 29 September 2009. It halts seven times on the 1,968 km to Howrah.', 'https://en.wikipedia.org/wiki/Mumbai_CSMT%E2%80%93Howrah_Duronto_Express')]
