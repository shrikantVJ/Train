"""Writes routes/r<no>.py for a train made of researched pieces: see parts.py. add(no, doc, name, ...) is called from short lists; the module it writes can be edited by hand afterwards."""
import os
def add(no, doc, name, T, parts, coaches, note, *, other='', who='etrain', livery='lhb_red', days=127, text='daily', vmax=130, loco='WAP-7', src=('ix', 'et'), wiki=None, times=None, lead=420, tail=420, nl='', keep='()'):
    u = dict(ix=f'https://www.ixigo.com/trains/{no}', et=f'https://etrain.info/train/{no}/schedule'); pages = [u[s] for s in src]; times = times or ('Times: ' + (' and '.join(pages) + ', which agree' if len(pages) > 1 else pages[0]) + ', read 25 December 2026')
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'r{no}.py'), 'w', encoding='utf-8').write(f'''"""{no} {doc}"""
from routes.parts import sheet
NAME = {name!r}; LIVERY = {livery!r}; LEAD, TAIL = {lead}, {tail}; DAYS = {days}; DAYS_TEXT = {text!r}; VMAX = {vmax}
TIMES = {times!r}
T, NOTES = sheet(\'\'\'{T.strip()}\'\'\', {other!r}, {who!r}, {keep})
PARTS = {parts!r}
COACHES = {coaches!r}; LOCO = 'WAP-7'; LOCO_REAL = {loco!r}
COACH_NOTE = {note!r}
COACH_SRC = {pages + ([wiki] if wiki else [])!r}
{nl.strip()}
''')
