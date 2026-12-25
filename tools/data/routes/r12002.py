"""12002 Bhopal Shatabdi, New Delhi to Rani Kamlapati: the first Shatabdi, all in daylight"""
from routes.r12627 import parse
NAME = 'New Delhi - Rani Kamlapati (Bhopal) Shatabdi Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 700; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/12002', 'https://etrain.info/train/Bhopal-Shtbdi-12002/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''NDLS New Delhi|0||06:00|1|1
MTJ Mathura Junction|141|07:19|07:20|1|1
AGC Agra Cantt|195|07:50|07:55|1|1
DHO Dhaulpur Junction|247|08:39|08:40|1|2
MRA Morena|275|08:57|08:58|1|1
GWL Gwalior Junction|313|09:23|09:28|1|1
JHS V Lakshmibai Jhansi Junction|410|10:45|10:50|1|1
LAR Lalitpur Junction|500|11:42|11:43|1|2
BINA Bina Junction|563|12:40|12:42|1|3
BPL Bhopal Junction|701|14:12|14:15|1|1
HBJ Rani Kamlapati|707|14:40||1|1''')
NOTES = {'DHO': 'ixigo lists platform 4.', 'JHS': 'Code now VGLJ.', 'HBJ': 'Habibganj until 2021; code now RKMP.'}
VIA = ['NDLS', 'NZM', 'PWL', 'MTJ', 'AGC', 'DHO', 'MRA', 'GWL', 'JHS', 'LAR', 'BINA', 'BHS', 'BPL', 'HBJ']; RELIEF = [('NDLS', 'HBJ', .3)]
COACHES = 'ENG EOG1 E1 E2 C1-C14 EOG2'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-5 of Ghaziabad shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, E1, E2, C1 to C14, power car); ixigo lists the same seated coaches. Wikipedia: LHB coaches, WAP-5 of Ghaziabad. A WAP-7 is drawn as stand-in. The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Rani_Kamalapati%E2%80%93New_Delhi_Shatabdi_Express']
BIO = [('NDLS', -1, 'urban'), ('FDB', 4, 'gangetic'), ('DHO', -2, 'thar'), ('HET', 3, 'gangetic'), ('BAO', 2, 'malwa'), ('BPL', -3, 'urban')]
BORROW = [('12951', set(), [('MTJ', 'NDLS')])]
BORROW_FACTS = {'12951': ['Flames of the refinery', 'Gandhi was stopped here', 'Six years a capital', "Humayun's Tomb"]}
ADD = [('BPL', 'HBJ', 23.22212, 77.43943)]  # the 2016 table still ends at Bhopal
