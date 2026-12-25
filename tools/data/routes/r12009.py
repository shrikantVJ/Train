"""12009 Mumbai Central - Ahmedabad Shatabdi, a morning up the coast"""
from routes.r12627 import parse
NAME = 'Mumbai Central - Ahmedabad Shatabdi Express'; LIVERY = 'shatabdi'; LEAD, TAIL = 420, 700; DAYS = 126; DAYS_TEXT = 'every day but Sunday'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/12009', 'https://etrain.info/train/Shatabdi-Exp-12009/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''BCT Mumbai Central|0||06:20|1|1
BVI Borivali|30|06:43|06:45|1|6
VAPI Vapi|170|08:05|08:07|1|1
ST Surat|263|09:21|09:24|1|1
BH Bharuch Junction|322|10:02|10:04|1|3
BRC Vadodara Junction|392|10:54|10:59|1|2
ANND Anand Junction|427|11:30|11:32|1|3
ND Nadiad Junction|446|11:46|11:48|1|2
ADI Ahmedabad Junction|491|12:40||1|1''')
NOTES = {'BCT': 'Station code today is MMCT; the open data uses the older BCT, kept here so both match.', 'ND': 'etrain lists platform 3.'}
VIA = ['BCT', 'BVI', 'BSR', 'PLG', 'VAPI', 'BL', 'ST', 'BH', 'BRC', 'ANND', 'ND', 'ADI']
COACHES = 'ENG EV2 EOG1 C1-C13 K1 E1-E3 EOG2 EV1'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 or WAP-5 of Vadodara shed'
COACH_NOTE = 'Order from etrain.info (engine, EV2, power car, C1 to C13, K1, E1 to E3, power car, EV1); ixigo lists the same seated coaches without the glass-roofed ones. Wikipedia: LHB coaches, WAP-7 or WAP-5 of Vadodara, first Shatabdi with a Vistadome coach at both ends. The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Mumbai_Central%E2%80%93Ahmedabad_Shatabdi_Express']
BIO = [('BCT', -1, 'mumbai_urban'), ('BYR', 1.2, 'konkan'), ('NIG', 1.7, 'mumbai_urban'), ('VR', 2.5, 'konkan'), ('BIM', 2.5, 'bhima_sugarcane'), ('KSB', 2, 'black_cotton'), ('BRC', 8, 'bhima_sugarcane'), ('MAN', -3, 'urban')]
BORROW = [('12951', set(), [('BCT', 'BRC')])]
BORROW_FACTS = {'12951': ['Built in 21 months', 'Running since 1972', 'Bandra, 1888', 'Once called Berewla', 'Out over Vasai creek', 'A second crossing', 'Vaitarna in two parts', 'Villages ringed by water', 'Atomic coast', 'Chikoo country', 'Where the Parsis landed', 'A fire that never goes out', 'Home of electric engines', 'The little line to Waghai', 'Fruit with a title', "The fire's earlier home", 'Over the Tapi', 'The Silver Jubilee Bridge', 'Its golden neighbour', 'A palace in a park', "The Maharaja's station"]}
DROP = ('BDTS', 'MYGL')
