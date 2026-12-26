"""12430 New Delhi to Lucknow AC Superfast by Moradabad and Bareilly"""
from routes.parts import sheet
NAME = 'New Delhi - Lucknow AC Superfast Express'; LIVERY = 'lhb_red'; LEAD, TAIL = 420, 420; DAYS = 127; DAYS_TEXT = 'daily'; VMAX = 130
TIMES = 'Times: https://etrain.info/train/12430/schedule, read 25 December 2026'
T, NOTES = sheet('''NDLS|0||23:25|1|9
GZB|26|00:03|00:05|2|2
MB|167|02:13|02:20|2|1
BE|258|03:33|03:35|2|1
SPN|328|04:40|04:42|2|2
LKO|493|07:25||2|1''', '', 'etrain', ())
PARTS = [('12429', 'NDLS', 'LKO')]
COACHES = 'ENG PWR BE1 H1 A6-A1 M3-M1 B9-B1 PWR'; LOCO = 'WAP-7'; LOCO_REAL = 'not listed on the page read'
COACH_NOTE = 'Order from etrain.info. The LHB coaches in red and grey are our estimate. All coaches are air conditioned. The order on a given day can change.'
COACH_SRC = ['https://etrain.info/train/12430/schedule']

