"""16346 Netravati Express, Thiruvananthapuram to Mumbai LTT along the west coast (timetable outside the monsoon), the way back of 16345"""
from routes.parts import sheet
NAME = 'Thiruvananthapuram - Mumbai LTT Netravati Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 110
TIMES = 'Times: https://www.ixigo.com/trains/16346 as far as Thane, https://etrain.info/train/16346/schedule for the end at Lokmanya Tilak Terminus (17:05) and the platforms, read 25 December 2026; the monsoon timetable (June to October) is slower'
T, NOTES = sheet('''TVC|0||09:15|1|3
VAK|41|09:51|09:52|1|1
QLN|65|10:22|10:25|1|2
KPY|92|10:49|10:50|1|1
KYJ|106|11:06|11:08|1|1
HAD|119|11:22|11:23|1|1
AMPA|137|11:41|11:42|1|2
ALLP|149|11:52|11:55|1|1
SRTL|173|12:15|12:16|1|2
ERS|206|13:10|13:15|1|1
AWY|225|13:38|13:40|1|3
DINR|247|14:00|14:01|1|2
TCR|280|14:30|14:33|1|2
SRR|313|16:20|16:25|1|7
KTU|343|16:54|16:55|1|1
TIR|358|17:13|17:15|1|1
PGI|374|17:29|17:30|1|1
CLT|399|18:00|18:05|1|4
BDJ|445|18:38|18:40|1|2
TLY|467|18:58|19:00|1|1
CAN|488|19:32|19:35|1|1
KPQ|502|19:49|19:50|1|1
PAY|521|20:04|20:05|1|1
CHV|536|20:24|20:25|1|1
NLE|541|20:32|20:33|1|1
KZE|551|20:44|20:45|1|2
KGQ|574|21:08|21:10|1|2
MAJN|621|22:45|22:50|1|1
SL|643|23:30|23:32|1|1
UD|702|00:20|00:22|2|1
KUDA|747|00:48|00:50|2|1
BYNR|794|01:20|01:22|2|1
BTJL|816|01:40|01:42|2|1
MRDW|836|01:54|01:56|2|1
KT|892|02:24|02:26|2|2
KAWR|969|03:20|03:22|2|1
CNO|1005|03:52|03:54|2|1
MAO|1051|04:35|04:45|2|1
KRMI|1091|05:16|05:18|2|1
THVM|1116|05:38|05:40|2|1
KUDL|1191|07:12|07:14|2|1
RAJP|1296|08:14|08:16|2|2
RN|1386|09:10|09:15|2|2
SGR|1432|10:24|10:26|2|1
CHI|1492|11:38|11:40|2|1
KHED|1533|12:10|12:12|2|1
ROHA|1671|13:35|13:40|2|2
PNVL|1748|14:52|14:55|2|5
TNA|1783|15:47|15:50|2|8
LTT|1801|17:05||2|5''', 'SRR 6, TLY 2, KT 1, CHI 2, KHED 2', 'etrain', ())
PARTS = [('16345', 'TVC', 'LTT')]
COACHES = 'ENG HCP GRD GN GN A2 A1 M1 B4-B1 S8 PC S7-S1 GN GN PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'WAP-5'
COACH_NOTE = 'Order from etrain.info (engine, parcel van, guard, two general, A2, A1, M1, B4 to B1, S8, pantry, S7 to S1, two general, power car), the mirror image of 16345; ixigo shows the same coaches the other way round. Wikipedia: LHB coaches since 26 September 2019, a WAP-5 all the way. The order on a given day can change.'
COACH_SRC = ['https://www.ixigo.com/trains/16346', 'https://etrain.info/train/16346/schedule', 'https://en.wikipedia.org/wiki/Netravati_Express']
SAME = ('16345',); NOFACT = ("Journey's end",)
NOTES['TNA'] = 'ixigo gives no departure; three minutes assumed.'; NOTES['MAO'] = 'Kilometres between Thokur and Roha are the published fare distances, about 40% more than the rails.'
