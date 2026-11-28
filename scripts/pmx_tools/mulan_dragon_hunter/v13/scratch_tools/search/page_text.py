"""Print the image URLs and the visible text of an HTML page (any encoding).

usage: python -I page_text.py <file.html> [encoding] [max_chars]
"""
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')  # -I ignores PYTHONIOENCODING; the console is GBK
path = sys.argv[1]
enc = (sys.argv[2] if len(sys.argv) > 2 else None) or None
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 4000
b = open(path, 'rb').read()
if enc is None:
    m = re.search(rb'charset=["\']?([A-Za-z0-9_-]+)', b[:4000])
    enc = m.group(1).decode() if m else 'utf-8'
t = b.decode(enc, 'replace')
imgs = re.findall(r'''(?:src|data-src|data-original|href|content)\s*=\s*["']([^"']+?\.(?:jpg|jpeg|png|gif|webp)(?:\?[^"']*)?)["']''', t, flags=re.I)
imgs += re.findall(r'''url\(["']?([^)"']+?\.(?:jpg|jpeg|png|webp))''', t, flags=re.I)
print('== images (%d) ==' % len(set(imgs)))
for u in dict.fromkeys(imgs):
    print(u)
txt = re.sub(r'<script.*?</script>', ' ', t, flags=re.S | re.I)
txt = re.sub(r'<style.*?</style>', ' ', txt, flags=re.S | re.I)
txt = re.sub(r'<[^>]+>', ' ', txt)
txt = re.sub(r'&nbsp;', ' ', txt)
txt = re.sub(r'\s+', ' ', txt)
print('== text ==')
print(txt[:limit])
