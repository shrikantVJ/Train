"""12001 Bhopal Shatabdi, Rani Kamlapati to New Delhi, the way back of 12002"""
from routes.parts import sheet
NAME = 'Rani Kamlapati (Bhopal) - New Delhi Shatabdi Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12001 and https://etrain.info/train/12001/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''RKMP|0||15:10|1|1
BPL|7|15:22|15:25|1|2
BINA|145|17:00|17:02|1|4
LAR|208|17:35|17:36|1|3
VGLJ|297|18:40|18:45|1|4
GWL|395|19:40|19:45|1|2
MRA|433|20:10|20:11|1|2
DHO|461|20:45|20:46|1|3
AGC|513|21:20|21:25|1|2
MTJ|567|22:00|22:01|1|2
NDLS|707|23:50||1|1''', 'GWL 3, DHO 1', 'etrain', ())
PARTS = [('12002', 'HBJ', 'NDLS')]
COACHES = 'ENG PWR C14-C1 E2 E1 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-5 of Ghaziabad shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, C14 to C1, E2, E1, power car); ixigo lists the same seated coaches. Wikipedia: LHB coaches, WAP-5 of Ghaziabad. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12001', 'https://etrain.info/train/12001/schedule', 'https://en.wikipedia.org/wiki/Rani_Kamalapati%E2%80%93New_Delhi_Shatabdi_Express']
SAME = ('12002',)
