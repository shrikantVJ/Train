"""Jalandhar to Amritsar."""
from gaz.rivers import R
from gaz.places import P, H, M, J, X, GEN
from gaz.stations import q
W = 'https://en.wikipedia.org/wiki/'; s = lambda n: n + '_railway_station'; SS = {'only': ('12029',)}
ST = {'JUC': q(5, 236.5, s('Jalandhar_City_Junction'), tier=1, note='Two of the five platforms end here.'), 'BEAS': q(2, 233, s('Beas_Junction'), tier=2, note='The page gives 233 m and 237 m.'), 'ASR': q(10, 233, s('Amritsar_Junction'), tier=1, note='1A, 1B and 1 to 8; platform 8 is for goods, 1B for the army.')}
ELEV_EST = dict(KRE=232, HMR=230, DIW=229, BTR=234, JNL=234, MOW=234); GUESS = dict(KRE=2, JNL=2, HMR=2, DIW=2)
RIVERS = [R('Kali Bein', ('HMR', 'DIW', .3), 60, 18.3, 5), R('Beas', ('DIW', 'BEAS', .62), 720, 45.7, 10), R('Upper Bari Doab canal branch', ('BTR', 'TRA', .5), 35, 18.3, 4)]
PLACES = [
 M('Sports goods workshops, Jalandhar', ('JUC', 'W', 1500), None, 2000, W + 'Jalandhar'), M('Radha Soami Satsang, Beas', ('BEAS', 'N', 2500), None, 2500, W + 'Beas_City'), M('Golden Temple', (31.62, 74.87639), None, 200, W + 'Golden_Temple', max=6000), M('Wheat and potato fields of the Doaba', ('KRE', 'HMR', .5, 'E', 300), None, 5000), M('Beas flood plain, tall grass', ('DIW', 'BEAS', .35, 'S', 600), None, 2500),
 P('embankment', 'High bank before the Beas', ('DIW', 'BEAS', .25), 900, height=8), J('Jalandhar junction', 'JUC', 'Firozpur, Nakodar, Pathankot, Hoshiarpur', 1000), J('Beas junction', 'BEAS', 'Tarn Taran'), J('Amritsar junction', 'ASR', 'Attari, Pathankot, Khem Karan', 1000),
 *[X(n, a, b, f) for n, a, b, f in [('Sura Nussi', 'SRX', 'KRE', .5), ('Hamira', 'KRE', 'HMR', .6), ('Butari', 'BBKR', 'BTR', .5), ('Tangra', 'TRA', 'JNL', .4), ('Mananwala', 'JNL', 'MOW', .5)]]]
TOWNS = [('JUC', 'Jalandhar', 868929), ('KRE', 'Kartarpur', 25662), ('JNL', 'Jandiala Guru', 29232), ('ASR', 'Amritsar', 1159227)]
CHECKED = {'Jalandhar': W + 'Jalandhar', 'Kartarpur': W + 'Kartarpur,_India', 'Jandiala Guru': W + 'Jandiala_Guru', 'Amritsar': W + 'Amritsar'}
FACTS = [
 (('SRX',), 'Where coaches come from', 'The coach factory at Kapurthala, to the west, has built more than half of all the coaches on Indian Railways.', W + 'Rail_Coach_Factory,_Kapurthala'),
 (('HMR',), 'A palace like Versailles', "Kapurthala's Jagatjit Palace of 1908 was modelled on Versailles and Fontainebleau.", W + 'Kapurthala'),
 (('DIW',), 'Where Alexander turned back', 'In 326 BC his soldiers would not march past the Beas. It is the smallest of the five rivers of Punjab.', W + 'Beas_River'),
 (('BEAS', 'BBKR', .3), 'Dera Beas', 'Millions come to Beas each year for the gatherings of the Radha Soami Satsang.', W + 'Beas_City'),
 (('JNL',), 'Brass by hand', 'The brass and copper pots of the Thatheras of Jandiala Guru joined the UNESCO craft list in 2014.', W + 'Jandiala_Guru'),
 (('MOW',), 'A meal for everyone', 'The kitchen of the Golden Temple serves over 100,000 free meals a day, to people of any faith.', W + 'Golden_Temple'),
 (('ASR',), 'Amritsar', 'Guru Ram Das founded the city in 1574. The station opened in 1862, on the line to Lahore.', W + 'Amritsar ; ' + W + s('Amritsar_Junction'))]
