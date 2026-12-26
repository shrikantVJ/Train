"""12008 Shatabdi, Mysuru to Chennai Central by Bengaluru and Katpadi, the way back of 12007"""
from routes.parts import sheet
NAME = 'Mysuru - Chennai Central Shatabdi Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 420; DAYS = 111; DAYS_TEXT = 'every day but Thursday'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/12008 and https://etrain.info/train/12008/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''MYS|0||14:15|1|6
SBC|139|16:05|16:10|1|7
KPD|371|19:23|19:25|1|2
MAS|500|21:25||1|2''', 'MAS 1', 'etrain', ())
PARTS = [('12007', 'MYS', 'MAS')]
COACHES = 'ENG PWR K1 E1 E2 C1-C12 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 or WAP-5 of Royapuram or Erode shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, K1, E1, E2, C1 to C12, power car); ixigo lists the same seated coaches. Wikipedia: LHB coaches since 2013, one Anubhuti coach. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12008', 'https://etrain.info/train/12008/schedule', 'https://en.wikipedia.org/wiki/Chennai_Central%E2%80%93Mysore_Shatabdi_Express']
SAME = ('12007',)
