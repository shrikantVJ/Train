"""58501 Visakhapatnam to Kirandul: over the Eastern Ghats to Araku, then Koraput and Bastar"""
from routes.r12627 import parse
NAME = 'Visakhapatnam - Kirandul Passenger'; LIVERY = 'icf_blue'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 100
IX, ET = 'https://www.ixigo.com/trains/58501', 'https://etrain.info/train/Vskp-Krdl-Passenger-58501/schedule'; TIMES = f'Times: {IX} and {ET}, which agree, read 25 December 2026'
T = parse('''VSKP Visakhapatnam Junction|0||07:00|1|6
MIPM Marripalem|5|07:11|07:12|1|2
SCM Simhachalam|8|07:18|07:20|1|2
PDT Pendurti|17|07:31|07:32|1|3
KTV Kottavalasa Junction|26|07:40|07:42|1|3
MVW Mallividu|35|07:56|07:57|1|3
SUP Shrungavarapukota|52|08:15|08:17|1|2
BDVR Boddavara|60|08:27|08:28|1|2
CMDP Chimidipalli|90|09:25|09:26|1|1
BGHU Borraguhalu|98|09:41|09:46|1|1
KVLS Karakavalasa|110|10:03|10:04|1|1
SMLG Shimiliguda|119|10:28|10:29|1|2
ARK Araku|131|11:00|11:05|1|1
GPJ Gorapur|141|11:19|11:20|1|1
DPC Darliput|153|11:40|11:41|1|1
PFU Padua|163|11:54|11:55|1|1
BHJA Bheja|173|12:09|12:10|1|1
MKRD Machhakunda|184|12:24|12:25|1|2
PBV Paliba|197|12:42|12:43|1|1
SUKU Suku|205|12:53|12:54|1|1
KRPU Koraput Junction|216|13:20|13:30|1|1
MVF Manabar|223|13:42|13:43|1|2
JRT Jarati|232|13:57|13:58|1|1
MVG Maligura|243|14:16|14:17|1|1
CTS Chhatriput|250|14:28|14:29|1|2
JYP Jeypore|257|14:45|14:50|1|1
DIR Dhanapur Orissa|264|15:00|15:01|1|1
KDPA Khadapa|271|15:11|15:12|1|2
CJS Charamula Kusumi|278|15:21|15:22|1|1
KPRR Kotpar Road|290|15:36|15:37|1|1
AGB Ambagaon|297|15:47|15:48|1|1
AGZ Amagura|307|15:59|16:00|1|2
NKX Nakti Semra|315|16:09|16:10|1|1
JDB Jagdalpur|322|16:25|16:30|1|1
KMEZ Kumhar Marenga|330|16:40|16:41|1|2
TPQ Tokopal|339|16:50|16:51|1|2
BDXX Bade Arapur|344|16:58|16:59|1|2
DMK Dilmili|356|17:15|17:16|1|1
SZY Silak Jhori|367|17:33|17:34|1|1
KMSD Kumhar Sadra|377|17:48|17:49|1|2
KKLU Kaklur|389|18:06|18:07|1|2
KWGN Kawargaon|401|18:24|18:25|1|2
DBF Dabpal|410|18:37|18:38|1|2
GIZ Gidam|420|18:52|18:53|1|1
DWZ Dantewara|428|19:03|19:04|1|1
KMLR Kamalur|440|19:23|19:24|1|1
BHNS Bhansi|453|19:44|19:45|1|1
BCHL Bacheli|463|20:03|20:05|1|1
KRDL Kirandul|471|21:00||1|2''')
NOTES = {'TPQ': 'Both timetables spell it Topokal.'}
ADD = [('SUP', 'BDVR', 18.175095, 83.112494), ('JDB', 'KMEZ', 19.038845, 81.94987), ('BCHL', 'KRDL', 18.63806, 81.25889)]; DROP = ('KRDL',)  # stops the 2016 list of this train lacks; places from the same open data; Kirandul is misplaced there, its place is from https://en.wikipedia.org/wiki/Kirandul_railway_station
VIA = ['VSKP', 'SCM', 'PDT', 'KTV', 'SUP', 'BDVR', 'SLPM', 'TXD', 'CMDP', 'BGHU', 'KVLS', 'SMLG', 'ARK', 'DPC', 'PFU', 'MKRD', 'PBV', 'KRPU', 'JRT', 'MVG', 'CTS', 'JYP', 'KDPA', 'KPRR', 'JDB', 'BDXX', 'DMK', 'SZY', 'KKLU', 'DBF', 'DWZ', 'KMLR', 'BHNS', 'BCHL', 'KRDL']
TIGHT = [('BDVR', 'ARK', 205, 3, 1), ('ARK', 'KRPU', 250, 4), ('KRPU', 'JYP', 205, 3), ('BDXX', 'KRDL', 250, 4)]; GRADE = [('BDVR', 'ARK', 55), ('MVF', 'JYP', 60), ('BDXX', 'SZY', 80), ('DWZ', 'KRDL', 80)]; RELIEF = [('VSKP', 'BDVR', .15), ('BDVR', 'ARK', 0), ('ARK', 'KRDL', 0)]
COACHES = 'ENG GRD GN1 D1-D3 EV3 GN2 S1 GN3 GN4 SLR EV1 EV2'; LOCO = 'WAP-7'; LOCO_REAL = 'WAG-7, per the page of the line\'s express'
COACH_NOTE = 'Order from etrain.info (engine, guard, general, D1 to D3, DE1, general, S1, two general, guard and luggage, two glass-roofed coaches). DE1 is drawn as a chair car. A WAP-7 is drawn as stand-in. The order on a given day can change.'
COACH_SRC = [ET, IX, 'https://en.wikipedia.org/wiki/Visakhapatnam%E2%80%93Kirandul_Express']
BIO = [('VSKP', -1, 'urban'), ('SCMN', 1, 'odisha_coast'), ('SUP', 3, 'seshachalam'), ('SLPM', -6, 'ghats'), ('SMLG', 1, 'seshachalam'), ('ARK', 6, 'palar_lakes'), ('MVF', 3, 'seshachalam'), ('JYP', -1, 'odisha_coast'), ('BDXX', 3, 'seshachalam'), ('KWGN', 0, 'odisha_coast'), ('KMLR', 0, 'seshachalam')]
