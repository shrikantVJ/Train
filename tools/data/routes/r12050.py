"""12050 Gatimaan Express, Hazrat Nizamuddin to Jhansi by Agra and Gwalior"""
from routes.parts import sheet
NAME = 'Hazrat Nizamuddin - Jhansi Gatimaan Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 420; DAYS = 95; DAYS_TEXT = 'every day but Friday'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12050/schedule, read 25 December 2026'
T, NOTES = sheet('''NZM|0||08:10|1|4
AGC|188|09:50|09:55|1|1
GWL|306|11:07|11:09|1|1
VGLJ|403|12:35||1|6''', '', 'etrain', ())
PARTS = [('12002', 'NZM', 'JHS')]
COACHES = 'ENG PWR C1-C4 E1 E2 C5-C8 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-5'
COACH_NOTE = 'Order from etrain.info. Wikipedia: coaches of LHB design, WAP-5 engine. The Shatabdi colours are the nearest we have. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12050/schedule', 'https://en.wikipedia.org/wiki/Gatimaan_Express']
FACTS = [(('OKA',), 'Gatimaan Express', 'On 5 April 2016 it first ran to Agra, at up to 160 km/h. Since June 2024 the limit is 130, until the Kavach safety system is in.', 'https://en.wikipedia.org/wiki/Gatimaan_Express')]
