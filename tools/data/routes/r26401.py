"""26401 Vande Bharat, Jammu Tawi to Srinagar: the Shivalik tunnels, Katra, the Anji and Chenab bridges, the Pir Panjal tunnel and the Kashmir valley"""
from routes.r12627 import parse
NAME = 'Jammu Tawi - Srinagar Vande Bharat Express'; LIVERY = 'vandebharat'; LEAD, TAIL = 420, 420; DAYS = 127 - 4; DAYS_TEXT = 'every day but Tuesday'; VMAX = 110
IX, ET = 'https://www.ixigo.com/trains/26401', 'https://etrain.info/train/Vande-Bharat-Exp-26401/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''JAT Jammu Tawi|0||06:20|1|6
UHP Martyr Captain Tushar Mahajan (Udhampur)|54|07:39|07:41|1|1
SVDK Shri Mata Vaishno Devi Katra|78|08:05|08:10|1|1
REAI Reasi|97|08:28|08:30|1|2
BAHL Banihal|190|09:56|09:58|1|1
SINA Srinagar|269|11:10||1|3''')
NOTES = {'JAT': 'etrain lists platform 7.', 'UHP': 'Udhampur until September 2023; code now MCTM, the older UHP is kept.', 'REAI': 'etrain lists platform 1.', 'BAHL': 'Between Bakkal and Banihal our rails are about 14% shorter than the real line, which bends more inside its tunnels.', 'SINA': 'The station is at Nowgam, 8 km from the city centre. etrain lists platform 1.'}
WAY = ['JAT', 'BLA', 'SGRR', 'MNWL', 'RMJK', 'UHP']  # known to the 2016 table; the rest opened later: places from the published kilometres laid along the surveyed rails
NEWLINE = [('UHP', 'SVDK', 32.98159, 74.93512), ('SVDK', 'REAI', 33.10922, 74.89361), ('REAI', 'BAKK', 33.15809, 74.8739), ('BAKK', 'DUGA', 33.17088, 74.9554), ('DUGA', 'SWKE', 33.17453, 75.03717), ('SWKE', 'SGDN', 33.26429, 75.13269), ('SGDN', 'SMBR', 33.29707, 75.20672), ('SMBR', 'KARI', 33.38015, 75.13039), ('KARI', 'BAHL', 33.45092, 75.18881), ('BAHL', 'HRSB', 33.56726, 75.19344), ('HRSB', 'QG', 33.58881, 75.15745), ('QG', 'SDUA', 33.67051, 75.13751), ('SDUA', 'ANT', 33.73837, 75.10727), ('ANT', 'BJBA', 33.78768, 75.07668), ('BJBA', 'PJGM', 33.84204, 75.03948), ('PJGM', 'ATPA', 33.88761, 74.9921), ('ATPA', 'RPAP', 33.93071, 74.95077), ('RPAP', 'KAPE', 33.95345, 74.91304), ('KAPE', 'PMPE', 33.99614, 74.89462), ('PMPE', 'SINA', 34.02363, 74.84819)]
ADD = NEWLINE
VIA = ['JAT', 'BLA', 'SGRR', 'MNWL', 'RMJK', 'UHP', 'SVDK', 'REAI', 'BAKK', 'SGDN', 'SMBR', 'BAHL', 'QG', 'ANT', 'SINA']
GRADE = [('JAT', 'QG', 75)]; RELIEF = [('JAT', 'QG', 0), ('QG', 'SINA', .05)]; TIGHT = [('JAT', 'UHP', 330, 3)]
COACHES = 'ENG C1-C7 E1 E2 C8-C18'; LOCO = 'WAP-7'; LOCO_REAL = 'no separate engine: motors under the coaches, a driving cab at each end'
COACH_NOTE = 'Order from ixigo.com and etrain.info (C1 to C7, E1, E2, C8 to C18). Grown from 8 to 20 coaches when the run was extended to Jammu on 2 May 2026 (indiatvnews.com). The real train is one self-propelled unit with heated windscreens; an engine and LHB chair cars are drawn as stand-in.'
COACH_SRC = [IX, ET, 'https://www.indiatvnews.com/business/news/srinagar-jammu-vande-bharat-train-check-train-number-timings-route-and-other-details-2026-04-30-1039464']
BIO = [('JAT', -1, 'urban'), ('JAT', 4, 'himalaya_foot')]
