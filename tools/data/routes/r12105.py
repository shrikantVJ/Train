"""12105 Vidarbha Express, Mumbai CSMT to Gondia"""
from routes.parts import sheet
NAME = 'Mumbai CSMT - Gondia Vidarbha Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12105/schedule and https://www.ixigo.com/trains/12105, read 25 December 2026; they differ by 13 minutes at Badnera, where etrain is used'
T, NOTES = sheet('''CSMT|0||19:05|1|18
DR|9|19:17|19:20|1|5
TNA|34|19:43|19:45|1|5
KYN|54|20:04|20:07|1|4
IGP|137|21:30|21:35|1|1
NK|188|22:22|22:25|1|2
MMR|261|23:23|23:25|1|2
CSN|328|00:13|00:15|2|2
JL|420|01:23|01:25|2|3
BSL|445|02:00|02:05|2|6
MKU|495|02:48|02:50|2|2
NN|523|03:10|03:12|2|2
SEG|547|03:38|03:40|2|2
AK|584|04:15|04:20|2|2
MZR|622|04:48|04:50|2|2
BD|663|05:45|05:50|2|2
CND|692|06:13|06:15|2|2
DMN|709|06:30|06:32|2|2
PLO|729|06:48|06:50|2|2
WR|758|07:12|07:15|2|1
AJNI|834|08:22|08:24|2|1
NGP|837|08:55|09:00|2|3
KP|851|09:22|09:24|2|2
BRD|899|09:53|09:55|2|2
TMR|917|10:08|10:10|2|2
TRO|938|10:23|10:25|2|2
G|967|11:15||2|5''', 'CSMT 14, DR 10, CND 1, KP 1, TRO 1', 'ixigo', ())
PARTS = [('12859', 'CSTM', 'G')]
COACHES = 'ENG DL2 D3 D2 S10-S1 B5-B1 A3-A1 HA1 D1 DL1'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Ajni shed'
COACH_NOTE = 'Order from etrain.info (engine, DL2, D3, D2, S10 to S1, B5 to B1, A3 to A1, HA1, D1, DL1). ixigo lists six sleepers and two M coaches, Wikipedia seven sleepers. LHB coaches, WAP-7 of Ajni per Wikipedia. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12105/schedule', 'https://www.ixigo.com/trains/12105', 'https://en.wikipedia.org/wiki/Vidarbha_Express']
FACTS = [(('BY', 'DR', .5), 'To Vidarbha', 'The train is named after the region around Nagpur, where it once ended. It was the first air-braked rake of the Nagpur division.', 'https://en.wikipedia.org/wiki/Vidarbha_Express')]
