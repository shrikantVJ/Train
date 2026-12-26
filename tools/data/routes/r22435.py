"""22435 Vande Bharat, Varanasi to New Delhi by Prayagraj and Kanpur, the way back of 22436"""
from routes.parts import sheet
NAME = 'Varanasi - New Delhi Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 111; DAYS_TEXT = 'every day but Thursday'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/22435 and https://etrain.info/train/22435/schedule, which agree, read 25 December 2026'
T, NOTES = sheet('''BSB|0||15:00|1|1
PRYJ|135|16:30|16:32|1|6
CNB|330|18:30|18:32|1|1
NDLS|771|23:00||1|16''', '', 'etrain', ())
PARTS = [('22436', 'BSB', 'NDLS')]
COACHES = 'ENG C18-C12 E2 E1 C11-C1'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com (C18 to C12, E2, E1, C11 to C1); etrain.info still shows 16 coaches. Wikipedia: 20 coaches since the third generation trainset came on 16 September 2024. The real train is one self-propelled unit; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = ['https://www.ixigo.com/trains/22435', 'https://etrain.info/train/22435/schedule', 'https://en.wikipedia.org/wiki/New_Delhi_%E2%80%93_Varanasi_Vande_Bharat_Express']
SAME = ('22436',)
