import sys
import addon_utils
addon_utils.enable('mmd_tools', default_set=True)
from mmd_tools.core import pmx
m = pmx.load(sys.argv[sys.argv.index('--') + 1])
std = ['全ての親', 'センター', 'グルーブ', '腰', '上半身', '上半身2', '上半身3', '首', '頭', '下半身', '左肩', '左腕', '左腕捩', '左ひじ', '左手捩', '左手首',
       '右肩', '右腕', '右ひじ', '右手首', '左足', '左ひざ', '左足首', '左足ＩＫ', '左つま先ＩＫ', '右足ＩＫ', '右足', '右ひざ', '右足首', '左足D', '左ひざD', '左足首D', '両目', '左目']
names = [b.name for b in m.bones]
for s in std:
    if s in names:
        b = m.bones[names.index(s)]
        print('%-8s idx %3d parent %-8s pos (%.2f %.2f %.2f) ik %s' % (s, names.index(s), names[b.parent] if b.parent is not None and b.parent >= 0 else '-', b.location[0], b.location[1], b.location[2], b.isIK))
    else:
        print('%-8s MISSING' % s)
print('total bones', len(names))
print('first 60:', names[:60])
