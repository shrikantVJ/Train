"""Painted textures for the code-built town parts (src/world/settlement/town.ts): facades, openings, wall adverts and cut-outs, with lit twins for the night.
Original artwork, invented names. Needs pillow and numpy; writes PNGs that props_urban_town.mjs packs into public/assets/props_urban_town.lod0.glb."""
import math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = '/home/user/work/khidki/blender/assets/'; OUT = D + 'props_urban_src/town/'; F = D + 'stn_stalls_fonts/'
S = 1024; C = 256  # painted at twice the shipped size
R = random.Random(5); NR = np.random.RandomState(5)
def font(n, s): return ImageFont.truetype(F + n + '.ttf', s, layout_engine=ImageFont.Layout.RAQM)
def noise(w, h, f, seed, oct=4, sx=1., sy=1.):
    r = np.random.RandomState(seed); o = np.zeros((h, w)); a = 1; t = 0
    for k in range(oct):
        gx = max(2, int(f * sx * 2 ** k)); gy = max(2, int(f * sy * 2 ** k)); g = r.rand(gy, gx).astype(np.float32); g = np.concatenate([g, g[:1]], 0); g = np.concatenate([g, g[:, :1]], 1)
        im = Image.fromarray(g); x = np.asarray(im.resize((int(w * (gx + 1) / gx) , int(h * (gy + 1) / gy)), Image.BICUBIC))[:h, :w]; o += a * x; t += a; a *= .5
    return o / t
def plaster(w, h, seed, base=(236, 231, 220), dirt=.35, streak=.5):
    """Lime-washed cement: blotches, runs of black algae below every ledge, patches of repair."""
    n = noise(w, h, 5, seed); m = noise(w, h, 24, seed + 1); st = noise(w, h, 3, seed + 2, 5, sx=22, sy=.7); v = 1 - dirt * np.clip(n * 1.5 - .55, 0, 1) - .10 * (m - .5) - streak * np.clip(st - .56, 0, 1) * 2.2
    p = noise(w, h, 6, seed + 9) > .71; v = np.where(p, v * .86 + .02, v); a = np.asarray(base)[None, None] * v[..., None]; a[..., 2] *= 1 - .10 * np.clip(n - .4, 0, 1); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def shade(im, box, k0, k1, vert=True):
    """Multiply a box by a ramp from k0 to k1: painted contact shadow."""
    x0, y0, x1, y1 = [int(v) for v in box]; x0, y0 = max(0, x0), max(0, y0); a = np.asarray(im.crop((x0, y0, x1, y1))).astype(float); n = a.shape[0] if vert else a.shape[1]; r = np.linspace(k0, k1, n); a[..., :3] *= (r[:, None, None] if vert else r[None, :, None]); im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x0, y0))
def ink(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
WOOD = [(92, 62, 40), (58, 92, 78), (54, 78, 110), (120, 88, 52), (96, 38, 32), (70, 104, 92)]
CLOTH = [(178, 58, 52), (214, 160, 60), (64, 104, 150), (92, 138, 96), (188, 108, 136), (222, 214, 196), (120, 72, 128), (208, 116, 60), (70, 130, 140)]
WARM = [(255, 176, 92), (255, 196, 120), (255, 160, 74)]; COOL = [(196, 226, 255), (214, 236, 255), (178, 240, 220)]
def ramp(e, box, c, k0=.55, k1=1.):
    x0, y0, x1, y1 = [int(v) for v in box]; h, w = y1 - y0, x1 - x0
    if h < 2 or w < 2: return
    yy, xx = np.mgrid[0:h, 0:w]; g = np.exp(-(((xx / w - .5) / .6) ** 2 + ((yy / h - .22) / .7) ** 2)); a = np.asarray(c)[None, None] * (k0 + (k1 - k0) * g)[..., None]; e.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x0, y0))
def room(e, ed, box, r, cool=None):
    """What a lit room shows from outside: wall glow, a tube light or bulb, a shelf, a head or two, half-drawn curtains."""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0; cool = r.random() < .45 if cool is None else cool; c = r.choice(COOL if cool else WARM); wall = r.choice([(1, .95, .85), (.75, 1, .85), (.8, .9, 1), (1, .8, .78)]); c2 = tuple(a * b for a, b in zip(c, wall)); ramp(e, box, c2, .32, .8)
    if cool: ed.rectangle((x0 + w * .3, y0 + h * .1, x0 + w * .8, y0 + h * .14), fill=(255, 255, 255))
    else: ed.ellipse((x0 + w * .45, y0 + h * .1, x0 + w * .45 + w * .1, y0 + h * .1 + w * .1), fill=(255, 244, 214))
    if r.random() < .5: ed.rectangle((x0 + w * r.uniform(.05, .3), y0 + h * .5, x0 + w * r.uniform(.4, .6), y1), fill=ink(c2, .22))  # cupboard
    if r.random() < .35: q = x0 + w * r.uniform(.3, .75); ed.ellipse((q - w * .07, y0 + h * .48, q + w * .07, y0 + h * .48 + w * .16), fill=ink(c2, .12)); ed.rounded_rectangle((q - w * .15, y0 + h * .48 + w * .15, q + w * .15, y1 + 4), 6, fill=ink(c2, .12))
    if r.random() < .75:
        cl = r.choice(CLOTH); k = tuple(int(a * b / 255 * .75) for a, b in zip(c, cl)); a0 = r.uniform(.2, .5); mode = r.random()
        if mode < .35: ramp(e, (x0, y0, x1, y1), k, .5, 1.)
        else:
            ramp(e, (x0, y0, x0 + w * a0, y1), k, .45, .9)
            if mode < .8: ramp(e, (x1 - w * a0 * .8, y0, x1, y1), k, .45, .9)
        for q in range(int(x0), int(x1), 7): ed.line((q, y0, q, y1), fill=None)
def window(im, d, e, ed, x0, y0, w, h, r, grille=True, frame=None, chajja=True, lit=True):
    """One window with reveal, shutters or grille, and a sunshade; day on im, night on e."""
    x1, y1 = x0 + w, y0 + h; frame = frame or r.choice(WOOD); d.rectangle((x0 - 5, y0 - 5, x1 + 5, y1 + 7), fill=(196, 190, 178)); g = (34 + r.randint(0, 16), 40 + r.randint(0, 14), 46 + r.randint(0, 12)); d.rectangle((x0, y0, x1, y1), fill=g)
    if r.random() < .6: cl = r.choice(CLOTH); a = r.uniform(.25, .95); d.rectangle((x0, y0, x0 + w * a, y1), fill=ink(cl, .55)); [d.line((q, y0, q, y1), fill=ink(cl, .42), width=2) for q in range(int(x0), int(x0 + w * a), 8)]
    else: d.polygon([(x0, y0 + h * .5), (x1, y0 + h * .1), (x1, y0 + h * .4), (x0, y0 + h * .85)], fill=ink(g, 1.7))  # sky in the glass
    if lit: room(e, ed, (x0, y0, x1, y1), r)
    n = 2 if w < 70 else 3
    for k in range(n + 1): q = x0 + w * k / n; d.rectangle((q - 3, y0, q + 3, y1), fill=frame); ed.rectangle((q - 3, y0, q + 3, y1), fill=(0, 0, 0))
    for q in (y0, y1, y0 + h * .3): d.rectangle((x0 - 3, q - 3, x1 + 3, q + 3), fill=frame); ed.rectangle((x0 - 3, q - 3, x1 + 3, q + 3), fill=(0, 0, 0))
    if grille:
        gc = r.choice([(40, 38, 36), (210, 206, 196), (120, 60, 40)])
        for k in range(1, int(w / 9)): q = x0 + 9 * k; d.line((q, y0, q, y1), fill=gc, width=1); ed.line((q, y0, q, y1), fill=(0, 0, 0), width=2)
        for k in range(1, int(h / 26)): q = y0 + 26 * k; d.line((x0, q, x1, q), fill=gc, width=2)
    shade(im, (x0, y0, x1, y0 + h * .35), .45, 1); shade(im, (x0, y1 + 7, x1, y1 + 40), .8, 1); d.rectangle((x0 - 9, y1 + 5, x1 + 9, y1 + 11), fill=(206, 200, 188))
    if chajja: d.rectangle((x0 - 14, y0 - 24, x1 + 14, y0 - 13), fill=(208, 203, 192)); d.rectangle((x0 - 14, y0 - 13, x1 + 14, y0 - 10), fill=(120, 114, 104)); shade(im, (x0 - 14, y0 - 10, x1 + 14, y0 + 16), .55, .95)
def door(im, d, e, ed, x0, y0, w, h, r, open_=False, col=None, lit=True):
    x1, y1 = x0 + w, y0 + h; col = col or r.choice(WOOD); d.rectangle((x0 - 7, y0 - 7, x1 + 7, y1), fill=ink(col, .7))
    if open_:
        d.rectangle((x0, y0, x1, y1), fill=(30, 27, 25)); lit and room(e, ed, (x0, y0, x1, y1), r); d.polygon([(x0, y0), (x0 + w * .22, y0 + 7), (x0 + w * .22, y1), (x0, y1)], fill=col); ed.polygon([(x0, y0), (x0 + w * .22, y0 + 7), (x0 + w * .22, y1), (x0, y1)], fill=(20, 14, 8))
        if r.random() < .5: cl = r.choice(CLOTH); d.rectangle((x0 + w * .22, y0, x1, y0 + h * .55), fill=ink(cl, .7)); [d.line((q, y0, q, y0 + h * .55), fill=ink(cl, .5), width=2) for q in range(int(x0 + w * .22), int(x1), 9)]; ramp(e, (x0 + w * .22, y0, x1, y0 + h * .55), tuple(int(v * .5) for v in cl), .5, 1)
    else:
        d.rectangle((x0, y0, x1, y1), fill=col)
        for a in (0, .5):
            for b in (.06, .38, .68): q = (x0 + w * (a + .07), y0 + h * b, x0 + w * (a + .43), y0 + h * (b + .25)); d.rectangle(q, fill=ink(col, .78)); d.rectangle((q[0] + 4, q[1] + 4, q[2] - 2, q[3] - 2), fill=ink(col, 1.12))
        d.line((x0 + w / 2, y0, x0 + w / 2, y1), fill=ink(col, .4), width=3); ed.rectangle((x0 + 3, y1 - 4, x1 - 3, y1 - 1), fill=(150, 100, 50))
    shade(im, (x0, y0, x1, y0 + h * .2), .5, 1)
def balcony(im, d, e, ed, x, y, r, w=224):
    """Slab, railing, door behind, washing over the rail."""
    x0 = x + (C - w) / 2; x1 = x0 + w; f = y + 214; d.rectangle((x0, y + 34, x1, f), fill=(176, 170, 158)); shade(im, (x0, y + 34, x1, f), .45, .82); door(im, d, e, ed, x0 + 20, y + 62, 66, f - y - 62, r, r.random() < .5); window(im, d, e, ed, x0 + 116, y + 84, 82, 74, r, chajja=False)
    if r.random() < .7: ed.rectangle((x0 + 92, y + 46, x0 + 128, y + 50), fill=(255, 255, 255)); a = np.asarray(e.crop((int(x0), y + 34, int(x1), int(f)))).astype(float); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; g = np.exp(-(((xx - 108) / 70) ** 2 + ((yy - 14) / 70) ** 2)); a += np.asarray((120, 140, 160))[None, None] * g[..., None] * .6; e.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (int(x0), y + 34))
    solid = r.random() < .4; top = f - 62; rc = r.choice([(40, 40, 42), (222, 218, 208), (110, 60, 44)])
    if solid: d.rectangle((x0, top, x1, f), fill=(224, 219, 206)); ed.rectangle((x0, top, x1, f), fill=(0, 0, 0)); [d.rectangle((x0 + 10 + k * 34, top + 14, x0 + 32 + k * 34, f - 12), fill=(188, 182, 168)) for k in range(6)]
    else:
        for k in range(0, int(w), 8): d.line((x0 + k, top, x0 + k, f), fill=rc, width=2)
        d.rectangle((x0, top - 3, x1, top + 3), fill=rc)
    q = x0 + 8
    while q < x1 - 34 and r.random() < .8: ww = r.randint(16, 40); c = r.choice(CLOTH); d.rectangle((q, top, q + ww, top + r.randint(34, 72)), fill=ink(c, .9)); ed.rectangle((q, top, q + ww, top + 50), fill=(0, 0, 0)); q += ww + r.randint(2, 20)
    d.rectangle((x0 - 4, f, x1 + 4, f + 9), fill=(214, 208, 196)); d.rectangle((x0 - 4, f + 9, x1 + 4, f + 12), fill=(110, 104, 96)); shade(im, (x0 - 4, f + 12, x1 + 4, min(y + C, f + 36)), .6, .95)
def facade(name, seed, mix):
    r = random.Random(seed); im = plaster(S, S, seed, dirt=.4, streak=.65); d = ImageDraw.Draw(im); e = Image.new('RGB', (S, S)); ed = ImageDraw.Draw(e)
    for j in range(4):
        y = j * C; d.rectangle((0, y, S, y + 11), fill=(205, 199, 186)); d.rectangle((0, y + 11, S, y + 14), fill=(128, 121, 110)); shade(im, (0, y + 14, S, y + 40), .78, 1)
        for i in range(4):
            x = i * C; k = mix[(j * 4 + i) % len(mix)]
            if k == 'w': w = r.choice([92, 104, 118]); window(im, d, e, ed, x + (C - w) / 2 + r.randint(-16, 16), y + 84, w, 104, r)
            elif k == 'v': window(im, d, e, ed, x + 98, y + 70, 48, 44, r, grille=False); d.line((x + 178, y, x + 178, y + C), fill=(132, 128, 120), width=8); d.line((x + 180, y, x + 180, y + C), fill=(178, 174, 164), width=2); shade(im, (x + 186, y, x + 214, y + C), .82, .92, False)
            elif k == 'a': window(im, d, e, ed, x + 42, y + 84, 96, 104, r); d.rectangle((x + 160, y + 132, x + 218, y + 172), fill=(222, 220, 212)); d.ellipse((x + 166, y + 137, x + 196, y + 167), fill=(96, 96, 94)); shade(im, (x + 160, y + 172, x + 218, y + 215), .6, .95)
            elif k == 'b': balcony(im, d, e, ed, x, y, r)
            elif k == '2': [window(im, d, e, ed, x + q, y + 88, 62, 92, r) for q in (42, 152)]
    save(im, name); save(e.filter(ImageFilter.GaussianBlur(1.2)), name + '_e')
def save(im, n): im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(OUT + n + '.png')
# ---------------- openings: 4 x 4 cells, each a piece of wall with one thing in it, bottom of the cell = floor
def openings():
    r = random.Random(11); im = plaster(S, S, 40, dirt=.25, streak=.35); d = ImageDraw.Draw(im); e = Image.new('RGB', (S, S)); ed = ImageDraw.Draw(e)
    def cell(i): return (i % 4) * C, (i // 4) * C
    x, y = cell(0); door(im, d, e, ed, x + 8, y + 8, 240, 248, r, col=(58, 96, 84))                      # 0 double door shut
    x, y = cell(1); door(im, d, e, ed, x + 8, y + 8, 240, 248, r, True, col=(112, 78, 46))                # 1 door open
    for i, g in ((2, True), (3, True), (4, False), (5, True)): x, y = cell(i); window(im, d, e, ed, x + 14, y + 34, 228, 196, r, g, chajja=True)  # 2-5 windows
    x, y = cell(6); d.rectangle((x, y, x + C, y + C), fill=(120, 124, 122)); [d.rectangle((x, y + k, x + C, y + k + 5), fill=(92, 96, 95)) for k in range(0, C, 12)]; shade(im, (x, y, x + C, y + 60), .5, 1); d.rectangle((x + 108, y + 226, x + 148, y + 238), fill=(50, 50, 50)) # 6 shutter down
    for i in (7, 8):                                                                                      # 7, 8 shops open
        x, y = cell(i); d.rectangle((x, y, x + C, y + C), fill=(38, 32, 28)); ramp(e, (x, y, x + C, y + C), COOL[0] if i == 7 else WARM[1], .35, .9)
        for j in range(5):
            yy = y + 26 + j * 34; q = x + 6
            while q < x + C - 14: w = r.randint(8, 22); h = r.randint(16, 28); c = r.choice(CLOTH + [(230, 226, 214), (60, 130, 80)]); d.rectangle((q, yy + 30 - h, q + w, yy + 30), fill=ink(c, .8)); ed.rectangle((q, yy + 30 - h, q + w, yy + 30), fill=ink(c, .85)); q += w + r.randint(1, 5)
            d.rectangle((x, yy + 30, x + C, yy + 34), fill=(94, 78, 60)); ed.rectangle((x, yy + 30, x + C, yy + 34), fill=(50, 40, 30))
        d.rectangle((x + 10, y + 188, x + C - 60, y + C), fill=r.choice([(150, 60, 48), (70, 100, 120)])); ed.rectangle((x + 10, y + 188, x + C - 60, y + C), fill=(60, 40, 30)); ed.rectangle((x + 60, y + 10, x + 190, y + 17), fill=(255, 255, 255)); shade(im, (x, y, x + C, y + 70), .4, 1)
        for k in range(5): q = x + 20 + k * 44; d.rounded_rectangle((q, y + 6, q + 14, y + 6 + r.randint(24, 60)), 3, fill=r.choice(CLOTH)); ed.rounded_rectangle((q, y + 6, q + 14, y + 40), 3, fill=ink(r.choice(CLOTH), .6))
    x, y = cell(9); d.rectangle((x + 10, y + 10, x + C - 10, y + C - 10), fill=(190, 182, 166))           # 9 concrete jaali
    for a in range(5):
        for b in range(5): d.rectangle((x + 20 + a * 45, y + 20 + b * 45, x + 54 + a * 45, y + 54 + b * 45), fill=(52, 48, 44)); ramp(e, (x + 20 + a * 45, y + 20 + b * 45, x + 54 + a * 45, y + 54 + b * 45), (150, 100, 52), .7, 1)
    x, y = cell(10); [door(im, d, e, ed, x + 10 + k * 124, y + 40, 100, 216, r, col=c, lit=False) for k, c in enumerate([(120, 130, 134), (88, 118, 140)])]    # 10 outhouse doors
    x, y = cell(11); door(im, d, e, ed, x + 8, y + 8, 240, 248, r, True, col=(60, 84, 120))                                                              # 11 door open, tube light
    x, y = cell(12); br = Image.fromarray(np.uint8(np.clip(np.stack([noise(C, C, 10, 60) * 60 + v for v in (120, 76, 58)], -1), 0, 255))); im.paste(br, (x, y)); [d.line((x, y + k, x + C, y + k), fill=(158, 150, 136), width=3) for k in range(0, C, 17)]; [d.line((x + k + (8 if j % 2 else 25), y + j * 17, x + k + (8 if j % 2 else 25), y + j * 17 + 17), fill=(150, 142, 128), width=2) for j in range(16) for k in range(-8, C - 20, 34)]; d.rectangle((x + 60, y + 60, x + 196, y + C), fill=(24, 22, 21)); shade(im, (x + 60, y + 60, x + 196, y + 130), 1.4, .8) # 12 opening of an unfinished floor
    x, y = cell(13); window(im, d, e, ed, x + 14, y + 34, 228, 196, r, False); d.rectangle((x + 60, y + 110, x + 196, y + 216), fill=(206, 204, 196)); [d.line((x + 66, y + k, x + 190, y + k), fill=(132, 132, 128), width=3) for k in range(118, 212, 8)]  # 13 window with desert cooler
    x, y = cell(14); d.rectangle((x, y, x + C, y + C), fill=(60, 104, 118)); [d.rectangle((x + k, y, x + k + 6, y + C), fill=(48, 86, 98)) for k in range(0, C, 20)]; [d.rectangle((x, y + k, x + C, y + k + 8), fill=(84, 126, 138)) for k in (20, 120, 230)]; a = noise(C, C, 7, 88); q = np.asarray(im.crop((x, y, x + C, y + C))).astype(float); q = np.where((a > .6)[..., None], np.array([118, 72, 46])[None, None] * (.7 + .5 * a[..., None]), q); im.paste(Image.fromarray(np.uint8(np.clip(q, 0, 255))), (x, y))  # 14 rusty sheet gate
    x, y = cell(15); room(e, ed, (x + 14, y + 34, x + 242, y + 230), r, True); window(im, d, e, ed, x + 14, y + 34, 228, 196, r, True)                       # 15 window
    save(im, 'open'); save(e.filter(ImageFilter.GaussianBlur(1)), 'open_e')
# ---------------- wall adverts and shop boards: 2 x 6
def ads():
    im = Image.new('RGB', (S, S)); H = S // 6; W = 512; T = [
        ('tam', 'நிலவு சிமெண்ட்', 'popb', 'STRONG AS STONE', (28, 74, 150), (255, 224, 64)), ('popb', 'VELVI PIPES', 'tam', 'விவசாயிகளின் தேர்வு', (232, 226, 206), (176, 34, 32)),
        ('dev', 'शेतकरी खत केंद्र', 'popm', 'SEEDS  ·  PUMPS  ·  PIPES', (26, 110, 62), (250, 244, 220)), ('dev', 'प्रवेश सुरू आहे', 'popb', 'SAHYADRI ENGLISH SCHOOL', (250, 214, 60), (150, 28, 40)),
        ('popb', 'PLOTS FOR SALE', 'popm', 'BANK LOAN AVAILABLE', (240, 236, 224), (24, 70, 140)), ('bebas', 'THUNGA CEMENT', 'popm', 'BUILDS FOR GENERATIONS', (190, 38, 30), (255, 246, 226)),
        ('tam', 'அன்னை டீ ஸ்டால்', 'popm', 'TEA  COFFEE  TIFFIN', (150, 30, 36), (255, 220, 110)), ('dev', 'माऊली चहा', 'popm', 'VADAPAV  MISAL  POHE', (244, 150, 30), (60, 20, 16)),
        ('bebas', 'SRI HAMPA MOBILES', 'popm', 'RECHARGE  REPAIR', (30, 40, 90), (120, 230, 220)), ('popb', 'NEELA MEDICALS', 'popm', 'DRUGGIST  OPEN 24 HRS', (236, 240, 236), (18, 120, 70)),
        ('popb', 'GOWRI HARDWARE', 'popm', 'PAINTS  SANITARY  TOOLS', (246, 206, 40), (36, 34, 32)), ('tam', 'முருகன் ஜவுளி', 'popm', 'SAREES  DHOTIES', (120, 24, 92), (255, 226, 170))]
    for i, (f1, a, f2, b, bg, fg) in enumerate(T):
        x, y = (i % 2) * W, (i // 2) * H; p = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(p); s = 84
        while d.textlength(a, font=font(f1, s)) > W - 40: s -= 3
        d.text((W / 2, H * .4), a, font=font(f1, s), fill=fg, anchor='mm'); s = 34
        while d.textlength(b, font=font(f2, s)) > W - 60: s -= 2
        d.text((W / 2, H * .82), b, font=font(f2, s), fill=fg, anchor='mm')
        if i < 6: d.rectangle((6, 6, W - 7, H - 7), outline=fg, width=5)
        else: d.rectangle((0, 0, W - 1, H - 1), outline=(70, 66, 60), width=7)
        q = np.asarray(p).astype(float); n = noise(W, H, 9, 100 + i, 5); st = noise(W, H, 3, 130 + i, 4, 20, .8); k = 1 if i < 6 else .45; wall = np.array([196, 186, 168])[None, None] * (.8 + .4 * n[..., None]); m = np.clip((n - .58) * 9, 0, 1)[..., None] * .8 * k; q = q * (1 - m) + wall * m; q *= (1 - .55 * k * np.clip(st - .5, 0, 1) * 2)[..., None]; q[-26:] *= np.linspace(1, .7, 26)[:, None, None] if i < 6 else 1; q = q * .86 + 16; im.paste(Image.fromarray(np.uint8(np.clip(q, 0, 255))), (x, y))
    im.resize((512, 512), Image.LANCZOS).save(OUT + 'ads.png')
# ---------------- cut-outs with alpha, 4 x 4
def cut():
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = random.Random(23)
    def laundry(x, y, w, h):                                                                             # row 0: washing lines, two of 512 x 256
        d.line((x, y + 16, x + w, y + 16), fill=(60, 56, 50, 255), width=4); q = x + 8
        while q < x + w - 30:
            k = r.random(); c = r.choice(CLOTH + [(236, 232, 222)] * 2); s = ink(c, .72)
            if k < .4: ww, hh = r.randint(60, 110), r.randint(150, 214); ww = min(ww, x + w - q - 4); d.rectangle((q, y + 16, q + ww, y + hh), fill=c); [d.line((q + j, y + 20, q + j + 3, y + hh), fill=s, width=4) for j in range(8, ww, 17)]; d.rectangle((q, y + hh - 16, q + ww, y + hh - 6), fill=r.choice(CLOTH))
            elif k < .75: ww, hh = 56, r.randint(70, 90); d.polygon([(q, y + 16), (q + ww, y + 16), (q + ww + 14, y + 44), (q + ww - 2, y + 54), (q + ww - 6, y + 16 + hh), (q + 6, y + 16 + hh), (q + 2, y + 54), (q - 10, y + 44)], fill=c); d.line((q + ww / 2, y + 18, q + ww / 2, y + 14 + hh), fill=s, width=3)
            else: ww, hh = 44, 124; d.polygon([(q, y + 16), (q + ww, y + 16), (q + ww + 2, y + hh), (q + ww * .58, y + hh), (q + ww * .5, y + 52), (q + ww * .42, y + hh), (q - 2, y + hh)], fill=ink(c, .7))
            q += ww + r.randint(8, 26)
    laundry(0, 0, 512, 256); laundry(512, 0, 512, 256)
    def rubbish(x, y):                                                                                   # row 1: plastic and leaves
        for k in range(420):
            t = r.random(); px = x + 128 + (r.random() + r.random() - 1) * 122; hmax = 150 * max(0, 1 - abs(px - x - 128) / 122) ** .8; py = y + 252 - r.random() * hmax; s = r.uniform(4, 11); c = r.choice([(204, 200, 190), (186, 188, 190), (84, 108, 140), (150, 78, 62), (120, 104, 84), (110, 98, 82), (86, 76, 62), (132, 118, 98), (100, 90, 74), (94, 84, 70), (196, 168, 80), (92, 120, 80), (60, 56, 52), (140, 126, 106)]); d.polygon([(px + math.cos(a) * s * r.uniform(.5, 1.2), py + math.sin(a) * s * r.uniform(.3, .9)) for a in (0, 1.2, 2.4, 3.7, 5)], fill=ink(c, r.uniform(.5, .95)) + (255,))
    rubbish(0, 256)
    for k in range(150): a, q = r.uniform(0, 6.28), 120 * r.random() ** .6; px, py = 384 + math.cos(a) * q, 384 + math.sin(a) * q; s = r.uniform(3, 9); c = r.choice([(204, 200, 190), (190, 190, 188), (96, 116, 142), (150, 84, 66), (128, 112, 90), (108, 96, 78), (176, 156, 96)]); d.polygon([(px + math.cos(b) * s * r.uniform(.5, 1.2), py + math.sin(b) * s * r.uniform(.5, 1.1)) for b in (0, 1.2, 2.4, 3.7, 5)], fill=ink(c, r.uniform(.6, .95)) + (255,))  # litter from above
    def leaves(x, y, w, h, n, cs, sz, shape):
        for k in range(n):
            u, v = r.random(), r.random()
            if not shape(u, v): continue
            px, py = x + u * w, y + v * h; a = r.uniform(0, 6.28); s = r.uniform(*sz); c = ink(r.choice(cs), .55 + .6 * (1 - v) * r.uniform(.7, 1.15)); d.polygon([(px + math.cos(a) * s, py + math.sin(a) * s), (px + math.cos(a + 1.6) * s * .4, py + math.sin(a + 1.6) * s * .4), (px - math.cos(a) * s, py - math.sin(a) * s), (px - math.cos(a + 1.6) * s * .4, py - math.sin(a + 1.6) * s * .4)], fill=c + (255,))
    GR = [(92, 118, 58), (74, 100, 50), (112, 130, 66), (60, 86, 46)]; leaves(516, 260, 248, 248, 1500, GR, (6, 13), lambda u, v: (u - .5) ** 2 / .22 + (v - .55) ** 2 / .24 < 1 - .35 * r.random()); leaves(772, 262, 248, 246, 1100, GR + [(150, 60, 110)], (5, 11), lambda u, v: v > .12 + .5 * abs(math.sin(u * 7)) * r.random())  # shrub, creeper
    # row 2: banana plant, barbed wire, dish and aerial, people-sized tulsi pot
    for a, l, k in ((-1.2, 150, .9), (-.7, 170, 1), (-.25, 190, 1.1), (.2, 190, 1), (.65, 170, .95), (1.15, 150, .85), (-1.7, 110, .8), (1.7, 110, .75)):
        pts = [(128 + math.sin(a * t) * l * t, 512 + 150 - math.cos(a * t) * l * t * .95 + (t ** 3) * 34 * abs(a)) for t in np.linspace(0, 1, 9)]; wd = [2, 14, 22, 26, 27, 25, 20, 12, 2]; Lf = [(px - w * .9, py - w * .3) for (px, py), w in zip(pts, wd)]; Rt = [(px + w * .9, py + w * .3) for (px, py), w in zip(pts, wd)]; c = ink((112, 142, 60), k); d.polygon(Lf + Rt[::-1], fill=c + (255,)); d.line(pts, fill=ink(c, 1.3) + (255,), width=4); [d.line((pts[j], Lf[j]), fill=ink(c, .7) + (255,), width=2) for j in range(1, 8)]
    d.polygon([(114, 768), (142, 768), (136, 640), (120, 640)], fill=(120, 116, 74, 255))
    for yy in (30, 100, 170, 240): d.line((256, 512 + yy, 512, 512 + yy + 6), fill=(70, 62, 56, 255), width=5); [d.line((256 + k, 512 + yy - 9, 256 + k + 9, 512 + yy + 13), fill=(70, 62, 56, 255), width=4) for k in range(10, 250, 32)]
    d.ellipse((536, 540, 690, 676), fill=(172, 172, 168, 255)); d.ellipse((552, 552, 684, 668), fill=(206, 206, 200, 255)); d.line((612, 610, 566, 572), fill=(70, 70, 70, 255), width=6); d.ellipse((556, 562, 576, 582), fill=(60, 60, 60, 255)); d.line((622, 670, 622, 768), fill=(90, 88, 84, 255), width=9); d.line((728, 520, 728, 768), fill=(110, 108, 104, 255), width=7); [d.line((728 - l, 534 + k * 22, 728 + l, 534 + k * 22), fill=(130, 128, 124, 255), width=5) for k, l in enumerate((22, 28, 32, 36, 40))]
    d.polygon([(836, 700), (956, 700), (944, 768), (848, 768)], fill=(178, 86, 56, 255)); d.rectangle((828, 690, 964, 706), fill=(196, 104, 70, 255)); leaves(800, 540, 190, 160, 700, GR, (5, 11), lambda u, v: (u - .5) ** 2 / .2 + (v - .5) ** 2 / .24 < 1)
    # row 3: railing (tiles), poster cluster, hanging wires, folded tarpaulin
    for k in range(0, 256, 16): d.line((k + 4, 780, k + 4, 1022), fill=(52, 50, 50, 255), width=5)
    for yy in (776, 1012, 900): d.rectangle((0, yy, 256, yy + 8), fill=(60, 58, 57, 255))
    for k in range(9): x0, y0 = 262 + (k % 5) * 48 + r.randint(-3, 3), 780 + (k // 5) * 116 + r.randint(-6, 14); c = r.choice([(224, 60, 44), (240, 200, 60), (50, 110, 180), (236, 232, 220), (40, 140, 90)]); d.rectangle((x0, y0, x0 + 44, y0 + 96), fill=c + (255,)); d.ellipse((x0 + 11, y0 + 12, x0 + 33, y0 + 40), fill=(150, 104, 78, 255)); [d.rectangle((x0 + 5, y0 + 50 + j * 13, x0 + 39 - r.randint(0, 12), y0 + 57 + j * 13), fill=ink(c, .35) + (255,)) for j in range(3)]; r.random() < .5 and d.polygon([(x0 + 44, y0), (x0 + 24, y0), (x0 + 44, y0 + 40)], fill=(0, 0, 0, 0))
    a = np.asarray(im).copy(); m = a[..., 3] > 127; n = noise(S, S, 30, 7); a[..., :3] = np.clip(a[..., :3] * (.78 + .44 * n[..., None]), 0, 255).astype(np.uint8)
    # spread colour under the cut so that mip levels do not grow dark edges
    b = Image.fromarray(np.dstack([a[..., :3] * m[..., None], (m * 255).astype(np.uint8)]).astype(np.uint8), 'RGBA').resize((512, 512), Image.BOX); q = np.asarray(b).astype(float); rgb = q[..., :3]; al = q[..., 3:] / 255; acc = rgb.copy(); w = al.copy()
    for s in (2, 6, 16, 40): k = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))).filter(ImageFilter.GaussianBlur(s)); kw = np.asarray(Image.fromarray(np.uint8(al[..., 0] * 255)).filter(ImageFilter.GaussianBlur(s))).astype(float)[..., None] / 255; f = np.asarray(k).astype(float) / np.maximum(kw, .02); miss = np.clip(1 - w, 0, 1); acc += f * miss * (kw > .02); w += miss * (kw > .02)
    out = np.clip(acc, 0, 255).astype(np.uint8); Image.fromarray(out, 'RGB').save(OUT + 'cut.png'); Image.fromarray(np.uint8(al[..., 0] * 255)).save(OUT + 'cut_m.png')
facade('fac_a', 3, 'wwvaw2wvawvww2wa'); facade('fac_b', 8, 'bwbvwbabbvbwabwb'); openings(); ads(); cut()
sh = Image.new('RGB', (2048, 1024), (90, 120, 90))
for i, n in enumerate(['fac_a', 'fac_b', 'open', 'ads', 'fac_a_e', 'fac_b_e', 'open_e', 'cut']): sh.paste(Image.open(OUT + n + '.png'), ((i % 4) * 512, (i // 4) * 512))
sh.save('/tmp/set/atlas.jpg', quality=90)
