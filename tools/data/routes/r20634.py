"""20634 Vande Bharat, Thiruvananthapuram to Kasaragod by Kottayam"""
from routes.parts import sheet
NAME = 'Thiruvananthapuram - Kasaragod Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 111; DAYS_TEXT = 'every day but Thursday'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/20634, read 25 December 2026'
T, NOTES = sheet('''TVC|0||05:15|1|1
QLN|65|06:03|06:05|1|2
CNGR|126|06:51|06:53|1|3
KTYM|161|07:18|07:21|1|1
ERN|223|08:17|08:20|1|1
TCR|295|09:20|09:23|1|2
SRR|327|10:02|10:04|1|7
CLT|413|11:03|11:05|1|4
CAN|502|12:03|12:05|1|1
KGQ|588|13:20||1|3''', '', 'etrain', ())
PARTS = [('20633', 'TVC', 'KGQ')]
COACHES = 'ENG C1-C11 E1 E2 C12-C18'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com (C1 to C11, E1, E2, C12 to C18). The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://www.ixigo.com/trains/20634']

