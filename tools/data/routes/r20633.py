"""20633 Vande Bharat, Kasaragod to Thiruvananthapuram by Kottayam"""
from routes.parts import sheet
NAME = 'Kasaragod - Thiruvananthapuram Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 111; DAYS_TEXT = 'every day but Thursday'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/20633 (25 December 2026); https://etrain.info/train/20633/schedule has Shoranur at 17:44 and Kozhikode at 16:33'
T, NOTES = sheet('''KGQ|0||14:30|1|3
CAN|86|15:28|15:30|1|3
CLT|175|16:28|16:30|1|3
SRR|261|17:28|17:30|1|4
TCR|294|18:00|18:03|1|1
ERN|366|19:12|19:15|1|2
KTYM|428|20:10|20:13|1|2
CNGR|463|20:44|20:46|1|1
QLN|524|21:32|21:34|1|1
TVC|588|22:40||1|1''', '', 'etrain', ())
PARTS = [('16345', 'KGQ', 'ERN'), ('12625', 'ERN', 'TVC')]
COACHES = 'ENG C18-C12 E2 E1 C11-C1'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com (C18 to C12, E2, E1, C11 to C1). The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://www.ixigo.com/trains/20633', 'https://etrain.info/train/20633/schedule']

