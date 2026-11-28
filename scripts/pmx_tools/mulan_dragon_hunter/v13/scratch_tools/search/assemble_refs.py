"""Copy the found 花木兰·水晶猎龙者 design references into one folder with readable names,
write index.html (local gallery with sources) + 总览.jpg (contact sheet of the key pictures).

usage: python -I assemble_refs.py <out_dir> [<dl_dir> [<v12_web_dir>]]
  dl_dir      = the ref\dl folder the search scripts downloaded into (default .\ref\dl)
  v12_web_dir = the v12 work folder mulan12\web (design sheet + its 4x crops; default .\mulan12\web)
"""
import html
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
OUT = sys.argv[1]
S = sys.argv[2] if len(sys.argv) > 2 else os.path.join('ref', 'dl')
OLD = sys.argv[3] if len(sys.argv) > 3 else os.path.join('mulan12', 'web')
COMING = 'https://pvp.qq.com/coming/skins/154-4.html'
WALL = 'https://pvp.qq.com/web201605/wallpaper.shtml'
HERO = 'https://pvp.qq.com/web201605/herodetail/154.shtml'
PK52 = 'https://www.52pk.com/gl/6978750.shtml'
HPOI = 'https://www.hpoi.net/hobby/52245'
A18183 = 'https://www.18183.com/yxzjol/201908/2334837.html'
POXIAO = 'https://poxiao.qq.com/web20240426/play.html?part=3'
SOHU = 'https://www.sohu.com/a/339793682_120081232'

# (section, src, dst name, caption, source url, key-for-overview)
ITEMS = [
    ('A', OLD + r'\img\20170703_988-406_1957928.jpg', 'A01_官方设计稿_灵感及角色设计_带标注.jpg',
     '官方「灵感及角色设计」图（2017-07）：龙角大剑｜正面｜头盔侧面｜背面｜去掉裙甲的臀部皮裤｜短剑。图上标注：龙角大剑、水晶、龙羽翼、皮裤。目前找到的最全的官方设计稿。', COMING, True),
    ('A', OLD + r'\design_4x.png', 'A02_官方设计稿_AI放大4倍_不是原图.png',
     '上一张用 ESRGAN 放大 4 倍（11-22 做 v12 时生成），方便看细节。<b>不是原图</b>，细节是 AI 补出来的，量尺寸以原图为准。', '', False),
    ('A', OLD + r'\d_head_front.png', 'A03_头盔正面_放大裁切_不是原图.png', '从放大图裁出的头盔正面。', '', False),
    ('A', OLD + r'\d_head_side.png', 'A04_头盔侧面_放大裁切_不是原图.png',
     '从放大图裁出的头盔侧面：两片角向后掠、贴着头侧，马尾从头顶的护套里竖起来。', '', True),
    ('A', S + r'\art2017\pic3.52pk.com_5329500_182417_1.jpg', 'A05_官方三视图_无标注_2017-04首发.jpg',
     '2017-04-23 官方公布皮肤时配的三视图（无标注版，比 A01 少一个臀部视图）。网上转载最大只有 450 px。', PK52, False),
    ('A', S + r'\art2017\pic3.52pk.com_5329500_182428_1.jpg', 'A06_官方武器设计_龙角大剑和双短剑_2017-04.jpg',
     '同期官方武器图：龙角护手的大剑 + 背后两把短剑。300×479，转载里最清楚的一份。', PK52, True),
    ('B', S + r'\wallpaper\wp_pc_8.jpg', 'B01_官方原画_现版_官网壁纸_1920x1440.jpg',
     '官网壁纸「水晶猎龙者-花木兰」（2019-01-18 上架），现版原画，官方最大尺寸 1920×1440。同一张另有 1920×1200 / 1920×1080 等 7 个尺寸。', WALL, True),
    ('B', S + r'\official\skin_hero-info_154_154-bigskin-4.jpg', 'B02_官方原画_现版_无logo_1920x882.jpg',
     '英雄资料页大图，与 B01 同一版，没有 logo，裁成横幅。', HERO, False),
    ('B', S + r'\official\skin_hero-info_154_154-mobileskin-4.jpg', 'B03_官方原画_现版_手机竖版_727x1071.jpg',
     '手机竖版：人物占画面更大，胸甲、护腕、裙甲的细节比横版清楚。', HERO, True),
    ('B', OLD + r'\img\20170712__5816914.jpg', 'B04_官方原画_2017版_带标题_1920x882.jpg',
     '2017-07 爆料站页面的旧版原画（人物在左），胸口比现版更露。看改版前后用。', COMING, False),
    ('B', OLD + r'\img\20170703_978-558_1963658.jpg', 'B05_官方原画_2017版_海报_978x558.jpg', '同一时期的旧版海报。', COMING, False),
    ('B', S + r'\art2017\pic3.52pk.com_5329500_182405_1.jpg', 'B06_官方原画_2017-04首发版_近景.jpg',
     '2017-04 首发时的原画近景（初版，之后海报改过 5 次，见 F 组）。', PK52, False),
    ('C', S + r'\art2017\pic3.52pk.com_5329500_182423_1.jpg', 'C01_官方局内模型_2017-04首发_水晶底座.jpg',
     '官方公布图里的局外展示模型（2017 首发版建模）。', PK52, True),
    ('C', S + r'\bili_cv\cv1915531_a7ea520a275853336f73d558affd1993dd5ad2a1.jpg', 'C02_局内模型_2019-01优化前后对比.jpg',
     '2019-01-23 版本更新给这款皮肤换了模型：左为优化前（头冠大、红色多），右为优化后（现版：白色马尾、整体更暗）。现在游戏里是右边这版。', 'https://www.bilibili.com/read/cv1915531', True),
    ('C', OLD + r'\img\20170426_011_3378231.jpg', 'C03_官方游戏截图_2017_1.jpg', '爆料站的 4 张游戏截图（2017 版模型）。', COMING, False),
    ('C', OLD + r'\img\20170426_021_3380192.jpg', 'C04_官方游戏截图_2017_2.jpg', '', COMING, False),
    ('C', OLD + r'\img\20170426_031_3381657.jpg', 'C05_官方游戏截图_2017_3.jpg', '', COMING, False),
    ('C', OLD + r'\img\20170426_041_3384468.jpg', 'C06_官方游戏截图_2017_4.jpg', '', COMING, False),
]
HP = S + r'\hpoi'
hp_files = sorted(f for f in os.listdir(HP) if f.startswith('official_'))
hp_notes = {1: '实拍摆台（荣耀典藏版）', 2: '与手机比大小', 3: '尺寸标注（荣耀典藏版，高350mm）', 4: '底座龙头', 5: '底座龙头特写',
            6: '背面偏左上（背部橙色晶板、肩扛大剑）', 7: '典藏版和荣耀典藏版', 8: '头部特写（头盔侧面、白色马尾、脸）',
            9: '全身背面（背部晶板、裙甲、短剑、马尾）', 10: '全身侧面', 11: '腿和裙甲侧后方特写', 12: '背面上半身特写'}
for i, f in enumerate(hp_files, 1):
    ITEMS.append(('D', HP + '\\' + f, 'D%02d_DAMTOYS手办官图_%s.jpg' % (i, hp_notes.get(i, '')),
                  ('DAMTOYS × 王者荣耀 官方授权 1/8 雕像（2019-08，锋芒系列第二弹）官图，hpoi 不登录最大 690 px：' if i == 1 else '')
                  + hp_notes.get(i, ''), HPOI, i in (8, 9, 10)))
FA = S + r'\figure_article'
ITEMS += [
    ('D', FA + r'\ali213_2019081724829370.jpg', 'D13_手办_宣传主图.jpg', '手办预售主视觉（992×584）。', A18183, False),
    ('D', FA + r'\ali213_2019081724831462.jpg', 'D14_手办_设计过程_屏幕上是官方设计稿.jpg',
     '手办设计过程：左边屏幕上就是官方的彩色设计稿（正面 / 去裙甲 / 背面 / 武器），右边是手办线稿方案。', A18183, False),
    ('D', FA + r'\ali213_201908172483121.jpg', 'D15_手办_3D雕刻原型.jpg', '手办 3D 雕刻原型（ZBrush 灰模）。', A18183, False),
    ('D', FA + r'\ali213_2019081724832699.jpg', 'D16_手办_零件上色_拆件.jpg',
     '拆件上色照：大剑、两把短剑、裙甲片、水晶、护手分开摆着，能看出零件怎么分。', A18183, True),
    ('D', FA + r'\ali213_2019081724833936.jpg', 'D17_手办_典藏版和荣耀典藏版.jpg', '两个版本对比（1080×741）。', A18183, False),
]
GF = S + r'\figure_gif'
turn_notes = ['全身正面', '右侧', '背面（龙翼底座）', '侧面上半身', '正面上半身', '正面近景', '胸像']
for i in range(7):
    ITEMS.append(('D', GF + '\\turn_%02d.png' % i, 'D18_手办转台_%d_%s.png' % (i + 1, turn_notes[i]),
                  '宣传 GIF 拆出的第 %d 帧：%s。' % (i + 1, turn_notes[i]) if i == 0 else turn_notes[i], A18183, False))
PX = S + r'\poxiao'
ITEMS += [
    ('E', PX + r'\zlkdatasys_images_image_20240726_17219650349474.png', 'E01_星之破晓_水晶猎龙者_英雄头像.png',
     '《王者荣耀星之破晓》（2023）里花木兰就用水晶猎龙者造型，这是官网英雄列表的头像（新画的，头盔和发色同现版）。完整海报没找到。', POXIAO, False),
    ('E', PX + r'\zlkdatasys_images_image_20240305_17096283573958.png', 'E02_星之破晓_水晶猎龙者_小头像.png', '', POXIAO, False),
    ('F', S + r'\17173\cms3_XkkXChblausDrpd.jpg', 'F01_2016爆料_旧版局外模型背面.jpg',
     '2016-12 的爆料截图：花木兰重做前的旧版水晶猎龙者，设计和现版不同，只看演变。', 'https://news.17173.com/z/pvp/content/12072016/162637278.shtml', False),
    ('F', S + r'\17173\cms3_DnRItVbldzaBceD.jpg', 'F02_2016爆料_旧版局外模型正面.jpg', '', 'https://news.17173.com/z/pvp/content/12122016/155749774.shtml', False),
]
po = S + r'\posters'
pnames = ['初代', '初代b', '二代', '三代', '四代', '五代', '现版']
for i, f in enumerate(sorted(x for x in os.listdir(po) if x.startswith('sohu_'))):
    ITEMS.append(('F', po + '\\' + f, 'F%02d_海报变化_%s.jpg' % (i + 3, pnames[i]),
                  '历代海报（自媒体加了梗图和字，只看改了哪里）：初代 → 二代加肩纱 → 三代胸口裤头加布 → 四代加胸饰、腰间两把短剑 → 五代头发从蓝染成金 → 现版。' if i == 0 else pnames[i],
                  SOHU, False))

SECTIONS = {
    'A': ('官方设计稿', '天美出的设计图。做模型时结构、零件以这组为准。'),
    'B': ('官方原画', '现版 = 2019 年后的原画（B01–B03）；B04–B06 是 2017 年的旧版。'),
    'C': ('官方局内模型', '游戏里的 3D 模型。2019-01 换过一次模型，现在是 C02 右边那版。动态 3D 展示见 BV1iqKTepEDC（文件夹外的 参考_游戏内3D模型.jpg）。'),
    'D': ('官方授权手办（DAMTOYS 1/8，2019）', '照着官方设计做的实物，有背面、侧面和头盔特写，补设计稿缺的角度。'),
    'E': ('《星之破晓》（2023）', '王者 IP 的动作游戏里花木兰默认就是这套造型；官网只有头像。实机视频：B 站 av489968902、av317440432。'),
    'F': ('历史版本（只看演变，不当依据）', '2016 年旧版和海报的 6 次修改。'),
}

os.makedirs(OUT, exist_ok=True)
rows = []
for sec, src, dst, cap, url, key in ITEMS:
    if not os.path.isfile(src):
        print('MISSING', src)
        continue
    d = os.path.join(OUT, dst)
    shutil.copy2(src, d)
    with Image.open(d) as im:
        size = im.size
    rows.append((sec, dst, cap, url, key, size, os.path.getsize(d)))
print(len(rows), 'files copied')

# index.html
css = """
:root{--bg:#f6f5f2;--fg:#1d1d1f;--muted:#6b6b70;--card:#fff;--line:#e2e0da;--accent:#b34d12}
@media (prefers-color-scheme:dark){:root{--bg:#17171a;--fg:#ececef;--muted:#9a9aa2;--card:#222226;--line:#34343a;--accent:#f08a3c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei","PingFang SC",sans-serif}
main{max-width:1280px;margin:0 auto;padding:24px 16px 60px}h1{font-size:24px;margin:0 0 6px}h2{font-size:19px;margin:36px 0 4px;color:var(--accent)}
.sub{color:var(--muted);margin:0 0 14px}.intro{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;display:flex;flex-direction:column}
.card a.img{display:block;background:#0c0c0e}.card img{display:block;width:100%;height:240px;object-fit:contain}
.card .t{padding:8px 10px 10px;font-size:13px}.card .n{font-weight:600;word-break:break-all}.card .m{color:var(--muted);font-size:12px}
.wide{grid-column:1/-1}.wide img{height:auto;max-height:520px}a{color:var(--accent)}
"""
parts = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
         '<title>水晶猎龙者设计原图</title><style>%s</style></head><body><main>' % css,
         '<h1>花木兰·水晶猎龙者 设计原图</h1>',
         '<p class="sub">2026-11-22 网上搜集。点图片看原尺寸；文件都在本网页所在的文件夹里。</p>',
         '<div class="intro"><b>官方设计说明</b>（爆料站「灵感及特性介绍」原文）：此款花木兰的皮肤设计中，全身采用龙甲来制作，包括武器上的龙角，盔甲的龙甲，裙摆的龙翼。'
         '除了龙的元素以外，我们加入了水晶的元素：屠龙过后，将其巢穴最重要的龙之水晶做在了装备中。再搭配皮质、镂空等服装款式。'
         '颜色采用橘色色系，搭配一些火焰效果，例如大剑上的火焰特效。<br><br>'
         '<b>没找到的</b>：比 988×406 更大的官方设计稿；手办厂家的「四视施工图」（没公开）；hpoi 手办高清大图要登录；星之破晓的完整海报。'
         '</div>']
for sec in 'ABCDEF':
    title, note = SECTIONS[sec]
    parts.append('<h2>%s</h2><p class="sub">%s</p><div class="grid">' % (html.escape(title), note))
    for s, dst, cap, url, key, size, nbytes in rows:
        if s != sec:
            continue
        wide = ' wide' if dst.startswith(('A01', 'A02', 'B01', 'B04')) else ''
        src_html = ('<br>来源：<a href="%s">%s</a>' % (html.escape(url), html.escape(url.split('//', 1)[-1][:60]))) if url else ''
        parts.append('<div class="card%s"><a class="img" href="%s"><img loading="lazy" src="%s" alt=""></a>'
                     '<div class="t"><div class="n">%s</div><div class="m">%d×%d，%d KB%s</div><div>%s</div></div></div>'
                     % (wide, html.escape(dst), html.escape(dst), html.escape(dst), size[0], size[1], nbytes // 1024, src_html, cap))
    parts.append('</div>')
parts.append('</main></body></html>')
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write('\n'.join(parts))

# overview sheet of the key pictures
keys = [r for r in rows if r[4]]
cell_w, cell_h, lab = 640, 520, 30
cols = 3
n = len(keys)
sheet = Image.new('RGB', (cols * cell_w, ((n + cols - 1) // cols) * (cell_h + lab)), (24, 24, 26))
d = ImageDraw.Draw(sheet)
font = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 18)
for i, (s, dst, cap, url, key, size, nb) in enumerate(keys):
    im = Image.open(os.path.join(OUT, dst)).convert('RGB')
    im.thumbnail((cell_w - 8, cell_h - 8), Image.LANCZOS)
    x = (i % cols) * cell_w + (cell_w - im.size[0]) // 2
    y = (i // cols) * (cell_h + lab) + (cell_h - im.size[1]) // 2
    sheet.paste(im, (x, y))
    d.text(((i % cols) * cell_w + 8, (i // cols) * (cell_h + lab) + cell_h + 2), os.path.splitext(dst)[0][:44], fill=(235, 235, 235), font=font)
sheet.save(os.path.join(OUT, '总览.jpg'), quality=90)
print('index.html + 总览.jpg', sheet.size, len(keys), 'key pictures')
