"""12346 Saraighat Express, Guwahati to Howrah by the Naranarayan Setu, the way back of 12345"""
from routes.parts import sheet
NAME = 'Guwahati - Howrah Saraighat Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12346, read 25 December 2026'
T, NOTES = sheet('''GHY|0||12:40|1|1
KYQ|7|12:55|13:00|1|1
GLPT|129|14:38|14:40|1|2
NBQ|209|15:30|15:40|1|6
KOJ|237|16:00|16:02|1|1
NOQ|316|17:05|17:07|1|2
NCB|334|17:30|17:32|1|3
FLK|372|18:02|18:04|1|1
DQG|395|18:28|18:30|1|2
NJP|460|19:55|20:05|1|6
KNE|547|21:05|21:07|1|2
MLDT|693|23:38|23:48|1|3
NFK|727|00:20|00:22|2|2
RPH|814|01:38|01:40|2|1
SNT|842|02:02|02:04|2|4
BHP|874|02:29|02:31|2|2
BWN|926|03:28|03:30|2|5
HWH|1020|05:20||2|9''', '', 'etrain', ())
PARTS = [('12345', 'GHY', 'HWH')]
COACHES = 'ENG GN GN HA1 A2 A1 B5-B1 PC S7-S1 GN GN'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Howrah or Siliguri Junction shed'
COACH_NOTE = 'Order from ixigo.com (engine, two general, HA1, A2, A1, B5 to B1, pantry, S7 to S1, two general). Wikipedia: 22 LHB coaches, WAP-7 of Howrah or Siliguri. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12346', 'https://en.wikipedia.org/wiki/Saraighat_Express']
SAME = ('12345',)
