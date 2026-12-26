"""12345 Saraighat Express, Howrah to Guwahati by Malda, New Jalpaiguri and the Naranarayan Setu"""
from routes.parts import sheet
NAME = 'Howrah - Guwahati Saraighat Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12345/schedule and https://www.ixigo.com/trains/12345, which agree, read 25 December 2026'
T, NOTES = sheet('''HWH|0||16:05|1|9
BWN|95|16:57|16:59|1|1
BHP|146|17:48|17:53|1|1
SNT|179|18:19|18:21|1|3
RPH|207|18:50|18:52|1|2
NFK|293|20:31|20:33|1|3
MLDT|328|21:20|21:30|1|2
KNE|473|23:28|23:30|1|1
NJP|561|01:05|01:15|2|1
DQG|626|02:20|02:22|2|1
FLK|649|02:46|02:48|2|2
NCB|687|03:18|03:20|2|4
NOQ|705|03:40|03:42|2|1
KOJ|784|04:38|04:40|2|2
NBQ|812|05:45|05:55|2|1
GLPT|892|06:35|06:37|2|1
KYQ|1014|08:58|09:03|2|1
GHY|1020|09:40||2|1''', 'HWH 15, BWN 2, MLDT 4, NJP 4, NBQ 6', 'ixigo', ())
PARTS = [('22301', 'HWH', 'NJP'), ('22227', 'NJP', 'NBQ'), ('gap', 'NBQ', 'KYQ', 'assam'), ('22227', 'KYQ', 'GHY')]
COACHES = 'ENG SLR GN GN S1-S7 PC B1-B5 A1 A2 HA1 GN GN GRD VP'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Howrah or Siliguri Junction shed'
COACH_NOTE = 'Order from etrain.info (engine, guard and luggage, two general, S1 to S7, pantry, B1 to B5, A1, A2, HA1, two general, guard, parcel van); ixigo has the same passenger coaches. Wikipedia: 22 LHB coaches, WAP-7 of Howrah or Siliguri. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12345/schedule', 'https://www.ixigo.com/trains/12345', 'https://en.wikipedia.org/wiki/Saraighat_Express']
FACTS = [(('LLH',), 'A battle and a bridge', 'Saraighat is where the Ahoms beat the Mughals on the Brahmaputra. The train, begun on 6 July 1995, bears the name.', 'https://en.wikipedia.org/wiki/Saraighat_Express')]
