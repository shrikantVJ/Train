#!/usr/bin/env python3
"""Builds timetable.json, stations.json, consist.json (and corrects passing_seed.json) for 22102. Owner: stations agent.
Run: python3 build_stations_sources.py      Hand-checked facts live here and in passing_names.tsv; the JSON files are generated.
passing_seed.json = stop list of old train 11044 (same route) from github.com/datameet/railways (CC0)."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
def rd(f): return json.load(open(f'{HERE}/{f}', encoding='utf-8'))
def wr(f, o): json.dump(o, open(f'{HERE}/{f}', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
W = 'https://en.wikipedia.org/wiki/'
RY, IX, ET = 'https://www.railyatri.in/time-table/22102', 'https://www.ixigo.com/trains/22102', 'https://etrain.info/train/22102/schedule'
IRI = 'https://indiarailinfo.com/train/pdf/madurai-mumbai-ltt-weekly-sf-express-22102/1009/76/72'
SRMAP = 'https://sr.indianrailways.gov.in/cris//uploads/files/1748432253622-System%20Map%202025%20Signed.pdf'

# ================================================================ timetable
def hm(t, day):
    if t is None: return None
    h, m = t.split(':'); return (day - 1) * 1440 + int(h) * 60 + int(m)
# code, name, timetable km, measured track km, arr, day, dep, day, platform, lat, lon, elev, state, zone, average delay at arrival (min, December 2026, etrain)
T = [
('MDU','Madurai Junction',0,0,None,1,'16:00',1,'5',9.9199,78.1103,133,'Tamil Nadu','SR',2),
('DG','Dindigul Junction',66,62.05,'16:55',1,'17:00',1,'3',10.3538,77.9855,280,'Tamil Nadu','SR',1),
('TPJ','Tiruchchirappalli Junction',161,154.66,'18:25',1,'18:30',1,'1',10.7941,78.6854,84,'Tamil Nadu','SR',3),
('VRI','Vriddhachalam Junction',284,277.63,'20:00',1,'20:02',1,'2',11.5350,79.3161,43,'Tamil Nadu','SR',9),
('VM','Villupuram Junction',338,332.19,'21:13',1,'21:15',1,'3',11.9430,79.5001,43,'Tamil Nadu','SR',10),
('MLMR','Melmaruvathur',406,399.54,'22:08',1,'22:10',1,'1',12.4296,79.8338,48,'Tamil Nadu','SR',8),
('CGL','Chengalpattu Junction',441,435.11,'22:38',1,'22:40',1,'2',12.6929,79.9815,40,'Tamil Nadu','SR',10),
('CJ','Kanchipuram',477,471.06,'23:13',1,'23:15',1,'2',12.8489,79.7031,84,'Tamil Nadu','SR',24),
('TRT','Tiruttani',524,516.3,'00:03',2,'00:05',2,'1',13.1792,79.6114,88,'Tamil Nadu','SR',30),
('RU','Renigunta Junction',582,569.9,'01:00',2,'01:10',2,'1',13.6363,79.5063,115,'Andhra Pradesh','SCoR',35),
('RJP','Razampeta',656,645,'02:09',2,'02:10',2,'2',14.1845,79.1527,145,'Andhra Pradesh','SCoR',38),
('HX','Kadapa Junction',707,696,'02:58',2,'03:00',2,'2',14.4517,78.8292,137,'Andhra Pradesh','SCoR',34),
('GY','Gooty Junction',863,852,'05:19',2,'05:20',2,'2',15.1492,77.6258,365,'Andhra Pradesh','SCoR',25),
('GTL','Guntakal Junction',892,880,'05:50',2,'06:00',2,'6',15.1756,77.3666,451,'Andhra Pradesh','SCoR',38),
('AD','Adoni',943,932,'06:43',2,'06:45',2,'4',15.6170,77.2749,421,'Andhra Pradesh','SCoR',37),
('MALM','Mantralayam Road',984,973,'07:18',2,'07:20',2,'2',15.9490,77.2992,332,'Andhra Pradesh','SCoR',37),
('RC','Raichur Junction',1013,1002,'07:58',2,'08:00',2,'3',16.1924,77.3392,407,'Karnataka',None,24),
('WADI','Wadi Junction',1120,1110,'10:10',2,'10:15',2,'3',17.0543,76.9915,428,'Karnataka','CR',13),
('SDB','Shahabad',1130,1120,'10:27',2,'10:28',2,'1',17.1217,76.9435,404,'Karnataka','CR',16),
('KLBG','Kalaburagi Junction',1157,1147,'10:52',2,'10:55',2,'3',17.3144,76.8244,454,'Karnataka','CR',17),
('SUR','Solapur Junction',1270,1260,'12:20',2,'12:25',2,'3',17.6645,75.8934,455,'Maharashtra','CR',41),
('DD','Daund Junction',1458,1446,'15:05',2,'15:10',2,'2',18.4635,74.5786,515,'Maharashtra','CR',55),
('PUNE','Pune Junction',1533,1522,'16:30',2,'16:35',2,'1',18.5294,73.8731,560,'Maharashtra','CR',67),
('KYN','Kalyan Junction',1672,1660,'19:27',2,'19:30',2,'5',19.2347,73.1297,9,'Maharashtra','CR',68),
('TNA','Thane',1692,1678,'19:52',2,'19:55',2,'8',19.1858,72.9754,7,'Maharashtra','CR',67),
('LTT','Lokmanya Tilak Terminus',1709,1695,'20:30',2,None,2,'4',19.0703,72.8917,6,'Maharashtra','CR',98),
]
stops = []
for c, n, km, kt, a, ad, d, dd, p, la, lo, e, s, z, dl in T:
    q = dict(code=c, name=n, km=km, kmTrack=kt, arr=hm(a, ad), dep=hm(d, dd), platform=p, lat=la, lon=lo, elev=e, state=s, zone=z, avgDelayMin=dl)
    stops.append({k: v for k, v in q.items() if v is not None or k in ('arr', 'dep')})
wr('timetable.json', stops)

# ================================================================ consist
CON_SRC = ('Order from two sites (etrain.info, easemytrip.com), each listing 22102 and 22101. The two directions are mirror images (etrain leaves out one GN), which fits a rake that is never turned: from Madurai the AC coaches are next to the engine, '
 'S1 is near the back. LHB coaches, Kalyan shed WAP-7: Wikipedia. Not certain for today: ixigo and trainman still show S1 at the front for 22102 and six AC-3 coaches; livery is our assumption.')
def C(label, kind, asset, interior=None, **k):
    d = dict(label=label, kind=kind, asset=asset)
    if interior: d['interior'] = interior
    d.update(k); return d
coaches = [C('WAP-7', 'loco', 'wap7'),
 C('SLR', 'general', 'lhb_general', 'int_sleeper', real='LSLRD: guard, luggage and disabled-access coach with 31 to 46 seats', assetAlt='lhb_eog', approx=True),
 C('GN1', 'general', 'lhb_general', 'int_sleeper', board='GS'), C('GN2', 'general', 'lhb_general', 'int_sleeper', board='GS'), C('A1', 'ac2', 'lhb_ac2', 'int_ac3')]
coaches += [C(f'B{i}', 'ac3', 'lhb_ac3', 'int_ac3', **({'approx': True} if i == 7 else {})) for i in range(7, 0, -1)]
coaches += [C(f'S{i}', 'sleeper', 'lhb_sleeper', 'int_sleeper') for i in range(9, 0, -1)]
coaches += [C('GN3', 'general', 'lhb_general', 'int_sleeper', board='GS'), C('EOG', 'eog', 'lhb_eog', real='generator car, with luggage space and guard')]
wr('consist.json', dict(coaches=coaches, livery='lhb_red_grey', source=CON_SRC, approx=True, vmaxKmh=130, coachCount=len(coaches) - 1, reversals=[],
  sources=[ET, 'https://etrain.info/train/Ltt-Mdu-Sf-Exp-22101/schedule', 'https://www.easemytrip.com/railways/train-coach/22102/', 'https://www.easemytrip.com/railways/train-coach/22101/',
           'https://trainman.in/train/22102', 'https://trainman.in/train/22101', IX, W + 'Lokmanya_Tilak_Terminus%E2%80%93Madurai_Express', W + 'LHB_coach', W + 'WAP7']))

# ================================================================ the 26 halts
# platforms, side in reality (1 = probably right; inferred), platformLen, island, roof, fob, building, tier, en, hi, local, lang, extra names, note, source
L = {
'MDU':(7,1,620,True,'peb',2,'stn_madurai',1,'MADURAI JN','मदुरै जं.','மதுரை சந்திப்பு','ta',{},'7 platforms, 11 tracks. Listings give platform 3, 4 or 5 for this train.',W+'Madurai_Junction_railway_station'),
'DG':(5,1,600,True,'peb',1,'stn_small_colonial',2,'DINDIGUL JN','दिंडुक्कल जं.','திண்டுக்கல் சந்திப்பு','ta',{},'5 platforms. Wikipedia gives 287 m elevation, the timetable site 280 m.',W+'Dindigul_Junction_railway_station'),
'TPJ':(9,-1,650,False,'peb',2,'stn_trichy',1,'TIRUCHCHIRAPPALLI JN','तिरुच्चिराप्पल्लि जं.','திருச்சிராப்பள்ளி சந்திப்பு','ta',{},'9 platforms, 17 tracks, Indo-Gothic building. Platform 1 on today\'s listing, 3 elsewhere. Elevation 84 m (Wikipedia: 95 m).',W+'Tiruchirappalli_Junction_railway_station'),
'VRI':(4,1,600,True,'shelters',1,'stn_small',2,'VRIDDHACHALAM JN','वृद्धाचलम जं.','விருத்தாசலம் சந்திப்பு','ta',{},'4 platforms.',W+'Vriddhachalam_Junction_railway_station'),
'VM':(7,1,600,True,'peb',2,'stn_villupuram',1,'VILLUPURAM JN','विल्लुपुरम जं.','விழுப்புரம் சந்திப்பு','ta',{},'6 or 7 platforms (Wikipedia gives both), 600 m and 550 m long, 14 tracks.',W+'Viluppuram_Junction_railway_station'),
'MLMR':(4,-1,560,False,'shelters',1,'stn_small',3,'MELMARUVATHUR','मेलमरुवत्तूर','மேல்மருவத்தூர்','ta',{},'4 platforms, double line.','https://srv21.indiarailinfo.com/station/tips/783'),
'CGL':(8,-1,600,True,'peb',2,'stn_modern',2,'CHENGALPATTU JN','चेंगलपट्टु जं.','செங்கல்பட்டு சந்திப்பு','ta',{},'8 platforms, 9 tracks.',W+'Chengalpattu_Junction_railway_station'),
'CJ':(3,1,560,True,'shelters',1,'stn_small',2,'KANCHIPURAM','कांचीपुरम','காஞ்சிபுரம்','ta',{},'3 platforms, 3 tracks, on a single line beside Ponneri lake.',W+'Kanchipuram_railway_station'),
'TRT':(3,-1,560,False,'shelters',1,'stn_small',2,'TIRUTTANI','तिरुत्तणि','திருத்தணி','ta',{},'3 side platforms.',W+'Tiruttani_railway_station'),
'RU':(5,-1,620,False,'peb',2,'stn_modern',1,'RENIGUNTA JN','रेणिगुंटा जं.','రేణిగుంట జం.','te',{},'5 platforms.',W+'Renigunta_Junction_railway_station'),
'RJP':(2,-1,560,False,'shelters',1,'stn_small',3,'RAZAMPETA','राजमपेट','రాజంపేట','te',{},'2 platforms, double line.',W+'Razampeta_railway_station'),
'HX':(3,-1,600,True,'shelters',1,'stn_small_colonial',2,'KADAPA JN','कडपा जं.','కడప జం.','te',{},'3 platforms, 5 tracks. Old spelling Cuddapah. Elevation 137 m (Wikipedia: 146 m).',W+'Kadapa_railway_station'),
'GY':(5,-1,600,True,'shelters',1,'stn_small_colonial',2,'GOOTY JN','गुत्ती जं.','గుత్తి జం.','te',{},'Wikipedia says 2 platforms, but two timetable sites put this train on 5 or 5B, so at least 5 are numbered.',RY),
'GTL':(7,-1,650,True,'peb',2,'stn_small_colonial',1,'GUNTAKAL JN','गुंतकल जं.','గుంతకల్లు జం.','te',{},'7 platforms. Every source agrees on platform 6.','https://indiarailinfo.com/station/map/141?tt=0'),
'AD':(4,1,560,True,'shelters',1,'stn_small',3,'ADONI','आदोनि','ఆదోని','te',{},'4 platforms, 5 tracks. Elevation 421 m (Wikipedia: 435 m).',W+'Adoni_railway_station'),
'MALM':(3,-1,580,True,'shelters',1,'stn_small',2,'MANTRALAYAM ROAD','मंत्रालयम रोड','మంత్రాలయం రోడ్','te',{'kn':'ಮಂತ್ರಾಲಯಂ ರೋಡ್'},'3 platforms. Station building, stalls and waiting rooms on platform 1.','https://indiarailinfo.com/station/tips/krishna-ksn/143'),
'RC':(3,1,600,True,'peb',1,'stn_small_colonial',2,'RAICHUR JN','रायचूर जं.','ರಾಯಚೂರು ಜಂ.','kn',{'ur':'رائچور جنکشن'},'3 platforms, 5 tracks.','https://indiarailinfo.com/station/blog/raichur-junction-rc/144'),
'WADI':(4,-1,620,True,'shelters',1,'stn_small_colonial',2,'WADI JN','वाडी जं.','ವಾಡಿ ಜಂ.','kn',{},'4 platforms.',W+'Wadi_Junction_railway_station'),
'SDB':(3,-1,560,False,'shelters',1,'stn_small',3,'SHAHABAD','शहाबाद','ಶಹಾಬಾದ್','kn',{},'3 platforms (the Wikipedia page repeats Wadi\'s data, so this is weak).',W+'Shahabad_railway_station'),
'KLBG':(4,1,620,True,'peb',1,'stn_modern',2,'KALABURAGI JN','कलबुरगि जं.','ಕಲಬುರಗಿ ಜಂ.','kn',{},'4 platforms, 8 tracks, being extended to 6. Platforms 2 and 3 share an island with an escalator.',W+'Kalaburagi_Junction_railway_station'),
'SUR':(5,1,650,True,'peb',2,'stn_small_colonial',1,'SOLAPUR JN','सोलापुर जं.','सोलापूर जं.','mr',{},'5 platforms, 7 tracks.',W+'Solapur_railway_station'),
'DD':(6,-1,640,True,'shelters',2,'stn_small_colonial',2,'DAUND JN','दौंड जं.','दौंड जं.','mr',{},'Wikipedia says 5 platforms; a timetable site uses a platform 6. 14 tracks.',W+'Daund_Junction_railway_station'),
'PUNE':(6,-1,600,False,'heritage',3,'stn_heritage',1,'PUNE JN','पुणे जं.','पुणे जं.','mr',{},'6 platforms, 12 tracks, 3 footbridges, building of 1925.',W+'Pune_Junction_railway_station'),
'KYN':(8,1,620,True,'peb',3,'stn_modern',1,'KALYAN JN','कल्याण जं.','कल्याण जं.','mr',{},'8 platforms in use, 6 more being built. Platforms 4 and 5 share an island.',W+'Kalyan_Junction_railway_station'),
'TNA':(10,1,600,True,'peb',3,'stn_modern',1,'THANE','ठाणे','ठाणे','mr',{},'10 platforms, 10 tracks. Every source agrees on platform 8.',W+'Thane_railway_station'),
'LTT':(7,1,650,True,'terminal',1,'stn_ltt',1,'LOKMANYA TILAK TERMINUS','लोकमान्य तिलक टर्मिनस','लोकमान्य टिळक टर्मिनस','mr',{},'7 platforms, 23 tracks, dead-end terminus. Listings give platform 3, 4 or 7.',W+'Lokmanya_Tilak_Terminus'),
}
elev = {s['code']: s['elev'] for s in stops}; out = {}
for c, (n, side, plen, isl, roof, fob, bld, tier, en, hi, loc, lang, extra, note, src) in L.items():
    out[c] = dict(code=c, platforms=n,
      ourSide=-1,           # the engine keeps the opposite line at d = +5.3 everywhere, so a slab on the right cannot be built
      realSideGuess=side,   # which side the real platform probably is; inferred from platform numbers of both directions
      platformLen=plen, island=isl, roof=roof, fob=fob, elev=elev[c], building=bld, tier=tier,
      names=dict(en=en, hi=hi, local=loc, localLang=lang, **extra), notes=note, approx=True, source=src)

# ================================================================ stations passed
# Southern Railway System Map 2025: chainages in km, turned into km from Madurai (kmTrack scale)
OFF = {}
for k, v in dict(KON=491.20,SER=482.45,SDN=473.66,VDP=465.92,KQN=454.85,ABI=444.02).items(): OFF[k] = 494.95 - v
for k, v in dict(TMP=424.44,VDM=416.66,AYR=408.32,KFC=399.0,VPJ=390.51,MPA=376.53,SMDM=366.75,KLS=358.77,PUG=349.27).items(): OFF[k] = 494.95 - v
for k, v in dict(TPTN=332.07,SRGM=328.48,UKV=326.02,VLDE=319.74,LLI=313.47,KTTR=308.30,PMB=299.80,KKPM=295.19,KLGM=286.26,SLTH=277.30,ALU=270.54,OTK=261.99,VER=257.25,SNDI=253.42,MTUR=245.21,
   ICG=241.0,PNDM=235.71,TLNR=225.96,PVN=209.8,ULU=198.0,PRKL=187.53,TVNL=178.76,KDMD=170.49,VVN=149.92,PEI=144.44,MTL=134.84,TMV=125.48,MMK=84.48,KGZ=80.83,PTM=73.08,OV=68.37).items(): OFF[k] = 494.95 - v
for k, v in dict(RDY=4.83,VB=8.07,PALR=11.49,PYV=14.95,WJ=21.84,TMLP=48.59,TKO=56.16,AJJ=68.48).items(): OFF[k] = 435.11 + v
for k, v in dict(POI=88.42,VKZ=92.0,NG=96.08,EKM=97.6,VGA=104.58,PUT=111.53,TDK=118.32,PUDI=125.22).items(): OFF[k] = 435.11 + v
# Open-data coordinates that disagree with the official chainage by more than 0.8 km, moved along the line
FIX = dict(OTK=(11.2176,79.1025),ICG=(11.3563,79.2137),TLNR=(11.4721,79.2710),TVNL=(11.8431,79.4144),KDMD=(11.8987,79.4578),VVN=(12.0480,79.5428),PEI=(12.0966,79.5510),RDY=(12.7266,79.9542),VB=(12.7503,79.9362),
   TMLP=(12.9469,79.6754),TKO=(13.0079,79.6741),VGA=(13.3815,79.5583),TDK=(13.4960,79.5307),PUDI=(13.5509,79.5084))
ELEV = dict(SRGM=71,ALU=70,TMV=47,AJJ=85,YA=152,TU=237,HG=473,KWV=516,LNL=622,KAD=545,KJT=51.75)       # Wikipedia station pages
PF = dict(SRGM=4,ALU=3,TMV=3,AJJ=8,YA=2,TU=3,YG=3,HG=3,KWV=5,LNL=3,KAD=3,KJT=4,MHLC=2)
HALT = set('CII SMDM ICG VER KTTR UKV VRT RDY VB PYV NTT PTM TKO VKZ'.split())                      # marked (H) on the map
SUBURBAN = set('NRL SHLU VGI BUD ABH ULNR VLDI THK DI KOPR DIVA MLND NHU BND KJMG VK GC VVH SVJR KK DAPD KSWD PMP CCH AKRD DEHR'.split())
CABINS = {'AJJN','SVF','GYJ','DDAM','DDJA','DDAP','BGWI','SLRW','NAGC','NNCN'}
NOTE = dict(AJJ='The direct line may skip the platforms by a bypass; the train does not halt.', MHLC='Technical halt: nearly all trains going down the ghat stop here briefly for a brake check.', KAD='One timetable site shows a 1 minute stop here at 17:35.')
STOPFOR = dict(MHLC=dict(reason='brake check', minutes=2, approx=True, source=W+'Monkey_Hill_railway_station'), KAD=dict(reason='technical', minutes=1, approx=True, source=IRI))
names = {r[0]: r[1:] for r in (l.rstrip('\n').split('\t') for l in open(f'{HERE}/passing_names.tsv', encoding='utf-8') if l.strip())}
seed = rd('passing_seed.json')
for r in seed:
    if r[0] in FIX: r[2], r[3] = FIX[r[0]]
json.dump(seed, open(f'{HERE}/passing_seed.json', 'w', encoding='utf-8'), ensure_ascii=False)
seed = [r for r in seed if r[0] not in CABINS]
def dist(a, b):
    p, q = map(math.radians, (a[2], b[2])); dl = math.radians(b[3] - a[3])
    return 12742 * math.asin(math.sqrt(math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(dl / 2) ** 2))
KM = {s['code']: s['km'] for s in stops}; KT = {s['code']: s['kmTrack'] for s in stops}
for d in (KM, KT): d['GR'] = d['KLBG']
cum = [0.0]
for a, b in zip(seed, seed[1:]): cum.append(cum[-1] + dist(a, b))
idx = [i for i, r in enumerate(seed) if r[0] in KM]; passing = []
low = {'of', 'and'}
def nice(en): return ' '.join('JN' if w == 'JN' else w.capitalize() if w[0] != '(' else '(' + w[1:].capitalize() for w in en.split()).replace('JN', 'Junction')
for i, j in zip(idx, idx[1:]):
    a, b = seed[i][0], seed[j][0]
    for m in range(i + 1, j):
        c, _, la, lo = seed[m]; f = (cum[m] - cum[i]) / (cum[j] - cum[i]); kt = OFF.get(c, KT[a] + (KT[b] - KT[a]) * f); f = (kt - KT[a]) / (KT[b] - KT[a])
        en, hi, loc, lang = names[c]
        q = dict(code=c, name=nice(en), lat=la, lon=lo, km=round(KM[a] + (KM[b] - KM[a]) * f, 1), kmTrack=round(kt, 1), approx=c not in OFF, names=dict(en=en, hi=hi, local=loc, localLang=lang))
        if c in STOPFOR: q['technicalHalt'] = STOPFOR[c]
        passing.append(q)
        big = c in PF and c != 'MHLC'
        l = dict(code=c, platforms=PF.get(c, 4 if c in SUBURBAN else 2), ourSide=-1, platformLen=560 if big else 270 if c in HALT or c in SUBURBAN else 420, island=False, roof='shelters', fob=1 if big or c in SUBURBAN else 0, tier=2 if big else 3,
          building='stn_small_colonial' if big else 'stn_small', names=q['names'], approx=True, source='Platform count: Wikipedia station page' if c in PF else 'Layout is a typical one, not surveyed; name in local script written by us from standard spelling')
        if c in ELEV: l['elev'] = ELEV[c]
        if c in NOTE: l['notes'] = NOTE[c]
        out[c] = l
passing.sort(key=lambda q: q['kmTrack'])
out['passing'] = passing; wr('stations.json', out)

# ================================================================ checks
assert all(a['km'] < b['km'] and a['kmTrack'] < b['kmTrack'] and a['dep'] < b['arr'] for a, b in zip(stops, stops[1:]))
assert len(out) - 1 == 26 + len(passing) and len({p['code'] for p in passing}) == len(passing)
print(len(stops), 'stops', len(passing), 'passing', len(coaches) - 1, 'coaches')
seq = [r[0] for r in seed if r[0] in names]; print('order differs from open data:', [(p['code'], s) for p, s in zip(passing, seq) if p['code'] != s])
for a, b in zip(stops, stops[1:]): print(f"{a['code']}-{b['code']} {b['kmTrack']-a['kmTrack']:.0f} km {(b['kmTrack']-a['kmTrack'])/(b['arr']-a['dep'])*60:.0f} km/h", end='; ')
