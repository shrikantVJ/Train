"""Station facts that carry a page: platforms p, height e in metres, page src; bld = building model, tier 1 to 3. NOW: today's code where the 2016 station table still has the old one."""
W = 'https://en.wikipedia.org/wiki/'
NOW = dict(CSTM='CSMT', MGS='DDU', ALD='PRYJ', JHS='VGLJ', HBD='NDPM', HBJ='RKMP', GR='KLBG', SBC='SBC', BCT='MMCT', MUV='BNRS')
q = lambda p, e, page, **k: dict(src=page if page.startswith('http') else W + page, **({'p': p} if p else {}), **({'e': e} if e is not None else {}), **k)
ST = {
 'CSTM': q(18, None, 'Chhatrapati_Shivaji_Terminus', tier=1, bld='stn_heritage', roof='terminal', note='11 main line and 7 suburban platforms; the World Heritage building of 1888 is drawn with our plain heritage model.'),
 'DR': q(7, 6.6, 'Dadar_railway_station', tier=1, bld='stn_modern', note='7 platforms on the Central side, 7 more on the Western side next door.'),
 'KJT': q(4, 51.8, 'Karjat_railway_station', tier=2, bld='stn_small_colonial'), 'LNL': q(3, 622, 'Lonavala_railway_station', tier=2, bld='stn_small_colonial'), 'SVJR': q(3, None, 'Shivajinagar_railway_station', tier=2, note='Two platforms and the newer 1A for suburban trains.'), 'TNA': q(10, None, 'Thane_railway_station', tier=1),
 'BY': q(None, None, 'Byculla_railway_station', tier=2, bld='stn_heritage'),
}
# heights without a page: our estimate, used only to keep the coarse ground grid in line
ELEV_EST = dict(CSTM=8, KAD=547, BY=6, CLA=6, TNA=7, KYN=9, SVJR=554)
SUBURBAN = set('MSD SNRD BY CHG CRD PR MTN SIN CLA VVH GC VK KJMG BND NHU MLND KLVA MBQ DIVA KOPR DI THK SHAD ABY TLA'.split())
GUESS = dict(CLA=8, DI=5, DIVA=8, GC=4, MLND=4, BND=4, VK=4, KAD=3, CCH=4, DAPD=4, SHAD=3, ABY=3, TLA=3)
