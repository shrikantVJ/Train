"""12124 Deccan Queen, Pune to Mumbai CSMT: the office train, down the Bhor Ghat in the morning light"""
from routes.r12627 import parse
from routes.back import back
import routes.r12123 as Q
NAME = 'Pune - Mumbai CSMT Deccan Queen'; LIVERY = Q.LIVERY; LEAD, TAIL = 700, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
IX, ET = 'https://www.ixigo.com/trains/12124', 'https://etrain.info/train/Deccan-Queen-12124/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''PUNE Pune Junction|0||07:15|1|4
LNL Lonavala|64|08:06|08:07|1|2
DR Dadar|183|10:03|10:05|1|12
CSTM Mumbai CSMT|192|10:25||1|9''')
NOTES = {'CSTM': 'Station code today is CSMT; the open data uses the older CSTM, kept here so both match. etrain lists platform 8.', 'PUNE': 'etrain lists platform 1.', 'DR': 'etrain lists platform 6.'}
PLACE, WAY, VIA, BIO = back('12123', [t[0] for t in T], Q.VIA)
TIGHT, GRADE, RELIEF = Q.TIGHT, Q.GRADE, Q.RELIEF
COACHES = 'ENG PWR D1 C1-C4 DC D2-D8 DL1 EV1'; LOCO = 'WAP-7'; LOCO_REAL = Q.LOCO_REAL
COACH_NOTE = 'Order from etrain.info (engine, power car, D1, C1 to C4, dining car, D2 to D8, DL1, EV1), the mirror image of 12123; ixigo lists nearly the same. Green livery: the nearest one we have. The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Deccan_Queen']
BORROW = [('22102', {'TKW', 'MHLC'}, [('TNA', 'PUNE')])]
BORROW_FACTS = {'22102': ['Chikki halt', 'Tunnel 26', 'Brake test', 'Bhor Ghat', '1 in 37', 'Two forts, one hill', 'The toy train', 'Kalyan', 'Parsik tunnel']}
