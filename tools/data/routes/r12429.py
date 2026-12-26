"""12429 Lucknow to New Delhi AC Superfast by Bareilly and Moradabad"""
from routes.parts import sheet
NAME = 'Lucknow - New Delhi AC Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12429/schedule, read 25 December 2026'
T, NOTES = sheet('''LKO|0||23:30|1|1
SPN|165|01:57|01:59|2|3
BE|236|02:54|02:56|2|2
MB|326|04:30|04:35|2|4
GZB|467|06:45|06:47|2|3
NDLS|493|07:30||2|9''', '', 'etrain', ())
PARTS = [('gap', 'LKO', 'GZB', 'gangetic'), ('12017', 'GZB', 'NDLS')]
COACHES = 'ENG PWR B1-B9 M1-M3 A1-A6 H1 BE1 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from etrain.info. The LHB coaches in red and grey are our estimate. All coaches are air conditioned. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12429/schedule']
GAPWAY = {('LKO', 'GZB'): ['LKO', 'AMG', 'KKJ', 'MLD', 'DIL', 'RBD', 'SAN', 'UTA', 'DLQ', 'BLM', 'BGH', 'MST', 'KAR', 'HRI', 'KUF', 'BEG', 'TDP', 'AJI', 'AIG', 'KH', 'PRPM', 'ROZA', 'SPN', 'BTRA', 'TLH', 'MK', 'BLPU', 'TSA', 'PMR', 'RYS', 'CHTI', 'BE', 'CBJ', 'PKRA', 'BTO', 'DAN', 'NRS', 'MIL', 'DUN', 'DAM', 'SAR', 'RMU', 'MPH', 'DLP', 'KGF', 'MB', 'LPB', 'HKP', 'KIV', 'AMRO', 'KFPR', 'MHHR', 'GJL', 'KHE', 'GGB', 'GMS', 'SMBL', 'QXR', 'BBO', 'HPU', 'KKMB', 'PKW', 'DS', 'MFH', 'GZB']}; GAPVIA = ('AMG', 'SAN', 'BLM', 'HRI', 'ROZA', 'SPN', 'TLH', 'BE', 'RMU', 'MB', 'AMRO', 'GJL', 'GMS', 'HPU', 'PKW')
