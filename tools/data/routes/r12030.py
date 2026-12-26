"""12030 Swarna Shatabdi, Amritsar to New Delhi, the way back of 12029"""
from routes.parts import sheet
NAME = 'Amritsar - New Delhi Swarna Shatabdi Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 420; DAYS = 111; DAYS_TEXT = 'every day but Thursday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12030 and https://etrain.info/train/12030/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''ASR|0||16:50|1|1
BEAS|43|17:18|17:20|1|2
JUC|79|17:53|17:56|1|2
PGW|100|18:14|18:16|1|1
LDH|136|18:50|18:55|1|1
RPJ|222|19:52|19:54|1|2
UMB|250|20:26|20:30|1|3
NDLS|448|22:50||1|3''', 'UMB 1, NDLS 8', 'etrain', ())
PARTS = [('12029', 'ASR', 'NDLS')]
COACHES = 'ENG PWR E3-E1 C14-C1 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-5 or WAP-7 of Ghaziabad shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, E3 to E1, C14 to C1, power car); ixigo lists the same seated coaches. Wikipedia: 14 chair cars, 3 executive coaches, 2 generator cars. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12030', 'https://etrain.info/train/12030/schedule', 'https://en.wikipedia.org/wiki/New_Delhi%E2%80%93Amritsar_Swarna_Shatabdi_Express']
SAME = ('12029',)
