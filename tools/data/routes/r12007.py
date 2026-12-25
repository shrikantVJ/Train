"""12007 Chennai Central - Mysuru Shatabdi by Katpadi and Bengaluru, a morning in daylight"""
from routes.r12627 import parse
NAME = 'Chennai Central - Mysuru Shatabdi Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 420; DAYS = 127 - 16; DAYS_TEXT = 'every day but Thursday'; VMAX = 110
IX, ET = 'https://www.ixigo.com/trains/12007', 'https://etrain.info/train/Shatabdi-Exp-12007/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''MAS Chennai Central|0||06:00|1|7
KPD Katpadi Junction|130|07:28|07:30|1|1
SBC KSR Bengaluru|362|10:30|10:35|1|6
MYS Mysuru Junction|500|13:00||1|6''')
NOTES = {'MAS': 'etrain lists platform 2.', 'SBC': 'etrain lists platform 7.'}
VIA = ['MAS', 'PER', 'AVD', 'TRL', 'AJJ', 'SHU', 'WJR', 'KPD', 'GYM', 'AB', 'JTJ', 'KPN', 'BWT', 'MLO', 'KJM', 'BNC', 'SBC', 'KGI', 'RMGM', 'MAD', 'MYA', 'S', 'MYS']
GRADE = [('JTJ', 'BSM', 65), ('BSM', 'SBC', 90), ('SBC', 'MYS', 80)]; RELIEF = [('MAS', 'KPD', .2), ('KPD', 'JTJ', .25), ('JTJ', 'BWT', .05), ('BWT', 'MYS', .2)]
COACHES = 'ENG EOG1 C12-C1 E2 E1 K1 EOG2'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 or WAP-5 of Royapuram or Erode shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, C12 to C1, E2, E1, K1, power car); ixigo lists the same seated coaches. Wikipedia: LHB coaches since 2013, one Anubhuti coach (K1). The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Chennai_Central%E2%80%93Mysore_Shatabdi_Express']
BIO = [('MAS', -1, 'urban'), ('PAB', 1, 'tn_coast_plain'), ('MLPM', 0, 'tn_dry_plain'), ('KPD', 6, 'palar_lakes'), ('PU', -3, 'raichur_boulder'), ('BWT', -3, 'palar_lakes'), ('WFD', -2, 'urban'), ('KGI', 3, 'palar_lakes'), ('BID', 5, 'raichur_boulder'), ('CPT', 3, 'palar_lakes'), ('MYA', -4, 'bhima_sugarcane'), ('NHY', 2, 'urban')]
DROP = ('MNGT', 'SGWF', 'VPY')
