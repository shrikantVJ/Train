"""12015 Ajmer Shatabdi, New Delhi to Daurai by Alwar and Jaipur, a morning along the Aravallis"""
from routes.r12627 import parse
NAME = 'New Delhi - Daurai (Ajmer) Shatabdi Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/12015', 'https://etrain.info/train/Ajmer-Shatabdi-12015/schedule'; TIMES = f'Times: {IX} and {ET}, read 25 December 2026; they agree but for the arrival at Jaipur'
T = parse('''NDLS New Delhi|0||06:10|1|10
DEC Delhi Cantt|16|06:38|06:40|1|1
GGN Gurgaon|32|06:56|06:58|1|1
RE Rewari Junction|84|07:45|07:47|1|1
AWR Alwar Junction|158|08:32|08:35|1|2
BKI Bandikui Junction|218|09:19|09:21|1|2
GADJ Gandhinagar Jaipur|303|10:16|10:19|1|2
JP Jaipur Junction|309|10:35|10:45|1|2
KSG Kishangarh|418|12:03|12:05|1|2
AII Ajmer Junction|443|12:50|13:00|1|4
DOZ Daurai|450|13:35||1|1''')
NOTES = {'BKI': 'ixigo lists platform 3.', 'JP': 'Arrival 10:35 from etrain; ixigo lists 10:40.'}
VIA = ['NDLS', 'DEE', 'PTNR', 'DEC', 'GGN', 'GHH', 'PTRD', 'RE', 'BWL', 'KRH', 'AWR', 'RHG', 'BKI', 'DO', 'GADJ', 'JP', 'FL', 'NRI', 'KSG', 'MD', 'AII', 'DOZ']; RELIEF = [('NDLS', 'RE', .15), ('RE', 'DOZ', .3)]
ADD = [('AII', 'DOZ', 26.395479, 74.619596)]  # the 2016 table still ends at Ajmer
COACHES = 'ENG EOG1 C1-C14 E1 E2 EOG2'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-5 or WAP-7 of Ghaziabad shed'
COACH_NOTE = 'Order from etrain.info (engine, power car, C1 to C14, E1, E2, power car); ixigo lists the same coaches. Wikipedia: LHB coaches, WAP-5 or WAP-7 of Ghaziabad. The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/New_Delhi%E2%80%93Daurai_(Ajmer)_Shatabdi_Express']
BIO = [('NDLS', -1, 'urban'), ('GGN', 5, 'gangetic'), ('BKI', 2, 'thar'), ('KWP', -1, 'urban'), ('KKU', 1, 'thar'), ('MD', 0, 'urban'), ('AII', 3, 'thar')]
