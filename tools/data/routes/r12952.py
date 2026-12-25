"""12952 New Delhi to Mumbai Central, Tejas Rajdhani: the way back of 12951, with an evening past Mathura and a morning down the Gujarat coast.
Stations, rails and everything beside the line come from the research for 12951, turned round."""
from routes.r12627 import parse
from routes.back import back
NAME = 'New Delhi - Mumbai Central Tejas Rajdhani Express'; LIVERY = 'tejas'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
IX, ET = 'https://www.ixigo.com/trains/12952', 'https://etrain.info/train/Mumbai-Rajdhani-12952/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''NDLS New Delhi|0||16:55|1|3
KOTA Kota Junction|465|21:30|21:40|1|2
NAD Nagda Junction|690|23:57|23:59|1|2
RTM Ratlam Junction|731|00:30|00:33|2|4
BRC Vadodara Junction|993|03:40|03:50|2|1
ST Surat|1122|05:13|05:18|2|2
BVI Borivali|1355|07:38|07:40|2|7
BCT Mumbai Central|1384|08:35||2|3''')
NOTES = {'BVI': 'etrain lists platform 5.', 'BCT': 'Station code today is MMCT; the open data uses the older BCT, kept here so both match. etrain lists platform 2.'}
PLACE, WAY, VIA, BIO = back('12951', [t[0] for t in T], ['MTJ', 'BTE', 'SWM', 'RMA', 'DARA', 'SGZ', 'MEP', 'DHD', 'GDA', 'BH', 'BL', 'VAPI', 'PLG', 'VR', 'BSR', 'ADH'])
DROP = ('CRG', 'MYGL', 'BDTS'); TIGHT = (); GRADE = [('RTM', 'GDA', 95)]; RELIEF = [('NDLS', 'MTJ', .3), ('MTJ', 'KOTA', .4), ('KOTA', 'GDA', .4), ('GDA', 'BCT', .2)]
COACHES = 'ENG HCP EOG1 A5-A1 H1 PC B11-B1 EOG2'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 or WAP-5 of Vadodara or Valsad shed'
COACH_NOTE = 'Order from etrain.info (engine, parcel van, power car, A5 to A1, H1, pantry, B11 to B1, power car), the mirror image of 12951; ixigo lists the same passenger coaches. Wikipedia: Tejas LHB rake since 19 July 2021. The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Mumbai_Central%E2%80%93New_Delhi_Tejas_Rajdhani_Express']
BORROW = [('12951', set(), [('NDLS', 'BCT')])]
BORROW_FACTS = {'12951': ['A maze of tracks', "Humayun's Tomb", 'Six years a capital', 'Gandhi was stopped here', 'Flames of the refinery', 'Govardhan', 'The fort that held', 'Winter visitors', 'Pillar of 371', 'A small, old statue', 'Tiger station', 'Cement since 1912', 'Temple on the bend', 'Power by the river', 'Through the pass', 'The Dara viaduct', 'Floors of Kota stone', 'Coriander City', 'One platform, two states', 'The road to Mathura', 'First meeting with the Chambal', 'Head office on the hill', 'Across the Mahi', 'Lights on: a tunnel', 'Over the Anas', 'Railway town', "An emperor's birthplace", 'The long climb', 'Line of 1893', 'The hill of Pavagadh', "The Maharaja's station", 'A palace in a park', 'Its golden neighbour', 'The Silver Jubilee Bridge', 'Over the Tapi', "The fire's earlier home", 'Fruit with a title', 'The little line to Waghai', 'Home of electric engines', 'A fire that never goes out', 'Where the Parsis landed', 'Chikoo country', 'Atomic coast', 'Villages ringed by water', 'Vaitarna in two parts', 'A second crossing', 'Out over Vasai creek', 'Once called Berewla', 'Bandra, 1888', 'Running since 1972', 'Built in 21 months']}
