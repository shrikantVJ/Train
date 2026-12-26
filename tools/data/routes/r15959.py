"""15959 Kamrup Express, Howrah to Dibrugarh by Nabadwip, Azimganj and Rangiya"""
from routes.parts import sheet
NAME = 'Howrah - Dibrugarh Kamrup Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 93; DAYS_TEXT = 'Sun, Tue, Wed, Thu, Sat'; VMAX = 110
TIMES = 'Times: https://etrain.info/train/15959/schedule, read 25 December 2026'
T, NOTES = sheet('''HWH|0||18:35|1|8
BDC|40|19:20|19:25|1|2
ABKA|82|19:53|19:57|1|3
NDAE|105|20:15|20:19|1|3
KWAE|144|21:05|21:10|1|3
SALE|162|21:24|21:26|1|1
KGLE|203|21:47|21:49|1|1
AZ|217|22:21|22:26|1|1
JRLE|252|23:12|23:14|1|1
NILE|272|23:33|23:35|1|1
DGLE|282|23:46|23:48|1|2
NFK|297|00:17|00:22|2|2
MLDT|332|01:15|01:25|2|4
SM|366|01:53|01:55|2|
HCR|387|02:12|02:14|2|2
BOE|420|02:50|02:52|2|
KNE|477|03:35|03:40|2|1
AUB|508|04:03|04:05|2|1
NJP|564|05:15|05:25|2|1
JPE|598|06:03|06:05|2|2
NMX|609|06:18|06:20|2|2
DQG|630|06:35|06:40|2|1
FLK|652|07:10|07:12|2|2
NCB|690|07:55|08:00|2|5
NOQ|709|08:15|08:20|2|1
KAMG|729|08:38|08:40|2|2
GOGH|755|09:00|09:02|2|
FKM|778|09:15|09:17|2|3
KOJ|788|09:30|09:32|2|2
NBQ|816|10:40|10:50|2|3
BNGN|818|11:02|11:04|2|2
SBE|852|11:30|11:32|2|2
BPRD|860|11:40|11:45|2|2
PBL|881|12:02|12:04|2|1
TIHU|891|12:13|12:15|2|1
NLV|908|12:30|12:32|2|1
RNY|925|12:48|12:53|2|2
KYQ|966|14:35|14:40|2|1
GHY|973|15:05|15:20|2|1
CPK|1064|16:43|16:45|2|2
HJI|1108|17:18|17:20|2|2
LKA|1123|17:33|17:35|2|2
LMG|1153|18:30|18:40|2|1
DPU|1185|19:18|19:20|2|1
DMV|1222|19:55|20:05|2|1
SZR|1258|20:52|20:54|2|2
BXP|1268|21:05|21:07|2|1
FKG|1292|22:15|22:17|2|1
MXN|1330|23:05|23:15|2|1
AGI|1358|23:50|23:52|2|1
SLGR|1384|00:30|00:32|3|1
BOJ|1418|01:05|01:07|3|2
NAM|1450|01:32|01:34|3|1
NHK|1462|01:46|01:48|3|1
DJG|1471|02:00|02:02|3|1
NTSK|1487|02:35|02:45|3|2
DBRG|1529|04:10||3|1''', '', 'etrain', ())
PARTS = [('gap', 'HWH', 'NFK', 'gangetic'), ('22301', 'NFK', 'NJP'), ('12345', 'NJP', 'NBQ'), ('12423', 'NBQ', 'DBRG')]
COACHES = 'ENG SLR GN GN GN A2 A1 B6-B1 PC S7-S1 GN GRD'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Howrah shed, WDP-4D of Siliguri shed beyond Guwahati'
COACH_NOTE = 'Order from etrain.info. Wikipedia: LHB coaches; a WAP-7 of Howrah to Guwahati and a WDP-4D diesel of Siliguri beyond, drawn as one electric engine all the way. The red and grey paint is our estimate. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/15959/schedule', 'https://en.wikipedia.org/wiki/Kamrup_Express']
DROP = ('KZPR', 'KZPE', 'HSM', 'NFKS', 'AJLE', 'HJN', 'HWHG', 'SYAE'); GAPVIA = ('SRP', 'BDC', 'ABKA', 'NDAE', 'KWAE', 'SALE', 'KGLE', 'AZ', 'JRLE', 'NILE', 'DGLE')
FACTS = [(('LLH',), 'Kamrup Express', 'It first ran on 1 July 1975, only as far as New Bongaigaon: the broad gauge had not reached Guwahati yet.', 'https://en.wikipedia.org/wiki/Kamrup_Express')]
