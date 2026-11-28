# Delivery of v12 beside v1..v11: the PMX files (sword on the back / in the hand) share textures_v12\ (paths
# rewritten), v12_preview*.png, the dance mp4 and the comparison sheet 参考对比_v12.jpg.
#   python deliver12.py <delivery dir> --pmx <assembled.pmx> [<assembled2.pmx> ...] [--previews <dir with preview*.png>]
#                       [--mp4 <file>] [--sheet "label|image[|x0,y0,x1,y1]" ...]
# A sheet tile whose label starts with 参考 gets a warm label, the others a cool one.
import argparse
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "v2"))
import pmxlib as L  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
ap = argparse.ArgumentParser()
ap.add_argument("dst")
ap.add_argument("--pmx", nargs="+", required=True)
ap.add_argument("--ver", default="v12")
ap.add_argument("--previews", default="")
ap.add_argument("--mp4", default="")
ap.add_argument("--sheet", nargs="*", default=[])
ap.add_argument("--sheet-height", type=int, default=1100)
a = ap.parse_args()
ver = a.ver
tex_dst = os.path.join(a.dst, "textures_" + ver)
os.makedirs(tex_dst, exist_ok=True)
for src in a.pmx:
    src = os.path.abspath(src)
    M = L.load(src)
    for t in M.textures:
        base = os.path.basename(t.path)
        if not os.path.isfile(t.path):
            raise SystemExit("texture missing: " + t.path)
        shutil.copyfile(t.path, os.path.join(tex_dst, base))
        t.path = os.path.abspath(os.path.join(tex_dst, base))
    out_pmx = os.path.join(a.dst, os.path.basename(src))
    L.save(M, out_pmx)
    back = L.load(os.path.abspath(out_pmx))
    print("pmx", out_pmx, "textures", len(back.textures), "missing", [t.path for t in back.textures if not os.path.isfile(t.path)])
if a.previews:
    for f in ("preview.png", "preview_dance.png", "preview_gaze.png", "preview_morphs.png"):
        p = os.path.join(a.previews, f)
        if os.path.isfile(p):
            shutil.copyfile(p, os.path.join(a.dst, ver + "_" + f))
        else:
            print("  (no %s)" % f)
if a.mp4 and os.path.isfile(a.mp4):
    shutil.copyfile(a.mp4, os.path.join(a.dst, os.path.basename(a.mp4)))
if a.sheet:
    font = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 30)
    H = a.sheet_height
    tiles = []
    for spec in a.sheet:
        parts = spec.split("|")
        im = Image.open(parts[1]).convert("RGB")
        if len(parts) > 2:
            im = im.crop(tuple(int(float(v)) for v in parts[2].split(",")))
        tiles.append((parts[0], im.resize((int(im.width * H / im.height), H), Image.LANCZOS)))
    sheet = Image.new("RGB", (sum(im.width for _l, im in tiles) + 12 * (len(tiles) - 1), H + 50), (18, 18, 18))
    d = ImageDraw.Draw(sheet)
    x = 0
    for lab, im in tiles:
        sheet.paste(im, (x, 50))
        d.text((x + 8, 6), lab, fill=(255, 235, 170) if lab.startswith("参考") else (170, 230, 255), font=font)
        x += im.width + 12
    sheet.save(os.path.join(a.dst, "参考对比_" + ver + ".jpg"), quality=92)
print("delivered:", [f for f in sorted(os.listdir(a.dst)) if ver in f])
