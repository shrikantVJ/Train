"""12423 Dibrugarh Rajdhani, Dibrugarh to New Delhi by Guwahati, New Jalpaiguri, Barauni and Patliputra"""
from routes.parts import sheet
NAME = 'Dibrugarh - New Delhi Rajdhani Express'; LIVERY = 'rajdhani'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://www.ixigo.com/trains/12423, read 25 December 2026; the kilometre figure at Dibrugarh on that page is out of line with the rest'
T, NOTES = sheet('''DBRG|0||20:35|1|1
NTSK|45|21:20|21:30|1|1
MXN|202|23:40|23:45|1|1
FKG|240|00:45|00:47|2|1
DMV|310|02:00|02:07|2|1
DPU|347|02:42|02:44|2|1
LMG|379|03:15|03:20|2|4
CPK|469|04:36|04:38|2|1
GHY|560|06:20|06:35|2|1
RNY|607|07:28|07:30|2|1
NBQ|717|09:00|09:10|2|5
KOJ|744|09:50|09:52|2|1
NCB|842|10:58|11:00|2|3
NJP|968|13:05|13:15|2|6
KNE|1055|14:20|14:22|2|2
KIR|1151|16:20|16:30|2|5
NNA|1208|17:08|17:10|2|2
MNE|1266|18:03|18:05|2|1
BJU|1331|19:05|19:15|2|4
PPTA|1439|21:30|21:40|2|1
DNR|1445|21:56|21:58|2|3
DDU|1647|00:53|01:00|3|4
PRYJ|1800|02:50|02:52|3|2
CNB|1994|04:55|05:00|3|3
NDLS|2435|10:30||3|15''', '', 'etrain', ())
PARTS = [('gap', 'DBRG', 'GHY', 'assam'), ('22227', 'GHY', 'NJP'), ('22301', 'NJP', 'BOE'), ('gap', 'BOE', 'BJU', 'gangetic'), ('gap', 'BJU', 'MGS', 'gangetic'), ('12301', 'MGS', 'NDLS')]
COACHES = 'ENG H1 A5-A1 PC BE1 B12-B1'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-7 of Ghaziabad or Tughlakabad shed'
COACH_NOTE = 'Order from ixigo.com (engine, H1, A5 to A1, pantry, BE1, B12 to B1). Wikipedia: LHB coaches, WAP-7 of Ghaziabad or Tughlakabad. Power cars and guard coaches are not listed there. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/12423', 'https://en.wikipedia.org/wiki/Dibrugarh_Rajdhani_Express']
DROP = ('TSKG', 'RXRX', 'EOCM', 'MGSO', 'KIRB', 'BJUP')
GAPWAY = {('DBRG', 'GHY'): ['DBRG', 'CKW', 'LHL', 'DKM', 'CHB', 'PNT', 'NTSK', 'TSKG', 'SPGN', 'CGF', 'BDT', 'DJG', 'NHK', 'BTZ', 'NAM', 'BFD', 'BRNR', 'SPK', 'LPTA', 'BOJ', 'SFR', 'LXA', 'MUGN', 'SLGR', 'NZR', 'MZA', 'NMT', 'AGI', 'SLX', 'LH', 'NCH', 'MEG', 'MXN', 'KQY', 'TTB', 'CFG', 'KXL', 'FKG', 'OTN', 'JMI', 'BHGN', 'BXP', 'SZR', 'NJN', 'CJA', 'BXJ', 'KHKT', 'DMV', 'RXRX', 'RXR', 'DSR', 'DLDE', 'DPU', 'NLN', 'LCT', 'BRLF', 'LMG', 'LMGS', 'PKB', 'LKG', 'HWX', 'LKA', 'DHRY', 'HJI', 'JGJN', 'JMK', 'KWM', 'LPN', 'CPK', 'TGE', 'DML', 'SNBR', 'AJRE', 'JID', 'BRHU', 'KKET', 'TTLA', 'DGU', 'PNB', 'TKC', 'PHI', 'NNGE', 'NMY', 'NGC', 'GHY'],
 ('BOE', 'BJU'): ['BOE', 'MFA', 'SRI', 'MENP', 'JAU', 'BHNP', 'SI', 'GRR', 'DNQ', 'NYT', 'KIRB', 'KIR', 'SMO', 'CRR', 'BKHR', 'KUE', 'KTRH', 'NNA', 'KHQ', 'BIGH', 'THB', 'NNR', 'BRKB', 'BRKD', 'PSR', 'GAI', 'MSK', 'CDBN', 'MNE', 'KGG', 'UMNR', 'SKJ', 'SANH', 'LKN', 'DPL', 'LAK', 'BGS', 'SHHT', 'TIL', 'BEHT', 'BJUP', 'BJU'],
 ('BJU', 'MGS'): ['BJU', 'TGA', 'BCA', 'VPN', 'HBP', 'MOG', 'NNNL', 'SPP', 'MNO', 'SDG', 'DES', 'CSR', 'AYRN', 'HJP', 'SEE', 'PPTA', 'DNR', 'NEO', 'GNHI', 'SDE', 'PATL', 'BTA', 'PAIL', 'VHCH', 'KWR', 'KUA', 'JMIR', 'ARA', 'JGWL', 'KRS', 'KYA', 'XSAN', 'RNTE', 'BEA', 'ASJP', 'BYN', 'SKRI', 'RPR', 'VKDH', 'TWG', 'DURE', 'BUE', 'BXR', 'PWXP', 'CSA', 'BQW', 'GMR', 'KKRH', 'BWH', 'USK', 'DLN', 'DRV', 'ZNA', 'BHCL', 'DHA', 'TLAM', 'SLD', 'KCA', 'EOCM', 'MGSO', 'MGMY', 'MGS']}
GAPVIA = ('NTSK', 'DJG', 'SLGR', 'MXN', 'FKG', 'DMV', 'DPU', 'LMG', 'HJI', 'CPK', 'JID', 'KIR', 'KUE', 'NNA', 'MNE', 'KGG', 'BCA', 'SPP', 'HJP', 'SEE', 'DNR', 'ARA', 'BXR', 'DLN')
RELIEF = [('DBRG', 'GHY', .15), ('BOE', 'MGS', .1)]
FACTS = [(('CKW', 'DKM', .5), 'Rajdhani of the east', 'It first ran on 26 October 1996, as far as Guwahati. Today it leaves Dibrugarh every day.', 'https://en.wikipedia.org/wiki/Dibrugarh_Rajdhani_Express')]
NOTES['PPTA'] = 'The train crosses the Ganga by the Digha to Sonpur bridge, so it calls here and not at Patna Junction.'
