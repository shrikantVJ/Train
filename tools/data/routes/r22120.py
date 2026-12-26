"""22120 Tejas Express, Madgaon to Mumbai Dadar, the way back of 22119"""
from routes.parts import sheet
NAME = 'Madgaon - Mumbai Dadar Tejas Express'; LIVERY = 'tejas'; LEAD, TAIL = 420, 420; DAYS = 109; DAYS_TEXT = 'every day but Monday and Thursday, outside the monsoon'; VMAX = 110
TIMES = 'Times: https://etrain.info/train/22120/schedule and https://www.ixigo.com/trains/22120, which agree, read 25 December 2026'
T, NOTES = sheet('''MAO|0||15:35|1|3
KRMI|41|16:05|16:07|1|1
KUDL|140|17:02|17:04|1|1
RN|335|18:55|19:00|1|2
CHI|441|20:10|20:12|1|1
PNVL|697|22:25|22:27|1|5
TNA|732|23:05|23:07|1|6
DR|757|23:30||1|6''', 'PNVL 6, DR 12', 'ixigo', ())
PARTS = [('22119', 'MAO', 'DR')]
COACHES = 'ENG EV1 PWR E1 C1-C11 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WDP-4D diesel of Kalyan shed all the way, per Wikipedia'
COACH_NOTE = 'Order from etrain.info (engine, glass-roofed EV1, power car, E1, C1 to C11, power car); ixigo has the same seated coaches. An electric engine is drawn; Wikipedia names a WDP-4D diesel. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/22120/schedule', 'https://www.ixigo.com/trains/22120', 'https://en.wikipedia.org/wiki/Mumbai_CSMT%E2%80%93Madgaon_Tejas_Express']
SAME = ('22119',)
NOTES['DR'] = 'Both pages end the run at Dadar, not at CSMT. ' + NOTES['DR']
