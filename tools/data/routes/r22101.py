"""22101 Lokmanya Tilak Terminus to Madurai: the way back of 22102, with the Bhor Ghat in the afternoon and Tamil Nadu by day.
Stations, rails and everything beside the line come from the research for 22102, turned round."""
from routes.r12627 import parse
from routes.back import back
NAME = 'Mumbai LTT - Madurai Express'; LIVERY = 'lhb_red_grey'; LEAD, TAIL = 420, 420; DAYS = 8; DAYS_TEXT = 'Wednesday'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/22101', 'https://etrain.info/train/Ltt-Mdu-Sf-Exp-22101/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''LTT Lokmanya Tilak Terminus|0||13:15|1|6
TNA Thane|18|13:36|13:38|1|7
KYN Kalyan Junction|38|14:02|14:05|1|6
KJT Karjat|84|14:48|14:50|1|1
PUNE Pune Junction|176|16:35|16:40|1|6
DD Daund Junction|252|18:00|18:05|1|3
SUR Solapur Junction|440|20:30|20:35|1|1
KLBG Kalaburagi Junction|553|21:57|22:00|1|2
SDB Shahabad|579|22:40|22:42|1|3
WADI Wadi Junction|589|23:05|23:10|1|2
RC Raichur Junction|697|00:38|00:40|2|1
MALM Mantralayam Road|725|01:03|01:05|2|3
AD Adoni|766|01:38|01:40|2|1
GTL Guntakal Junction|818|02:45|02:50|2|7
GY Gooty Junction|846|03:19|03:20|2|2
HX Kadapa|1002|05:23|05:25|2|1
RJP Razampeta|1053|06:08|06:10|2|1
RU Renigunta Junction|1127|07:50|08:00|2|3
TRT Tiruttani|1185|08:58|09:00|2|3
CJ Kanchipuram|1232|10:03|10:05|2|2
CGL Chengalpattu Junction|1268|10:53|10:55|2|6
MLMR Melmaruvathur|1304|11:24|11:25|2|2
VM Villupuram Junction|1371|12:25|12:30|2|5
VRI Vriddhachalam Junction|1426|13:13|13:15|2|3
TPJ Tiruchchirappalli Junction|1549|15:25|15:30|2|4
DG Dindigul Junction|1643|16:55|17:00|2|4
MDU Madurai Junction|1709|18:30||2|2''')
NOTES = {'LTT': 'etrain lists platform 2.', 'PUNE': 'etrain lists platform 1.', 'MLMR': 'Platform not listed; ours. Stops at Kadapa, Razampeta, Renigunta, Tiruttani and Melmaruvathur are from etrain.', 'MDU': 'etrain lists platform 3.'}
PLACE, WAY, VIA, BIO = back('22102', [t[0] for t in T], ['CLA', 'LNL', 'SVJR', 'KWV', 'YG', 'KDP', 'KPU', 'AJJ', 'TMV', 'TRX', 'ALU', 'VDM', 'SDN'])
DROP = ('DDAP', 'SVF', 'AJJN')  # cabins and junction points, not stations
TIGHT = [('KJT', 'LNL', 230, 3)]; GRADE = [('KJT', 'LNL', 37)]; RELIEF = [('KYN', 'KJT', .3), ('KJT', 'LNL', 0), ('LNL', 'DD', .2), ('DD', 'GTL', .4), ('GTL', 'MDU', .4)]
COACHES = 'ENG EOG GN1 S1-S9 B1-B7 A1 GN2 GN3 SLR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Kalyan shed'
COACH_NOTE = 'Order from etrain.info: the mirror image of 22102, as the rake is never turned. ixigo lists six AC-3 coaches with A1 in front of them. Wikipedia: LHB coaches, WAP-7 of Kalyan. The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Lokmanya_Tilak_Terminus%E2%80%93Madurai_Express']
BORROW = [('22102', set(), [('LTT', 'MDU')])]
BORROW_FACTS = {'22102': ['Fourteen gopurams', 'Over the Vaigai', 'Betel country', 'The wall to the west', 'Sirumalai', 'A fort on one rock', 'Lock town', 'Murukku stop', 'Rockfort', 'Kaveri', 'The great tower', 'Kollidam', 'An ancient dam downstream', 'A town with two names', 'Marudaiyar bridge', 'Cement and seashells', 'A stone tree', 'Vellar', 'Clay country', 'Thenpennai', 'Five ways out', 'Bridge 452', 'Gingee beyond the dark', 'Om Shakti temple', 'Madurantakam lake', 'Vedanthangal', 'Palar', 'Kolavai lake', 'Silk and stone', 'Tiruttani', 'Doorway to Tirupati', 'Seven hills', 'Red sanders forest', 'Mango platform', 'A monument of rock', 'This very train', 'Cheyyeru', 'Vontimitta', 'Papagni', 'Rayalaseema power', 'A hidden gorge', 'Mangapatnam, 1902', 'Chitravathi', 'Tadipatri', 'Gooty fort', 'Where lines cross', 'Cotton market', 'Tungabhadra', 'Where two railways met', 'Raichur fort', 'Lights at Shaktinagar', 'Krishna', 'Yadgir rock', 'Wadi cement', 'The floor you walked on', 'Tur dal and domes', 'Ganagapur Road', 'Akkalkot', 'Solapur chadar', 'Little railway', 'Ujani backwater', 'Look for flamingos', 'Daund', 'Two forts, one hill', 'The toy train', 'Kalyan', 'Parsik tunnel', 'Creek of flamingos']}
