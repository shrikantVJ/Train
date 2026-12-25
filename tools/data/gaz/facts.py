"""Captions: (place, title, text up to 140 characters, page[, options]). The place decides the side: a compass word or a lat/lon beside the line. Nothing here may say left, right, up or down the line."""
W = 'https://en.wikipedia.org/wiki/'; DQ = W + 'Deccan_Queen'; CST = W + 'Chhatrapati_Shivaji_Terminus'; DQ1 = {'only': ('12123',)}; DQ2 = {'only': ('12123', '12124')}
FACTS = [
 (('CSTM',), 'A station like a cathedral', 'Frederick William Stevens drew this terminus. It opened on 20 May 1888 and has been a World Heritage Site since 2004.', CST, {'skip': ('10103',)}),
 (('CSTM', 'MSD', .8), 'Queen of the Deccan', 'This train first ran on 1 June 1930. Its regulars still mark its birthday every 1 June at Pune.', DQ, DQ2),
 (('BY',), 'Byculla, since 1853', 'One of the stops on the first railway in 1853. The present Grade I heritage building opened on 1 July 1892.', W + 'Byculla_railway_station'),
 (('DR',), 'Busiest stop in the city', 'In 1920 Dadar was among the first stations to get colour light signals. About 211,000 people a day began a trip here in 2016-17.', W + 'Dadar_railway_station'),
 (('VVH',), 'First behind electric power', 'The Deccan Queen was the first long-distance train here to run behind an electric engine, and the first with a dining car.', DQ, DQ2),
 (('BND',), 'Green for a queen', 'The dark green coaches with brown and yellow curves were chosen in 2020, partly because green keeps its look in the monsoon.', DQ, DQ2),
 (('TNA',), 'Where it all began', "India's first passenger train came here from Bori Bunder on 16 April 1853: 34 km, 14 coaches, about 400 people.", W + 'Thane_railway_station'),
 (('KJT',), 'Extra engines, please', 'Trains for Pune stop at Karjat to take bankers, two or three engines that push from behind up to Lonavala.', DQ, DQ1),
 (('KJT', 'KAD', .12), 'The great climb', 'At its peak in January 1861 some 42,000 people were at work on this incline. It opened in 1863.', W + 'Bhor_Ghat', DQ1),
 (('KJT', 'KAD', .5), '28 tunnels', 'Between Palasdari and Khandala the line threads 28 tunnels. The first incline had 25, and eight arched stone viaducts.', W + 'Bhor_Ghat', DQ1),
 (('LNL', 'MVL', .1), 'Bankers off', 'At 622 m the engines that pushed us are taken off, and the run over the Maval valley begins.', W + 'Lonavala_railway_station', DQ1),
 (('SVJR',), 'Once called Bhamburde', 'Shivajinagar station was long known as Bhamburde, the old name of this part of Pune.', W + 'Shivajinagar_railway_station'),
 ((18.7385, 73.3710), "Duke's Nose", 'The sharp peak near Khandala is named after the Duke of Wellington. Locals call it Nagphani, the cobra hood.', W + 'Khandala'),
 ((18.7070, 73.4760), 'Lohagad', 'Lohagad means iron fort. It stands 1,033 m above the sea.', W + 'Lohagad'),
 ((18.7830, 73.4704), 'Karla', "In this hill is the largest rock-cut prayer hall in India, about 45 m deep and 14 m high.", W + 'Karla_Caves'),
 ((18.7282, 73.4817), 'Bhaja caves', 'Twenty-two caves were cut into this hillside in the 2nd century BC.', W + 'Bhaja_Caves'),
 (('PUNE',), 'Pune, 1925', 'Trains have come here since 1858. The stone building was finished in 1925.', W + 'Pune_Junction_railway_station'),
]

# Captions written for the other direction: what they say when a train passes the other way (title kept unless a second one is given). BORROW_FACTS uses them.
REVERSED = {
 'Running since 1972': 'The first Rajdhani from Bombay left on 17 May 1972. It became a daily train only in October 2000.',
 'A second crossing': 'Between the island and Bhayandar lies this north channel. Trains use concrete bridges of 1983 and 2004.',
 'The hill of Pavagadh': 'The lone hill is Pavagadh, about 800 m high. With old Champaner it became a World Heritage Site in 2004.',
 'Head office on the hill': 'Ratlam, at 493 m, is the headquarters of a railway division with 120 stations.',
 'The road to Mathura': ('This is the old Nagda-Muttra State Railway, 542 km almost due south from Mathura to Nagda.', 'The road from Mathura'),
 'Govardhan': 'The sacred hill nearby is 8 km long but only 30 m high at its top.',
 'The long climb': ('Down from Rentiya to Limkheda the line falls 1 in 150, the steepest broad gauge stretch of the Ratlam division.', 'The long descent'),
 'The Dara viaduct': 'Sixteen spans on tall black stone piers carry the northbound track beside us through the hills.',
 'First meeting with the Chambal': ('Nagda sits on the Chambal. Its Birla works is called Asia\'s largest maker of viscose staple fibre.', 'Last sight of the Chambal'),
 'Lights on: a tunnel': ('A new tunnel was dug at Panch Pipliya in 1988 to ease the line through these hills.', 'Tunnel of 1988'),
 "The fire's earlier home": 'Before Udvada, the sacred Parsi fire was kept at Navsari, brought after Sanjan was attacked.',
 'Lights at Shaktinagar': 'Eight units, 1,720 MW. The power station drinks from the Krishna beside it.',
 'Sirumalai': 'This massif covers about 200 sq km. Coffee and a small hill banana grow on top.',
 'Kaveri': 'The river splits in two here. Srirangam, between the arms, is an island about 31 km long.',
 'Vedanthangal': "India's oldest wildlife sanctuary lies near here. More than 40,000 birds gather in a season.",
 'Tiruttani': 'The hill carries a Murugan temple, one of the six sacred homes of the god.',
 'Gingee beyond the dark': ('West of Tindivanam, Gingee fort climbs hills about 240 m high. It joined the World Heritage list in 2025.', 'Gingee'),
 'Vontimitta': 'The Kodandarama temple stands in a village about 151 m above the sea.',
 'Tungabhadra': 'The first bridge here ran 4,060 feet on 58 spans. Mantralayam lies downstream.',
 'This very train': ('In November 2021 floods covered the track from Nandalur to Rajampet. Our sister train 22102 was sent another way.', 'The flood of 2021')}
