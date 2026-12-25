"""22119 Tejas Express, Mumbai to Madgaon: the fast day train down the Konkan"""
from routes.r12627 import parse
import routes.r10103 as K
NAME = 'Mumbai CSMT - Madgaon Tejas Express'; LIVERY = 'tejas'; LEAD, TAIL = 420, 420; DAYS = 127 - 2 - 16; DAYS_TEXT = 'every day but Monday and Thursday, outside the monsoon'; VMAX = 110
IX, ET = 'https://www.ixigo.com/trains/22119', 'https://etrain.info/train/Tejas-Express-22119/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''CSTM Mumbai CSMT|0||05:50|1|9
DR Dadar|9|06:00|06:02|1|10
TNA Thane|34|06:23|06:25|1|5
PNVL Panvel|69|06:48|06:50|1|7
CHI Chiplun|325|09:30|09:32|1|2
RN Ratnagiri|431|11:10|11:15|1|1
KUDL Kudal|626|13:10|13:12|1|1
KRMI Karmali|725|14:10|14:12|1|1
MAO Madgaon Junction|765|15:00||1|1''')
NOTES = {'CSTM': 'Station code today is CSMT; the open data uses the older CSTM, kept here so both match. etrain lists platform 18.', 'DR': 'etrain lists platform 4.', 'CHI': 'etrain lists platform 1. Kilometres south of Roha are the published fare distances, about 40% more than the rails.'}
OLD_NO = '10103'  # the train is newer than the 2016 table; the Mandovi Express takes the same line
VIA, GRADE, RELIEF, BIO, BORROW, BORROW_FACTS, DROP = K.VIA, K.GRADE, K.RELIEF, K.BIO, K.BORROW, K.BORROW_FACTS, K.DROP
COACHES = 'ENG EOG1 C11-C1 E1 EOG2 EV1'; LOCO = 'WAP-7'; LOCO_REAL = 'WDP-4D diesel of Kalyan shed all the way, per Wikipedia'
COACH_NOTE = 'Order from etrain.info (engine, power car, C11 to C1, E1, power car, glass-roofed EV1); ixigo has the same seated coaches. An electric engine is drawn as stand-in. The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Mumbai_CSMT%E2%80%93Madgaon_Tejas_Express']
