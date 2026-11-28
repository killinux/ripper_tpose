"""Print size / mode / bytes of image files.  usage: python -I imgsize.py <files or globs...>"""
import glob
import os
import sys

from PIL import Image

for pat in sys.argv[1:]:
    for f in sorted(glob.glob(pat)) or [pat]:
        try:
            with Image.open(f) as im:
                print('%-60s %5dx%-5d %-5s %8d B' % (os.path.basename(f), im.size[0], im.size[1], im.mode, os.path.getsize(f)))
        except Exception as e:  # noqa: BLE001
            print('%-60s ERROR %s' % (os.path.basename(f), e))
