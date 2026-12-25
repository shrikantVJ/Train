"""Station and train names from shouting capitals to reading case."""
import re
KEEP = {'SF', 'AC', 'MEMU', 'DEMU', 'EMU', 'MMTS', 'LTT', 'CST', 'CSMT', 'JP', 'MG', 'BG', 'II', 'III', 'IV', 'DLS', 'BSB', 'VIP'}
FIX = {'JN': 'Jn', 'EXP': 'Express', 'PASS': 'Passenger', 'SPL': 'Special', 'RD': 'Road', 'CANTT': 'Cantt', 'JN.': 'Jn'}
def nice(s, keep=frozenset()):
    s = re.sub(r'\s+', ' ', (s or '').replace('_', ' ').replace('|', ' ')).strip(' .-')
    def w(m):
        x = m.group(0); u = x.upper()
        return u if u in keep else FIX[u] if u in FIX else x.capitalize() if x.isupper() or (x.islower() and x not in ('and', 'of')) else x
    return re.sub(r"[A-Za-z']+", w, s)
JUNK = re.compile(r'cabin|goods|\bctl\b|\btransh|\bmmr$|\byard\b|block hut|c panel', re.I)
def junk(code, name):
    """timing points in the timetable that have no platform or name board"""
    return bool(re.match(r'(XX|YY)-', code) or JUNK.search(name or '') or ((name or '').upper().strip() == code and not re.search('[AEIOUY]', code)))
