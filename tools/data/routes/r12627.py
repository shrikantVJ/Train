"""12627 Karnataka Express, Bengaluru to New Delhi by Daund and Manmad"""
NAME = 'KSR Bengaluru - New Delhi Karnataka Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 700; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/12627', 'https://etrain.info/train/Karnataka-Exp-12627/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
R = '''SBC KSR Bengaluru|0||19:20|1|1
BNC Bengaluru Cantt|5|19:31|19:32|1|2
YNK Yelahanka Junction|27|20:00|20:02|1|1
HUP Hindupur|111|21:06|21:08|1|1
PKD Penukonda|148|21:34|21:35|1|1
SSPN Sathya Sai Prasanthi Nilayam|168|21:54|21:55|1|1
DMM Dharmavaram Junction|201|22:40|22:45|1|1
ATP Anantapur|235|23:13|23:15|1|1
GTL Guntakal Junction|302|00:25|00:30|2|2
AD Adoni|354|01:13|01:15|2|3
MALM Mantralayam Road|395|02:03|02:05|2|3
RC Raichur Junction|423|02:43|02:45|2|1
YG Yadgir|492|03:38|03:40|2|2
WADI Wadi Junction|531|04:40|04:45|2|4
GR Kalaburagi Junction|567|05:17|05:20|2|3
SUR Solapur Junction|680|07:10|07:15|2|5
KWV Kurduvadi Junction|759|08:18|08:20|2|2
DD Daund Junction|868|10:00|10:05|2|2
ANG Ahilyanagar|952|11:27|11:30|2|1
BAP Belapur|1019|12:38|12:40|2|1
KPG Kopargaon|1063|13:37|13:40|2|1
MMR Manmad Junction|1105|14:50|14:55|2|2
JL Jalgaon Junction|1265|16:40|16:42|2|2
BSL Bhusaval Junction|1289|17:10|17:15|2|5
BAU Burhanpur|1343|18:03|18:05|2|2
KNW Khandwa Junction|1412|19:17|19:20|2|2
ET Itarsi Junction|1596|21:20|21:25|2|1
BPL Bhopal Junction|1694|23:00|23:05|2|2
BINA Bina Junction|1832|01:08|01:10|3|2
JHS V Lakshmibai Jhansi Junction|1985|02:50|02:58|3|4
GWL Gwalior Junction|2082|04:05|04:07|3|2
AGC Agra Cantt|2200|05:35|05:40|3|3
MTJ Mathura Junction|2254|06:20|06:25|3|2
NZM Hazrat Nizamuddin|2388|08:33|08:35|3|2
NDLS New Delhi|2395|09:00||3|6'''
def parse(R):
    o = []
    for l in R.split('\n'): n, k, a, d, day, p = l.split('|'); c, n = n.split(' ', 1); o.append((c, n, int(k), a or None, d or None, int(day), p))
    return o
T = parse(R)
NOTES = {'GTL': 'etrain prints 320 km; ixigo has 302, which fits the direct line by Khadarpet.', 'DD': 'The train changes direction here; we draw a loop west of the station instead of moving the engine to the other end.', 'GR': 'Code now KLBG, once Gulbarga.', 'JHS': 'Code now VGLJ.', 'ANG': 'Ahmednagar until lately.'}
VIA = ['SBC', 'BNC', 'BYPL', 'YNK', 'DBU', 'HUP', 'PKD', 'SSPN', 'DMM', 'ATP', 'KLU', 'KDT', 'GTL', 'AD', 'RC', 'YG', 'WADI', 'GR', 'SUR', 'KWV', 'DD', 'ANG', 'BAP', 'KPG', 'MMR', 'CSN', 'JL', 'BSL', 'BAU', 'KNW', 'KKN', 'HD', 'ET', 'HBD', 'BPL', 'BHS', 'BINA', 'LAR', 'JHS', 'GWL', 'DHO', 'AGC', 'MTJ', 'PWL', 'NZM', 'NDLS']
TIGHT = [('BNI', 'BKA', 300, 4)]; GRADE = [('BNI', 'BKA', 75), ('MKL', 'TDV', 80), ('BYPL', 'GBD', 80), ('HUP', 'DMM', 95), ('SRL', 'VBR', 90), ('ANK', 'MMR', 80)]
RELIEF = [('SBC', 'GTL', .25), ('GTL', 'DD', .4), ('DD', 'MMR', .25), ('MMR', 'BAU', .15), ('BAU', 'KNW', .1), ('KNW', 'HBD', .2), ('HBD', 'BKA', 0), ('BKA', 'NDLS', .3)]
COACHES = 'ENG HCP SLR1 GS1 S1-S7 PC B1-B6 A1 A2 H1 GS2 GS3 EOG'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 or WAP-4'
COACH_NOTE = 'Order from etrain.info (engine, parcel van, guard and luggage, general, S1 to S7, pantry, B1 to B6, A1, A2, H1, two general, power car). ixigo shows the rake the other way round with B1 to B5. Wikipedia: LHB coaches since November 2021, 23 in all. Which end leads on a given day can differ.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Karnataka_Express']
BIO = [('SBC', -1, 'urban'), ('YNK', 2, 'palar_lakes'), ('MKL', -2, 'raichur_boulder'), ('GBD', 3, 'rayalaseema'), ('KDT', 0, 'black_cotton'), ('MALM', -3, 'raichur_boulder'), ('YS', 4, 'black_cotton'), ('YG', -4, 'raichur_boulder'), ('NW', -3, 'deccan_limestone'), ('GR', 12, 'deccan_plateau'), ('KWV', 2, 'bhima_sugarcane'), ('BWD', 0, 'deccan_plateau'), ('RRI', -3, 'bhima_sugarcane'), ('KPG', 5, 'deccan_plateau'), ('CSN', 0, 'black_cotton'), ('MWD', 0, 'bhima_sugarcane'), ('BAU', 3, 'malwa'), ('BNI', 1.5, 'ghats'), ('BKA', 2, 'malwa'), ('BAO', -2, 'gangetic'), ('HET', -3, 'thar'), ('DHO', 2, 'gangetic'), ('FDB', -4, 'urban')]
BORROW = [('22102', {'KLBG', 'PAA'}, [('GTL', 'DD')]), ('12951', set(), [('MTJ', 'NDLS')])]
BORROW_FACTS = {'22102': ['Where lines cross', 'Cotton market', 'Raichur fort', 'Lights at Shaktinagar', 'Krishna', 'Yadgir rock', 'Wadi cement', 'The floor you walked on', 'Tur dal and domes', 'Ganagapur Road', 'Akkalkot', 'Solapur chadar', 'Look for flamingos'], '12951': ['Flames of the refinery', 'Gandhi was stopped here', 'Six years a capital', "Humayun's Tomb"]}
DROP = ('RRJ', 'GY', 'PLU', 'NKDO', 'TIM')  # the 67 km from Anantapur to Guntakal in today's table is the direct line by Khadarpet, not the way through Gooty
ADD = [('KLU', 'KDT', 14.98178, 77.54383), ('KDT', 'VPL', 15.04457, 77.44227), ('VPL', 'GPU', 15.08692, 77.39985), ('GPU', 'HNMN', 15.14918, 77.37691)]
