"""Decal atlas for int_sleeper: berth plates 1-80, notices, labels. Original artwork. Owner: int_sleeper.
make_atlas(path) writes a 2048 px PNG and returns {key: (u0, v0, u1, v1)} with v up (Blender convention)."""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
S = 2048
F = '/usr/share/fonts/'
LAT = F + 'truetype/liberation/LiberationSans-Bold.ttf'
DEV = '/tmp/lmd/NotoSansDevanagari%5Bwdth%2Cwght%5D.ttf'
DEV2 = F + 'truetype/freefont/FreeSansBold.ttf'

def font(sz, dev=False):
    if not dev: return ImageFont.truetype(LAT, sz)
    if os.path.exists(DEV):
        f = ImageFont.truetype(DEV, sz)
        ax = f.get_variation_axes(); f.set_variation_by_axes([700 if 'eight' in str(a.get('name')) else 100 for a in ax])
        return f
    return ImageFont.truetype(DEV2, sz)

def make_atlas(path):
    im = Image.new('RGB', (S, S), (200, 200, 196)); d = ImageDraw.Draw(im); R = {}; rnd = random.Random(3)
    def reg(k, x, y, w, h): R[k] = ((x + 1.5) / S, 1 - (y + h - 1.5) / S, (x + w - 1.5) / S, 1 - (y + 1.5) / S)
    def text(x, y, w, s, sz, col, dev=False, anchor='mm'):
        f = font(sz, dev)
        while f.getlength(s) > w and sz > 8: sz -= 1; f = font(sz, dev)
        d.text((x, y), s, fill=col, font=f, anchor=anchor)
    BL, WH, CR, RD, GR = (22, 48, 104), (238, 238, 232), (226, 222, 206), (178, 26, 22), (18, 104, 58)
    names = ['LOWER', 'MIDDLE', 'UPPER']; hi = ['निचली', 'बीच की', 'ऊपरी']
    # three-berth plaques a/b per bay, and side plaques: 10 columns, 3 rows of 200x250
    for b in range(10):
        n = b * 8
        for row, nums in enumerate(((n + 1, n + 2, n + 3), (n + 4, n + 5, n + 6), (n + 7, n + 8))):
            x, y, w, h = b * 200, row * 250, 200, 250; d.rectangle((x, y, x + w, y + h), fill=WH); d.rectangle((x + 7, y + 7, x + w - 8, y + h - 8), outline=BL, width=4)
            rows = list(zip(nums, names, hi))[::-1] if row < 2 else [(nums[1], 'SIDE UPPER', 'साइड ऊपरी'), (nums[0], 'SIDE LOWER', 'साइड निचली')]
            rh = (h - 30) / len(rows)
            for i, (num, en, hn) in enumerate(rows):
                cy = y + 15 + rh * (i + .5)
                if i: d.line((x + 14, cy - rh / 2, x + w - 15, cy - rh / 2), fill=BL, width=2)
                text(x + 54, cy, 78, str(num), 56, BL); text(x + 142, cy - 13, 92, en, 21, BL); text(x + 142, cy + 14, 92, hn, 21, BL, True)
            reg(('pa', 'pb', 'ps')[row] + str(b + 1), x, y, w, h)
    # single number plates: 20 columns, 4 rows of 100x64
    for n in range(80):
        x, y = (n % 20) * 100, 752 + (n // 20) * 66; d.rectangle((x, y, x + 99, y + 64), fill=BL); d.rectangle((x + 4, y + 4, x + 95, y + 60), outline=WH, width=2); text(x + 50, y + 33, 80, str(n + 1), 46, WH); reg(f'n{n+1}', x, y, 100, 65)
    Y = 1024
    # alarm notice
    x, y, w, h = 0, Y, 512, 256; d.rectangle((x, y, x + w, y + h), fill=RD); d.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=WH, width=4)
    text(x + 256, y + 46, 470, 'गाड़ी रोकने के लिए ज़ंजीर खींचिए', 40, WH, True); text(x + 256, y + 102, 470, 'TO STOP TRAIN PULL CHAIN', 38, WH)
    text(x + 256, y + 156, 470, 'बिना उचित कारण के खींचना दंडनीय है', 25, WH, True); text(x + 256, y + 200, 470, 'PENALTY FOR USE WITHOUT REASONABLE CAUSE', 22, WH); reg('alarm', x, y, w, h)
    # emergency window
    x, y, w, h = 512, Y, 512, 128; d.rectangle((x, y, x + w, y + h), fill=RD); text(x + 256, y + 40, 480, 'आपातकालीन खिड़की', 44, WH, True); text(x + 256, y + 92, 480, 'EMERGENCY WINDOW', 42, WH); reg('emwin', x, y, w, h)
    # no smoking
    x, y, w, h = 512, Y + 128, 512, 128; d.rectangle((x, y, x + w, y + h), fill=WH); d.rectangle((x + 5, y + 5, x + w - 6, y + h - 6), outline=RD, width=3)
    cx, cy = x + 66, y + 64; d.rectangle((cx - 34, cy - 6, cx + 22, cy + 6), fill=(30, 30, 30)); d.rectangle((cx + 24, cy - 6, cx + 34, cy + 6), fill=(200, 90, 30)); d.ellipse((cx - 48, cy - 48, cx + 48, cy + 48), outline=RD, width=10); d.line((cx - 32, cy - 32, cx + 32, cy + 32), fill=RD, width=9)
    text(x + 315, y + 42, 360, 'धूम्रपान निषेध', 40, RD, True); text(x + 315, y + 90, 360, 'NO SMOKING', 40, RD); reg('nosmoke', x, y, w, h)
    # charging label, max weight, luggage, do-not-lean, toilet, water, exit
    def label(k, x, y, w, h, bg, fg, a, b, fs=34):
        d.rectangle((x, y, x + w, y + h), fill=bg); d.rectangle((x + 4, y + 4, x + w - 5, y + h - 5), outline=fg, width=3); text(x + w / 2, y + h * .32, w - 24, a, fs, fg, True); text(x + w / 2, y + h * .7, w - 24, b, fs, fg); reg(k, x, y, w, h)
    label('charge', 1024, Y, 256, 96, WH, BL, 'मोबाइल चार्जिंग', 'MOBILE CHARGING')
    label('lug', 1280, Y, 384, 96, WH, BL, 'अपने सामान का ध्यान रखें', 'LOOK AFTER YOUR LUGGAGE', 30)
    label('litter', 1664, Y, 384, 96, GR, WH, 'स्वच्छता बनाए रखें', 'KEEP THE COACH CLEAN', 34)
    label('wc', 1024, Y + 96, 256, 128, BL, WH, 'शौचालय', 'TOILET', 48)
    label('water', 1280, Y + 96, 384, 128, WH, RD, 'यह पानी पीने योग्य नहीं है', 'NOT FOR DRINKING', 38)
    label('door', 1664, Y + 96, 384, 128, (228, 186, 40), (24, 24, 24), 'चलती गाड़ी में द्वार पर न खड़े हों', 'DO NOT STAND AT OPEN DOOR', 34)
    # coach plate S5 80 berths
    x, y, w, h = 1024, Y + 224, 512, 128; d.rectangle((x, y, x + w, y + h), fill=BL); text(x + 120, y + 64, 200, 'SL', 100, WH); text(x + 345, y + 42, 290, '80 शायिकाएं', 42, WH, True); text(x + 345, y + 92, 290, '80 BERTHS', 42, WH); reg('coach', x, y, w, h)
    # fuse panel legend
    x, y, w, h = 1536, Y + 224, 512, 128; d.rectangle((x, y, x + w, y + h), fill=(205, 208, 206))
    for i, s in enumerate(('L1 LIGHTS', 'L2 LIGHTS', 'NIGHT LTS', 'FANS A', 'FANS B', 'CHARGING', 'WRA PUMP', 'EM. LTS')): text(x + 66 + (i % 4) * 127, y + 36 + (i // 4) * 58, 118, s, 20, (30, 30, 34)); 
    reg('fuse', x, y, w, h)
    label('danger', 0, Y + 256, 256, 128, (228, 190, 30), (30, 20, 20), 'खतरा 110 V', 'DANGER 110 V', 38)
    # newspaper (abstract print)
    x, y, w, h = 0, 1408, 512, 640; d.rectangle((x, y, x + w, y + h), fill=(214, 208, 192)); d.rectangle((x + 20, y + 18, x + w - 20, y + 74), fill=(214, 208, 192)); text(x + 256, y + 48, 440, 'THE MORNING LINE', 50, (32, 32, 34)); d.line((x + 20, y + 80, x + w - 20, y + 80), fill=(40, 40, 40), width=3)
    d.rectangle((x + 24, y + 96, x + 330, y + 124), fill=(60, 60, 60)); d.rectangle((x + 24, y + 132, x + 260, y + 156), fill=(66, 66, 66)); d.rectangle((x + 24, y + 172, x + 330, y + 350), fill=(120, 118, 112)); d.polygon(((x + 24, y + 350), (x + 120, y + 240), (x + 200, y + 300), (x + 270, y + 220), (x + 330, y + 290), (x + 330, y + 350)), fill=(84, 82, 78)); d.ellipse((x + 230, y + 190, x + 262, y + 222), fill=(196, 192, 180))
    for c, (cx, y0) in enumerate(((24, 366), (130, 366), (236, 366), (344, 96), (428, 96))):
        for yy in range(y + y0, y + h - 20, 9):
            if rnd.random() < .06: continue
            d.line((x + cx, yy, x + cx + (rnd.randint(40, 94) if rnd.random() < .15 else (94 if c < 3 else 72)), yy), fill=(118, 114, 104), width=3)
    reg('paper', x, y, w, h)
    # bottle label
    x, y, w, h = 512, 1408, 512, 128; d.rectangle((x, y, x + w, y + h), fill=(28, 98, 168)); d.rectangle((x, y + 88, x + w, y + h), fill=WH)
    for i in range(2): text(x + 128 + i * 256, y + 34, 230, 'KHIDKI JAL', 34, WH); text(x + 128 + i * 256, y + 68, 230, 'packaged drinking water', 18, WH); text(x + 128 + i * 256, y + 108, 230, '1 LITRE', 22, (28, 98, 168))
    reg('bottle', x, y, w, h)
    # checked gamcha cloth and striped blanket and suitcase tag
    x, y, w, h = 512, 1536, 512, 512; a = np.zeros((512, 512, 3), np.float32) + np.array([206, 200, 186]); g = np.arange(512)
    st = ((g % 64) < 20) | (((g % 64) > 26) & ((g % 64) < 31)); a[:, st] = a[:, st] * .45 + np.array([150, 30, 30]) * .55; a[st, :] = a[st, :] * .5 + np.array([140, 26, 28]) * .5; a += np.random.default_rng(1).normal(0, 7, a.shape); a[::4] *= .94; a[:, ::4] *= .95
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x, y)); reg('gamcha', x, y, w, h)
    x, y, w, h = 1024, 1408, 512, 640; a = np.zeros((640, 512, 3), np.float32) + np.array([74, 60, 58]); g = np.arange(640)
    for lo, hi_, c in ((30, 60, (150, 120, 70)), (74, 84, (190, 180, 160)), (300, 420, (92, 34, 38)), (440, 450, (190, 180, 160)), (556, 600, (150, 120, 70))): a[lo:hi_] = c
    a *= (1 + .07 * np.random.default_rng(2).normal(0, 1, (640, 512, 1))); a[:, ::3] *= .9; a[::3] *= .92
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (x, y)); reg('blanket', x, y, w, h)
    # phone screen
    x, y, w, h = 1536, 1408, 256, 512; a = np.linspace(0, 1, h)[:, None, None]; g = (np.array([16, 26, 58]) * (1 - a) + np.array([176, 92, 58]) * a) * np.ones((h, w, 1)); im.paste(Image.fromarray(g.astype(np.uint8)), (x, y)); text(x + 128, y + 116, 220, '18:42', 78, WH); text(x + 128, y + 172, 220, 'Fri 25 Dec', 28, WH); d.rounded_rectangle((x + 60, y + 440, x + 196, y + 476), 16, outline=WH, width=3); d.rounded_rectangle((x + 66, y + 446, x + 158, y + 470), 10, fill=(90, 210, 120)); reg('phone', x, y, w, h)
    # biscuit packet
    x, y, w, h = 1792, 1408, 256, 512; d.rectangle((x, y, x + w, y + h), fill=(214, 160, 34)); d.rectangle((x, y + 150, x + w, y + 340), fill=(150, 24, 28)); text(x + 128, y + 220, 230, 'GLUCO', 62, WH); text(x + 128, y + 282, 230, 'biscuits', 40, (240, 210, 120)); reg('biscuit', x, y, w, h)
    # wear on the printed plates only
    arr = np.asarray(im).astype(np.float32); rg = np.random.default_rng(5); n = Image.fromarray((rg.random((128, 128)) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6)); k = np.asarray(n).astype(np.float32)[..., None] / 255
    arr *= .91 + .13 * k; im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); im.save(path); return R
if __name__ == '__main__': make_atlas('/home/user/work/khidki/blender/preview/int_sleeper_atlas.png')
