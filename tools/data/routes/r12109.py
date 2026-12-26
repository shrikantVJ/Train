"""12109 Panchavati Express, Mumbai CSMT to Manmad, the evening train up the Thal Ghat"""
from routes.parts import sheet
NAME = 'Mumbai CSMT - Manmad Panchavati Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://etrain.info/train/12109/schedule, read 25 December 2026; https://www.ixigo.com/trains/12109 has the same start and end, a halt at Kasara (20:12) and differs by 1 to 8 minutes at Dadar and Igatpuri'
T, NOTES = sheet('''CSMT|0||18:15|1|14
DR|9|18:28|18:30|1|11
KYN|54|19:07|19:10|1|4
IGP|137|20:42|20:47|1|2
DVL|182|21:23|21:25|1|1
NK|188|21:32|21:35|1|1
NR|219|21:55|21:56|1|1
LS|236|22:10|22:11|1|1
MMR|261|22:50||1|1''', 'CSMT 12, DR 10, NR 2, LS 3, MMR 4', 'ixigo', ())
PARTS = [('12137', 'CSTM', 'MMR')]
COACHES = 'ENG PWR GN GN GN GN GN GN D12-D1 C2 C1 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the pages read'
COACH_NOTE = 'Order from etrain.info (engine, power car, six general, D12 to D1, C2, C1, power car); ixigo lists nine general and D9 to D1. LHB coaches in red and grey are our estimate. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12109/schedule', 'https://www.ixigo.com/trains/12109']

