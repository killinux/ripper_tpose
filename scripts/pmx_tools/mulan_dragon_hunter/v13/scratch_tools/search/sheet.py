"""Contact sheet of images with their file names and sizes.

usage: python -I sheet.py <out.jpg> <cell_px> <cols> <files or globs...>
"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

out, cell, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
files = []
for pat in sys.argv[4:]:
    files += sorted(glob.glob(pat)) or [pat]
files = [f for f in files if os.path.isfile(f)]
try:
    font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 14)
except OSError:
    font = ImageFont.load_default()
rows = (len(files) + cols - 1) // cols
lab = 20
sheet = Image.new('RGB', (cols * cell, rows * (cell + lab)), (40, 40, 40))
d = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    try:
        im = Image.open(f)
        im.load()
        size = im.size
        im = im.convert('RGB')
    except Exception as e:  # noqa: BLE001
        d.text(((i % cols) * cell + 4, (i // cols) * (cell + lab) + 4), 'ERR %s' % e, fill=(255, 80, 80), font=font)
        continue
    im.thumbnail((cell - 4, cell - 4))
    x = (i % cols) * cell + (cell - im.size[0]) // 2
    y = (i // cols) * (cell + lab) + (cell - im.size[1]) // 2
    sheet.paste(im, (x, y))
    d.text(((i % cols) * cell + 4, (i // cols) * (cell + lab) + cell), '%d %s %dx%d' % (i, os.path.basename(f)[:40], size[0], size[1]), fill=(230, 230, 230), font=font)
sheet.save(out, quality=88)
print(out, sheet.size, len(files), 'images')
