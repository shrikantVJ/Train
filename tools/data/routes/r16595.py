"""16595 Panchaganga Express, Bengaluru to Karwar by Hassan, down the Sakleshpur ghat at night and up the coast at dawn"""
from routes.parts import sheet
NAME = 'KSR Bengaluru - Karwar Panchaganga Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/16595 and https://etrain.info/train/16595/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''SBC|0||18:50|1|8
YPR|6|19:00|19:02|1|3
KIGL|73|19:52|19:53|1|2
CNPA|147|20:49|20:50|1|2
HAS|180|21:30|21:40|1|1
SKLR|222|22:20|22:30|1|1
SBHR|332|01:20|01:25|2|2
KBPR|375|02:08|02:10|2|1
BNTL|399|02:39|02:40|2|1
SL|437|03:35|03:37|2|1
MULK|449|03:46|03:48|2|1
UD|495|04:16|04:18|2|1
BKJ|518|04:40|04:42|2|1
KUDA|540|05:05|05:07|2|1
BYNR|587|05:26|05:28|2|1
BTJL|609|05:48|05:50|2|1
MRDW|630|06:04|06:06|2|1
HNA|666|06:24|06:26|2|1
KT|686|06:42|06:44|2|1
GOK|712|06:57|06:59|2|1
ANKL|723|07:10|07:12|2|1
KAWR|763|08:25||2|1''', 'YPR 6, HAS 2, SBHR 1', 'etrain', ())
PARTS = [('gap', 'SBC', 'SL', 'palar_lakes'), ('16345', 'SL', 'KAWR')]
COACHES = 'ENG GRD GN GN GN S1-S7 SE1 ME1 ME2 B1 A1 HA1 GN PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WDP-4D diesel of Krishnarajapuram shed all the way, per Wikipedia'
COACH_NOTE = 'Order from etrain.info (engine, guard, three general, S1 to S7, SE1, ME1, ME2, B1, A1, HA1, general, power car); ixigo has two general at each end. An electric engine is drawn; Wikipedia names a WDP-4D diesel. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/16595', 'https://etrain.info/train/16595/schedule', 'https://en.wikipedia.org/wiki/Panchaganga_Express']
GAPWAY = {('SBC', 'SL'): ['SBC', 'MWM', 'YPR', 'BAW', 'SDVL', 'KIGL', 'SBGA', 'CNPA', 'HAS', 'ALUR', 'SKLR', 'DOGL', 'YDK', 'SBHR', 'BAJE', 'KDBA', 'YDM', 'KNYR', 'NRJ', 'KBPR', 'BNTL', 'SL']}; GAPVIA = ('YPR', 'BAW', 'KIGL', 'CNPA', 'HAS', 'SKLR', 'SBHR', 'KBPR', 'BNTL')
NEWST = {'KIGL': (77.0296, 13.0180), 'SBGA': (76.4908, 12.8680), 'CNPA': (76.3872, 12.8962)}  # opened after the 2016 table; laid on the surveyed rails at the towns
TIGHT = [('SKLR', 'SBHR', 200, 2, 1)]; GRADE = [('SKLR', 'SBHR', 48), ('BAW', 'HAS', 95)]; RELIEF = [('SBC', 'SKLR', .3), ('SKLR', 'SBHR', 0), ('SBHR', 'SL', .1)]
BIO = [('SBC', -1, 'urban'), ('SDVL', 0, 'palar_lakes'), ('KIGL', 8, 'raichur_boulder'), ('CNPA', 0, 'palar_lakes'), ('ALUR', 0, 'kerala'), ('SKLR', 1, 'ghats'), ('SBHR', 1, 'kerala')]
NOTES['SBHR'] = 'The table gives 110 km from Sakleshpur; the rails measure about 55. Fares on the ghat are charged on a longer distance. ' + NOTES.get('SBHR', '')
FACTS = [(('BAW',), 'Five rivers', 'The train is named after the Gangavali near Gokarna and the Panchagangavalli of Udupi. It first ran on 7 March 2020.', 'https://en.wikipedia.org/wiki/Panchaganga_Express')]
