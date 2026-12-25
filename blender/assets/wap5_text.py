"""Lettering of the WAP-5 (invented running number) as one small alpha texture for wap5_make.mjs."""
from PIL import Image, ImageDraw, ImageFont
import os
F = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'; W, H = 512, 256; im = Image.new('RGBA', (W, H), (240, 238, 230, 0)); d = ImageDraw.Draw(im)
def put(t, box, col):
    x0, y0, x1, y1 = box; s = 200
    while True:
        f = ImageFont.truetype(F, s); b = d.textbbox((0, 0), t, font=f)
        if b[2] - b[0] <= x1 - x0 and b[3] - b[1] <= y1 - y0: break
        s -= 1
    d.rectangle(box, fill=(*col, 0)); d.text(((x0 + x1 - b[2] + b[0]) / 2 - b[0], (y0 + y1 - b[3] + b[1]) / 2 - b[1]), t, font=f, fill=(*col, 255))
put('30042', (4, 4, 508, 120), (240, 238, 230)); put('30042', (4, 128, 252, 188), (168, 24, 30)); put('GHAZIABAD', (260, 128, 508, 188), (168, 24, 30)); put('WAP 5', (4, 196, 252, 252), (168, 24, 30)); put('N. RLY', (260, 196, 508, 252), (168, 24, 30))
os.makedirs('/tmp/coach', exist_ok=True); im.save('/tmp/coach/wap5_text.png')
