"""Kothavalasa to Kirandul: over the Eastern Ghats by Borra and Araku, across Koraput and Bastar to the iron hills."""
from gaz.rivers import R
from gaz.places import P, H, M, J, X, GEN
from gaz.stations import q
W = 'https://en.wikipedia.org/wiki/'; s = lambda n: n + '_railway_station'; KK = W + 'Kothavalasa%E2%80%93Kirandul_line'; ET = 'https://allurisitharamaraju.ap.gov.in/engineering-tourism/'
ST = {'SMLG': q(None, 996, W + 'Shimiliguda', note='The page gives 996 m and 997 m.'), 'ARK': q(1, 925, s('Araku'), tier=2, note='One platform and four tracks.'), 'KRDL': q(3, 631, s('Kirandul'), tier=2)}
ELEV_EST = dict(MVW=60, SUP=72, BDVR=95, SLPM=245, TXD=360, CMDP=552, BGHU=690, KVLS=865, GPJ=918, DPC=905, PFU=893, BHJA=885, MKRD=880, PBV=880, SUKU=882, KRPU=880, MVF=865, JRT=810, MVG=735, CTS=690, JYP=640, DIR=610, KDPA=590, CJS=580, KPRR=570, AGB=562, AGZ=558, NKX=553, JDB=552, KMEZ=555, TPQ=560, BDXX=565, DMK=670, SZY=680, KMSD=645, KKLU=595, KWGN=555, DBF=505, GIZ=440, DWZ=405, KMLR=455, BHNS=565, BCHL=625)
GUESS = dict(BGHU=1, KRPU=3, JYP=2, JDB=3, SMLG=2, SUP=2, MKRD=2, MVF=2, CTS=2, KDPA=2, AGZ=2, KMEZ=2, TPQ=2, BDXX=2, KMSD=2, KKLU=2, KWGN=2, DBF=2)
RIVERS = [R('Gosthani', ('KTV', 'MVW', .75), 90, 18.3, 7), R('Ravine at Tyada', ('TXD', 'CMDP', .3), 90, 18.3, 22), R('Gosthani gorge at Borra', ('CMDP', 'BGHU', .76), 110, 18.3, 28), R('Ravine above Borra', ('BGHU', 'KVLS', .45), 100, 18.3, 24), R('Machkund headwater', ('DPC', 'PFU', .5), 60, 18.3, 7), R('Kolab', ('MVG', 'CTS', .2), 160, 30.5, 14), R('Indravati feeder at Kotpar', ('KPRR', 'AGB', .5), 80, 18.3, 6), R('Indravati', ('NKX', 'JDB', .55), 420, 30.5, 9), R('Shankini at Dantewada', ('GIZ', 'DWZ', .85), 150, 30.5, 8), R('Stream at Bhansi', ('KMLR', 'BHNS', .6), 60, 18.3, 8)]
tun = dict(asset='lm_tunnels', node='portal_masonry_single', tracks=1); HOW = ' (58 tunnels on the whole line, up to 520 m); where they lie and how long each is, estimated by us'
def spread():
    n = 0
    for a, b, k in [('BDVR', 'SLPM', 3), ('SLPM', 'TXD', 8), ('TXD', 'CMDP', 10), ('CMDP', 'BGHU', 8), ('BGHU', 'KVLS', 8), ('KVLS', 'SMLG', 7), ('SMLG', 'ARK', 3), ('MVG', 'CTS', 2), ('CTS', 'JYP', 5), ('DMK', 'SZY', 4)]:
        for i in range(k): n += 1; yield P('tunnel', f'KK line tunnel {n}', (a, b, .09 + .82 * (i + .5) / k), 520 if n == 24 else 70 + (n * 67) % 260, KK + HOW, number=n, **tun)
PLACES = [*spread(),
 H('Simhachalam hill', 17.766, 83.245, 5500, 260, 1600, 'laterite'), M('Simhachalam temple', (17.7665, 83.2505), None, 80, W + 'Simhachalam_Temple', max=6000), M('Borra Caves', (18.1667, 83.0), None, 200, W + 'Borra_Caves', max=14000), H('Galikonda', 18.245, 82.975, 9000, 520, 3200, 'granite', W + 'Araku_Valley (5,000 feet); place and width estimated', max=14000, shape='ridge'), H('Ananthagiri hills', 18.235, 83.015, 9000, 420, 2600, 'granite', max=14000), H('Hills over Sivalingapuram', 18.225, 83.10, 8000, 450, 2500, 'granite'), H('Hills north of Chimidipalli', 18.305, 83.085, 8000, 430, 2400, 'granite'), H('Ridge over Araku', 18.375, 82.885, 7000, 330, 2200, 'granite'), H('Ridge south of Araku', 18.29, 82.86, 7000, 320, 2200, 'granite'), H('Hills of Padua', 18.42, 82.64, 7000, 230, 2100, 'granite'), H('Hills of Machkund', 18.56, 82.72, 8000, 260, 2400, 'granite'), H('Hills near Koraput', 18.82, 82.765, 7000, 240, 2100, 'granite'), H('Ghat above Jeypore', 18.895, 82.61, 8000, 330, 2400, 'granite'), H('Hills of Dilmili', 19.02, 81.71, 7000, 190, 2100, 'sandstone'), H('Hills of Kaklur', 18.86, 81.66, 7000, 180, 2000, 'sandstone'), H('Bailadila range', 18.70, 81.205, 22000, 620, 3600, 'laterite', W + 'Bailadila_Range (1,210 or 1,276 m); width estimated', max=16000, shape='ridge'), H('Bailadila range, north', 18.79, 81.22, 9000, 560, 3000, 'laterite', W + 'Bailadila_Range; width estimated', max=16000, shape='ridge'),
 M('Coffee under tall trees', ('SMLG', 'ARK', .55, 'N', 200), None, 3500, W + 'Araku_Valley'), P('lake', 'Kolab reservoir', ('SUKU', 'KRPU', .6, 'W', 5000), 5000, GEN, True, 9000, areaHa=9000), M('Jagannath temple, Koraput', ('KRPU', 'E', 1500), None, 80, W + 'Koraput'), M('Rice and cashew mills, Jeypore', ('JYP', 'W', 1200), None, 800, W + 'Jeypore,_Odisha'), M('Iron ore yard, Bacheli', ('BCHL', 'W', 700), None, 1500, KK), M('Iron ore loading, Kirandul', ('KRDL', 'W', 500), None, 1500, KK), M('Danteshwari temple', ('DWZ', 'W', 1800), None, 80, W + 'Dantewada'),
 J('Kothavalasa junction', 'KTV', 'Vizianagaram'), J('Koraput junction', 'KRPU', 'Rayagada'), P('cutting', 'Hillside shelf below Tyada', ('SLPM', 'TXD', .02), 400, depth=9), P('cutting', 'Red earth cutting, Koraput', ('MKRD', 'PBV', .5), 700, depth=6), P('embankment', 'Bank over the paddy, Jeypore', ('DIR', 'KDPA', .4), 900, height=4),
 *[X(n, a, b, f) for n, a, b, f in [('Mallividu', 'MVW', 'SUP', .5), ('Araku', 'ARK', 'GPJ', .5), ('Padua', 'PFU', 'BHJA', .5), ('Suku', 'PBV', 'SUKU', .5), ('Khadapa', 'KDPA', 'CJS', .5), ('Ambagaon', 'AGB', 'AGZ', .5), ('Tokapal', 'TPQ', 'BDXX', .5), ('Gidam', 'DBF', 'GIZ', .5)]]]
TOWNS = [('KRPU', 'Koraput', 156716), ('JYP', 'Jeypore', 84830), ('JDB', 'Jagdalpur', 325463), ('DWZ', 'Dantewada', 13633)]
CHECKED = {'Koraput': W + 'Koraput', 'Jeypore': W + 'Jeypore,_Odisha', 'Jagdalpur': W + 'Jagdalpur', 'Dantewada': W + 'Dantewada'}
FACTS = [
 (('SCM',), 'Covered in sandal', 'The god of Simhachalam wears a coat of sandal paste all year. It comes off on one day, Akshaya Tritiya.', W + 'Simhachalam_Temple', {'only': ('58501',)}),
 (('MVW',), 'Built for iron', 'Japan helped to pay for this line, opened in 1966 and 1967 to bring iron ore down to the port.', KK),
 (('BDVR', 'SLPM', .3), '58 tunnels', 'The line has 58 tunnels and 84 major bridges. Most of the climb lies ahead of you.', KK + ' ; ' + ET),
 (('TXD',), 'Up the Eastern Ghats', 'From the coast plain at Kothavalasa the rails climb to 996 m at Shimiliguda.', ET),
 (('BGHU',), 'Borra Caves', 'Limestone caves at about 705 m, reaching 80 m down. William King George explored them in 1807.', W + 'Borra_Caves'),
 (('KVLS',), 'Galikonda', 'At about 1,500 m it is one of the highest peaks of Andhra Pradesh.', W + 'Araku_Valley'),
 (('SMLG',), 'Once the highest', 'At 996 m this was long the highest broad gauge station in India.', W + 'Shimiliguda ; ' + ET),
 (('ARK',), 'Araku coffee', 'The forest department brought coffee here. Tribal families now grow it on plots of two acres.', W + 'Araku_Valley'),
 (('GPJ',), 'Wires since 1982', 'The whole line to Kirandul has been electric since 1982.', KK),
 (('SUKU',), 'Hills of Deomali', 'Deomali, the highest mountain of Odisha, stands in Koraput district.', W + 'Koraput'),
 (('KRPU',), 'A temple for all', "Koraput's Jagannath temple is open to everyone, unlike the one at Puri.", W + 'Koraput'),
 (('JYP',), 'Seat of kings', 'Vir Vikram Dev founded Jeypore in the mid 17th century. Its mills clean rice and cashew.', W + 'Jeypore,_Odisha'),
 (('JDB',), 'Heart of Bastar', 'Jagdalpur lies at 552 m. The wide Chitrakote falls are its best known sight.', W + 'Jagdalpur'),
 (('DWZ',), 'Where two rivers meet', 'Dantewada stands on the Shankini and the Dhankini, with the temple of Danteshwari.', W + 'Dantewada'),
 (('BHNS',), 'Hump of an ox', 'That is what Bailadila means. The range holds very high grade iron ore.', W + 'Bailadila_Range'),
 (('KRDL',), 'End of the line', 'Ore trains start here on their 445 km way to Kothavalasa, and on to the port.', KK)]
