"""12431 Trivandrum Rajdhani, Thiruvananthapuram to Delhi along the Konkan coast, the longest Rajdhani run (timetable outside the monsoon)"""
from routes.parts import sheet
NAME = 'Thiruvananthapuram - Hazrat Nizamuddin Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 52; DAYS_TEXT = 'Tuesday, Thursday and Friday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12431 and https://etrain.info/train/12431/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''TVC|0||19:15|1|5
QLN|65|20:11|20:13|1|2
ALLP|149|21:33|21:35|1|1
ERS|206|22:30|22:35|1|1
TCR|280|23:48|23:50|1|2
SRR|313|00:45|00:50|2|7
CLT|399|01:57|02:00|2|4
CAN|488|03:12|03:15|2|1
KGQ|574|04:14|04:15|2|2
MAJN|621|05:20|05:25|2|1
UD|702|06:40|06:42|2|1
KAWR|969|09:00|09:02|2|1
MAO|1051|10:00|10:10|2|1
SWV|1161|11:30|11:32|2|1
RN|1386|13:55|14:00|2|2
PNVL|1748|17:52|17:55|2|5
BSR|1815|19:30|19:35|2|6
ST|2030|22:15|22:18|2|1
BRC|2159|23:51|23:59|2|3
RTM|2421|03:47|03:50|3|5
KOTA|2687|06:45|06:55|3|1
NZM|3144|12:30||3|7''', 'TVC 2, SRR 5, CLT 1, MAJN 2, KAWR 2, MAO 2, NZM 5', 'etrain', ())
PARTS = [('16345', 'TVC', 'DTVL'), ('gap', 'DTVL', 'BSR', 'konkan'), ('12951', 'BSR', 'NZM')]
COACHES = 'ENG PWR H2 H1 A5-A1 PC B12-B1 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 or WAP-5 of Ghaziabad, Tughlakabad or Vadodara shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, H2, H1, A5 to A1, pantry, B12 to B1, power car); ixigo has the same order. Wikipedia: LHB coaches, WAP-7 or WAP-5. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12431', 'https://etrain.info/train/12431/schedule', 'https://en.wikipedia.org/wiki/Thiruvananthapuram_Rajdhani_Express']
FACTS = [(('KCVL',), 'The longest Rajdhani', 'No other Rajdhani runs as far. The first one left on 3 July 1993. By the rails it is about 2,850 km to Delhi.', 'https://en.wikipedia.org/wiki/Thiruvananthapuram_Rajdhani_Express')]
DROP = ('DIVA', 'DWJN', 'UBCN')
