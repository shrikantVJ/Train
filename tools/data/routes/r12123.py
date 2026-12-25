"""12123 Deccan Queen, Mumbai CSMT to Pune over the Bhor Ghat"""
NAME = 'Mumbai CSMT - Pune Deccan Queen'; LIVERY = 'garibrath'; LEAD, TAIL = 420, 700; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
IX, ET = 'https://www.ixigo.com/trains/12123', 'https://etrain.info/train/Deccan-Queen-12123/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = [('CSTM', 'Mumbai CSMT', 0, None, '17:10', 1, '9'), ('KJT', 'Karjat', 100, '18:33', '18:35', 1, '1'), ('LNL', 'Lonavala', 128, '19:18', '19:20', 1, '1'), ('SVJR', 'Shivajinagar', 190, '20:09', '20:10', 1, '2'), ('PUNE', 'Pune Junction', 192, '20:25', None, 1, '5')]
NOTES = {'CSTM': 'Station code today is CSMT; the open data uses the older CSTM, kept here so both match.', 'KJT': 'Halt for bankers.'}
DROP = ('LTT',); VIA = ['CSTM', 'DR', 'CLA', 'TNA', 'KYN', 'KJT', 'LNL', 'SVJR', 'PUNE']; TIGHT = [('KJT', 'LNL', 230, 3)]; GRADE = [('KJT', 'LNL', 37)]; RELIEF = [('KJT', 'LNL', 0), ('LNL', 'SVJR', .15), ('KYN', 'KJT', .3)]
COACHES = 'ENG EV1 DL1 D8-D2 DC C4-C1 D1 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WCAM-3, WCAM-2 or WAP-7 of Kalyan shed'
COACH_NOTE = 'Order from etrain.info (engine, EV1, DL1, D8 to D2, pantry, C4 to C1, D1, power car); ixigo lists the same seated coaches. Wikipedia: LHB coaches since June 2022, Vistadome, dining car, dark green with brown and yellow curves. The green livery here is the nearest one we have. Order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Deccan_Queen']
BIO = [('CSTM', -1, 'mumbai_urban'), ('BUD', 1.5, 'konkan'), ('KJT', 2, 'ghats'), ('LNL', 3, 'deccan_plateau'), ('DEHR', -1, 'urban')]
BORROW = [('22102', {'TKW', 'MHLC'}, [('TNA', 'PUNE')])]
BORROW_FACTS = {'22102': ['Parsik tunnel', 'Kalyan', 'The toy train', 'Two forts, one hill']}
ADD = [('PDI', 'TKW', 18.85287, 73.35333), ('TKW', 'MHLC', 18.76916, 73.36375)]  # ghat stations missing from the 2016 table, places from route22102
