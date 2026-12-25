"""Delhi to Ajmer by Rewari, Alwar and Jaipur, along the Aravalli hills."""
from gaz.rivers import R
from gaz.places import P, H, M, J, X, GEN
from gaz.stations import q
W = 'https://en.wikipedia.org/wiki/'; s = lambda n: n + '_railway_station'
ST = {'DEC': q(4, None, s('Delhi_Cantonment'), tier=2), 'GGN': q(3, 214.4, s('Gurgaon'), tier=2), 'RE': q(8, 246, s('Rewari_Junction'), tier=1), 'AWR': q(3, 271, s('Alwar_Junction'), tier=1), 'BKI': q(6, 222, s('Bandikui_Junction'), tier=2, bld='stn_small_colonial'), 'GADJ': q(2, 428.63, s('Gandhinagar_Jaipur'), tier=2, note='Entrances on both sides.'), 'JP': q(8, 428, s('Jaipur_Junction'), tier=1), 'FL': q(5, 388, s('Phulera_Junction'), tier=2), 'KSG': q(2, 457, s('Kishangarh'), tier=2), 'AII': q(6, 464, s('Ajmer_Junction'), tier=1), 'DOZ': q(1, None, s('Daurai'), tier=3)}
ELEV_EST = dict(DEC=222, PTRD=232, KRH=262, RHG=290, BU=262, DO=333, BAI=372, KUT=385, JOB=395, SALI=405, TL=428, DOZ=458); GUESS = dict(DO=3, GHH=4, PM=3, PTRD=3, KRH=3, RHG=2, NRI=2, MD=4)
RIVERS = [R('Sahibi', ('MJNL', 'AIA', .4), 120, 18.3, 5, dry=1), R('Ruparel', ('MWW', 'MKH', .45), 60, 18.3, 5, dry=1), R('Banganga', ('KVGM', 'BAK', .5), 180, 18.3, 6, dry=1), R('Dhund', ('KUT', 'KWP', .25), 90, 18.3, 6, dry=1), R('Bandi', ('BOBS', 'JOB', .4), 60, 18.3, 5, dry=1), R('Mashi', ('SK', 'SALI', .5), 45, 18.3, 5, dry=1)]
PLACES = [
 M('Runways of Delhi airport', ('PM', 'SMDP', .5, 'E', 1500), None, 3500, W + 'Indira_Gandhi_International_Airport'), M('Office towers of Gurgaon', ('GGN', 'E', 3500), None, 4000, W + 'Gurgaon'), M('Factories, Bawal', ('BWL', 'W', 1500), None, 3000), M('Steam shed and railway museum, Rewari', ('RE', 'W', 350), None, 200, W + 'Rewari_Railway_Heritage_Museum'),
 H('Aravalli ridge, Khairthal', 27.81, 76.585, 7000, 170, 1500, 'sandstone', shape='ridge'), H('Alwar hills', 27.575, 76.575, 11000, 300, 2300, 'sandstone', W + 'Alwar (300 m above the city); width estimated', shape='ridge'), H('Hills of Sariska', 27.36, 76.50, 15000, 330, 3800, 'sandstone', max=16000, shape='ridge'), H('Rajgarh hills', 27.225, 76.655, 7000, 230, 1700, 'sandstone'), H('Bhangarh hills', 27.105, 76.36, 11000, 280, 3000, 'sandstone', max=22000, shape='ridge'),
 M('Bala Qila, Alwar', (27.572, 76.588), 'fort_hill', 700, W + 'Alwar', max=6000), H('Dausa fort hill', 26.893, 76.316, 900, 120, 500, 'granite'), H('Hills of Jhir and Banskho', 26.895, 76.12, 6000, 180, 1500, 'sandstone'), H('Jhalana hills, Jaipur', 26.873, 75.832, 6500, 150, 1200, 'sandstone'), H('Nahargarh ridge, Jaipur', 26.945, 75.818, 7000, 180, 1300, 'sandstone', shape='ridge'),
 M('Pink city walls', ('JP', 'E', 1500), None, 1500, W + 'Jaipur'), P('lake', 'Sambhar Salt Lake', (26.915, 75.10), 9000, W + 'Sambhar_Salt_Lake', True, 19000, areaHa=20000), H('Hill of Naraina', 26.80, 75.165, 1400, 80, 600, 'granite'), M('Marble yards, Kishangarh', ('KSG', 'W', 1500), None, 3000, W + 'Kishangarh'), P('lake', 'Gundolav lake, Kishangarh', ('KSG', 'E', 1500), 900, areaHa=60),
 H('Hills of Gegal', 26.525, 74.74, 6000, 170, 1400, 'granite'), H('Madar hill', 26.462, 74.665, 3000, 150, 800, 'granite'), H('Taragarh hill, Ajmer', 26.440, 74.612, 3600, 280, 1200, 'granite'), H('Nag Pahar', 26.475, 74.585, 9000, 300, 1700, 'granite', shape='ridge'), M('Ajmer Sharif dargah', (26.4562, 74.6283), 'dargah_dome', 120, W + 'Ajmer'), P('lake', 'Ana Sagar', (26.475, 74.625), 1500, W + 'Ajmer', areaHa=180),
 P('cutting', 'Cutting through the ridge', ('GEK', 'LR', .5), 900, depth=6), P('cutting', 'Gap at Banskho', ('BSKO', 'JHIR', .5), 700, depth=5), P('embankment', 'Bank over the Banganga plain', ('KVGM', 'BAK', .2), 900, height=5),
 J('Garhi Harsaru junction', 'GHH', 'Farukhnagar'), J('Rewari junction', 'RE', 'Hisar, Rohtak, Loharu, Narnaul', 1200), J('Alwar junction', 'AWR', 'Mathura', 900), J('Bandikui junction', 'BKI', 'Bharatpur, Agra', 900), J('Jaipur junction', 'JP', 'Sikar, Sawai Madhopur', 1200), J('Phulera junction', 'FL', 'Makrana, Jodhpur; Ringas, Rewari', 900), J('Ajmer junction', 'AII', 'Chittaurgarh, Pushkar', 1000),
 *[X(n, a, b, f) for n, a, b, f in [('Patli', 'PT', 'TJNR', .4), ('Khalilpur', 'IHP', 'KIP', .5), ('Ajaraka', 'AIA', 'KNAR', .4), ('Harsauli', 'HSI', 'KRH', .4), ('Malakhera', 'MKH', 'DGW', .5), ('Baswa', 'BU', 'GLNA', .5), ('Jatwara', 'BNDN', 'JW', .5), ('Bobas', 'SHNX', 'BOBS', .5), ('Sakhun', 'NRI', 'SK', .5), ('Tiloniya', 'GLTA', 'TL', .4)]]]
TOWNS = [('GGN', 'Gurgaon', 876969), ('RE', 'Rewari', 143021), ('AWR', 'Alwar', 341422), ('DO', 'Dausa', 85960), ('JP', 'Jaipur', 3046163), ('KSG', 'Kishangarh', 154886), ('AII', 'Ajmer', 542321)]
CHECKED = {k: W + k for k in ('Gurgaon', 'Rewari', 'Alwar', 'Dausa', 'Jaipur', 'Kishangarh', 'Ajmer')}
FACTS = [
 (('GGN',), 'Two names', 'The city has been Gurugram in law since 27 September 2016. Many people still say Gurgaon.', W + 'Gurgaon'),
 (('RE',), 'Home of steam', 'The shed of 1893 at Rewari is the only steam engine shed left in India. Eleven old engines there still run.', W + 'Rewari_Railway_Heritage_Museum'),
 (('KNGT',), 'The Fairy Queen', 'Built in 1855, she is the oldest steam engine that still works. In winter she brings visitors from Delhi to Rewari.', W + 'Rewari_Railway_Heritage_Museum'),
 (('AWR',), 'A fort on the ridge', 'Bala Qila stands about 300 m above Alwar. Its walls run 5 km along the Aravalli hills.', W + 'Alwar'),
 (('MKH',), 'Tiger hills', 'The hills to the west shelter the Sariska Tiger Reserve, a national park since 1982.', W + 'Alwar'),
 (('BU',), 'Bhangarh', 'An empty town and its fort of 1573 lie behind these hills.', W + 'Bhangarh_Fort'),
 (('ARNA',), 'Down 3,500 steps', 'Chand Baori at Abhaneri is a stepwell of 13 levels, about 30 m deep and over a thousand years old.', W + 'Chand_Baori'),
 (('GADJ',), 'Run by women', 'Gandhinagar Jaipur was the first station in India run by women alone.', W + s('Gandhinagar_Jaipur')),
 (('JP',), 'Why it is pink', 'Jaipur was painted pink in 1876 to welcome the Prince of Wales. Many avenues still are.', W + 'Jaipur'),
 (('KKU',), 'A planned city', 'Sawai Jai Singh II founded Jaipur on 18 November 1727. It joined the World Heritage list in 2019.', W + 'Jaipur'),
 (('HDA',), "India's largest salt lake", 'Sambhar lies to the north, about 35 km long. It gives some 196,000 tonnes of salt a year.', W + 'Sambhar_Salt_Lake'),
 (('NRI',), 'Pink in winter', 'Tens of thousands of flamingos spend the cold months on the Sambhar lake.', W + 'Sambhar_Salt_Lake'),
 (('GLTA',), 'Barefoot College', 'Begun at Tiloniya in 1972 by Bunker Roy, it trains village women as solar engineers.', W + 'Barefoot_College'),
 (('KSG',), 'Marble city', 'Kishangarh is known as the marble city of India.', W + 'Kishangarh'),
 (('LR',), 'Lake of Anaji', 'Ana Sagar in Ajmer was dug under Anaji between 1135 and 1150.', W + 'Ajmer'),
 (('AII',), 'The shrine of Ajmer', 'The dargah of Khwaja Moinuddin Chishti stands at the foot of Taragarh hill. About 125,000 pilgrims come each day.', W + 'Ajmer')]
