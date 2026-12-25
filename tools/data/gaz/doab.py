"""Ghaziabad to Dehradun by Meerut, Saharanpur and Haridwar."""
from gaz.rivers import R
from gaz.places import P, H, M, J, X, GEN
from gaz.stations import q
W = 'https://en.wikipedia.org/wiki/'; s = lambda n: n + '_railway_station'; TB = 'https://www.tribuneindia.com/news/archive/community/doon-haridwar-rail-track-a-graveyard-of-wildlife-310550'
ST = {'MTC': q(6, 224.3, s('Meerut_City_Junction'), tier=1, note='1A and 1 to 5.'), 'MOZ': q(5, 245.8, s('Muzaffarnagar'), tier=2), 'SRE': q(6, 275, s('Saharanpur_Junction'), tier=1, note='Trains from Delhi to Dehradun turn back here.'), 'RK': q(5, 268, s('Roorkee'), tier=2), 'HW': q(9, 294, s('Haridwar_Junction'), tier=1, note='Four of the nine platforms end here.'), 'DDN': q(5, 637, s('Dehradun'), tier=1, bld='stn_small_colonial')}
ELEV_EST = dict(GZN=214, MDNR=219, PRTP=222, MUT=226, DRLA=230, KAT=238, DBD=256, TPZ=272, CDL=268, LDR=256, DSNI=246, ATMO=248, PRI=262, JWP=284, MOTC=318, RWL=345, QSR=385, DWO=485, HRW=575)
GUESS = dict(MUT=3, KAT=3, DBD=3, TPZ=4, IQB=2, JWP=3, RWL=3, DWO=2, HRW=2)
RIVERS = [R('Kali Nadi', ('MSP', 'JDW', .4), 90, 18.3, 6), R('Upper Ganga Canal at Roorkee', ('RK', 'DNRA', .15), 70, 30.5, 6), R('Solani', ('LDR', 'DSNI', .55), 260, 30.5, 7, dry=1), R('Ratmau Rao', ('IQB', 'RK', .45), 180, 18.3, 5, dry=1), R('Pathri Rao', ('PRI', 'IKK', .5), 120, 18.3, 5, dry=1), R('Ranipur Rao', ('JWP', 'HW', .45), 130, 18.3, 5, dry=1), R('Motichur Rao', ('MOTC', 'RWL', .3), 160, 18.3, 6, dry=1), R('Suswa', ('QSR', 'DWO', .35), 150, 30.5, 8), R('Song', ('QSR', 'DWO', .8), 260, 30.5, 8, dry=1), R('Rispana', ('HRW', 'DDN', .55), 100, 18.3, 7, dry=1)]
PLACES = [
 M('Sugar mill, Modinagar', ('MDNR', 'E', 600), 'sugar_mill', 200), M('Sugar mill, Daurala', ('DRLA', 'W', 500), 'sugar_mill', 200), M('Sugar mill, Khatauli', ('KAT', 'E', 900), 'sugar_mill', 200), M('Sugar mill, Mansurpur', ('MSP', 'W', 500), 'sugar_mill', 200), M('Sugar mill, Rohana Kalan', ('RNA', 'E', 500), 'sugar_mill', 200), M('Sugar mill, Deoband', ('DBD', 'E', 800), 'sugar_mill', 200), M('Sugar mill, Iqbalpur', ('IQB', 'W', 500), 'sugar_mill', 200),
 M('Darul Uloom, Deoband', ('DBD', 'W', 900), None, 200, W + 'Deoband'), M('Company Garden, Saharanpur', (29.968, 77.561), None, 500, W + 'Saharanpur'), M('Solani aqueduct', (29.879, 77.892), None, 300, W + 'Roorkee', max=5000), M('Har Ki Pauri', (29.9566, 78.1710), None, 200, W + 'Haridwar'), M('Mansa Devi hill temple', (29.9580, 78.1650), None, 60, max=4000),
 H('Siwalik ridge over Haridwar', 29.965, 78.155, 5000, 230, 1100, 'sandstone', shape='ridge'), H('Chandi hill, across the Ganga', 29.935, 78.19, 5000, 260, 1500, 'sandstone'), H('Siwalik hills of Rajaji, west', 30.07, 78.09, 16000, 330, 3300, 'sandstone', max=14000, shape='ridge'), H('Siwalik hills of Rajaji, south', 30.00, 78.135, 7000, 280, 2000, 'sandstone', shape='ridge'), H('First Himalayan range, Narendranagar', 30.16, 78.27, 16000, 900, 4500, 'granite', max=18000, shape='range'), H('Mussoorie ridge', 30.45, 78.08, 22000, 1500, 6000, 'granite', max=22000, shape='range'),
 M('Sal forest of Rajaji', ('MOTC', 'QSR', .55, 'W', 60), None, 14000, TB + ' (14 km of track through the reserve); place estimated'), P('embankment', 'Bank over the Ganga Khadar', ('DSNI', 'ATMO', .6), 900, height=4), P('cutting', 'Foot of the hills north of Haridwar', ('HW', 'MOTC', .35), 700, depth=9),
 J('New Ghaziabad junction', 'GZN', 'Hapur, Moradabad, Delhi'), J('Meerut City junction', 'MTC', 'Hapur, Khurja'), J('Tapri junction', 'TPZ', 'Shamli, Delhi', 500), J('Saharanpur junction', 'SRE', 'Ambala', 1000), J('Laksar bypass', 'DSNI', 'Laksar, Moradabad'), J('Raiwala junction', 'RWL', 'Rishikesh'),
 *[X(n, a, b, f) for n, a, b, f in [('Guldhar', 'GUH', 'MDNR', .5), ('Pabli Khas', 'MUT', 'PQY', .6), ('Sakhoti Tanda', 'SKF', 'KAT', .5), ('Bamanheri', 'BMHR', 'RNA', .5), ('Talheri', 'DBD', 'THJ', .6), ('Baliakheri', 'BAE', 'SNKE', .5), ('Chodiala', 'CDL', 'IQB', .5), ('Pathri', 'ATMO', 'PRI', .5), ('Doiwala', 'DWO', 'HRW', .4)]]]
TOWNS = [('MTC', 'Meerut', 1310000), ('MOZ', 'Muzaffarnagar', 351838), ('DBD', 'Deoband', 97037), ('SRE', 'Saharanpur', 705478), ('RK', 'Roorkee', 132889), ('HW', 'Haridwar', 228832), ('DDN', 'Dehradun', 574840)]
CHECKED = {k: W + k for k in ('Meerut', 'Muzaffarnagar', 'Deoband', 'Saharanpur', 'Roorkee', 'Haridwar', 'Dehradun')}
FACTS = [
 (('MDNR',), 'To the hills since 1995', 'The Dehradun Shatabdi first ran on 26 January 1995.', W + 'Dehradun_Shatabdi_Express', {'only': ('12017',)}),
 (('MTC',), 'May 1857', 'On 10 May 1857 jailed soldiers broke out here, and the great revolt began. The day is still a local holiday.', W + 'Meerut'),
 (('MUT',), 'Cricket and scissors', 'Meerut makes sports goods, as Jalandhar does, and has long been known for its scissors.', W + 'Meerut'),
 (('MOZ',), 'Sugar bowl', 'Muzaffarnagar trades in jaggery and is called the sugar bowl of Uttar Pradesh.', W + 'Muzaffarnagar'),
 (('DBD',), 'A school of 1866', 'Darul Uloom, the seminary of Deoband, was founded on 21 May 1866.', W + 'Deoband'),
 (('SRE',), 'Turning back', 'The train changes direction here. It leaves with the engine at the other end.', W + 'Dehradun_Shatabdi_Express', {'only': ('12017',)}),
 (('BAE',), 'Carved in wood', 'Saharanpur is known for wood carving, and for a botanical garden older than 1750.', W + 'Saharanpur'),
 (('RK',), "India's first engine", 'In December 1851 the engine Jenny Lind pulled a goods train here, to help build the Ganges Canal.', W + 'Roorkee'),
 (('DNRA',), 'The great canal', 'The Ganges Canal opened on 8 April 1854. The engineering college founded here in 1847 is now IIT Roorkee.', W + 'Roorkee'),
 (('JWP',), 'Where the river meets the plain', 'The Ganga has come 253 km from Gaumukh when it leaves the hills at Haridwar.', W + 'Haridwar'),
 (('HW',), 'Gate of the gods', 'Evening prayers are held on the steps of Har Ki Pauri. Haridwar is one of four places of the Kumbh Mela.', W + 'Haridwar'),
 (('MOTC',), 'Elephants on the line', 'For 14 km the track runs through the Rajaji Tiger Reserve. Trains killed 20 elephants here from 1987 to 2002.', TB),
 (('QSR',), 'Rajaji', 'The park covers 820 sq km of the Siwalik hills. It became a tiger reserve in 2015.', W + 'Rajaji_National_Park'),
 (('HRW',), 'Rice of an exile', 'Dehradun basmati is said to have come with Dost Mohammad Khan, an Afghan ruler in exile.', W + 'Dehradun'),
 (('DDN',), 'End of the line', 'The station dates from 1899, and trains came in 1900. The Survey of India has its headquarters here.', W + s('Dehradun') + ' ; ' + W + 'Dehradun')]
