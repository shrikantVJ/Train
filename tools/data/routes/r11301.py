"""11301 Udyan Express, Mumbai CSMT to Bengaluru by the Bhor Ghat, Solapur and Guntakal"""
from routes.r12627 import parse, DROP as D7
NAME = 'Mumbai CSMT - KSR Bengaluru Udyan Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 700; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
IX, ET = 'https://www.ixigo.com/trains/11301', 'https://etrain.info/train/Udyan-Express-11301/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''CSTM Mumbai CSMT|0||07:55|1|10
DR Dadar|9|08:07|08:10|1|10
KYN Kalyan Junction|53|08:42|08:45|1|4
LNL Lonavala|128|10:33|10:35|1|1
PUNE Pune Junction|192|11:40|11:45|1|3
URI Uruli|220|12:13|12:15|1|2
DD Daund Junction|267|12:55|13:00|1|3
KWV Kurduvadi Junction|376|14:13|14:15|1|3
SUR Solapur Junction|455|15:35|15:40|1|3
AKOR Akalkot Road|490|16:11|16:13|1|1
DUD Dudhani|518|16:35|16:37|1|1
GUR Ganagapur Road|541|16:58|17:00|1|2
GR Kalaburagi Junction|568|17:30|17:35|1|1
SDB Shahabad|594|17:58|18:00|1|3
WADI Wadi Junction|605|18:30|18:35|1|2
NW Nalwar|618|18:49|18:50|1|2
YG Yadgir|643|19:08|19:10|1|1
SADP Saidapur|667|19:24|19:25|1|1
KSN Krishna|687|19:40|19:50|1|1
RC Raichur Junction|712|20:13|20:15|1|1
MALM Mantralayam Road|741|20:43|20:45|1|1
AD Adoni|782|21:18|21:20|1|1
GTL Guntakal Junction|837|22:15|22:25|1|3
ATP Anantapur|905|23:28|23:30|1|4
DMM Dharmavaram Junction|938|00:35|00:40|2|2
SSPN Sathya Sai Prasanthi Nilayam|971|01:10|01:12|2|2
PKD Penukonda|991|01:30|01:31|2|1
HUP Hindupur|1029|01:55|01:57|2|3
GBD Gauribidanur|1052|02:14|02:15|2|3
DBU Doddaballapur|1091|02:50|02:51|2|3
YNK Yelahanka Junction|1112|03:14|03:15|2|1
BNC Bengaluru Cantt|1135|05:08|05:09|2|1
SBC KSR Bengaluru|1139|06:00||2|3''')
NOTES = {'SADP': 'Narayanpet Road in older tables.', 'CSTM': 'Station code today is CSMT; the open data uses the older CSTM, kept here so both match. etrain lists platform 17.', 'GTL': 'etrain prints 833 km and 919 km for Anantapur; ixigo has 837 and 905, which fits the direct line by Khadarpet.', 'GR': 'Code now KLBG, once Gulbarga.', 'DR': 'etrain lists platform 4.'}
DROP = ('LTT', 'RRJ', 'GY', 'PLU', 'NKDO', 'TIM', 'NRPD'); ADD = [('LGRE', 'SADP', 16.570244, 77.250024), ('PDI', 'TKW', 18.85287, 73.35333), ('TKW', 'MHLC', 18.76916, 73.36375), ('GTL', 'HNMN', 15.14918, 77.37691), ('HNMN', 'GPU', 15.08692, 77.39985), ('GPU', 'VPL', 15.04457, 77.44227), ('VPL', 'KDT', 14.98178, 77.54383)]
VIA = ['CSTM', 'DR', 'CLA', 'TNA', 'KYN', 'KJT', 'LNL', 'SVJR', 'PUNE', 'DD', 'KWV', 'SUR', 'GR', 'WADI', 'YG', 'RC', 'AD', 'GTL', 'KDT', 'KLU', 'ATP', 'DMM', 'SSPN', 'PKD', 'HUP', 'DBU', 'YNK', 'BYPL', 'BNC', 'SBC']
TIGHT = [('KJT', 'LNL', 230, 3)]; GRADE = [('KJT', 'LNL', 37), ('TDV', 'MKL', 80), ('GBD', 'BYPL', 80), ('DMM', 'HUP', 95)]; RELIEF = [('KYN', 'KJT', .3), ('KJT', 'LNL', 0), ('LNL', 'DD', .2), ('DD', 'GTL', .4), ('GTL', 'SBC', .25)]
COACHES = 'ENG SLR1 GS1 B3-B1 H1 A3-A1 M2 M1 S8-S1 GS2 EOG'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Kalyan shed'
COACH_NOTE = 'Order from etrain.info (engine, guard and luggage, general, B3 to B1, H1, A3 to A1, M2, M1, S8 to S1, general, power car). ixigo shows nearly the same order with B4 to B1, two A and one M coach. Wikipedia: LHB coaches since November 2019, WAP-7 of Kalyan end to end. The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Udyan_Express']
BIO = [('CSTM', -1, 'mumbai_urban'), ('BUD', 1.5, 'konkan'), ('KJT', 2, 'ghats'), ('LNL', 3, 'deccan_plateau'), ('DEHR', -1, 'urban'), ('LONI', -3, 'bhima_sugarcane'), ('KWV', -2, 'deccan_plateau'), ('GR', -12, 'deccan_limestone'), ('NW', 3, 'raichur_boulder'), ('YG', 4, 'black_cotton'), ('YS', -4, 'raichur_boulder'), ('MALM', 3, 'black_cotton'), ('KDT', 0, 'rayalaseema'), ('GBD', -3, 'raichur_boulder'), ('MKL', 2, 'palar_lakes'), ('YNK', -2, 'urban')]
BORROW = [('22102', {'TKW', 'MHLC', 'KLBG', 'PAA'}, [('TNA', 'GTL')])]
BORROW_FACTS = {'22102': ['Parsik tunnel', 'Kalyan', 'The toy train', 'Two forts, one hill', 'Where lines cross', 'Cotton market', 'Raichur fort', 'Lights at Shaktinagar', 'Krishna', 'Yadgir rock', 'Wadi cement', 'The floor you walked on', 'Tur dal and domes', 'Ganagapur Road', 'Akkalkot', 'Solapur chadar', 'Look for flamingos']}
OLD_NO = '16529'  # its number in the 2016 table
