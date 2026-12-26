"""10104 Mandovi Express, Madgaon to Mumbai CSMT on the Konkan Railway (timetable outside the monsoon), the way back of 10103"""
from routes.parts import sheet
NAME = 'Madgaon - Mumbai CSMT Mandovi Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/10104 and https://etrain.info/train/10104/schedule, which agree, read 25 December 2026; the monsoon timetable (June to October) is slower'
T, NOTES = sheet('''MAO|0||09:15|1|3
KRMI|41|09:44|09:46|1|1
THVM|65|10:06|10:08|1|1
PERN|80|10:20|10:22|1|1
SWV|111|10:40|10:42|1|1
KUDL|140|11:02|11:04|1|1
SNDD|154|11:15|11:17|1|1
KKW|179|11:30|11:32|1|1
VBW|222|11:56|11:58|1|1
RAJP|246|12:20|12:22|1|1
ADVI|291|13:20|13:22|1|1
RN|335|14:25|14:30|1|2
SGR|382|15:02|15:04|1|1
CHI|441|15:34|15:36|1|1
KHED|482|16:06|16:08|1|1
MNI|578|17:06|17:08|1|1
PNVL|697|18:57|19:00|1|5
TNA|732|20:37|20:40|1|8
DR|757|21:07|21:10|1|12
CSMT|765|21:45||1|17''', 'MAO 1, CHI 2, TNA 6, CSMT 18', 'etrain', ())
PARTS = [('10103', 'MAO', 'CSTM')]
COACHES = 'ENG GRD GN GN S1-S7 PC HA1 A1 B1-B4 M1 M2 GN GN PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Kalyan, WAP-4 or WAG-5 of Bhusaval'
COACH_NOTE = 'Order from etrain.info (engine, guard, two general, S1 to S7, pantry, HA1, A1, B1 to B4, M1, M2, two general, power car); ixigo has the same order with M3. Wikipedia: LHB coaches. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/10104', 'https://etrain.info/train/10104/schedule', 'https://en.wikipedia.org/wiki/Mandovi_Express']
SAME = ('10103',)
