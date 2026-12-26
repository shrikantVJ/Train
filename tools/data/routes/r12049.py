"""12049 Gatimaan Express, Jhansi to Hazrat Nizamuddin by Gwalior and Agra"""
from routes.parts import sheet
NAME = 'Jhansi - Hazrat Nizamuddin Gatimaan Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 420; DAYS = 95; DAYS_TEXT = 'every day but Friday'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12049/schedule, read 25 December 2026'
T, NOTES = sheet('''VGLJ|0||15:00|1|7
GWL|98|16:03|16:05|1|2
AGC|216|17:30|17:35|1|3
NZM|403|19:30||1|3''', '', 'etrain', ())
PARTS = [('12050', 'JHS', 'NZM')]
COACHES = 'ENG PWR C8-C5 E2 E1 C4-C1 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-5'
COACH_NOTE = 'Order from etrain.info. Wikipedia: coaches of LHB design, WAP-5 engine. The Shatabdi colours are the nearest we have. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12049/schedule', 'https://en.wikipedia.org/wiki/Gatimaan_Express']

