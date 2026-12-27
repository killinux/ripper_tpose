# 更新日志

本文件记录会改变提取结果、Blender 操作或导出行为的更新，最新内容放在最前面。

今后每次功能更新必须同时补充一条记录，并至少写明：

1. 日期与版本；
2. 新增或修复内容；
3. 用户如何操作；
4. 实现原理与兼容性；
5. 已执行的验证。

日期按项目当前使用时区 `Asia/Shanghai` 记录。

---

## 2026-12-27 — 归档精简并搬到 D 盘：只留 blend / pmx 成品和高清材质，`E:\game_export` 改成指向 `D:\game_export` 的联接（`scripts/archive/slim_move`）

1. **起因**：用户「E:\game_export 下面导出的想做个清理，目前已经导出的完整的 blender和pmx ，按游戏目录，把有用的都移动到D:盘，
   保留高清材质的，然后E盘的清理掉」「D盘中哪些可清理的也盘点一下，最终按游戏分类只留一份」。E 盘当时只剩 59.5 GB；
   归档 155,528 个文件 462.8 GB（合集是硬链接，实占 430.8 GB）。
2. **新增**：`scripts/archive/slim_move/` 一套脚本：`walk_index.py`（文件索引，带硬链接号）、`classify.py`（每个文件归到
   哪一类的规则）、`migrate.py`（`plan` / `copy` / `verify` / `selfcheck` / `swap` / `delete` / `dedupe` 等）、
   `link_check.py`、`relink_hq.py`（画廊链接）、`d_state.py`、`d_leftovers.py`（D 盘工作目录）、`drive_top.py`（整盘占用）。
   用法和注意事项在 `scripts/archive/README.md` 的「精简并搬到 D 盘」一节。
3. **结果和兼容性**：归档现在在 `D:\game_export`（116,813 个文件，贴图去重后实占 237 GB），`E:\game_export` 是指向它的
   目录联接，原来的路径、画廊链接、脚本默认值都不用改。不再保留（已删，没有副本）：`xps` 目录、pmx 目录里的
   `*_converted.blend` 和 `_scenes` / `_check` 下的测试 .blend、`_meta\mod_sources`、`_work` 缓存、ThroneOfDesire 的 `fbx`、
   已有 `_HQ.blend` / `_HD` 版本的造型的普通版（例外写在 `keep_exceptions.txt`）。各造型 `textures\` 里内容相同的贴图合并成
   硬链接（34,889 个，70 GB）：改贴图要另存再替换，不要原地改写。画廊：剑星、美服洛英两页里指向普通版的链接改到高清版；
   各画廊的 XPS 按钮（约 1,640 个链接）失效。`archive_exports.py` 的归档规则没改。
4. **用户操作**：模型照旧从 `E:\game_export\<游戏>\<角色>\blend|pmx\<造型>\` 打开（实际在 D 盘）。爆衣插件、胸部六种对比
   这些演示场景的 BGM 用相对路径指到 `E:\Downloads\mmd`，要从 `E:\game_export\...` 打开，直接从 `D:\game_export\...` 打开
   没有声音。同一天按用户勾选删了 D 盘的 `stellarblade_exports`、`roe_exports`、`hs2_exports`、`venom_mods`、`ninjar`、
   `vindictus`（洛英美服客户端）；日志和清单留在各游戏的 `_meta\<目录名>_leftovers_20261227\`。
5. **实现原理**：先建文件索引，按路径规则把每个文件归到「保留」或「不搬」的类别。复制时边拷边算 md5、写成 `.part~` 再改名、
   回读核对；原来互为硬链接的文件在目标盘照做；合集里的硬链接跟随归档原件，合集自己的文件照搬。切换时把旧目录整体改名、
   原位置 `mklink /J`，再按清单删旧目录——只删「目标盘上有同样大小的副本、而且源文件拷完以后没再改过」的文件和点名批准的
   类别。记录在 `D:\game_export\_meta\migrate_20261227\`（`manifest.sqlite`、`index_before_swap.sqlite`、`selfcheck_*.json`）。
6. **验证**：先做样品（美服洛英 49 个造型）；全量复制 0 个失败；从 D 盘全量重读 md5 三遍（去重前两遍、去重后一遍），
   不一致的只有事后重新生成的 8 个 README 和剑星的 `models.json`；2,532 个保留的 .blend 用 Blender 3.6 后台全部打开，
   2,782 个 .pmx 的贴图表逐个核对，报出的缺失都是 E 盘上原来就缺的或 BGM 的相对路径；旧目录 155,528 个文件删除 0 个失败，
   E 盘可用 59.5 → 516 GB。

## 2026-12-26 — Rise of Eros：伊娜丝·圣夜赠礼「胸罩(开)」版（卡池 A040 的样子）导出成 blend / PMX / XPS；画廊每张卡片补上游戏官方中文名（可搜索）；画廊卡片的变体存根名修正

1. **起因**：用户「ROE又有新模型了，inase的，做成blender，pmx，xps吧」。查 12-25 晚的更新（运行时缓存 48 个文件，
   安装目录 11-13 以后没变，Steam 没有待更新）：游戏清单比 12-11 只多了 14 项（卡池 A040、横幅、头像、公告图），
   **没有新的伊娜丝模型包**，`export_new.py --list` 也是 0 个模型 / 0 套套装缺。伊娜丝这边新的只有卡池 A040
   「伊娜丝˙圣夜赠礼」，就是 12-12 已导出的套装 `a01:2026xmas`。但卡池图（`KV_GachaA040_bg`）穿的是「胸罩(开)」
   `XmasBraOpen_obj001`，「穿好」规则把它当替代态去掉了，12-12 那版是闭合的 `XmasBra_obj001`。游戏道具表两件
   都有名字（胸罩(闭) / 胸罩(开)），两种都是正式外观。
2. **新增**：`suit_overrides.json` 加变体 `a01:2026xmas_open`（`"from": "2026xmas"`，include `XmasBraOpen_obj001`，
   exclude `XmasBra_obj001`）；`python export_new.py a01:2026xmas_open` 导出 `pc_a01_2026xmas_open`。
3. **修正**：`html/make_gallery.py` 的套装卡片「底模 + 存根」按套装名拼存根包名，变体会写成不存在的
   `accessory_components_pc_<id>_suit_<变体>.ab`；新增 `stub_suit()` 按 `"from"` 写（和 `suit_bundle.stub_suit()`
   同一规则）。已生成页面里 `e01_latex_v2` 卡片的这一行也改了。
4. **用户操作**：先打开 `E:\game_export\RiseOfEros\Inase\pmx\pc_a01_2026xmas_open\pc_a01_2026xmas_open_bustB.pmx`
   （bustB = 胸部弹簧版）；Blender 用 `Inase\blend\pc_a01_2026xmas_open\pc_a01_2026xmas_open.blend`，
   XPS 在 `Inase\xps\pc_a01_2026xmas_open\`。闭合版仍是 12-12 的 `pc_a01_2026xmas`。
5. **验证**：导出 66 秒，游戏材质 17 个槽 / 保留 1 / 0 错误；PMX 撕裂 0、58 个顶点表情、胸部物理两侧；XPS 20 个网格、
   缺贴图 0、无权重顶点 0。胸口近景 6 个角度（贴图 + 实体）无穿模；PMX 用 mmd_tools 读回配舞蹈跑物理（4 帧 × 正面 /
   侧面），带子一直在乳房上方。归档 `archive_exports.py roe --only pc_a01_2026xmas_open`：3 个产物自检 3/3；
   画廊新卡片 + 缩略图，2,284 个链接 0 缺失、0 个 D 盘链接。对比图在
   `E:\game_export\RiseOfEros\_hq_trial\更新_1225\`。文档：`docs/roe-suit-assembly.md` 2026-12-26 一节、
   `scripts/riseoferos/README.md` 变体一条。
6. **画廊补官方中文名**（用户「画廊也补一下」；之前卡片只写编号，搜「星海琉璃」「圣夜赠礼」都搜不到）：
   - 新脚本 `scripts/riseoferos/official_names.py`：从游戏文本 `LOCALIZATION_DATASET` 读角色名（CharacterName）、
     战斗服名（BattleSuitName）、觉醒配色名（BattleSuitOutfit，如 `Luf_3_outfit1_name` = 星海琉璃——12-12 时游戏里还没有）、
     套装名（AccessorySet，对照表 `SUIT_SETS` 手写；`j01:defeatgod` = 神秘舞娘、`m01:doctor` = 淫欲俏护是按部件对上的）、
     泳装上衣 / 泳裤名（AccessoryPreview liteswim），写进 `scripts/riseoferos/html/official_names.json`
     （13 个角色、127 个战斗服、13 个觉醒配色、73 套套装）。`--check` 列出画廊里没有名字的卡片：0 张。
   - `html/make_gallery.py`：`card_name()` / `name_card()` 给每张卡片（新做的和页面上留着的）在编号下面加一行
     「角色·名字」，补全裸体 / 裸模 / 魔化部件 / 泳装 / 变体在括号里注明；名字放进 `data-oname`，搜索框一起搜；
     `--relayout` 也会补名字，不用 D 盘。附录「重新生成本页」加了说明。
   - `export_new.py` 归档前先跑 `official_names.py`，新模型卡片自动带名字。
   - 验证：`--relayout` 后 369 张卡片 369 个名字；去掉名字后页面和改之前只差样式一行、搜索一行；2,284 个链接 0 缺失、
     0 个 D 盘链接；无头 Edge 截图搜「星海琉璃」出 2 张（g03_outfit1 和它的补全裸体卡片）、搜「圣夜赠礼」出 2 张
     （闭合版和胸罩开）。README「总览网页」一节加了一条。

## 2026-12-12 — Rise of Eros：12-11 更新的新角色和套装高清导出（a13、m04、g03_outfit1、a01:2026xmas、m01:race）；修三处：补全裸体被紧身衣误导去跟随皮肤、2026 版头发着色器没认出来、新套装的游戏材质数据没重读

1. **起因**：用户「ROE出了新角色，都导出来吧」。12-11 晚的更新下到运行时缓存（410 个文件 / 2.7 GB，安装目录没变）。
   `export_new.py --list`：模型 3 个、套装 2 套，游戏清单里新增的角色包都已下载。官方名字（游戏文本）：
   - a13 = 伊娜丝·圣狩者（O Holy Hunter，红色束腰 + 白丝袜的圣诞装，右臂一只雪人）；
   - m04 = 天乃宫妃·圣槌祈铃（Jingle Bells，绳结 + 铃铛的圣诞装）；
   - g03_outfit1 = 露妃·墨染金香（Inked Gold）的新配色：黑金换成深蓝 + 彩光蓝，头发是蓝色（游戏文本里还没有这件的名字）；
   - a01:2026xmas = 伊娜丝·圣夜赠礼（Holy Night Gift，麋鹿发箍、蝴蝶结抹胸）；m01:race = 天乃宫妃的赛马装（马耳、
     马笼头、破洞牛仔裤、马靴；游戏文本里还没有套装名）。
2. **导出**：`python export_new.py a13 m04 g03_outfit1 a01:2026xmas m01:race --detach`，一次跑完 33 分钟。
   每个模型 .blend / PMX（+ `_bustB`）/ XPS 和 `_nude` / `_full`；套装 .blend / PMX / XPS。全部归档到
   `E:\game_export\RiseOfEros\`（Inase / Amano / Luf），画廊加了卡片。这是 `export_new.py` 第一次真跑模型
   （11-14 只跑过套装），流程本身没出错；实测时间写进了它的说明和 riseoferos README。
3. **修了三处**（都是这批模型暴露出来的，改在工具里，受影响的已重导、重新归档）：
   - **a13 的 `_nude`：胸变成了束腰罩杯的形状**（杯沿一道折痕、看不到乳头，大腿中间一道丝袜边的印子）。
     `complete_nude` 的身形跟随（11-14 为 i05 加的）按「5% 皮肤离裸模超过 1 cm」触发；a13 是 6.2%，但全在躯干
     （束腰把乳沟往上挤），最多 13.8 mm。真正体型不同的 i05 是 p95 59 mm。改成数超过 2 cm 的（`FOLLOW_DEEP`），
     a13 不再跟随，用家族裸模的身体；报告多了 `skin_deep_share` 和按身体部位的 `skin_off_regions`。
     对比图 `E:\game_export\RiseOfEros\_hq_trial\补全_a13\`；`docs/roe-complete-nude.md` 20.4。
   - **m04、g03_outfit1 的头发不是游戏材质**：游戏的 2026 版头发着色器只有 `_BaseMap` 和
     `_SpecularOcclusionShadowMaskMap`（R 高光遮罩、G 发丝遮蔽、B 阴影遮罩），没有旧版的 `_ShiftNoiseMap` / `HAIR_AM`，
     被当成「只有颜色贴图」留了 FBX 的普通材质。m04 深玫红导成了浅粉，g03_outfit1 的蓝发导成了棕发（`_full` 还错配了
     家族头发）。`role_of` 认出它，发丝遮蔽取 G。对比图 `E:\game_export\RiseOfEros\_hq_trial\头发着色器_m04_g03\`；
     `docs/roe-hq-materials.md` 第 2 节和第 5 节末尾。
   - **m01:race 27 个槽只换了 3 个游戏材质**（牛仔裤、上衣像乳胶一样反光，透明袖子一块块灰斑）：`m01.json` 是 12-06
     做的，没有 race 的材质；缓存检查对「要的材质不在 json 里」直接跳过，没去重读游戏。现在槽要的材质 / 颜色贴图找不到、
     而游戏里这个角色有比 json 新的材质 / 贴图包时自动重读一次（`newer_bundles`）。重导后 26 / 27 换上（剩眼睛覆盖层）。
     游戏材质插件用的是同一个文件，也一起受益。
4. **没有动的**：
   - m01 的裸体底模包也更新了：只是嘴部 328 个顶点挪了最多 2.6 mm（其余是顶点重排）和几段 eros01 动作，
     `pc_m01_nk_bs` 没重导（m04 的补全用它，差别在头部以外看不到）。
   - 积分商店的 13 件新饰品（圣诞帽、蕾丝内裤 / 丝袜、腰带、乳环 / 舌环等，所有角色通用）不是角色，没导。
   - 套装里「胸罩(开)」这类打开状态的件照旧不装（规则和 latex / stewardess 一样）。
   - 用到 2026 版头发的旧模型 c09_outfit1（10-17 导出）和可能的 b14_outfit1 没重导；c09_outfit1 的发色系数接近白色，
     改后差别主要是发丝遮蔽。
   - 头发的彩色高光（`_PrimarySpecularColor` 等）我们的材质对所有头发都没用，m04 改后比游戏视频还浅一点。
5. **用户怎么用**：E 盘 `Inase\{blend,pmx,xps}\pc_a13_hd(_nude/_full)`、`pc_a01_2026xmas`；`Amano\…\pc_m04_hd(_nude/_full)`、
   `pc_m01_race`；`Luf\…\pc_g03_outfit1_hd(_nude/_full)`。画廊 `scripts/riseoferos/html/index.html` 里都有卡片。
   下次更新还是 `python export_new.py --list`，再 `python export_new.py <名字> --detach`。
6. **验证**：
   - 归档自检：模型各 9/9、套装各 3/3；画廊 2,279 个链接 0 缺失。重新归档后 E 盘和 D 盘的文件逐个比过 md5 一致。
   - 预览图逐个看过，a13 / m04 / g03_outfit1 和游戏抽卡视频、立绘对比过；PMX 撕裂 0、表情 58、胸部物理两侧，
     XPS 无缺图（导出报告）。
   - 第一轮留在 E 盘、现在已不被引用的旧贴图 18 个（18.8 MB，m01:race 的 XPS 12 个、m04 / g03_outfit1 的
     `_nude` / `_full` XPS 6 个）没删，等用户确认。
   - 没在 MMD / XPS 本体里打开看过。

## 2026-11-28 — 剑星：热门服装 mod 下载页（41 个 mod、69 个文件）和这批的第一个样品（#174 Sexy Sweater）；`fill_materials.py` 现做的皮肤不再拿血迹层的粗糙度

1. **起因**：用户问还有哪些火的 mod 没下。11-22 调研的 30 个一个都还没下，又查了 11-22 之后新出的服装（11 个），都做进下载页。
   用户让我直接下载再转换：Nexus 的文件要登录才能下，只走用户自己的浏览器；先拿已经下好的 #174 做样品，下载监视器按 mod 号 + 精确字节数等其余的。
2. **新增**：`html/stellarblade_hot_outfits_1122.html`，四组表格（全时段下载最多 / 点赞特别高 / 最近的新热门 / 11-22 之后新出的）。
   每个 mod 有主图（Nexus 公开 GraphQL 的 `pictureUrl`，从 Nexus 直接加载，30 + 11 张都核对过能打开）、「更多截图」链接（mod 页面不登录脚本打不开）、
   中文说明、下载量 / 点赞 / 发布日期，以及要下的文件链接、大小和勾选框（勾选只存在浏览器里）。挑文件的规则写在页头：CNS 版和替换版二选一给 CNS 版、
   mod 标了必需的都列上、不用下 CNS 框架和 UE4SS。
3. **样品**：`nexus_batch/stage.py` / `looks.py` 加 Sexy Sweater（#174，Kaineriqa）的「不带内裤」版：替换 Crimson Wings 的网格 `CH_P_EVE_39`，
   底包和 Revealing Crimson Wings 一样用 `CH_P_EVE_OneMillion_01`，身体用 mod 自带的 `CH_EVE_BaseBody_V02_F1_A` / `_N`（和 mod 里的逐像素一致）。
   Blender / 高清 Blender / PMX / XPS 归档，插件对比图，画廊 55 + 8 套。
4. **修复**（`nexus_batch/fill_materials.py`）：现做材质时按名字取第一个带 rough 的标量。Eve 的皮肤母材质 `MA_Skin_EVE` 排第一的是血迹层的
   `BloodRoughness` 0.1，皮肤亮得像抹了油（样品第一版，还有 11-22 交付的 Vindictus Laniakea，**Laniakea 还没重做**）。新的 `instance_roughness()`：
   皮肤（祖先里有 `MA_Skin*`）取 `MinRoughness` / `MaxRoughness` 的中间（0.23 / 1.11 → 0.67；游戏按 ORSS 遮罩的 G 在两者之间取，高清版照这个接）；
   别的材质取第一个不属于别的图层（血迹、化妆、丝袜、菲涅尔……）的粗糙度，Black Sling 墨镜（0.36）、Crimson Wings 乳胶（0.30）的取值不变。
5. **验证**：样品改完重跑（`--redo swap,...`）皮肤是正常的哑光；跳舞预览正常，静止漂移 0.7 cm；归档自检 3/3；高清版皮肤按 ORSS 接（粗糙度 0.229–1.108，
   次表面散射同头部），毛衣加了针织花纹；插件 16/16、没缺图、两种模式再导出的 PMX 一致。

## 2026-11-28 — 花木兰·水晶猎龙者 v14：官方动作清单 + 招式复刻成 VMD（`make_move.py`，样片：大招·绽放刀锋）

1. **起因**：用户「看看官方这个水晶猎龙者的动作有哪些，把记个招数也复制出来」。
2. **内容**：从两段 B 站视频（游戏内模型查看器录屏 av114030526137227；近景 3D 视角对战 av561641385）和官网英雄页整理出官方动作：
   大厅 4 个（单击 / 双击 × 全身 / 特写）、局内待机跑步、轻剑普攻、空裂斩、旋舞之华、大招绽放刀锋、重剑普攻和技能、阵亡、复活
   （交付文件夹 `动作_v14初代\动作清单.md`，带时间）。样片：大招·绽放刀锋 84 帧：叉腰起手 → 右手从肩后拔大剑 → 双手在右肩蓄力 →
   上步转身横扫 → 双手握剑斜指地面收势。交付 `绽放刀锋.vmd`、`绽放刀锋.blend`、预览视频、和官方并排的对比视频。
3. **用法**：MMD 里读入 v14 PMX 再读 VMD。重新生成：`blender -b --python v13/make_move.py -- <v14.pmx> <out> --move bloom --render`，
   `.blend` 用 `v13/move_blend.py` 把 VMD 套到交付的模型 .blend 上。
4. **原理与兼容性**：v14 模型给大剑加了骨骼 `大剣`（父骨骼 上半身2），平时在背上；剑的轨迹按关键帧直接写，双手 IK 握剑柄、手首 跟剑柄转、
   手指握拳，身体 / 脚打关键帧，烘焙后用 mmd_tools 导出。几个坑：VMD 名字是 Shift-JIS，简体「剑」被写成 `?`，骨骼和表情改用「剣」
   （`大剣`、`大剣非表示`；v11–v13 的 `大剑非表示` / `头冠非表示` 有同样的隐患，没改）；A 姿势手臂共线，带极向目标的 IK 不弯肘
   （先预弯 15°）；IK 目标是手腕，要退半个手掌让剑柄穿过手心；mmd_tools 重新导入 PMX 会合成一个带全部形态键的网格（.blend 250 MB），
   动作 .blend 改为模型 .blend + 导入 VMD（63 MB）。v13 不受影响（`大剣` 骨骼只在 `--variant gen1` 里加）。
5. **验证**：模型 340 骨骼 / 60 表情的名字全部能编码成 Shift-JIS、不超过 15 字节；`verify_pmx.py`、`physics_test.py` 通过；
   IK 逐帧误差 0.00；VMD 套到交付模型上，手心到剑柄的距离 0.00–0.32（创作场景和导入后量出来完全一样）。没有在 MMD 本体里播放过。

## 2026-11-28 — 花木兰·水晶猎龙者 初代版（仿制 v14）：v13 那套脚本加 `--variant gen1`，做 2016 年初代海报的样子

1. **起因**：用户「下次继续做花木兰水晶猎龙者的第一代，更性感的版本」；看了样片后「肩上的钻石再改下，应该有盔甲覆盖到肩上的感觉」，
   交付后又「肩膀改成铠甲，不用和图一样」「盔甲再修得有光泽一点」「v14_arm_crystal 类似这种做的不像再看看」「头发再自然一点」。
2. **内容**：蓝灰色头发；没有上衣，深色罩杯只包住胸的外侧半边（盖住乳头），紫色爪尖伸向中间，下胸甲只在两侧，后背一条黑带；
   小三角比基尼，细带斜拉到胯骨上方，后面丁字；大腿中段以下深色长筒袜，加 v13 的青铜腿甲和靴子；
   肩部是板甲（弧形主肩甲带脊和护颈 + 三片层叠甲片，青铜包边和铆钉，大水晶镶在青铜圈里）；只背大剑（短剑是四代海报才加的）。
   盔甲做成高光泽：`mats.GLOSS`（只在 `--variant gen1` 打开）降低粗糙度、拉满清漆、提高 MMD 高光，并挂一张生成的加算球面贴图
   （只有左上一块光斑和一圈淡边缘光，大面积底光会把紫色洗成淡紫）。水晶照原画做成切面晶体：新函数 `shapes.shard`
   （扁宽晶片、顶部斜切、每个切面单独一条贴图带）+ `tex_crystal_facets`（6 条带亮暗不同、边缘亮线、切面纹、尖端发白），
   肩上一大两小成簇，头盔晶刃同样做成切面（平行的切面纹，平滑角 8°）。头发更自然（`gen1_hair.py`）：更多更细、长短不一的发缕，散发和细丝，马尾发梢散开；
   贴图画出一根根发丝和高光带（EEVEE 不支持各向异性高光），MMD 里加横向光带的球面贴图。头盔、马尾物理、裙甲沿用 v13。
   参考：初代海报（转载都在胸口贴了表情包，网上找不到干净的）、2016 年皮肤卡、三代海报（同一副罩杯）、2016 年旧版局外模型背面。
3. **用法**：`blender -b --python scripts/pmx_tools/mulan_dragon_hunter/v13/build.py -- --out <dir> --variant gen1 --pmx <dir>\pmx\v14.pmx --shots deliver,gen1,shoulder`，
   再用 `deliver.py`（贴图放 `textures_v14`）和 `view_blend.py`。成品在 `E:\game_export\RiseOfEros\_混搭\仿制_王者荣耀_花木兰_水晶猎龙者\`：
   `花木兰_水晶猎龙者_初代_仿制v14.pmx` / `.blend` / `官方对比_初代_v14.jpg` / `v14_预览.jpg`。
4. **原理**：新模块 `gen1_torso.py`、`gen1_legs.py`、`gen1_arms.py`、`gen1_weapons.py` 替换对应阶段；`finish.rename_prefix()` 把新部件、材质、
   贴图（连同磁盘上的文件）改名 `v14_*`；`mats.HAIR` 选头发配色。罩杯和比基尼都是皮肤复制件，用裁边函数一次裁出（比基尼是几块区域取并集）。
   几个坑写进了 `v13/README.md`：素体乳头不在胸部最前点（射线深度图做高通找到，罩杯在那里铺成拟合的球冠，否则复制出两颗黑珠）；
   裁边函数里角度和长度不能混用（切点插值偏移，边缘成撕纸状）；`wrap()` 的边做成锯齿会把整块甲的每一行拉弯（光照出波纹）；
   自己拼的 `G.shell` 两面顺序反了面全朝里，开着背面剔除就整块看不见（护颈第一次就是）；细的金属包边要单独一个亮一点的材质 `trim`。
   不加 `--variant` 时 v13 不变：重新建了一次 v13 导出，顶点 / 面 / 骨骼 / 表情数和材质顺序与交付的 v13 完全一致。
5. **验证**：`verify_pmx.py`（247,421 顶点 / 377,685 面 / 24 材质 / 340 骨骼 / 60 表情 / 24 刚体 / 6 关节；缺贴图 0、骨骼父子顺序错误 0、
   半透明材质在最后、重新导入后静止和摆姿势渲染正常）；`physics_test.py`（马尾 120 帧，尖端到头的距离 2.6–3.6，静止 2.93）；
   交付的 .blend 重新打开缺图 0。没有在 MMD 本体里跑过。

## 2026-11-22 — 花木兰·水晶猎龙者 仿制 v13：照 DAMTOYS 手办和官方设计稿在 Blender 里全部重新建模

1. **起因**：用户先让上网搜设计原图（官方设计稿、原画、DAMTOYS 官方授权手办的多角度官图，整理在交付文件夹的 `参考_设计原图\`），
   然后：「按照这个手办做吧，v13，重新做，不要用 v12 的任何东西，根据设计图做」。
2. **新增**：`scripts/pmx_tools/mulan_dragon_hunter/v13/`。外形、比例、配色照手办，结构照设计稿；头发、头盔、盔甲、武器全部由脚本在
   Blender 3.6 里生成，素体只留 Inase a08 的裸体身体和脸。成品 `花木兰_水晶猎龙者_仿制v13.pmx`（202,167 顶点 / 307,621 面 / 24 个材质）、
   `textures_v13\`、源文件 `花木兰_水晶猎龙者_仿制v13.blend`、`官方对比_v13.jpg`、`v13_预览.jpg`。
3. **怎么用**：`blender -b --python v13/build.py -- --out <目录> --pmx <目录>\pmx\v13.pmx --shots deliver`，再用 `deliver.py`、
   `view_blend.py` 放进交付文件夹；命令见 `v13/README.md`。MMD 里 `大剑非表示` 收起大剑，马尾是 4 节物理骨。
4. **原理**：
   - `surf.py` 用射线把身体表面重新采样成「角度 × 高度」的曲面，甲片的轮廓写成角度范围加上下边的高度函数，落到曲面上再加厚度；
   - `shapes.py` 的叶形鳞片、水晶、刃、发束拼出层叠的鳞甲和头发；
   - 紧身衣（皮裤、上衣、手套、靴面）复制皮肤的面，沿函数裁出整齐的边，权重同皮肤；被完全盖住的皮肤面删掉；
   - 硬零件取根部那一点皮肤的权重整片共用，刚性地跟着那块皮肤；
   - 材质是 Principled 节点，同时带 `mmd_base_tex` 节点和 `mmd_material` 属性，PMX 由 mmd_tools 导出。
5. **踩过的坑**（都写在 `v13/README.md`）：mmd_tools 改材质属性时会把自己的着色器接到输出上；导出器按物体名排材质顺序、
   从带 `mmd_bone_order_override` 修改器的第一个网格取骨骼顺序；8 位贴图的 `pixels` 就是 sRGB 值；没贴图的材质在 MMD 里发灰；
   导出的贴图固定放 `textures\`（交付文件夹里和 v1 的同名）。
6. **验证**：`verify_pmx.py` 解析交付的 PMX（材质顺序、骨骼父子顺序 0 处错、贴图 0 个缺失、60 个表情、24 个刚体、6 个关节）并重新导入，
   渲染静止和摆姿势（放下并弯曲手臂、转头、抬左腿）；`physics_test.py` 晃 120 帧，马尾末端到头的距离在 2.6–3.6 之间（静止 2.93）；
   交付的 .blend 重新打开渲染，0 张缺图。没有在 MMD 本体里跑过。

## 2026-11-22 — 剑星：mod 画廊补齐最后 4 套（Gantz Sling 三套的高清版、赤足的 XPS）；`hq_mod_outfits.py` 修两个读错游戏原版的坑

1. **起因**：`_mod画廊` 62 张卡片里 4 张发灰（少一种格式），都是之前做的：Gantz Sling 三套（11-14，`swap_mod_mesh.py`）没有高清 Blender，
   Original Proportions 赤足没有 XPS。用户：「补」。
2. **补的**：
   - 赤足：`blender2xps` 从归档的 `Eve_Nude_Barefoot.blend` 导出（189 根骨、10 个网格、113494 顶点），`archive_exports.py stellarblade --only Nude_Barefoot` 归档（自检通过）。
   - Gantz Sling：三个 zip 解到 `_meta\mod_sources\GantzSling_mtsqn\unzipped\`，登记进 `_meta\hq_materials\mod_outfits.json`（54 → 57 条），
     `hq_mod_outfits.py --only Mod_GantzSling[_RedKeyholeSuit|_KeyholeDress]` 出 `_HQ.blend`；插件对比图 `插件效果_游戏材质对比.jpg`；画廊 62/62。
3. **修复**（`scripts/stellarblade/hq_mod_outfits.py`）：
   - **CUE4Parse 的列表不跨容器合并**：替换型 mod 的包和游戏的包同一路径时，通配符两份都导出、并行写同一个 JSON（Gantz Sling 第一次跑就文件占用崩了；
     不崩时谁后写完算谁）。新 `listed()`：先 `-l` 把通配符换成精确的 `.uasset` 路径（不分大小写去重，同一 `/Game` 路径在两个挂载名下取 mod 自己的，
     没有就取游戏的 `SB/Content`），精确路径取读取顺序最高的一份（mod 的 `_P`）；`fetch_textures()` 一次列表、逐张精确导出；超长命令行分批。
   - **同名贴图先找到游戏那份**：`hq_materials.py` 按 `--textures` 顺序找，原来 `textures\mod`（mod 自己的贴图）排最后，替换型 mod 用游戏原名的贴图
     被底包的游戏原版顶掉；现在 `textures\mod` 排第一（`skin_record()` 同）。
4. **影响到已交付的**：查了这批 54 套。材质实例没有读错的（只有 Gantz Sling 撞上第一个坑）。第二个坑影响 12 套高清版：Crimson Wings BBB 的 8 套
   （两张法线 `UV1_N` / `UV2_N`）、Crimson Wings OP 的 4 套（底色 `UV1_A`）；它们的 PMX 带的是 mod 自己的贴图（md5 核对过），
   只有插件切到「游戏材质」时用到的高清版不对。用户：「1做」→ 用修好的脚本重做（`finish.py hq` / `finish.py addon`），
   插件每套 16–18 个材质全换上、没缺图、两种模式再导出一致；存档里同名贴图接错的 24 处 → 0 处。
5. **验证**：Gantz Sling 三套高清版的材质实例和 mod 自己那份参数一致（贴图 / 标量 / 颜色）；5 张同名贴图都接的是 mod 的；
   插件在 4 个 PMX 上（含 MoreJiggle，它用 Gantz Sling 的高清版）都是 17/17 换上、没缺图、两种模式再导出的 PMX 一致。
   Keyhole dress 第 4 个槽（21896 面）mod 网格挂的是 `MI_CH_P_EVE_V02_TypeB_Back`，普通版按槽名用了 29 号的材质，高清版这块沿用普通版。

## 2026-11-22 — 花木兰·水晶猎龙者 仿制 v12：轮廓和贴图直接从「MS移植第 44 期」的预览图上取，不再自己设计形状

**起因**：v11 把参考图里的零件都做了，但形状、比例、表面是自己设计的（又细又薄，参考图是厚重的整块甲）。
用户看过后说：「并不还原，我说了，重新做」。

**新增**（`scripts/pmx_tools/mulan_dragon_hunter/v4/`，说明见 [v4/README.md](../scripts/pmx_tools/mulan_dragon_hunter/v4/README.md)）：

- `img.py` + `card.py`：**从参考图上切零件**。在图上框一块，按颜色加手描多边形得到蒙版；蒙版算成距离场，
  在零件平面上铺三角网格、沿零线切开得到轮廓；按离边缘的距离给厚度；贴图就是参考图的这一块（蒙版外用蒙版内的颜色填满）。
  头冠、裙甲的每一片、腰间晶翼、膝甲、大剑都这样做。
- `build_v12.py`：v12 的配方。上衣和 V 形腰带贴着身体，改用**图像投影**：从上半身特写里把露肤区域抠出来，
  身体顶点按「身体高度 ↔ 图像行」的对应表换算到图像坐标，查蒙版决定在不在上衣里，贴图坐标也取这个图像坐标。
  臂甲、腿甲、靴子、紧身衣沿用 v11 从皮肤外推的叠片，加厚并换成参考图里的暖灰色。
- `render_pose.py`：把模型摆成固定姿势再渲染（`--pose ref_front` 是参考图的站姿），用来和参考图同姿势并排比。
- `grid.py`：把参考图的一块放大并画上像素网格，读坐标、核对手描的多边形。
- `assemble12.py`、`deliver12.py`、`tex12.py`：组装、交付、程序贴图。
- `pmx_to_blend.py`：把建好的 PMX 存成一份能直接打开看的 `.blend`（mmd_tools 导入，刚体和关节隐藏，视图设成材质预览，贴图用相对路径）。
- `v3/render_views.py` 加了 `--view-transform`（传 `Standard` 时不压色；不传和原来一样）。

**同日修正**（用户看过后问：「肩上的盔甲和头上的盔甲是对的么，看看官方的效果」）：对照官方的游戏内 3D 展示和原画，两处都不对。

- 肩甲：官方每个肩上是一块竖着的大水晶（黄尖、橙身）加一块小的，嵌在深色带爪的肩甲里，小臂外侧有橙色水晶刃。
  第一次直接搬了 v11 的「五块水晶散开」和黑色小臂鳍，没有重新对图。现在按官方改了。
- 头冠：官方的头冠宽约 1.9 个脸宽、角尖高出眉毛 2.6 个脸宽。第一次为了让头箍够到头发边缘放大了三分之一
  （移植版预览图里 HS2 的头小，头冠显得特别大）。比例从每像素 0.115 厘米改成 0.088。
- 马尾根部加了一圈深色分节的甲筒（官方有，第一次漏了）。
- 新增对比图 `官方对比_v12_头盔和肩甲.jpg`。

**同日再修正头盔**（用户给了官方页面 <https://pvp.qq.com/coming/skins/154-4.html>：「再看看这个，头盔什么问题，细节还原一下」）：
页面里的角色设计图有头盔的正面和侧面。

- 三片刃原来是立在额头前面的平板，官方是贴着头的两侧向后掠。现在侧片先沿头的椭圆绕到 38°，再沿切线伸出，整组后倒 20°。
- 底座的头发比头皮高 2–4.5 厘米，头盔套不上：发帽压贴头皮，刘海收到头盔的 V 形边缘里。
- 马尾（顶点、骨骼、刚体、关节一起）平移到头顶正中，加了竖着的深红色甲筒和筒口的白色马尾根，正面能在两角之间看到。
- 头冠比例改为每像素 0.098 厘米（角尖高出眉毛 36 厘米）。
- 接着（用户：「都做吧」）：头箍照设计图侧视图加了绕到耳朵的侧段和耳前的长尖角，护额的尖降到两眼之间；
  马尾的骨链前三节向上抬并烘焙成新的静止姿势（顶点、骨骼、刚体和关节的位置与朝向一起改），马尾先升起再向后落。
  带物理的手势舞里从侧面、背面看了四帧，马尾保持弧形、摆动正常。

**成品**：`E:\game_export\RiseOfEros\_混搭\仿制_王者荣耀_花木兰_水晶猎龙者\`

- `花木兰_水晶猎龙者_仿制v12.pmx`（大剑背在背上）和 `花木兰_水晶猎龙者_仿制v12_手持剑.pmx`（拿在右手），共用 `textures_v12\`；
- `花木兰_水晶猎龙者_仿制v12.blend`（背剑版导进 Blender 存的一份，约 330 MB，只用来看和摆姿势）；
- `参考对比_v12.jpg`（参考图和 v12 同姿势并排）、`v12_preview*.png`、`花木兰_水晶猎龙者_仿制v12_手势舞.mp4`；
- 表情开关：`大剑非表示`、`头冠非表示`。

**怎么用**：

```powershell
$V4 = "scripts\pmx_tools\mulan_dragon_hunter\v4"
# 参考图先裁掉界面、用 ESRGAN 放大（裁剪框和命令见 v4\README.md）；底座和 v11 相同
python $V4\build_v12.py build\b3_cut.pmx build\v12.pmx --ref ref --ref-hi ref4x [--sword hand] [--stages crown,skirt] [--debug dbg]
python scripts\pmx_tools\mulan_dragon_hunter\v2\recolor2.py build\textures
python $V4\assemble12.py build\v12.pmx out 花木兰_水晶猎龙者_仿制v12
blender -b --factory-startup --python $V4\render_pose.py -- --pmx out\花木兰_水晶猎龙者_仿制v12.pmx --out r\posed --pose ref_front --dark --views front:0:0:1.05:2.3
```

**原理和兼容性**：

- 每个零件按它所在的身体部位换算比例（参考图有透视，头大腿小）：头冠按头宽，裙甲按大腿长度，大剑按总长 160 厘米。
- 裙甲以她的左侧为准（正面图的右边、背面图的左边没被大剑挡住），右侧是镜像；侧翼分前后两叶，分别取自正面图和背面图。
- 从图上取的片自带高光，不加球面高光贴图（加算的球面贴图会让黑色发灰）。
- 只用 numpy + Pillow，PMX 读写仍走 mmd_tools 的模块。v1–v11 的脚本和成品不受影响。

**验证**：

- `v3/check_pmx.py` 两个 PMX 都是 `OK: no problems`（376,339 顶点、368,151 面、38 个材质、60 个表情）。
- 摆成参考图姿势的正面、背面和参考图并排看；默认站姿四个角度；手势舞 4 帧（不算物理）和带物理的预览图，甲片跟随身体，没有炸开。
- 已知差距写在 v4\README.md 末尾：肤色、手臂轮廓、背部宝石板、发型和甲筒的位置、头盔颜色、侧面厚度是推测的、面数比 v11 多。

## 2026-11-22 — 剑星：5 个 Vindictus mod 出 Blender / 高清 Blender / PMX / XPS（6 套）；批处理新加「换发型 / 加饰品」和「布料段下垂 + 飘带物理」

11-14 调研的剑星 Vindictus mod，当时只做了 Demon Maiden 一个样品（只有服装）。用户下齐了剩下的 7 个文件，这次补完。

**结果**（成品在 `E:\game_export\StellarBlade\Eve\{blend,xps,pmx}\<包名>\`，画廊 `scripts/stellarblade/nexus_batch/index.html` 现在 54 套）

| 一套 | mod | 底包 | 另外做了什么 |
|---|---|---|---|
| `Mod_HeraldOfGoddess` | #1670 CNS | `CH_P_EVE_23` | — |
| `Mod_VindictusLaniakea` | #2233 CNS | `CH_P_EVE_01_Body` | 换上它的 CNS 发型（金色侧马尾、蓝色发梢）；前臂上两条飘带转成下垂、有物理 |
| `Mod_EvilMaid` | #1347 替换型 | `CH_P_EVE_37_TypeB` | 加上它的角（替换圣诞 DLC 的雪橇耳饰）；身体用 mod 的皮肤贴图 |
| `Mod_SummerVacation`、`_Tits` | #1487 替换型 | `CH_P_EVE_51` | 身体用 mod 的皮肤贴图 |
| `Mod_VindictusDemonMaiden_Hair` | #1807 CNS + 发型替换 | `CH_P_EVE_01_Body` | 换上它的发型（白发夹红发、黑角）；11-14 只有服装的那套还在 |

**新加 / 改了什么**（`scripts/stellarblade/nexus_batch/`）

- **`attach_hair.py`（新）**：清单里写了 `hair`（mod 的发型）或 `acc`（饰品）的套，在 run_look 新加的 `hair` 一步里挂上去：
  - 游戏把发型挂在 `SC_Hair` 挂点上，它就在 `Bip001-Head`，没有偏移（`CH_P_EVE_01_Skeleton` 的挂点表）。
    挂的是发型网格的组件坐标系，发型根骨自己的朝向不起作用。
  - 归档包里默认发型的根骨 `Hair_Root` 当初是对到挂点上的。直接把新发型的根骨对上去，Nikke_03 发型转了 180°。
    现在挂点坐标系 = `Hair_Root` 的骨骼矩阵去掉导入器的骨骼轴约定（一个轴的循环置换），三套的方向都对。
  - 发型换掉 Eve 原来的三个头发物体和它们的 38 根骨骼；和底包重名的骨骼（`Root`、Laniakea 的 `root`）加 `Hair2_`，
    名字不像头发的加 `Hair_`。PMX 导出的 mmd_cloth_physics 只给头骨下面名字像头发的骨骼做物理。
  - 饰品（`--keep-hair --rigid Bip001-Head`）不删东西，整个绑在头骨上。
- **`hang_cloth.py`（新）**，run_look 的 `cloth` 一步：网格分段带布料模拟资产（`CorrespondClothAssetIndex >= 0`）的，
  游戏里由 NvCloth 模拟，网格里存的是绑定姿势。Laniakea 的飘带因此水平伸在身后一米多。
  - 长于 25 cm 的长条按挂接点转成竖直下垂；
  - 顺着它加一串骨骼（`Streamer_L/R_01..07`），PMX 里有飘带物理。不加骨骼时，飘带刚性跟着前臂，一抬手就竖到头顶上。
- **补材质**（`fill_materials.py`、`run_look.py`）：
  - 父链里有游戏头发母材质 `MA_CH_Hair` 的槽，按发根色 → 发梢色做。渐变走向用 `HairTexture`（ADIR）的第 4 个通道，
    透明用 `Alpha` 贴图，和归档里的头发材质一样是 Principled + 透明图。
  - CNS 的默认颜色（`VectorControls`）套进去，比如 Laniakea 的金发、蓝色发梢。
  - cue / fill 两步抽成 `read_slots()` / `run_fill()`，发型和饰品也用它们。
- **`looks.py` / `stage.py`**：
  - 加上这 6 套；
  - `stage.py` 的清单可以写完整路径；
  - Laniakea 的舞蹈预览按 MMD 物理方式渲染（`preview_args`）。在 Blender 里用 mmd_tools 默认物理时，它的侧马尾一开始就翻到头顶上；MMD 方式下正常。
- `finish.py`：README 和画廊卡片写上换发型 / 饰品 / 布料段；`scripts/stellarblade/README.md` 新加「Vindictus 那批 mod」一节。

**验证**

- 6 套 11 步全过，归档自检全过，高清版 6/6。
- 插件实测：每套 15 到 21 个材质全部换上，没有缺图，重导出一致。
- PMX 里被当成辅助壳的只有面部 6 个。
- 物理：Demon Maiden 头发 27 条链、143 个刚体；Laniakea 头发 3 条链，两条飘带各 8 个刚体。静止时链根漂移都小于 3 cm。
- 渲染核对：Demon Maiden 和 Laniakea 的前发在前、长发在后；Evil maid 的角左右对称长在头顶两侧。

## 2026-11-21 — 剑星 Nexus mod：依赖下齐，剩下 26 套补完（48 套全部导完）；补材质修三处：实例自己的贴图、母材质的默认图、半透明材质被当成辅助壳

11-15 那批 48 套里有 26 套在等依赖文件。今天用户下齐了 4 个：

- Crimson Wings 的「Base Textures For Replacement」和「Nude and Stocking」；
- #1183「All in One for CNS」；
- Skin Suit Undressed 的贴图。

这 26 套都导完、归档了。画廊 `scripts/stellarblade/nexus_batch/index.html`（存档里另有一份）48 套齐全。

**结果**（成品在 `E:\game_export\StellarBlade\Eve\{blend,xps,pmx}\<包名>\`）

| mod | 套数 |
|---|---|
| Crimson Wings BBB（#1933） | 16：红色旗袍 8、透明乳胶 7、裸体 1 |
| Cake 冷却服（#533，皮肤用 #1183） | 9 |
| Skin Suit Undressed（#3929） | 1 |

Black Sling（11-15 已归档）也重导了一次：它的深色墨镜片以前在 PMX / XPS 里看不见（见下面第 3 条）。旁边的 SDEF 样品是用旧 PMX 做的，
没动。

**修了什么**（`scripts/stellarblade/nexus_batch/`）

1. **Nude 更新包**（`looks.py`）：Crimson Wings 的「Nude and Stocking」更新包里，裸体和裸体加丝袜两个三件套在同一个文件夹，包路径相同。
   按文件夹放进 staging 会两个都挂上，读出来是哪个看运气。现在按文件名只放不带丝袜的那个；staging 条目可以写成 `(mod, 文件夹, 文件名)`。
2. **抄来的祖先材质**（`run_look.py` 的 fill 步、`fill_materials.py`，新增 `retex.py`）：
   - 抄完先按图名换上实例自己设的贴图。
   - 抄来的底色图不是实例自己的贴图（是母材质节点里默认引用的图），就不抄，改用实例的贴图和数值现做：颜色向量、粗糙度、
     半透明材质的正面不透明度（`Opacity Inner`）。
   - Crimson Wings 的乳胶 `Inst_1` / `Inst_2` 是游戏透明乳胶 `MI_EVE_Cos_08_Vinyl` 的实例。归档里这个乳胶的简化材质只有一张 NPC 皮肤图，
     原来抄过来贴在领口和裙子上，满是花纹。现在是半透明的黑色 PVC。
3. **半透明材质被当成辅助壳**（`fill_materials.py`）：XPS / PMX 导出把透明度在 0.001 到 0.5 之间的常数材质当成眼部遮挡壳这类辅助件，
   PMX 里透明度写 0；只有法线图的材质，PMX 会把法线图当颜色贴图。现在现做的材质没有底色贴图时，生成一张 8×8 的
   `<材质>_colour.png`（颜色加透明度），接到 Base Color，半透明的也接 Alpha。

另外：`mod_gallery.py` 全部导完时摘要不再写「灰色的在等下载」；`scripts/stellarblade/README.md`「一批 Nexus mod」一节和
`nexus_batch/README.md` 补了这几条。

**验证**

- 26 套 9 步全过；归档自检 78/78，重导的 9 套 27/27；高清版 26/26。
- 插件实测：每套 15 到 23 个材质全部换上，没有缺图；对比图里乳胶和镜片在「MMD 着色」「游戏材质」两边都看得见。
- 每个新导的 PMX 日志里，被当成辅助壳的只剩面部 6 个。
- 插件实测里 Nude 和 Black Sling 两种模式再导出的 PMX 有一个顶点的法线不同：那个顶点的三角形正反各一份，法线方向本来不确定，
  和材质无关。
- `python retex.py ALL` 扫过其他已导的套：只有 YoRHa 2B 制服的 5 个透明版槽受影响，它们 CNS 默认关掉、面已去掉，不用重做。

## 2026-11-21 — 漫威争锋：其余 7 个毒液 mod 批量转换（共 20 套）、脚本修正，毒液合集画廊扩到 13 个来源

用户选了「#4249 的 12 种体型全转」「只换贴图的两个套在模型上一起转」。每套都有 blend / PMX / XPS，PMX 跳默认测试舞检查。

用户说 push 时（21:55）批处理还在跑：
- #4249 的 12 种体型做到第 8 种；
- 之后自动按最终规则补跑前面 8 套（含 She-Venom 和 #6269）；
- 画廊和调研页先按已经跑完的刷新了，全部跑完后再刷新、再提交一次。

- **转了什么**（`E:\game_export\MarvelRivals\<英雄>\{blend,pmx,xps}\`）：
  - #5032 She-Venom over Spider-Man（蜘蛛侠的皮肤）；
  - #3899 Symbiote Storm Thicc 有 / 无披风 2 套；
  - #3739 Symbiote Storm Personal Edit；
  - #4249 Thicc Storm 的 12 种体型；
  - #4249 的 Anti-Venom 配色，叠在默认体型 M 上；
  - #6269 Sleek Symbiote Storm 配色，也叠在 #4249 的默认体型 M 上；
  - #7406 隐形女侠；
  - #10647 黑寡妇；
  - She-Venom #6188 按最终规则重导。
- **`export_mod.py` 新功能**：
  - 只换贴图的变体自动套在它改的那套游戏皮肤的模型上；
  - `--overlay` 叠同一个包里的配色，`--overlay-mod` 叠另一个 mod 的配色；
  - 变体名去掉所有变体共有的外层文件夹；
  - 重导时先清掉这一套原来的 blend / PMX / XPS 文件夹。
- **这批暴露的问题，都改进了脚本**（README 坑 8–15）：
  - 包路径大小写：有的 mod 根目录是小写 `marvel/Content`，命令行找不到它的材质，按名字猜成了蜘蛛侠的头部贴图（#5032 拼成一块块）。
    现在按 mod 包列表里的实际大小写请求；按名字猜只在一张贴图参数都没读到时才用。
  - 老 mod 的资源用新映射文件读出来是空的，就用第 1 赛季的映射文件再读一次（`--usmap-old`）。
  - 游戏自己的骨骼模型用 09-24 的映射文件读不出来（0 个 LOD），所以 #6269 叠在 mod 模型上。
  - 子材质把贴图设成空 = 去掉父材质那张（#7406 的皮肤原来被蜘蛛侠的自发光照白）。
  - 头发的透明遮罩是单独一张贴图：原来被当成 ORM 乘进颜色，头发成了黑白条纹；占位贴图 `T_Common_LinearBlack` 当 ORM 把头发乘黑。
    现在遮罩和 `OpacityMultiplier` 写进颜色贴图的 alpha，`BaseTint` 烤进颜色（`<贴图>_A.png` / `_T.png`），Blender、PMX、XPS 都一样；
    半透明材质用柔和的 alpha 混合。
  - 同一张图既当颜色又当高光时，第二次加载把颜色贴图也改成了 Non-Color，#7406 的黑色共生体渲成浅灰。
    现在按「文件 + 色彩空间」分开加载。
  - 眼睛：按 UE 眼球着色器把虹膜（半径 `IrisUVRadius`）和眼白烤成一张眼球贴图，原来虹膜拉满整个眼球，眼睛全黑；
    眼睛高光层隐藏。
- **画廊**：`collections/venom.json` 从 5 个来源 6 个模型扩到 13 个来源 26 个模型；
  `make_collection.py` 现在把每个造型目录做成归档目录的镜像，重导后不再生成的旧文件也删掉。
- **调研页**：`make_venom_page.py` 把文件夹名里每个 mod 编号都标成已导出（叠加配色的那套同时带两个编号）。

**用户怎么用**：打开 `E:\game_export\_毒液合集\index.html`；每张卡片上的「▶ 舞蹈」是 PMX 检查视频。

---

## 2026-11-21 — 花木兰·水晶猎龙者 仿制 v11：照「MS移植第 44 期」的预览图重新建模，盔甲从皮肤上「长」出来，零件和贴图全部程序生成

用户从 MS 移植的群里拿到了预览包，第 44 期就是游戏原模型移植到 HS2 的水晶猎龙者（mod 本体要另外买）。
用户：「基于现在有的原图，重新做吧，做个这个花木兰的水晶猎龙者出来」。

**改了什么**

- v1–v10 是拿别的游戏的盔甲零件拼的。v11 只留身体、脸（Inase a08 裸体版）和马尾（星刃 Eve），其余全部照参考图由脚本建模。
- 成品 `E:\game_export\RiseOfEros\_混搭\仿制_王者荣耀_花木兰_水晶猎龙者\花木兰_水晶猎龙者_仿制v11.pmx`
  （贴图 `textures_v11\`，约 25 万面，新增两个表情开关 `大剑非表示`、`头冠非表示`）。
- 新目录 `scripts/pmx_tools/mulan_dragon_hunter/v3/`：
  - `skinshell.py`：从身体表面按轮廓裁出一块、外推成盔甲板（带厚度的边），权重跟皮肤走；
  - `geo.py`：建模用的基本形状（刃、叶片状薄板、多边形板、宝石、水晶、管、放样），直接写进 PMX；
  - `parts.py`：头冠、水晶、晶翼、领口、利爪、膝甲、裙甲、背饰、短剑、大剑；
  - `textures.py`：全部贴图（黑甲、火焰、水晶、花瓣、剑身、球面高光）；
  - `build_v11.py`（配方）、`assemble11.py`、`deliver11.py`；
  - 看效果的工具：`bodymap.py`（带厘米网格的身体正 / 背 / 侧视图，轮廓坐标对着它读）、`probe.py`、
    `render_views.py`（任意角度渲染）、`pose_test.py`（导入 VMD 抽帧看变形）、`check_pmx.py`（结构检查）。

**怎么用**

```powershell
python scripts\pmx_tools\mulan_dragon_hunter\v3\build_v11.py build\b3_cut.pmx build\v11.pmx      # 约 1 分钟
python scripts\pmx_tools\mulan_dragon_hunter\v2\recolor2.py build\textures                        # 头发铂金、眼睛粉
python scripts\pmx_tools\mulan_dragon_hunter\v3\assemble11.py build\v11.pmx out 花木兰_水晶猎龙者_仿制v11
```

底座 `b3_cut.pmx` 怎么来、怎么渲染和交付，见 `scripts/pmx_tools/mulan_dragon_hunter/v3/README.md`。

**原理**

- 贴身的甲（紧身甲、胸甲、腰甲、肩 / 臂 / 腿的甲片、护胫）：给身体每个顶点算一个标量场，场 > 0 的地方就是甲，零线就是轮廓。
  轮廓画在身体坐标里（躯干用正视图的多边形，四肢用绕骨骼的柱坐标）。轮廓附近的三角形先细分再沿零线切开，
  沿法线外推几毫米，边缘补一圈连回皮肤。权重是皮肤权重的插值，所以甲跟着身体弯。
- 叠着的甲片靠倾斜的外推量：每片上缘离皮肤 3 mm、下缘 9–10 mm，压在下一片上。
- 描边：把「到轮廓的距离」写进 U，贴图只是一条横向渐变（边缘红棕亮线 → 暗槽 → 黑甲）。
- 其余零件用基本形状拼，挂在一根或两根骨骼上；裙甲没有物理，权重从根部的 下半身 渐变到末端的 足D。

**验证**

- `check_pmx.py`：面索引、权重、法线、贴图文件、材质面数、表情指向的材质都没有问题（22.1 万顶点、25.3 万面）。
- Blender 3.6（mmd_tools）里正面、背面、斜前、8 处特写逐张看过，没有破面和翻面。
- 手势舞抽 5 帧（正面 + 斜后），盔甲和裙甲跟着身体动，没有穿模。
- 跳舞视频里平的甲片一度整片发白：原因是带高光斑的球面贴图（一整片平板只取球面贴图上的一个像素），
  平板类零件换成柔和的球面贴图后消失；修之前后各抽帧看过。
- 预览图 4 张和手势舞视频都重新生成；和参考图的并排对比 `参考对比_v11.jpg`。
- 还差的：裙甲不会甩动（没做物理）；腿甲没有参考图那种雕刻细节；大剑背在背上而不是拿在手上。

---

## 2026-11-21 — 补交 ROE_pmx 窗口积压的改动：ROE PMX 默认带胸部物理，`render_pmx_dance.py` 特写 / MMD 物理 / 先烘焙，剑星 NPC 转 PMX 的修正，蒙皮权重指南

这些改动是 9-06 到 10-31 写的，一直在用，E 盘交付的文件就是用它们做的，只是没提交。

**改了什么**

- **ROE 导出 PMX 默认带胸部物理和碰撞体修正**
  - `export_character_model_blender.export_pmx` 和 ROE PMX Tools 插件的「③ 转换」都调
    `convert_rig_to_mmd(..., bust=True, collider_fixes=True)`。
  - 这两个功能的代码早就在仓库里，但默认关着。以前用仓库里的代码导出，PMX 没有胸部物理，和 E 盘上的文件不一样。
  - 插件日志多一项「胸 N 侧」；`export_character_models.ps1` 多打印胸部、胸前衣物和碰撞体的统计。
- **`scripts/riseoferos/render_pmx_dance.py`**
  - 第 6 个参数 `full` / `chest` / `chest:<角度>`：`chest` 是跟着上半身走的胸部特写，角度 28 是斜前方，90 是左侧。
  - 第 7 个参数 `blender` / `mmd` / `mmd:<重力>[:<子步数>]`：`mmd` 让关节按 MMD 的方式工作（`scripts/mmd_physics/mmd_like.py`）。
  - 动作前留 30 帧过渡，音乐对齐动作第 0 帧，开头不会把头发、布料甩飞。
  - 渲染前先烘焙物理。不烘焙时，渲出来的物理和逐帧模拟的不一样：g05 的胸被拉回静止姿势，饰带甩到胸前。
  - 已推的文档和脚本早就在用 `mmd` / `chest`：ROE 动作视频、第一后裔、永劫无间、爆衣、剑星和 HS2 的批量。之前仓库里的版本不认这两个参数。
- **`scripts/stellarblade/npc/export_npc_pmx.py`**：10-31 剑星 NPC 转 PMX 批量时加的修正，写进了 `scripts/stellarblade/npc/README.md`「导出 PMX」。
  - 合并骨架时只核对带蒙皮的同名骨，容差 0.5 cm。
  - 挂在身体辅助骨（扭转骨、肌肉 / 关节修正骨）下的布料链，改挂到往上第一根不是辅助骨的骨。
  - 几个网格都带表情形态键时，每个都混出同名表情。没有 `TeethLowerDown` 的 ARKit 头，配方去掉这个键。
  - 去掉只是另一个网格一部分的重复网格。
  - 写成辅助骨的脚趾改成 Biped 名。
- **`docs/skin-weighting-guide.md`**（9-27 写的）：蒙皮权重的业内做法，Blender 里能用的插件、设置和快捷键，和本仓库导出管线的关系。

**怎么用**：命令不变。`render_pmx_dance.py` 的两个新参数可以不写，默认还是 `full` 和 `blender`。

**兼容性**

- 用仓库代码导出的 ROE PMX 从此带胸部物理，和 E 盘上已有的文件一致。
- `render_pmx_dance.py` 不写新参数时，只多了 30 帧过渡和渲染前烘焙。

**验证**

- 这些改动写好后一直在用：E 盘的 ROE PMX、9-27 以后的跳舞预览、10-31 批量的 32 个 PMX（剑星 12 个，HS2 20 个）。
  批量后期加的 0.5 cm 容差，当时 Citizen_08 用它导出成功。
- 11-21 用干净副本（已提交的代码加这次的改动）把 Rael 重新导出到临时目录，E 盘的文件没动。
  - 10-31 只有她没导完：脚趾刚改完名，烘焙贴图时任务被杀。
  - 这次成功，没有报错：290 根骨、74 个刚体、94 个关节，网格没有撕裂，脚趾是 `Bip001-L/R-Toe0`。
- 批量本身还停在剑星 12 / 17、HS2 20 / 27，剩下的等用户说再跑。

## 2026-11-21 — 漫威争锋：换上新映射文件，She-Venom 用上游戏原版贴图

用户下载了 Variant Skin Studio（Nexus #13477）。

- **映射文件**：只从下载包里取出 `app\blender\Marvel.usmap`（2026-09-24），包里别的东西不运行。
  - SHA256 和它自带的 `SHA256SUMS.txt` 对得上；
  - 放到 `E:\tools\marvelrivals\_mappings\SkinStudio_1.0.6-Marvel.usmap`；
  - `export_mod.py` 默认用它，新加的 `--usmap` 可以换回别的。
- **效果**：游戏本体的材质参数、父材质的混合模式、游戏贴图都读得出来了。
  - She-Venom #6188 重导：身体、头、装饰全是游戏原版贴图，上衣和丁字裤是 mod 自带的；
  - 11-15 的替身版（头借 HS2 移植版的贴图、身体用纯色）备份在 `E:\game_export\MarvelRivals\_meta\backup_替身版_20261121\`。
- **第一次读全参数暴露的两个问题**（`build_blend.py`）：
  - 贴图分角色原来是先到先得，还看贴图名后缀。Venom 的特效噪声贴图 `FX - ChangeColor - NoiseTex` 排在 `BaseColor` 前面，整个身体刷成了绿黄噪声。
    现在先看参数名，后缀只补还空着的角色，特效 / 细节参数不参与。
  - 读出来的混合模式所有身体材质都是 Masked（给溶解特效用），颜色贴图的 alpha 其实全满。
    现在要颜色贴图里真有透明像素才裁剪。
- **检查**：
  - PMX 跳默认测试舞，没有撕裂；
  - XPS 0 警告，没有没权重的顶点；
  - 前后对比图 `材质对比_替身版vs游戏原版.jpg`。

**用户怎么用**：模型在 `E:\game_export\MarvelRivals\Venom\{blend,pmx,xps}\She-Venom_6188\`，舞蹈检查视频在 `pmx\She-Venom_6188\_check\dance.mp4`。

---

## 2026-11-15 — 临时文件清点和删除：`scripts/archive/temp_survey.py` + `delete_paths.py`

用户：「D:\sdef_compare 删了吧，还有哪些临时文件也清理一下，多窗口的都检查下」。以前每次清理都临时写脚本，这次做成仓库里的两个脚本，和只管登记过的 D 盘导出目录的 `delete_archived.py` 放在一起。

- `temp_survey.py` 只读，清点这些地方：
  - 各窗口的临时目录，`--claude-temp` 按会话记录标出属于哪个窗口；
  - D 盘工作目录、%TEMP%、存档里的备份和缓存。
  - 每行给大小、最新写入、硬链接（删了不腾空间）、数据量和链接点。
- `delete_paths.py` 只删用户在表里勾的：
  - 三种删法：整个删；只删数据（脚本、日志、对比图、视频留着）；只删渲染帧。
  - 30 分钟内有写入的目录跳过；junction 不跟进；`E:\Downloads` 和盘符根目录不删。
- 这次删掉的（都是用户在表里勾的）：
  - D:\sdef_compare；
  - 用 `delete_archived.py` 删的 D:\eldenring_exports 和 D:\sekiro_exports；
  - D:\sbm、D:\hs_gantz、D:\stellarblade_npc；
  - CCFF7R 的 `_work\raw` 缓存；
  - ROE 11-15 的修复前备份；
  - 六个窗口 11-14 以前旧临时目录里的数据（脚本、日志、jpg、mp4 留着）。
  - 一共腾出约 94 GB：C 盘 64.7、D 盘 22.7、E 盘 6.0。
- 没勾的留着：%TEMP% 里 34 个旧的 Blender 自动保存（2.79 GB）、崩溃转储、ROE 和 Vindictus 10 月的旧备份。

**用户怎么用**：见 `scripts/archive/README.md` 的「临时文件清点（多窗口）」一节。

---

## 2026-11-15 — 女毒液模型调研页进仓库：`scripts/venom` + `html/venom_female_models.html`

用户收尾时说「该提交的都提交吧」。这一页（女性毒液模型在哪能下到）一直是临时目录里的脚本生成的，没进仓库。

- 页面生成脚本 `make_venom_page.py`、两个抓取脚本搬进 `scripts/venom/`。
  - `nexus_venom.py`：Nexus 公开 v2 GraphQL，不用密钥；
  - `br_crawl_venom.py`：BetterRepack 的 HS2 / AI 少女 zipmod 公开库。
- 数据放在 `data/`。Nexus 只留页面列出的 64 个女性角色 mod（全量 1,891 个，要的话重新抓）。临时目录被清掉也能重新生成。
- 页面内容更新到现状：
  - 漫威争锋已经装了，能转，但游戏本体的贴图要新版映射文件；
  - 生化危机 2 / 3 重制版有流程，不用游戏本体；
  - 蜘蛛侠 2 的新版 `.model` 试过，没有工具能读；
  - 加了毒液合集画廊的链接；
  - 「已导出」标记只算 blend / PMX / XPS 都在的。
- BetterRepack 抓取脚本的说明原来还写着 GANTZ（从上一次的抓取脚本改来的），改正。

**用户怎么用**：浏览器打开 `html\venom_female_models.html`；重新生成：`python -I scripts\venom\make_venom_page.py`。

---

## 2026-11-15 — 毒液合集画廊：`E:\game_export\_毒液合集`

用户：「这些毒液导出的模型也做成画廊」。照 GANTZ 合集的做法，用 `scripts/archive/make_collection.py` 加一份清单
`collections/venom.json`。

**内容**：5 个来源、6 个模型，都有 blend / XPS / PMX。

| 来源 | 模型 |
|---|---|
| Marvel Heroes Omega #369 | Gwenom |
| 生化危机 3 重制版 #1424 | 蓝色 She-Venom Jill |
| 生化危机 3 重制版 #1561 | 黑色版 + Damage 版 |
| Marvel Rivals #6188 | She-Venom，替身版 |
| HS2 Studio 道具 | Fouetty 的 Venom |

- 227 个文件硬链接进合集，1.16 GB，不占额外空间；
- 每节写游戏、作者、发布日期、下载的文件、怎么转的、缺什么（发帽、替身颜色、成人向）；
- Nexus 的 4 张作者预览图放在 `D:\venom_collection_src\nexus\`，是公开地址，不用登录。

**`make_collection.py` 两个新功能**（GANTZ 合集重跑也能用）：

- `"thumb_top": f`：预览图下面还有一排特写的（marvelrivals / re_engine / marvelheroes 的预览是上排 4 个全身、下排 4 个头部特写，
  2640×1560），缩略图只留上面 f 的高度；
- 目录里的检查视频（`*.mp4`，比如 PMX 的 `_check\dance.mp4`）在卡片上加「▶ 舞蹈」链接。

**用户怎么用**：浏览器打开 `E:\game_export\_毒液合集\index.html`；以后再导了毒液 mod，在 `collections/venom.json` 加一节，重跑
`python scripts\archive\make_collection.py collections\venom.json`。

**验证**：无头 Edge 截图检查过页面：缩略图是正面全身，6 个模型各有 PMX / XPS / BLEND 和舞蹈链接，来源图和说明都在。

---

## 2026-11-15 — She-Venom（Marvel Rivals）先出替身版；`ue_mannequin` 修脚趾和胸骨；SDEF 前后对比视频

用户打开 `E:\game_export\MarvelRivals\Venom\blend\She-Venom_6188`，说「没有材质」。那是半成品测试：
mod 只带了短上衣和丁字裤，头、身体、腿用游戏原版 Venom 的材质，而公开映射文件（第 1 赛季）读不出游戏本体的贴图，所以都是灰的。
同一轮用户还要求做 PMX 待做清单第 6 项（SDEF 手肘膝盖）的 Black Sling 样品。

**She-Venom：等新映射文件期间的替身版**（`scripts/marvelrivals`）

- 先给每个材质刷一种纯色渲一张图，看清楚哪个材质盖哪里：头 `MI_1035001_Head`、躯干和手臂 `MI_1035001_Body`、腿 `MI_1035001_Equip`，
  只有短上衣和丁字裤 `MI_Mommy` 是 mod 自带的。
- 头：HS2 的 Venom 移植版（Fouetty）的头和 She-Venom 的头面数完全一样（46,462），是同一个游戏网格，
  它带的 `T_1035001_Head_D / N / ORM` 就是游戏原版贴图。
- 身体和腿：移植版的身体是另做的网格，贴图对不上。按 mod 作者在 Nexus 的预览图，用深藏青黑色加光泽代替。
- `export_mod.py` 新参数：
  - `--extra-textures <目录>`：游戏给不出的贴图按名字到别处找，文件名后带数字编号也认；
  - `--colour "<正则>=r,g,b[,粗糙度]"`：还是没有颜色贴图的材质用这个颜色代替灰色。

  报告里每个材质记 `from_extra` 和 `flat`，`build_blend.py` 把替身颜色的节点标成「替身颜色」。
- 顺手修了一个潜伏的 bug：材质信息按实例名和槽名各存一份，指向同一个字典，解析贴图时同一个材质处理了两遍。
- She-Venom 的 blend + PMX + XPS 归档，见 `E:\game_export\MarvelRivals\Venom\说明.md`。拿到新映射文件后去掉这两个参数重新导出，就是全原版。

**`biped_pmx` 的 `ue_mannequin` 映射**：She-Venom 是第一个走这个映射的 PMX，导出报告里查出两个问题，舞蹈视频里都不明显：

- **脚趾成了布料**：Venom 每只脚 5 根脚趾、每根 2 节，挂在 `ball_*` 下面。布料识别把这 5 条短链当成一片「外套」，加了 20 个物理刚体。
  现在把脚趾骨的权重并进 `ball_*`（MMD 只有一根脚尖骨）。
- **右胸没有物理**：胸骨 `L/R_Chest_Muscle_01_Jnt` 后面各挂一个没有皮肤的 `*_end` 标记骨，两者都匹配胸骨正则。
  按集合的随机顺序挑，右边挑中了 `_end`。现在按名字排序，并跳过 `_end`。

**SDEF 对比视频**（`scripts/pmx_tools/sdef_compare_video.py` + `compose_sdef_video.py`）

- Black Sling 的 SDEF 样品是另一个窗口 20:37 做的（`pmx_sdef_rings.py`，它没提交的文件这次没动），当时只有一张手肘静止对比图，膝盖的看不清。
- 这次出了两段视频：同一段舞（默认测试动作）、一段弯曲测试（右手肘到 140°、左膝到 130°）。
  - 原版、SDEF 上下并排；三栏分别是全身、右手肘、左膝；
  - 特写镜头每帧正对弯曲平面，正交相机，只渲关节前后一片；
  - 每帧标出关节一圈顶点到关节中心的距离比（1.00 = 不塌）。
- Blender 后台不执行 mmd_tools 的 SDEF 脚本驱动器，所以绑定后去掉驱动器，每帧手动调用 `FnSDEF.driver_function`。
- 视频在 `E:\game_export\StellarBlade\Eve\pmx\Mod_BlackSling\SDEF对比_舞蹈.mp4`（15 帧/秒，带音乐）和 `SDEF对比_弯曲.mp4`。
- 结果（Black Sling，手肘一圈 158 个、膝盖一圈 315 个 SDEF 顶点）：

  | 动作 | 原版最塌 | SDEF |
  |---|---|---|
  | 弯曲测试：手肘 140° | 0.37 | 1.00 |
  | 弯曲测试：膝盖约 100° | 0.28 | 1.00 |
  | 舞蹈：手肘最大 130° | 0.33 | 1.00 |
  | 舞蹈：膝盖（最多约 50°） | 0.92 | 1.00 |

  画面上，SDEF 不再把肘尖收成细尖，膝盖后面也不再夹扁。但大弯时 SDEF 的肘尖会鼓出一个带棱角的包，膝盖后面的折痕更深。
  这段舞里膝盖弯得少，两版几乎一样。好不好、铺到哪些游戏，等用户看视频定。

**删除**：用户同意后删了 3 个中间目录 `D:\re_engine_work`、`D:\hs2_studio_work`、`D:\mho_gwenom`，共 1.3 GB。
删之前查过：10 个归档 .blend 的 117 个外部文件都不在里面。

**验证**

- She-Venom 的 PMX：撕裂 0，最大拉伸 4.6 mm；18 个刚体（身体 16 个，两边胸部各 1 个），修好后没有布料；舞蹈视频按每秒 2 帧检查。
- 预览图和 mod 作者的 Nexus 预览图对照：身体深色、头部白斑、红舌头、白色短上衣。

---

## 2026-11-15 — 剑星：12 个 Nexus mod 出 Blender / 高清 Blender / PMX / XPS（22 套已导，26 套等依赖）+ mod 画廊；PMX：手肘膝盖 SDEF 新工具（样品）；剑星高清材质原理文档

用户在 `E:\Downloads\eve_mod_download` 下了 12 个剑星 mod，要求都转成高清 Blender、PMX、XPS，转完做画廊。拆开有 72 种变体，
用户选了「每种网格一份」：48 套。

**结果**（成品在 `E:\game_export\StellarBlade\Eve\{blend,xps,pmx}\<包名>\`）

| mod | 套数 | 状态 |
|---|---|---|
| Nikke Plus（#347） | 9（全身 / 连体衣 / 无外套 × 3 种身材） | 已导 |
| Crimson Wings OP（#3543） | 4（短 1 / 短 2 / 原版 / 长） | 已导 |
| Original Proportions（#30） | 3（赤足带阴毛、高跟、高跟带阴毛；赤足以前导过） | 已导 |
| YoRHa 礼服（#550）、YoRHa 2B 制服（#3577）、Black Sling（#4109）、Albion Nell（#4061）、Nude Natural（#740）、Revealing Crimson Wings（#221） | 各 1 | 已导 |
| Cake 冷却服（#533） | 9 | 等 #1183「All in One for CNS」（皮肤材质在里面） |
| Crimson Wings BBB（#1933） | 16（40 个变体里不同的网格） | 等「Base Textures For Replacement」和「Nude and Stocking」5.1 |
| Skin Suit Undressed（#3929） | 1 | 等贴图文件「Bigger Areola」 |

每套：`.blend`（PMX / XPS 由它导出）、`_HQ.blend`（游戏参数的材质）、PMX（26 个 MMD 表情、物理）、XPS、`插件效果_游戏材质对比.jpg`、
`README.txt`；mod 原件在 `_meta\mod_sources\<mod>\`。画廊 `scripts/stellarblade/nexus_batch/index.html`（链接指向 E 盘存档，和 `scripts/stellarblade/html/index.html` 一样；存档里另有一份 `E:\game_export\StellarBlade\_mod画廊\index.html`），48 套 + 之前导过的 8 套。

**怎么用**：`scripts/stellarblade/nexus_batch/README.md`（`batch.py` → `finish.py archive / sources / registry / hq / addon / readme /
gallery`；依赖下好后 `add_dep.py`）。

**原理和新踩的坑**（`scripts/stellarblade/README.md`「一批 Nexus mod」一节）
1. 读网格时 mod 的文件要当补丁（`<名>_P.*`）：CUE4Parse 并行挂载，同一路径的包谁赢是随机的，替换型 mod 3 次里 2 次读成了游戏原版网格。
2. UE Viewer 的 PSK 是每段网格一个材质（没面的槽不写、两段共用的写两次、关掉的段也写），槽名按 section 对、用三角形数核对；关掉的段去掉。
3. 只改参数的 mod 材质实例没有 `.mat`：沿 `Parent` 链拿最近一层归档里有的游戏材质（新索引 `_meta\material_index.json`，197 个 .blend、
   603 个材质名），都没有就用 CUE4Parse 导出的贴图现做。父材质叫 `Hide` 的部件游戏里不画，去掉。
4. CNS 默认选项（`.dekcns.json` 的 `TextureOptions[Value]`）：底色直接换，其余贴图进高清版；默认关的 `MaterialToggles` 去掉。
   同一个游戏材质挂在两个槽上、选项不同时（Nikke Plus 无外套款）拆成 `<材质>__slot<n>`，否则鞋子会被染成粉色。
5. `hq_mod_outfits.py`：登记表 `_meta\hq_materials\mod_outfits.json`（`files` / `any_mount` / `overrides` / `slot_materials`），网格槽直接引用的
   游戏材质也读，归档缺的贴图导出到 `textures\extra\`。新 `scripts/stellarblade/mod_gallery.py` 生成画廊。

**PMX：手肘、膝盖 SDEF**（pmx-todo 第 6 项，用户挑的，先做样品）：`scripts/vindictus/pmx_sdef.py` 只改正好挂在两根骨上的顶点，剑星、FF7、HS2
一个都没有（关节一圈挂着游戏自己的修正辅助骨）。新 `scripts/pmx_tools/pmx_sdef_rings.py`：辅助骨按层级归到关节两侧，付与关节骨 r < 1 的
半角修正骨按比例分，两边都有权重的顶点改成 SDEF（C = 关节骨头）。样品 `Eve\pmx\Mod_BlackSling\Eve_Mod_BlackSling_SDEF.pmx`（1070 个顶点）
+ `SDEF对比_手肘.jpg`：弯 120° 时关节一圈到肘中心的距离，原版平均缩到 0.90、最塌 0.51，SDEF 1.00；膝 110° 原版 0.94 / 0.55。
MMD 本体自己算 SDEF；Blender 要在侧栏「杂项」→「MMD SDEF驱动器」绑定。等用户看过再定铺开范围。

**文档**：新 `docs/stellarblade-hq-materials.md`（剑星高清材质的原理：为什么另存 `_HQ.blend`、存档目录、怎么做出来、插件怎么找、要放在哪），
插件 README 加了链接。

**验证**：22 套的插件实测全部材质换得上（15–37 个），没有缺贴图，两种状态再导出的 PMX 逐字节一致，去掉插件后节点清零；
PMX 26 个表情、权重没有漏到无关骨头；存档自检 66/66；SDEF 样品除 1070 个顶点外和原文件一致。

## 2026-11-15 — 女毒液 mod 批量转换：生化危机 3 / HS2 / Marvel Heroes 出高清 .blend + PMX + XPS；新增通用 PMX 骨骼映射、RE Engine 和 Marvel Rivals 流程；修正 Marvel Heroes 的骨骼旋转

用户在 `E:\Downloads\Venom_mod` 下了 14 个 mod，要求都转成高清 Blender、PMX 和 XPS。这些 mod 分属 5 个游戏。

**结果**（成品在 `E:\game_export\`）

| 游戏 | mod | 结果 |
|---|---|---|
| Marvel Heroes Omega | #369 Gwenom | `MarvelHeroesOmega\Gwenom\{blend,psk,pmx,xps}`：骨骼修正后重新导出 |
| 生化危机 3 重制版 | #1424 She-Venom Jill（蓝）、#1561 Black / Black Damage | `ResidentEvil3\Jill\{blend,pmx,xps}\`，3 套；头发贴图在游戏本体里，是纯色发帽 |
| HoneySelect 2 | [Fouetty] Venom Marvel Rivals（Studio 道具） | `HoneySelect2\Venom\{blend,pmx,xps}\Venom_MarvelRivals_Fouetty` |
| Marvel Rivals | 8 个（She-Venom、Storm、Sue Storm、黑寡妇） | 流程写好了；游戏本体的材质要新版 usmap，等用户下载 |
| 蜘蛛侠 2 | 2 个 Gwenom | 没做：新版 `.model` 的顶点格式没有工具能读（ALERT 只支持到 Rift Apart） |

**新增**

- `scripts/pmx_tools/biped_pmx/`：任意游戏的 .blend → PMX / XPS。
  - 把游戏骨骼映射成 3ds Max Biped 名字（`rigs/*.py`：`mho`、`ue_mannequin`、`re_engine`、`rigify_twk`），再接仓库现有的 Rise of Eros / Stellar Blade PMX 链和 blender2xps；
  - `rigtools.py` 提供改名、换父骨、去空骨、删无皮肤骨、合并表情骨、按左右拆胸骨；
  - 烘焙前把其他 UV 格的面挪回 0–1；
  - 可选把弯着绑定的手指拉直（`--straighten-fingers`）。
- `scripts/re_engine/`：生化危机 2 / 3 重制版的角色 mod → 高清 .blend + PMX + XPS。
  - RE Mesh Editor（Blender 4.5，工具在仓库外）导入，只在这次会话启用；
  - Blender 3.6 按 RE 贴图绑定（ALBM / NRMR / ATOS）重建材质；
  - 一个压缩包里有几个 mod 文件夹时，每个出一套。
- `scripts/marvelrivals/`：Marvel Rivals 皮肤 mod → 高清 .blend + PMX + XPS。
  - CUE4Parse 加公开的 usmap / 密钥，游戏容器用硬链接；
  - 材质实例连同父材质一代代读；读不出贴图参数时按名字到同一套皮肤里找贴图；
  - `fix_utoc.py` 修「标了加密、索引却是明文」的容器（#10647 黑寡妇）。
- `scripts/honeyselect2/studio_item_export.py`：HS2 的 Studio 道具 zipmod → .blend（AssetStudio FBX + UnityPy 贴图）。
- `scripts/marvelheroes`：加 PMX / XPS 说明；`write_psk.py` / `build_blend.py` 加关节检查（每个关节离它带动的皮肤多远）。

**修正**

- **Marvel Heroes 的骨骼旋转**（18117ae 里是错的）：包里存的是真正的局部旋转，PSK 的子骨要存共轭。原来子骨也按根骨的写法写，
  手臂链越往下越偏（手腕偏 0.65 m）。静止图看不出来；PMX 一跳舞，手指就甩出尖刺。
  现在子骨写 (x, -y, z, w)，根骨写 (x, -y, z, -w)；关节离皮肤平均 2.9 个游戏单位。之前用错误约定算是 20 以上。

**原理与坑**（细节在各 README）

- RE Mesh Editor 的「显示控制台」会让后台 Blender 崩溃，要关掉；
- 它按游戏路径缓存贴图，第二个 Jill 会拿到第一个的蓝色贴图，所以每次重新转；
- ALBM / NRMR / ATOS 的 alpha 是数据，要设 `CHANNEL_PACKED`，不然 PMX 的脸是黑的；
- AssetStudio 的 FBX 骨骼和皮肤差 100 倍，要统一单位；
- Unity 的 DXT5nm 法线要按「X 在 alpha、Y 在绿」解；
- UDIM 式 UV 分格会让颜色烘焙为空；
- Marvel Rivals 的公开 usmap 是第 1 赛季的：mod 的资源读得出，游戏本体的材质和贴图读不出，要新版（Nexus #13477 Variant Skin Studio 带的 `Marvel.usmap`）。

**用户怎么用**

- 打开 `E:\game_export\<游戏>\<角色>\blend\<名字>\<名字>.blend`；
- PMX 在 `pmx\<名字>\`，XPS 在 `xps\<名字>\`，每套都有 `preview.png`；
- 重新导出的命令见各个 README。

**验证**

- 每个 PMX 都用默认测试舞蹈（瓦雷莎手势舞）渲了视频，按每秒 2 帧检查；
- PMX 撕裂 0，Jill 最大拉伸 8.8 mm，Gwenom 1.2 mm；
- XPS 没有缺权重的顶点；
- .blend 用相对路径，单独打开没有缺失贴图（Gwenom 自检）；
- 预览和 mod 作者的截图对照：Gwenom 的商店图、Jill 的 mod 截图。

---

## 2026-11-15 — Marvel Heroes Omega 的 mod 不用游戏本体转 Blender：`scripts/marvelheroes`（第一个：Gwenom，Nexus #369）

用户问：`E:\Downloads\Venom` 下的 Gwenom mod 没有游戏本体，能不能转成 Blender。这个 mod 是 Marvel Heroes Omega 的
Nexus #369「Gwenom - Contest of Champions」（MysticalBlock55，1.1 版）。

**新增**

- `scripts/marvelheroes/`：
  - `export_upk.py`：一条命令把 mod 的 .zip（或 .upk）转成 `.blend`，同时出 PSK、PNG 贴图、材质参数和预览图；`--list` 先看包里有什么。
  - 各步骤也能单独跑：`upk.py`（包表和属性标签）、`skelmesh.py`（骨骼模型）、`materials.py`（材质实例参数）、
    `textures.py`（包里的贴图 → DDS → PNG）、`write_psk.py`（按 UE Viewer 的写法出 PSK）、`build_blend.py`（Blender 3.6 后台）。
- 成品：`E:\game_export\MarvelHeroesOmega\Gwenom\`。
  - `blend\Gwenom\Gwenom.blend`：109 根骨头，17,947 个三角形，4 个材质，高 1.685 m，面朝 -Y；
  - `blend\Gwenom\preview.png`：预览图；
  - `psk\Gwenom\`：PSK 和贴图；
  - `_meta\`：报告和 mod 自带的说明、图标；
  - `说明.md`。
- 女毒液列表页 `html/venom_female_models.html`（照例不进仓库）：
  - 按导出报告把 #369 标成「已导出 Blender」，带路径；
  - 其他 Marvel Heroes Omega 的 mod 标成「不用游戏本体」，比如 #397 Marvel Rivals 共生体 Storm。

**用户怎么用**

```powershell
python -I scripts\marvelheroes\export_upk.py "<mod.zip>" --out E:\game_export\MarvelHeroesOmega\<角色> --name <名字>
```

然后用 Blender 打开 `blend\<名字>\<名字>.blend`，切到「材质预览」。参数见 `scripts/marvelheroes/README.md`：
`--scale` 比例，`--spec-scale` 高光强度，`--keep-dummy` 保留占位三角形。

**原理与兼容性**

- **UE Viewer 不支持这个游戏**，四种对象都报错：
  - AnimSet：621 unread bytes；
  - 父材质：SerializeFMaterialResource 里 wrong export index；
  - 骨骼模型：wrong export index；
  - 贴图：Serializing behind stopper。

  拿十六进制对过：包表、属性标签和模型 / 贴图的原生数据都是标准 UE3（版本 868）的布局，只是名字全小写。
  所以自己读，每步都核对（索引数、顶点数、权重和 255、骨骼表）。对不上就停，不会出坏模型。
- **PSK 按 UE Viewer 的写法**：Y 镜像，骨骼四元数 Y、W 取反，三角形前两角对调。位置、法线、权重相同的顶点合成一个点。
  用 `io_scene_psk_psa` 导入后左右是对的。缩放 0.018，转到面朝 -Y，并应用变换。
- **材质**：照游戏的角色着色器 `chbasematerial_v2` 的参数建。
  - 原理化 BSDF 管漫反射，法线贴图的绿通道翻转；
  - 光泽 BSDF 管游戏的彩色高光，颜色 = 高光贴图 × `speccolorvalue` × 遮罩（R 通道）× `specmult` × 0.025；
  - 自发光是眼睛。

  游戏的 Blinn-Phong 不归一化，照搬数值时面罩整片发蓝白。和 mod 自带的商店图对过以后定的 0.025。
- **mod 的小动作**：
  - 一个三角形的占位分段，用原版 Spider-Gwen 材质，藏在头里，默认丢掉；
  - 左半身 UV 的 u 加了 1，是镜像 UV，贴图重复寻址，不要截到 0–1。
- **不用游戏本体的前提**：贴图在 mod 包里。游戏自己的贴图大图在 `.tfc` 缓存里，`--list` 会标出来。
- **没做**：包里 Spider-Gwen 的 354 个动作（UE3 压缩动画，UE Viewer 也读不了）、物理资产、挂点、转 PMX / XPS。

**验证**

- 网格：11,670 个 GPU 顶点合成 11,366 个点，17,947 个三角形，所有检查通过。分开跑的脚本重新出的 PSK 和贴图，与归档里的逐字节相同。
- 后台独立打开归档里的 .blend：
  - 10 张贴图都是相对路径，都在；
  - 网格有骨架修改器，72 个顶点组，4 个材质。
- 摆了几个姿势（手臂、肘、膝盖、头、腰）渲图，皮肤跟着骨骼走，没有撕裂。
- 和 mod 自带的商店图对照：黑紧身衣，黑面罩、白眼睛，粉色触手和兜帽边，背后白色蜘蛛标志。
- 一个误判：起初以为右手腕的白色贴片是左右 UV 不对称造成的。查下来两只手背都有，两边取到的颜色一样，是贴图本身的图案。

---

## 2026-11-15 — 新插件「模型细节」0.1.0：眼睛发亮有神（ROE、剑星、Vindictus 的 PMX 通用）

**新增**

- `scripts/blender_addons/model_details`（新，侧栏「细节」）：导入模型以后的细节修饰，一个面板一项。第一项「眼睛」：
  - 「眼睛发亮有神」按钮：
    - 虹膜自发光，下半圈更多（光穿过角膜照亮虹膜下缘），瞳孔不加；
    - 角膜湿润反光（Fresnel 混一层光泽）；
    - 虹膜上一大一小两个眼神光，方向按屏幕算（默认左上），两只眼睛同一边，转镜头也不变；
  - 7 个实时滑块，「恢复默认」「去掉」。
- `eyes.py`：从每个眼睛材质自己的贴图里测出虹膜中心、虹膜半径、瞳孔半径，效果的范围和眼神光的位置都按这些尺寸算。
  ROE 测得 0.26、剑星 0.10、Vindictus 0.19。

**用户怎么用**

- Blender 3.6 里已用目录联接装好：「偏好设置 → 插件」搜 `Model Details` 勾选（或重启）；
  选中模型，侧栏「细节 → 眼睛」，点「眼睛发亮有神」，拖滑块。
- 和三个游戏材质插件、ROE 插件的「2.6 游戏原版眼睛」都能一起用。换过游戏材质后面板会提示再点一次。

**原理与兼容性**

- 叠加，不替换：
  - 每个输出节点原来的着色先和一层光泽混合，再加上发光；
  - 不加输出节点，节点名 `mdx_eye_*` 不撞三个插件的前缀（`hq_` / `sbhq_` / `vhq_`）；
  - 所以各插件的 MMD / 游戏切换和移除照常，效果跟着走。
- 不改 mmd_tools 的节点和贴图，再导出 PMX 不变。
- 取代了 11-14 晚上做进「ROE 游戏材质」的眼睛按钮（那一版没提交，已撤回，ROE 游戏材质仍是 0.1.1）。
- 做法、三个游戏的眼睛对比、试过又放弃的办法：`docs/model-details-eyes.md`。

**验证**

- 后台 Blender 3.6，三个游戏各一套流程，全部通过：
  - MMD 着色；
  - 换游戏眼睛：ROE 2.6、剑星游戏材质、Vindictus 游戏材质；
  - 再点一次；
  - 游戏插件切 MMD；
  - 游戏插件删网络；
  - 「去掉」。
- Cycles 前后对比（EEVEE 抽查一致）：三个模型的 PMX 文件夹里的 `插件效果_眼睛发亮有神对比.jpg`。

## 2026-11-15 — Rise of Eros：f01 鬼角套装 oni 重导（整头头发被配成挑染的红色）；选材质的规则改三条；画廊在 D 盘清空后也能单独更新套装卡片

用户：「push吧，然后修1」。第 1 项就是全量检查里列的 f01 oni 头发问题，见上一条 2026-11-15 的检查条目。

### 问题和原因

- 11-14 导出的 f01:oni，整头头发是红色（Rana 平时是银发）；刘海那缕挑染反而没有游戏材质：.blend 里是纯橙色，PMX 里是浅灰色。
- 原因 1：那缕挑染的游戏材质 `Rana_Onihair_obj001@oni` 用家族头发贴图 `pc_f_nk_hair`，再乘橙红色。
  `hq_materials_blender.pick_material` 只要同一张贴图上有「本套装」版本（`@oni`）就选它，主头发也被它抢了。
- 原因 2：拼装器只在套装自己的包里找部件的贴图，家族头发贴图在头部的包里，所以挑染拼出来没有贴图，匹配不到任何材质。

### 改动

- `scripts/riseoferos/hq_materials_blender.py`：`pick_material` 改三条，批量导出和插件共用。
  1. 先在不带 `@` 的名字里选，选中的部件有本套装版本再换过去。只在同一部件的两个版本之间挑。
  2. 还分不出来时，套装部件的槽（名字带 `_obj001`）用部件材质，其他槽用家族 / 模型材质。
  3. 没有颜色贴图的槽，按名字找游戏材质（`by_name`）：拼装器的命名是「游戏材质名 + `_mat`」，截短的按开头匹配。
- `export_new.py f01:oni` 重导：解包 f01 底模 → 拼装 → 游戏材质 → PMX + 胸部 B 版 → XPS → 归档 + 画廊卡片。
  原文件（三种格式和缩略图）在 `E:\game_export\RiseOfEros\_meta\backup_替换前_20261115`。
- `scripts/riseoferos/html/make_gallery.py`：
  - 原来找不到 `D:\roe_exports\character_models_manifest.json` 就直接退出。这次重导时 D 盘 11-14 已经清空，卡片那一步就失败了。
  - 现在带 `--only` 时，页头沿用页面自己的，不做模型卡，只从导出目录重做指定的套装 / 裸模卡。

### 用户操作

- 什么都不用做。E 盘的 `Rana\{blend,pmx,xps}\pc_f01_oni` 已经是新的，画廊卡片和缩略图也更新了。
- 插件用户：重启 Blender 或 F3「Reload Scripts」后，新规则对导入的模型也生效。

### 验证

- 规则对比：500 个 .blend 的 5,444 个槽，新旧规则各选一次，只有 19 个不同，都在意料之中：
  - oni 的主头发和挑染；
  - f01 另外 5 套的主头发：新规则和现有文件一致，旧规则在 11-13 更新之后重导会选错；
  - 4 套眼镜的镜片和 latex 的亮面：现在能按名字找到游戏材质，要重导才生效，还没重导。
- 重导结果：
  - .blend 22 个材质里 18 个是游戏材质，眼睛 / 睫毛 / 眉毛以外没有普通材质；
  - PMX 主发 `pc_f_nk_hair`、挑染 `Rana_Onihair_obj001@oni`；XPS 37 个网格，没有缺贴图；
  - 归档自检 3/3，画廊 2,230 个链接都在；卡片只变了文件大小。
- 渲染：改前整头红、挑染白；改后银发配一缕带发丝的红挑染。PMX、插件游戏材质、.blend 预览三处一致。
  - 插件这次换 18 个，保留 4 个（眼睛 / 睫毛 / 眉毛），错误 0；
  - 用的是临时缓存，E 盘缓存没动。
- 重导把 f01 解包到了 `D:\roe_exports`（2.8 GB：f01 原始解包、套装、日志），可以再删，等用户说。

## 2026-11-15 — Vindictus 游戏材质插件：存档里 41 个 PMX 全部能在 Blender 里还原高清材质（Shiningwill_legacy 的截断名修好）

用户问：Vindictus: Defying Fate 是不是都有高清材质，在 Blender 里导入 PMX 能不能还原。
插件 `vindictus_game_materials`（10-11 做的）就是干这个的：mmd_tools 导入 PMX 以后，侧栏 MMD →「Vindictus 游戏材质」→
「换上游戏原始材质」。它从归档 .blend 搬来游戏的完整材质：颜色、法线、ARM 粗糙度 / 金属度、皮肤透光、头发三色和透明、眼睛。

**修复**：Blender2XPS 的材质名有长度上限，正好截在部件名中间时插件对不上。
例如 `4_Onepiece-T-pc-female-shiningwill-lower-01-MI-One`，原本是游戏材质 `T_pc_female_shiningwill_lower_01_MI` 加部件 `-Onepiece`。
现在名字末尾是部件名的开头时，把那一截去掉再找（`scripts/vindictus/game_materials_blender.py` 的 `match`）。

**验证**：用插件核心的命令行（`blender -b --factory-startup --python game_materials_blender.py -- <pmx>`，不开窗口），
把 `E:\game_export\Vindictus` 的 41 个 PMX 各导入一遍。修复前 40 个 100%、`Shiningwill_legacy` 22/29；
修复后它也是 29/29，合计 595/595 个材质。还渲了它的「MMD 着色 / 游戏材质」对比
（`E:\game_export\Vindictus\_游戏材质插件\Shiningwill_legacy_左MMD着色_右游戏材质.jpg`）：盔甲金属反光、锁子甲凹凸、丝巾光泽都回来了。
插件以目录联接装在 Blender 3.6，重开 Blender 后生效。

---

## 2026-11-15 — Rise of Eros：高清材质全量检查（只读）；「ROE 游戏材质」插件补上 j/k/m 裸体身体和魔化共用小件；310 个「裙子碰撞修正」PMX 改成相对路径；e10 / j06 的 PMX、i01–i04 的 XPS 补上漏掉的贴图

用户：「ROE中所有的模型都有高清材质么，是否在blender里都可以加载高清材质，检查一下，只检查，先不做」。
看完检查结果后：「先改3和 5 和7」。

### 检查（只读，什么都没改）

- 范围：`E:\game_export\RiseOfEros` 下 500 个 .blend、491 个 PMX 文件夹（加上变体共 1,304 个 PMX）、491 个 XPS。
- 做法：
  - 文件层面：每个 PMX 的材质对应哪张贴图；每个 XPS 的四张图。
  - 每个 .blend 在 Blender 里打开，数有游戏材质标记（`roe_game_material` / `roe_hq_role`）的材质。
  - 491 个 PMX：用 Blender 3.6 和用户自己的插件逐个导入，点「换上游戏原始材质」。
    - 插件里调数据脚本读游戏的那一步换成报错，所以不读游戏，也不写缓存。
    - 缓存里没有的 88 个角色：用 `hq_material_data.py <id> --out <临时目录>` 只读材质定义（不解贴图，每个 2.5 秒），
      按插件同样的规则逐个槽比对。
  - E 盘缓存全程没写，json 的修改时间核对过。
- 结果：
  - .blend：494 个是游戏材质。没有的 6 个是 h01 魔化 / 泳装、i01 魔化 / 水手服 / 泳装 / 裸模，是 10-02 定的 h、i 不转。
  - PMX / XPS：主要部件都是烘好游戏材质的贴图。导出时就没换上游戏材质的部件：
    - 4 套眼镜的镜片：PMX 里不透明、挡住眼睛；
    - f01 oni：主头发配错成挑染的材质，整头变红；
    - b14 / c09 outfit1 的头发、e01 latex 的三片亮面、a00 液体。
    - 详见 `docs/roe-hq-materials.md` §6。
  - 插件：0 报错。140 个 PMX 数据已在缓存，点了就换；351 个第一次点要先读游戏。
    此外有两类部件插件换不上：j/k/m 全套 / 裸体的裸体身体（38 个 PMX）、9 套魔化的共用小件。
  - 另外查出：
    - 310 个「裙子碰撞修正」PMX 的贴图是 E 盘绝对路径，文件夹拷走就找不到；
    - e10 的透明小部件、j06 的武器在 PMX 里没有贴图；
    - i01–i04 的 XPS 引用了不存在的 `missing.png`；
    - 47 个 .blend 有几张图放在同文件夹的 `textures\` 里，都在。
- 检查脚本和明细在会话的临时目录 `hqall\`：`check_files.py`、`check_blends.py`、`check_pmx.py`。没进仓库。

### 改动（用户选的 3、5、7）

- **3. 插件换不上的两类**（`scripts/riseoferos/hq_materials_blender.py`，插件调用的就是它）：
  - `other_cid()`：j / k / l / m 的裸模身体材质名只写家族字母（`pc_j_nk_body`），定义在 01 号角色的包里。
    这类名字现在对到 `<字母>01`。
  - `piece_albedos()`：PMX 里共用小件的贴图名是导出名（`Common_Legs_LegsArea_FMLlegring_obj001__pmx_diffuse`），
    从中拼出小件的颜色贴图名（`Common_FMLlegring_obj001_rgbx_Albedo`），数据脚本才会去读小件的包。
  - 批量导出不受影响：它的贴图名本来就是颜色贴图名，也不走「找别的角色」那一步。
- **5. 相对路径**：
  - 新工具 `scripts/pmx_tools/pmx_textures.py`（`list` / `relative` / `set`）。只改贴图表，其余字节原样，写完重新解析核对。
  - 310 个文件、2,450 条路径改成相对。
  - `scripts/mmd_physics/cloth_batch_fix.py` 拷修正版时也调用它。原因是修正版在另一个盘的工作文件夹里导出，
    mmd_tools 算不出相对路径。
- **7. 漏掉的贴图**：
  - e10、j06：各自全套版文件夹里有同一材质的 PMX 贴图（`pc_e10_hd_body1_Transparent__pmx_diffuse.png`、
    `wp_j_06_hd__pmx_diffuse.png`），拷过来，用 `pmx_textures.py set` 接到普通版和胸部 B 版。
  - i01–i04 的 XPS：补一张 8×8 的平法线图 `pc_i_ld_eyes__xps_bump.png`（现在的导出就是这样做的）。
    `.mesh` 里的 `missing.png` 换成它，长度前缀一起改，其余字节不变。
- 所有改过的文件，原文件都在 `E:\game_export\RiseOfEros\_meta\backup_替换前_20261115`（1.7 GB）。
  - 归档台账里这几个 E 盘文件的 md5 已经过时。D 盘源文件已删，重跑归档不会覆盖它们（同 09-26 FF7 的先例）。

### 用户操作

- 插件：重启 Blender，或 F3 →「Reload Scripts」，然后照常导入 PMX、点「换上游戏原始材质」。
  - j/k/m 的全套 / 裸体第一次点，会多读一次对应 01 号角色的数据；
  - 魔化套装第一次点，会读一次共用小件的包；都是几十秒。
- 「裙子碰撞修正」的文件夹现在可以整个拷到别处用。

### 验证

- 插件：7 个模型真的读游戏，缓存指到临时目录，E 盘缓存没动。下面每个都只剩眼睛、睫毛、眉毛，错误 0。
  - j02 全套：「j02 + j01×2」，换 8 个；k02 裸体：「k02 + k01×1」，换 4 个；m02 全套：「m02 + m01×2」，换 7 个；
  - a01 魔化：换 12 个，原来 8 个；k01 魔化：换 5 个；
  - b10 全套、g05 和改前一样，8 个、6 个。
- 原来就能用的 140 个 PMX 重跑：138 个结果完全一样。另外 2 个是 a01、g01 魔化，现在第一次点要读小件的包。
- 310 个文件：
  - 逐个重新解析：没有绝对路径，贴图都在；
  - 贴图表以外和备份逐字节相同；
  - 把 `pc_m01_hd` 整个文件夹拷到 C 盘再导入，8 张贴图都从拷贝里读到。
- e10 / j06：导入后部件有图（4096² / 2048²）。j06 用插件换 5 个，武器也换上了。
- i01 的 XPS：XPS Tools 导入，29 张图一张不缺，眼睛材质四张图齐。
- 没改的（用户没选）：f01 oni 的头发、4 套眼镜镜片、88 个角色预读进缓存、睫毛 / 虹膜新画法整批重导。

## 2026-11-15 — 高清材质：按用户决定只做 Vindictus（Defying Fate 41 个 PMX 完成）；工具补上 ROE 免烘焙、Vindictus 读游戏 .blend、整批脚本

接 11-14 的 pmx-todo 第 2 项（`docs/pmx-hq-materials.md`）。

**用户的决定**：全量整批（1,911 个 PMX）跑到第 51 个时，用户问清用途后叫停，改成只做 Vindictus。
`E:\game_export\Vindictus` 的 41 个 PMX 全部完成，0 个出错，用时 29 分钟，全程没开 MMD：
每个模型旁边一个 `_材质.pmx`，`E:\game_export\_raymmd\Vindictus\` 下 41 个 ray-mmd 文件夹（`scene.emm`）。
VindictusNA 要不要做、别的游戏已经生成的文件留不留，等用户定。

**改进（都写进了工具和文档）**

- 贴图通道后面接着带常数的运算（Math 的加减乘除、乘加、乘方、最小最大，Invert，Clamp，线性 Map Range）时，
  记下运算链在 Python 里算成图，不再走 Cycles 烘焙。ROE 的粗糙度 = 1 − 0.892 × G、金属度 = 0.914 × R、
  高光 = 0.5 × (0.7 × B + 0.3) 都是这种，一个模型从 251 秒降到 22 秒，一张不烘。
- 「主法线 + 平铺细节法线」的混合：主法线照用，细节那张写成 ray-mmd 的子法线（`NORMAL_SUB_MAP`，平铺次数 = Mapping 缩放）。
- 「PMX 自己的 UV」按材质算：ROE 头发的 UV 名和身体不同，之前头发法线被误送去烘焙。
- 源 .blend 依次试：`_converted.blend` 里一半以上材质没有 Principled BSDF 时，换归档 `blend\<造型>\*.blend`。
  Vindictus DF 就是这种：`_converted.blend` 里只剩 MMD 材质，第一次整批 41 个模型全按名字分类，板甲也成了布。
  PMX 贴图叫 `<游戏材质>_baked.png`，按名字反推游戏材质。现在 Fiona 19/19 个材质读到游戏材质，盔甲金属度 0.6–0.93。
- 名字是皮肤、贴图里皮肤色却不到 35% 的不当皮肤（CCFF7R Aerith 的「bodyA」是连衣裙 + 四肢，皮肤色 3%）。
- 皮肤 toon 阴影改成 (0.90, 0.81, 0.80)：原来的 (0.88, 0.76, 0.73) 让 TFD Viessa 脸颊发红。
- 同一个 .blend 的变体（ROE `_bustB` 等）只提取一次，结果缓存在 `E:\game_export\_raymmd\_cache\`。
- 新 `batch_all.py`：整个归档一次做完，后台、一次一个、正常优先级。跳过所有 `_` 开头的文件夹
  （合集、`_meta` 备份、`_混搭`、别的窗口管的 `_18系列`）。记账 `E:\game_export\_raymmd\_batch\ledger.jsonl`，
  中断后接着做，换了 `VERSION` 就重做。`--games` 只做某几个游戏。
- `mmd_drive.py`：`compare_many` 在一个 MMD 里连续出多个模型的对比图（用户问为什么每个都开一次 MMD）。
  出图尺寸对话框按标题等待，有一次被别的框抢了，出了 640×360。新增 `open_pmm`，先处理「change point not preserved」确认框。

**验证**：Vindictus 41/41 完成；分类合计金属 108、布 104、皮肤 144、光泽 20、半金属 16。
CCFF7R、TFD 的修正已用工具重算确认（bodyA 皮肤色 3% → 布；TFD 脸仍是皮肤）。
这一轮的改动还没在 MMD 里看：用户要求先别开 MMD，等用户方便时在一个 MMD 里抽查。

---

## 2026-11-14 — 剑星：Vindictus Demon Maiden（Nexus 1807，CNS 服装）样品：Blender / XPS / PMX / 高清 .blend，「剑星游戏材质」插件 20 个材质全部换得上；mod 高清脚本支持 swap_mod_mesh 成品（`_mod` 材质名）、根目录放文件的 zip，父材质的皮肤遮罩按法线相关性判断能不能直接用

**新增 / 修复**

- `scripts/stellarblade/hq_mod_outfits.py`：
  - 加了 `Mod_VindictusDemonMaiden`：mod 没装进游戏，从 `_meta\mod_sources\DemonMaiden\` 里那份 zip 读；网格 `CH_P_EVE_DemonMaiden`。
  - `mod_paks()`：`archive` 不给 `member` 时整包解到临时 `Paks\mod\`（文件在 zip 根目录的 mod）。
  - 贴图也去 `textures\mod\` 找（`swap_mod_mesh.py` 把 mod 的贴图放在那里）。
  - `--post` 找材质时先按实例名，找不到再找 `<名字>_mod`。
  - **皮肤遮罩**：新增 `layout_kept()`。mod 皮肤沿用父材质的 ORSS 遮罩时，比较 mod 的法线图和父材质的法线图（256 px，x / y 斜率的相关系数）。
    ≥ 0.5 说明是同一套 UV，直接接父材质的遮罩（拷进 `textures\extra\`）；否则照旧取平均值当常数。
    Demon Maiden 0.92（Eve 原版身体 V02_F1 重画），Fiona 四个皮肤 -0.01–0.01，Fiona 的结果不变。
- `scripts/stellarblade/hq_materials_blender.py`：新增 `find_material()`，同样先找实例名、再找 `<名字>_mod`。原来几套的结果不变（都按原名找得到）。

**用户如何操作**

- Blender 里用 mmd_tools 导入 `E:\game_export\StellarBlade\Eve\pmx\Mod_VindictusDemonMaiden\Eve_Mod_VindictusDemonMaiden.pmx`，
  侧栏 MMD 页点「换上游戏原始材质」，20 个材质全部换上。
- XPS：`Eve\xps\Mod_VindictusDemonMaiden\`；Blender：`Eve\blend\Mod_VindictusDemonMaiden\`（原版 + `_HQ.blend` + `README.txt`）。
- 重做高清版：`python scripts/stellarblade/hq_mod_outfits.py --only Mod_VindictusDemonMaiden`。

**实现原理与兼容性**

- CNS 服装不顶替原版，网格做在 `CH_P_EVE_01_Skeleton` 上：`swap_mod_mesh.py --base ...\Eve\blend\CH_P_EVE_01_Body` 换进 01 号成品，
  脸、头发、马尾是游戏原版；骨骼对齐误差 0.07 cm。**不要加 `--mesh-json`**：CNS 的 `.mat` 按材质实例名起，按槽名找全落空。
- mod 皮肤另设的 `CH_EVE_BaseBody_V02_F1_ORSS` 不是母材质 `MA_Skin_EVE` 的参数，游戏里不起作用，实际用的是父材质的遮罩。
- 先试过「皮肤面的 UV 中心落在遮罩有内容像素上的比例」，分不开两种情况（V02_F1 遮罩整张填满 100%；Fiona 的手对不上也有 97%），改用法线相关性。
- 带角的头发是 mod 的另一个文件（Hair），没下载，样品用 Eve 原版发型。

**已执行的验证**

- 插件实测（真实的插件按钮）：20/20 换上，挑中的是这套的高清 .blend；贴图不缺，没有留下库条目；两种状态再导出 PMX 逐字节一致；去掉后节点清零。
- 高清 .blend 引用的 30 张贴图都在自己的文件夹里。
- PMX：353 骨、26 个 MMD 表情、62 刚体 / 52 关节，撕裂 0、权重空洞 0、付与顺序违规 0；回读跳舞，静站 60 帧链根最大漂移 0.7 cm。
- XPS：233 骨、16 个网格，无警告。
- 归档：`archive_exports.py stellarblade --only Mod_VindictusDemonMaiden`，112 个文件，自检 3/3；zip 的 md5 和下载原件一致。

## 2026-11-14 — 剑星：Eve 穿 Vindictus Fiona（Nexus 1145）的高清 .blend，「剑星游戏材质」插件 22 个材质全部换得上；mod 高清脚本加三条规则（参数名不分大小写、法线贴图方向自动判断、借来的皮肤遮罩对不上 UV 时用平均值）

**新增 / 修复**

- `scripts/stellarblade/hq_mod_outfits.py`：
  - 加了 `Mod_VindictusFiona`：mod 挂载在 `test/Content`，网格 `CH_P_EVE_09`，只读 `test/Content/*.uasset`。
    衣服继承 Eve 服装 16 / 21 的材质，皮肤继承 `MI_P_EVE_09_Skin`。
  - **参数名不分大小写**：合并实例时按 UE 的 FName 规则处理。鞋子 `shoes` 的 `BaseColor` 盖过父实例的 `Basecolor`；
    之前拿到的是父实例里 Eve 衬衫的贴图。
  - **法线贴图方向**：新增 `normal_convention()`，按梯度场旋度判断绿通道方向，结果写进 `normals.json`。
    明显是 OpenGL 的（旋度比 DirectX 小 1.4 倍以上），`--post` 里按 OpenGL 读（`flip_green()`）。
    mod 的连衣裙 `PCF_005_Onepiece_N` 被反了绿通道；Defying Fate 原版和这套衣服另外三张都是 DirectX，所以游戏里裙子的凹凸是上下颠倒的。
  - **皮肤**：
    - 衣服自己的贴图里没有父实例的 `ORSS Mask` 时，那张遮罩是给别的身体 UV 画的（Fiona 借的是 Eve 身体的 `CH_P_EVE_BB_V01_ORSS`）。
      新增 `orss_mean()`：导出这张图，取 UV 岛内的平均值，换算成常数（粗糙度 0.473、高光 0.508）。
    - 母材质不透明的皮肤，存档接了底色透明通道的，断开并改成不透明。
  - `cue4parse()` 可以导 PNG。
- `scripts/stellarblade/hq_materials.py`：`describe()` 查贴图参数不分大小写。

**用户如何操作**

- Blender 里用 mmd_tools 导入 `E:\game_export\StellarBlade\Fiona\pmx\Mod_VindictusFiona\Eve_Mod_VindictusFiona.pmx`，
  在侧栏 MMD 页点「换上游戏原始材质」，22 个材质全部换上。
- 插件每次换材质时都会重扫存档，新的高清 .blend 能自动找到，不用重启、不用重新扫描。
- 重做：`python scripts/stellarblade/hq_mod_outfits.py --only Mod_VindictusFiona`（mod 要装在游戏的 `~mods` 里）。

**实现原理与兼容性**

- mod 的贴图本来就是原尺寸：和 Defying Fate 的 PCF_005 逐像素比过，衣服、身体 4096，脸 2048。
  缺的是材质：存档 .blend 只接了颜色，PMX 只能存颜色。
- mod 把借来的发光贴图和遮罩贴图都换成了纯黑（256²）：游戏里不发光，布纹、丝绸层都关着。高清版同样不接。
- 连衣裙法线按正确方向读，这一处和游戏不同，`README.txt` 里写明了。
- 原版 .blend、PMX 都没动，PMX 不用重导。
- 插件给每个 PMX 挑同名材质最多的高清 .blend。Fiona 的 PMX 22 个材质都在自己的高清版里；其他 Eve 的 PMX 和它只共用头部 13 个，打平时按文件夹顺序 Eve 在前，照旧用自己的。

**已执行的验证**

- 插件实测（真实的插件按钮）：
  - 22/22 换上，贴图不缺，没有留下库条目。
  - 游戏材质和 MMD 两种状态再导出，PMX 逐字节一致。
  - 「去掉游戏材质」后插件节点清零。
- 对比图 `Fiona\pmx\Mod_VindictusFiona\插件效果_游戏材质对比.jpg`：全身、胸、腿、脸，MMD 着色对游戏材质，浅灰环境光。
  裙子是白缎面加蕾丝暗纹，和 Defying Fate 原版的预览一致。
- 法线方向：9 张里 8 张判为 DirectX（旋度比 1.9–3.2），连衣裙判为 OpenGL（1.8）。
  对照组：剑星自己的 `Tex_P_EVE_Head_N`、Defying Fate 原版 PCF_005 四张，都是 DirectX。
- 旧的几套离线复查（不重建）：
  - Reika A / B：合并后的实例逐个相同，`describe()` 贴图相同，法线都是 DirectX。
  - 裸体：`custombody_N` 两个方向只差 4%，不翻转。
  - Reika B、裸体的皮肤本来就不透明、没接透明通道，新规则不改它们。

## 2026-11-14 — PMX 的 MMD 材质（第一步）和 ray-mmd 高清材质（第二步）：`scripts/pmx_tools/hq_materials/`，15 个游戏各一个样品

pmx-todo 第 2 项「MMD 里的材质」，用户选「两步都做」。做法、换算和坑见 `docs/pmx-hq-materials.md`。

**新增**

- `make_hq_materials.py <PMX 或文件夹>`：
  - 第一步，写 `<名字>_材质.pmx`（原文件不动）。按材质是什么（皮肤、头发、眼睛、睫毛、嘴、布、半金属、金属、
    乳胶 / 皮革 / 塑料、玻璃、发光件）配生成的 toon 渐变、sphere、高光和描边；
  - 第二步，写 ray-mmd 版到 `E:\game_export\_raymmd\<游戏>\<模型>\`：`model.pmx` 和贴图都是硬链接，
    每个材质一个 ray-mmd `.fx`，再加 MME 的 `scene.emm`。
  - 类别先按名字（英 / 中 / 日关键词），再用游戏贴图在这个材质自己的 UV 里量出来的金属度 / 粗糙度 / 自发光面积。
    贴图算强证据，节点树里的常数算弱证据。
- `extract_pbr_blender.py`：在 PMX 的源 .blend 里读每个材质的 Principled BSDF。源 .blend 是导出脚本留下的
  `*_converted.blend`，或 ROE 归档里的高清 .blend。能直接用的贴图（含单通道、1 − x、反绿通道的法线）直接引用，
  其余用 Cycles 烘焙。
- `mmd_drive.py`：用窗口消息驱动 MMD 本体。可以出对比图（原 / 第一步 / ray-mmd 三栏），在一个 MMD 里连续给多个
  模型存 `scene.pmm`；会读回 MME 的 MaterialMap 分页，核对有几个材质真的用上了我们的 .fx。
- 这台电脑的 MMD（`E:\tools\MikuMikuDanceE_v932x64`）装了 MME 0.37 x64（BowlRoll，SHA-1 和页面公布的一致）
  和 ray-mmd 1.5.2（GitHub tag）。

**用户怎么用**：普通 MMD 直接载入 `_材质.pmx`；ray-mmd 打开该模型 ray-mmd 文件夹里的 `scene.pmm`。
也可以自己载入 ray.x、天空盒、`model.pmx`，再在 MME 的 Effect Mapping 窗口 File → Open 选 `scene.emm`。
样品页：`scripts/pmx_tools/hq_materials/html/MMD材质样品.html`。

**踩过的坑**

- MME 只读模型同名 `.emd` 的 `[Effect]`（Main 分页）。`[MaterialMap]`、`[Effect@MaterialMap]` 都报错，
  所以按材质分配只能用 `.emm`。格式照 MME 自己存的文件：`[Effect@MaterialMap]`、`Owner = Acs1`、`Pmd3[n]`，
  必须有 `[Effect]` 段。
- MME 按日文编码处理路径：中文文件夹里的模型在它那里是乱码，.emm 对不上；.emd 根本找不到，而且不报错。
  所以 ray-mmd 版放在纯英文路径。
- 普通 MMD 会把加算 sphere 的 alpha 带进材质：有镂空的贴图透明处变灰斑，alpha 0 的 sphere 让整个材质消失。
  ELDEN RING 战斗服的外层（贴图不透明）也出现了灰斑。所以有镂空的材质不加 sphere，金属类默认不加 sphere。
- ray-mmd 的粗糙度换算：smoothness = 1 − roughness（`SMOOTHNESS_MAP_TYPE 2`）。法线图和 Blender 一样是 OpenGL 方向。

**验证**：15 个游戏各一个样品都在 MMD 9.32 本体里渲染了三栏对比（ROE、ELDEN RING、只狼、星刃、HS2、FF7 重制版 / 重生、
CCFF7R、Vindictus DF / NA、对魔忍 Squad / Collection / Action、永劫无间、TFD）。第二步每个样品的材质全部用上了游戏贴图，
共 186 个材质，MME 零编译错误。15 个 `scene.pmm` 在一个 MMD 会话里存好；在新开的 MMD 里打开 ELDEN RING 那个，18/18 个材质自动生效。
已知要调的：CCFF7R Aerith 的裙子和身体同一张贴图，被名字判成皮肤；TFD 脸的红晕被皮肤 toon 放大。
AION2 和「18」系列的文件归另一个窗口管，没碰。

---

## 2026-11-14 — GANTZ：ELDEN RING / 只狼 / 星刃 / HS2 的 GANTZ mod 全部转成 Blender + XPS + PMX；跨游戏合集 `E:\game_export\_GANTZ合集` 和注明出处的画廊

**新增**

- `scripts/eldenring` 认只狼了（同一家的格式；`D:\sekiro_exports`，归档成 `E:\game_export\Sekiro`），还加了：
  - 直接吃 `.rar` / `.7z`（7-Zip 解一次放 `work\_extracted\`）；旧式文件名 `<名>-<编号>-<版本>-<时间>.rar` 也认得 mod 编号；
  - `--set 标签=部件`：一个压缩包里几套衣服各出一个模型（Tifa Gantz：每种颜色三套，每套一个盔甲编号）；`--only-set`、`--label`、预设里的 `file_labels`（Black → 黑）；
  - `--from-step xps|pmx`：不重新解包，只重做后面几步；`--skip-done` 续跑批量。
- 新 `scripts/stellarblade/swap_mod_mesh.py`：只换一套原版衣服网格的 mod，把它的网格按骨骼对齐换进已归档的同款成品，mod 没带的材质槽沿用游戏原版。
  `export_pmx_blender.py` 加 `--bust-spring` / `--bust-limits`；`preview_pmx_blender.py` 加 `--dance-views front,side,back`。
- 新 `scripts/honeyselect2/coordinate_export.py`：服装卡 + zipmod 穿到角色卡上（zipmod 的 abdata 排在游戏前面查找，列表 CSV 并进物件列表，按类别对上 sideloader 的 ID）。
- 新 `scripts/archive/make_collection.py` + `collections/gantz.json`：按 JSON 清单把各游戏归档里的成品硬链接到一个主题目录，配本地画廊 `index.html` 和 `说明.md`；
  归档工具登记了 Sekiro（`fromsoft_collector`，和 ELDEN RING 共用）。合集现在 13 个来源、58 个造型；
  预览是正面 / 侧面 / 背面一长条的，清单里写 `"thumb_panels": 3`，缩略图只取正面。

**转出来的（都在 `E:\game_export\_GANTZ合集\`，按来源分目录）**

- ELDEN RING #4684 Tifa Gantz 9 个、#1196 DOA Naotora Gantz 1 个；只狼 #1838 Tifa Gantz 9 个（都带楔丸）；
- 星刃 Gantz Sling suit（Patreon m.tsqn）3 套 + 「更多摇晃」PMX；HS2 GGAdams Gantz Suit（Patreon）Full / Swim，穿在 Saki Kusano 身上；
- 合集里另有以前做的 FF7 重制版 #967 / #1707、FF7 重生 #817 / #1613、星刃 #3561、ELDEN RING #11065，和「18」系列 MMD 包。

**修复（ELDEN RING / 只狼工具，影响以后所有 mod）**

- 拿原版盔甲文件当模板的 mod：原版网格的三角面全收成一点，现在不要；含退化 / 重复三角面的网格会让 Blender 设自定义法线时崩溃，现在先去掉这些面。
- 断开的骨架（父骨缺失，局部变换被当成世界变换，差一米多）按顶端骨在完整骨架里的位置接回；骨架从保留网格最多的部件取；
  在别的骨架上做的部件（只狼 Tifa 的后发做在 NPC 骨架上，脖子差 25 cm）按游戏的方式做一次线性混合蒙皮挪回；
  文件里横着的 `Hair\d+` 头发（游戏靠物理吊下来）转成自然下垂。
- 贴图：同一用途列了几张时取 mod 里有的那张；任何在法线槽的图都生成 Blender / XPS 用的法线；`_n` 以外的普通法线图不再把蓝通道当光滑度；
  金属度取金属度槽那张图的红通道（Tifa Gantz 叫 `_s`）；有自发光贴图就用它；Pillow 打不开的 DDS（BC1_UNORM_SRGB）用 texconv 解。
- PMX：中文材质名的头发 / 眼睛也认；两边胸部挂在一根物理代理骨上的（`[cloth]BD_M_2140_Board_001`、`BD_M_[Bone]RopeA_02`）按左右分给左胸 / 右胸，各一个物理球；
  挂在布料代理骨或 `Hair\d+` 骨链上的长发也生成物理链。

**修复（HS2）**：衣服 `CmpClothes` 里当前穿着状态的那组对象，游戏会打开，有的 mod 在预制体里存成未激活；原来照预制体算，gyobobo 的 Gantz 全身内衬整件丢了。

**验证**：19 个 ELDEN RING / 只狼模型逐个看了正面 / 侧面 / 背面预览和 PMX 回读（静止 60 帧链根最多漂 0.9 cm、跳舞帧前后两面）；Tifa 9 + 9 个都有
7 束头发物理链、左右胸物理、眼睛骨骼，PMX 66–75 个刚体；Naotora 只有身体碰撞体（没有眼球网格和胸骨）。星刃三套骨骼对齐残差 0.002 cm，PMX 56 个刚体、
回读跳舞正常；HS2 两套对照 zipmod 作者的预览图。

**另外（HS2）**：新 `hs1_outfit_export.py` 把 Honey Select 一代的衣服按骨骼名重新绑到 HS2 角色上（一代单位是米，×10；Unity 5.3 的组件列表、
材质属性名两处老格式），`mask_covered_body.py` 删掉被衣服盖住的身体面；hankokoli 的 gantz suit 做了全身连体衣一套（穿在 Saki Kusano 身上）。
开胸 / 比基尼 / 长袜几种穿法没做，见 `docs/gantz-mods-todo.md`。

---

## 2026-11-14 — Rise of Eros：11-13 更新的新模型（i05 Sera 5 + 觉醒配色 i05_outfit1、f13 Rana 13）和两套服装（f01 鬼族、e01 乳胶 v2）高清导出；按名字一条命令导出新模型（`export_new.py`）；补全身体能跟随模型自己的身形和皮肤（`complete_nude` 的 `follow_skin` / `transfer_skin`）

**新增**

- 11-13 的 Steam 更新（安装目录 1,122 个文件 4.6 GB）普查：`extract_character.ps1 -List` 143 个编号（10-17 时 141），
  `export_suits.py --list` 69 套（68）。真正新的模型：
  - **i05** Sera 5「Immortal Spectre」（木乃伊绷带）和它的觉醒配色 **i05_outfit1**（黑绷带、红白头发，网格用 i05 的）；
  - **f13** Rana 13「Ghostly Enchantress」（羊角、眼镜、毛衣；f 家族在游戏里的英文名是 Alana），以前只是 45 KB 的空包；
  - 套装 f01:oni（鬼族）和 e01:latex 的 v2 紧身衣（黑色网格纹），用户要了，用新脚本导出（见下）。
  - c11 只有一个雕像姿势、Inase 13 只有技能配置；新敌人宝箱怪 mimic、床单幽灵 pornoghost 是怪物。
  - a03 / b01 / b14 / c01 / d01 / f01 / k04 / e11 的网格包被重新打包：每个网格的顶点数、尺寸和 E 盘归档一样；e11、
    c09_outfit1 的贴图和 10-17 的高清缓存逐像素相同；e01 sm、m01 swim 的零件也一样。不用重导。
- 三个模型照 10-17 的做法导出：主模型高清 .blend / PMX（+ 胸部 B 版）/ XPS，`_nude` / `_full` 各一份，归档到
  `E:\game_export\RiseOfEros\{Sera,Rana}\{blend,xps,pmx}\`，画廊加卡片。
- **补全身体跟随模型自己的身形和皮肤**（`complete_nude_body_blender.py`）：i05 的脸和骨架是 i01 的，身体不是（胸大，
  最多偏出 6.5 cm；胯、腿宽 1–3 cm）。原来补全照搬 `pc_i01_nk_bs` 的身体：`_nude` 是小胸，`_full` 的胸前绷带悬空。
  - `follow_skin`：裸模身体先贴到模型的皮肤上：沿法线找、按身体分区排除别处；衣服底下插值；放松几轮再贴回；
    附近没皮肤的贴到衣服里面；沿表面摊匀；抹平折叠。手、脚、头、脖子不动。
  - `transfer_skin`：身体材质的每张图（.blend 颜色 / MGAC / 法线，XPS diffuse / specular / bump，PMX diffuse）按位置
    从模型的皮肤取：纹身、乳晕都是她自己的。衣服盖着的地方、成片的布色（彩度低的白 / 灰 / 黑，或很暗；i05 的皮肤图上到处画着绷带，i05_outfit1 的是黑的）用裸模的，纹身、缝线这种细线留着；
    AO 一律用裸模的；跟随时挪得远的地方用周围的皮肤颜色，不用被拉开的裸模乳晕。
  - 只在需要时做：模型皮肤（手脚头颈除外）有 5% 以上离裸模超过 1 cm。i05 是 22.7%。

- **`scripts/riseoferos/export_new.py`**（用户：「写个脚本，下次有新模型，能指定名字就导出高清」）：把 10-17 和这次在
  临时目录里手动跑的一串收进一条命令：
  1. 提取；
  2. 高清导出；
  3. PMX 补表情、胸部；
  4. 准备家族裸模；
  5. `_nude` / `_full`；
  6. 它们的表情、胸部，带衣服版的身体跟着罩杯动；
  7. 只归档这几个、只加它们的画廊卡片，检查链接。

  用法：
  - `--list` 列出游戏里有、E 盘没有的模型、outfit 和套装；
  - 名字可以是编号（`i05`）、outfit（`i05_outfit1`）、套装（`f01:oni`），也可以是家族名 + 编号（`"Sera 5"`、
    `"Alana 13"`）；
  - 另有 `--detach`（单独的进程，打印日志路径）、`--from <步骤>`（中途停了接着做）、`--no-nude`、`--no-archive`、
    `--dry-run`。
- **变体套装**：`suit_overrides.json` 里写 `"from"`，同一套衣服的另一版就是一套新的。`e01:latex_v2` = latex 套装换上
  11-13 更新的 v2 紧身衣；原来的 `e01:latex` 排除 v2，样子不变。套装的贴图包现在连 `_update_N` 一起读（v2 的贴图只在
  `chara_tex_components_pc_e01_suit_latex_update_1.ab` 里）。

**用户操作**

```powershell
cd scripts\riseoferos
python export_new.py --list                      # 新出了什么
python export_new.py i05 "Alana 13" f01:oni      # 按编号 / 名字 / 套装，一条命令导出高清并归档
python complete_nude.py i05                      # 只做补全，默认 --follow auto
python complete_nude.py a02 --follow no          # 补全照旧做法
```

**原理与兼容性**

- 做法、参数和走过的弯路（只沿法线投射会皱、按距离反查把胸的下半排除掉、平滑太重胸缩小、贴到洞边胸被压平、
  不摊匀乳下鼓一圈、AO 带着绷带阴影）都写在 `docs/roe-complete-nude.md` 第 20 节。
- `follow_skin` 在颜色检查之前跑，裸体版、带衣服版的身体一样；贴图分版本写到 `<高清材质缓存>\skin\<模型>_<版本>\`，
  文件名和裸模的一样，身体换成材质副本。跟随过的身体不再做 17.11 的脖子调色。
- 以前补过的模型重跑时，皮肤离裸模远的（a02、k04、d07 的皮肤槽里有 6–27% 超过 1 cm）也可能走这条路；E 盘上的文件
  不会自己变。不想要加 `--follow no`。
- i01 的高清裸模只放在 D 盘工作目录里给 i05 用，没有归档：h / i 家族在 E 盘上的非高清文件照用户 10-02 的意思不动。

**验证**

- 归档：先 5 个（i05、i05_outfit1、f13 主模型，f13 的 `_nude` / `_full`）206 个文件，自检 15/15；画廊 2,204 个链接
  全部存在。
- i05：对上 8,338 个顶点、位移 p95 24 mm、最大 65 mm；身体 19,857 个顶点里 17,725 个落在她原来的皮肤上
  （照搬时 14,573）；贴图 4096，自己的皮肤约 55%，布的颜色约 37%，衣服盖着 8%；i05_outfit1 一样（55% / 38%）。
- 近看（正面 / 3/4 / 侧面，贴图和纯色）、线框对比原模型；还剩乳下折痕近看有点皱、绷带底下的颜色没有纹理（第 20.3 节）。
- `export_new.py` 第一次实测就是这两套服装（`python export_new.py f01:oni e01:latex_v2 --detach`）：
  - 先提取底模（f01 约 11 分钟）；
  - 每套导出高清 .blend / PMX（58 个表情、胸部 B 版）/ XPS，然后归档，自检各 3/3；
  - 画廊 2,230 个链接全部存在；
  - 之后 `--list`：模型 0 / 137、套装 0 / 70 没进 E 盘。
- 名字解析和步骤用 `--dry-run` 核对过：`"Sera 5"` → i05 + i05_outfit1，`"alana 13"` → f13。
- 鬼族套装刘海里的一缕橙红是游戏的设计：家族发色贴图 × 底色 (1, 0.2, 0)。
- **画廊**（用户：「补到 scripts/riseoferos 的画廊里」）：
  - 新卡片已在页面上；
  - 附录「导出脚本用法」最前面加了「游戏更新后：一条命令导出新模型 · export_new.py」（命令、名字的写法、七个步骤、
    选项），「补全身体」一节加了身形跟随的说明；
  - 页面用 `make_gallery.py --relayout` 按现有卡片重排（不需要 D 盘）：360 张卡片、2,230 个链接全部存在，附录用
    headless Edge 截图看过。
- 之后 `D:\roe_exports` 按用户的意思删掉（7.77 GB）。没归档的 75 个运行日志 / 清单先复制到
  `E:\game_export\RiseOfEros\_meta\roe_exports_leftovers_20261114\`；下次 `export_new.py` 会重建这个目录。

## 2026-11-14 — 花木兰·水晶猎龙者 v10：两个 Nexus mod 的零件拼进木兰（黑底橙晶）；mod 转换器的骨架修正；换装插件 0.4.1

**新增**

- v10 = v9 + 怪物猎人世界 Velkhana（Nexus #3318）的水晶头冠、护臂、大腿甲、护腿 / 靴、领口 + 上古卷轴 SE COCO Mulan（#89916）的带角肩甲，
  全部改成游戏里的黑底橙晶（`scripts/pmx_tools/mulan_dragon_hunter/v2/recolor10.py`：深蓝 V 纹 → 橙色火焰或橙线，冰晶 → 橙晶渐变，白甲 → 黑紫甲 + 细橙边）。
  成品 `E:\game_export\RiseOfEros\_混搭\仿制_王者荣耀_花木兰_水晶猎龙者\花木兰_水晶猎龙者_仿制v10.pmx` + `textures_v10\` + `v10_preview*.png`
  + `参考对比_v10.jpg` + 手势舞 mp4。做法：两个 mod 先整套「按体形贴合」搬到 a08 的完整裸体，挑零件后用换装插件
  `--no-fit --no-rotation --no-follow-body --min-gap 0` 原样移植进 v9（同一副骨架 = 恒等变换）。
  新脚本 `recolor10.py`、`cut_bone.py`（按挂的骨删面：头冠两侧的长耳坠）、`mat_flags.py`、`mat_shots.py`（一次导入渲多组特写，可隐藏材质比方案）、
  `probe_mats.py`、`probe_weights.py`。

**修正**

- `scripts/pmx_tools/mod_import/mod3_to_pmx.py`：MHW 骨盆根骨（function 13）原来叫センター、腰甲权重挂在它上面——别的模型的センター不在骨盆
  （a08 在 43 cm），按骨名搬过去腰甲掉到小腿；脊椎 / 头错一节，胸甲、头冠低 5–27 cm。改成标准 MMD 树（全ての親在地面、新センター无权重、
  13 → 下半身、1 → 上半身、2 → 上半身2、3 → 首、4 → 頭，关节上的辅助骨把权重交给关节的骨）。
- `nif_to_pmx.py`：Skyrim 的辅助骨原来全挂センター，改成编号链的上一节或最近的标准骨段；没蒙皮的形状节点不再建骨。
- 两个转换器的骨都没有尾端，换装插件比不了方向，T 字姿势衣服的手臂零件只被逐段平移：`mod_import/pmxlib.connect_tails()` 补上。
  归档的 Velkhana / COCO Mulan 的 PMX 和高清 .blend 用修好的转换器重新生成。
- 换装插件 0.4.1（`scripts/blender_addons/pmx_outfit_transfer/core.py`）：扭转骨按它在臂段上的比例对位（Skyrim 的上臂扭转骨在肩关节、
  ROE 的在上臂 80 %，COCO 的肩甲被拉到肘部）；不带物理的衣服骨不再按位置吸附到目标的物理骨；挂在「頭」这类标准骨上的衣服不再把供体头发的
  物理链复制一份。回归：ROE g05 → a08 full 默认设置，0.4 和 0.4.1 的输出顶点 / 面 / 骨 / 刚体 / 关节 / 表情数都相同，165 个顶点（g05 的披帛）挪了不到 1.3 mm，刚体不到 0.24 mm。

## 2026-11-01 — Nexus mod 转 PMX / 高清材质 .blend：怪物猎人世界 .mod3/.tex（Velkhana）和上古卷轴 SE .nif（COCO Mulan），工具 `scripts/pmx_tools/mod_import/`

**新增**

- 用户下了两个 mod（E:\Downloads）要「转成高清材质的 blender，然后衣服加入到木兰的改造中」。`scripts/pmx_tools/mod_import/`：
  `mhw_tex2dds.py`（MHW .tex → DDS → PNG，头格式和格式号见 README）、`mod3_to_pmx.py`（在 Blender 的 Python 里跑，用 Mod3-MHW-Importer 的
  解析器读 mod3/mrl3，按 bone function 起 MMD 骨名、按肩 / 脚踝高度缩放、Z 取反、面按法线重定绕向）、`nif_to_pmx.py`（PyNifly 的 pyn 库在普通
  Python 里读 Skyrim NIF，NPC 骨名 → MMD 名、按髋 / 脚踝缩放）、`pmx_to_hq_blend.py`（mmd_tools 导入 + Principled：NM / RMT / EM、_n / _m，打包、预览）。
- 归档：`E:\game_export\MonsterHunterWorld\Velkhana_SkimpyER\{pmx,blend}\…`、`E:\game_export\SkyrimSE\COCO_Mulan\{pmx,blend}\…`（各带 preview.png）。
- 木兰改造（v10）：Velkhana 整套试搬到 a08 上（scratch build10\v4_velk.pmx），贴合只对了一半（胸甲、腰裙没贴上），下次按件 `--no-fit` 搬再改色；
  COCO Mulan 的金属肩甲 / 领、裙还没搬。

**坑**

- GitHub release zip 用 curl 三次都截断（7z 打不开、zipfile 只能列目录）：换 ghproxy 镜像，下完 `zipfile.testzip()`。
- Blender 自带 Python 没 PIL、PyPI mathutils 在 3.13 装不上：MHW 解析在 Blender 里跑，贴图转换在外面跑。
- mmd_tools 导入 PMX 后场景输出格式是动画格式，渲染单帧前要设回 PNG。

## 2026-11-01 — ELDEN RING 角色 mod → 高清材质 Blender / XPS / PMX（`scripts/eldenring/`，一条命令）；第一个：Nexus 11065「Reika Hardsuit - Gantz」（GANTZ 玲花，带外骨骼 / 不带外骨骼两版）

**新增**

- `scripts/eldenring/`：读 FromSoftware 格式（`fromsoft.py`：DCX DFLT / KRAK、BND4、TPF、FLVER2、MATBIN，纯 Python + numpy），
  `unpack_mod.py` → `build_blend.py` → `export_xps_blender.py` / `export_pmx_blender.py`，`export_mod.py` 串成一条命令并回读预览（跳舞、眼睛转动）。
  本机不用装 Elden Ring；Oodle 用 CUE4Parse 的 DLL，BC6H 用 DirectXTex `texconv`（下载到 `E:\tools\directxtex\`）。
- 第一个 mod：`E:\game_export\EldenRing\Reika\`：`blend\mod11065_Reika_Hardsuit\`（24 个网格、74 根骨、4K 贴图），
  `xps\`、`pmx\` 各两版：完整版，和 `_无外骨骼`（不要巨型机械手臂、管子、刀，只有战斗服的玲花）。
  PMX：186 根骨、34 个刚体（身体碰撞体 + 胸部 + 胸前长发 7 束 16 节）、眼睛骨骼 + 両目。
- `scripts/archive/games.py` 登记 `eldenring`（`D:\eldenring_exports` → `E:\game_export\EldenRing`）。

**踩过的坑（脚本里都处理了，细节见 `scripts/eldenring/README.md`）**

- 左手系 Y 向上 → Blender 是镜像：三角形绕向翻转（拿顶点法线核对）；BND4 格式字节高位在前；FLVER 里 Spine / Pelvis 都是根骨；mod 权重和 0.5–1.9，逐顶点归一。
- BC6H 颜色贴图游戏当线性颜色用（按 sRGB 读皮肤偏红偏暗）；Pillow 会把 BC6H 截到 8 位，改用 texconv 解成浮点；BC6H 法线贴图是带符号的。
- 法线贴图是 DirectX 方向，**蓝通道是光滑度不是 Z**：派生 OpenGL 法线（Blender）、DirectX 法线（XPS）、粗糙度 = 1 - 蓝。
- 头发贴图几乎是黑的，游戏的毛发着色器把它染成铜橘色：按作者展示动图量出的颜色 `#a95e37` 重新上色（`--tint`）；外骨骼的蓝灯发光也是着色器做的，从贴图的青蓝色区域做自发光。
- 胸前的长发：`scripts/aion2/hair_chains.py` 只处理垂在背后的头发，生成时把骨架临时转 180°（并放大 100 倍，它按厘米算）。
- 武器没有游戏的握持数据：刀身沿小指根 → 食指根，刀柄在掌心。

## 2026-11-01 — 仿王者荣耀 花木兰·水晶猎龙者：用手头零件拼的 PMX（v1：Inase 盔甲 + 翼冠、Eve 高马尾、a08 大剑斜背、贴图改色；v2：Vindictus 四套零件补上护胸 / 龙爪 / 鳞甲短裤 / 肩甲，程序生成水晶和水晶剑刃）；配方脚本 `scripts/pmx_tools/mulan_dragon_hunter/`

**新增**

- 用户要一个王者荣耀花木兰·水晶猎龙者的模型。网上没有它的 PMX（模之屋上花木兰只有剑舞者一款，见配方 README 末尾的接口笔记），
  按用户的话「盔甲可以用 Inase 的，头也可以用 Inase 的」拼了一个：
  `E:\game_export\RiseOfEros\_混搭\仿制_王者荣耀_花木兰_水晶猎龙者\花木兰_水晶猎龙者_仿制v1.pmx`。
  - 身体、脸、盔甲、翼冠（当龙角头冠）、裙子物理：Inase `pc_a08_outfit1_hd_裙子碰撞修正`；
  - 高马尾：星刃 Eve 的两个头发材质，带 37 节头发物理，换装插件按骨骼搬过来；
  - 大剑：Inase a08 的插地大剑取一把，斜背在背上（`place_sword.py`，骨骼挂到 上半身2）；
  - 改色（`recolor.py`）：头发黑 → 铂金，盔甲金边 → 橙色水晶色、深色布 → 黑紫、灰板甲 → 深紫，大剑 → 黑紫 + 橙，眼睛 → 粉紫；
  - `assemble.py`：改过色的贴图顶替原名写进成品，PMX 贴图路径不变。
  - 附 `参考对比.jpg`（原画 | 正面 | 侧面 | 背面 | 头部）、预览图、手势舞视频；`_混搭\说明.md` 第 0i 节。
- `scripts/pmx_tools/mulan_dragon_hunter/README.md`：整条配方的命令、改色规则、踩过的坑、和原画的差距。

- **v2（同日下午，用户看过 v1 后「123456都继续改」）**：`花木兰_水晶猎龙者_仿制v2.pmx`（同文件夹，贴图 `textures_v2\`）。
  - 底座改成 a08 的裸体版 `pc_a08_hd_nude_bustB`（outfit1 的皮肤贴图上画着链子和黑手套，露腰穿帮），翼冠 / 耳饰从 outfit1 按骨骼拆出来搬回去；
  - 护胸：Vindictus Sanyaa（Dark Knight）黑马甲，`cut_collar.py` 切掉蓝披肩领（离皮肤 > 2 cm 的高处面 + 贴图是蓝色的面）；马甲是镂空网格，
    `under_plate.py` 从皮肤复制覆盖范围内的面、外推 4 mm 做黑底板（皮肤权重，随胸部物理）；
  - 龙爪：右手 Vindictus Miul（Devil Hunter）`hand_metal`，左手 Bel（White Shark）刺护腕；裙 / 腿：Bel 刺甲短裤、靴、膝甲；
    肩甲：Miri（Dragon Rises）`upper_metal` 按骨骼拆开只取肩臂 6 块。四个供体都走换装插件默认贴合（`--donor-body miri_skin_body01 --target-body pc_a01_nk_body`）；
  - 水晶：`add_crystals.py`，JSON 里每簇一个材质 + 大概位置，吸附到最近顶点、沿法线长六棱碎晶，BDEF1 到该顶点最重的骨骼，可镜像；
    长在肩甲（顶 / 外缘 / 后缘）、龙爪小臂和肘、护腕、胯、膝、头冠角、额前，胸口一颗粉晶；
  - 大剑：`crystal_blade.py` 把 a08 剑护手以外的旧刃（PCA 主轴上护手是刃侧最宽的一段）换成渐细的六角水晶刃 + 6 颗碎晶；
    `place_sword.py` 改成多个材质一起搬；
  - `recolor2.py`：头发更白的铂金，Miri 金色里最亮的 1/4 → 橙其余 → 黑紫，Bel 白 → 黑紫 / 藏青 → 紫 / 青 → 橙，Sanyaa 蓝花纹 → 暗紫、吊坠 → 粉；
  - `assemble2.py` 贴图路径存成相对 PMX 的 `textures\`；`参考对比_v2.jpg`、`v2_preview*.png`、v2 手势舞视频；说明.md 0i 加段；
    配方 `scripts/pmx_tools/mulan_dragon_hunter/v2/README.md`。
- **v3（同日傍晚，用户「左手也换成龙爪；短裤换成鳞甲裙；水晶做成原画那种不规则大块；龙头剑柄；肩甲的紫色深浅」）**：
  `花木兰_水晶猎龙者_仿制v3.pmx`（贴图 `textures_v3\`）。左手龙爪 = `mirror_material.py` 在供体上镜像 Miul 的 `hand_metal`
  （x 取反、绕向翻转、权重换到左右对应骨骼）后两只一起贴合；鳞甲裙 = Miri 连衣裙的裙摆（按骨骼拆开后散在 上半身 / 下半身 / 左足D 三块里，
  `cut_y.py` 各取 y ≤ 106 cm 的面），下面垫 Sanyaa 的黑短裤；水晶 = `add_crystals.py` 的 `"style": "chunk"`（不等边、鼓肚、错开双顶点的凿形尖，
  肩 11–19 cm）；龙头 = `crystal_blade.py --remove-guard` 删掉护手，`dragon_hilt.py` 在刃根放样一个低模龙头（头骨 / 上下颌 / 颊鳍 / 双角，
  眼 / 牙 / 刺是水晶），刃从嘴里出来；肩甲金色暗部 → 黑紫的明度 ×0.36 → ×0.26。`mat_views2.py` 加相机偏移看剑柄
  （`--cdepth`，不叫 `--cy`：Blender 的 Cycles 启动脚本也 argparse `--` 后面的参数，`--cy` 和 `--cycles-*` 撞成 ambiguous）。
- **v4（同日晚，用户「继续优化」）**：`花木兰_水晶猎龙者_仿制v4.pmx`（贴图 `textures_v4\`）。剑刃不再是一整块橙板：`crystal_blade.py` 给六角刃画
  专用贴图（两个宽面 = 发光橙色晶芯、两侧渐暗成晶边，四个斜面黑紫带橙纹），碎晶另成材质；龙头换成真雕刻的：Miri 肩甲顶上有个 4 cm 的龙首装饰，
  `uv_part.py` 按 UV 矩形把它的 922 个面从肩甲材质里抠出来（`--largest` 只留最大连通块），`place_prop.py` 放大 7 倍按「吻部 = 刃向、头顶 = 刃宽向」
  摆到刃根，贴图和肩甲同一张所以改色自动跟着；靴子换成 Vindictus（Defying Fate）Fiona PCF_067 的全板甲护胫 + 龙翼膝甲 + 尖头铁靴（供体没身体，
  `--donor-body-pmx` 指到 Fiona 的裸体 PMX 贴合）；`place_sword.py --centre-x -12` 整把剑右挪 12 cm 让龙头从马尾后露出来；Sanyaa 吊坠在脖子后面
  那截（像纹身）`cut_y.py --axis z` 切掉；头发再白一点。
- **v5（同日晚，用户「盔甲还是锐利一点，不要像石头」）**：`花木兰_水晶猎龙者_仿制v5.pmx`（贴图 `textures_v5\`）。像石头的原因：肩甲改色用阈值把
  带划痕的金鳞切成花斑状橙 / 紫，水晶又是鼓肚的不规则块。改法：`recolor2.metal_smooth` —— 底色暗紫金属、明度跟着模糊后的原亮度走（鳞片形体留下、花斑
  没了），只有高通超过阈值的鳞片边缘变成橙色亮线（Miri 肩甲 / 龙头、PCF_067 板甲靴都用它）；水晶改 `"style": "sharp"`（细长六棱柱，长 / 半径 ≈ 8，
  干净的六面尖，贴图加面间明暗差）；`sharpen_materials.py` 给盔甲 / 水晶材质开描边、提高光、加脚本生成的加算球面贴图（第一版太亮整套像塑料，
  改成只留一个小硬高光）。
- **v6（同日晚，用户「大小也看看，太大了」）**：`花木兰_水晶猎龙者_仿制v6.pmx`（贴图 `textures_v6\`）。水晶全部缩到 0.65 倍（肩上 8–14 cm、
  头冠角 9–14 cm、簇半径和埋深 0.8 倍，`crystals_orange6.json` / `crystals_pink6.json`），龙头 7 倍 → 5.5 倍（15 × 22 × 11 cm）。
- **v7（同日晚，用户给了游戏内 3D 展示视频 BV1iqKTepEDC：「3d效果是这样的，还原成这样的，和图片还是有差别的」）**：
  `花木兰_水晶猎龙者_仿制v7.pmx`（贴图 `textures_v7\`）。视频下载：yt-dlp 能解析但视频流在 upos-sz-mirrorcosov / akamai 两个 CDN 上都回 HTTP 567
  （B 站风控页），音频流能下；换成 `upos-sz-mirrorali.bilivideo.com` 同路径 + Referer 视频页 + Range 头，curl 拿到 206（`bili\`）。游戏里的 3D 和原画的差别：
  全身黑甲（手臂肩到手全包、腿到脚全板甲，只露腰）、肩甲是黑色尖刺款尖端带橙晶、胯部一圈黑板甲裙衬橙色火焰板片、领口橙晶、整体接近黑色。
  改法：手臂 = Miul `upper_metal` 尖刺臂甲（`mirror_material.py` 镜像到左臂）+ 双龙爪，去掉 Miri 金鳞肩甲（龙头仍从 Miri 肩甲抠）；腿 = PCF_067
  `4_Lower` 黑板甲裤和板甲靴一起贴合（Fiona 裸体 PMX 做供体身体），Sanyaa 短裤不要了；胸口粉晶换成三颗橙晶；水晶簇改吸附到 Miul 臂甲的刺尖
  （`crystals_orange7.json`）；Miri 裙摆压得更黑；`recolor2` 的金属底色更暗更灰（base_s 0.38，v 0.07–0.27）。交付里附 `参考_游戏内3D模型.jpg`（视频截帧）。
- **v8（同日晚，用户「要完全一样，继续改」）**：`花木兰_水晶猎龙者_仿制v8.pmx`（贴图 `textures_v8\`）。按游戏帧放大后的细节：
  胯部板甲裙 = `tassets.py` 程序生成的 8 片黑板片，每片内嵌橙→黄渐变的火焰形面板，沿腰线皮肤轮廓排一圈、向下外张 12°，前后片挂 下半身、侧片
  BDEF2 混到 左足D / 右足D（Miri 裙子不要了）；板甲裤 + 板甲靴改成 `--no-fit --min-gap 2` 搬（贴合的皮肤包裹会把膝甲的小片拉碎），a08 比 Fiona 腿粗、
  脚长会从甲里顶出来 → `hide_skin.py` 把皮肤材质 y < 99 cm（腿和脚）的面删掉，全身甲不需要腿；小腿加橙晶条（`crystals_orange8.json`，膝下两簇）；
  Eve 马尾 `cut_hair.py` 在 y 92 cm 附近按发丝错落（±8 cm）剪短到腰；Sanyaa 马甲的花纹改成橙色滚边。
- **v9（同日晚，用户「肩甲也改成黑底橙晶片的样子，继续」）**：`花木兰_水晶猎龙者_仿制v9.pmx`（贴图 `textures_v9\`）。`add_crystals.py` 新样式
  `"style": "plate"`：六棱柱截面压扁成 2.2 × 0.3 的扁晶片，宽面贴着甲面（薄轴 = 吸附点法线去掉生长方向分量，宽轴 = 两者叉积），尖端朝外上；
  Miul 黑臂甲上四排晶片（顶 4、中 4、下 3、后 2，`crystals_orange9.json`）叠成鳞状，头冠的角也改成 3 片晶翼。其余同 v8。

**用法**

- 配方 README 里 7 条命令，换零件、换配色改参数即可；三个脚本都是普通 Python。

**原理与兼容**

- 只用了现成工具（挑零件、换装插件）加两个小脚本，没有改插件。换装插件搬头发时要 `--no-fit --no-rotation --no-follow-body --min-gap 0`：
  身体贴合会把头发按体型差拉变形，朝向对齐会把刘海转到脑后。
- a08 的「武器」是两把 158 cm 的插地大剑，顶点集中在剑柄：摆放要用包围盒中点当转轴。
- **mmd_tools 保存 PMX 时用 `os.path.relpath(Texture.path, PMX 所在目录)` 写贴图路径：`Texture.path` 若本身是相对路径，relpath 按当前工作目录算，
  结果指到别的文件夹，整个模型洋红。要给 `Texture.path` 赋绝对路径再保存。**
- Sanyaa 马甲的镂空是网格的洞（贴图 alpha 全是 1），补 alpha 没用，要垫底板。

**验证**

- 三个视角和头部近景与原画并排看过：轮廓、发色、配色对得上；静止落体测试最大漂移 2.3 cm，没有超过 3 cm 的链；手势舞头发、裙子、大剑没有炸开。
- 和原画的差距写在 README 和 说明.md 里：链甲比基尼 vs 板甲护胸、没有龙爪手甲、长布裙 vs 鳞甲短裙、水晶只是颜色。
- v2：正 / 侧 / 背 / 头部和原画并排（参考对比_v2.jpg）；cloth_check_pmx 49 个动态刚体 0 个歪的盒子、0 个无布料关节；手势舞里头发、
  鳍、肩甲、龙爪、剑都跟着动没有炸开；preview 四图正常。

## 2026-10-31 — PMX Head Swap 0.3：脸只是一块面具的头（Genesis 8）也能换，高领身体的脖子不再穿模，骨骼表情修正；例子：星刃 Eve 的 Cooling Suit 换上 Tifa（FF7 AC 18）的头

**新增**

- 「源的脖子材质」（面板新字段；命令行 `--neck-from`；`core.cut_donor_neck`）：用于源的脸只是一块面具、脖子和后脑在身体材质里的模型
  （Genesis 8 / Daz 一类）。
  - 按目标脖子接缝的高度切：两人眼睛中心对齐，头保持目标的脖子长度。
  - 在这个材质上沿网格边切一圈，上半截成为 `<材质>_head`，当脸材质用。
  - 切口是一条绕脖子一圈、角度一直增加的网格边路径（DAG 最短路，离平面近的边便宜），焊接时目标接缝上的顶点一个不漏地切进去。
- 高领（自动，`core.collar_fit`）：目标的接缝藏在领子里时，新脖子不再从领子里穿出来。
  - 认领子：目标身体材质在接缝圈外 2.5 cm 以内、比接缝高出 0.5 cm 以上。
  - 领口上沿（再高 3 mm）以下，新脖子取目标原来那段脖子的形状：被去掉的、开口边沿着接缝的那个材质，
    每个顶点按角度和高度取它的半径和法线。
  - 上沿以上 2 cm 渐变回自己的形状。报告里多一项 `collar`。
- 头的碰撞体跟头走（自动）：源「頭」上的静态刚体替换目标的，位置随头摆放，碰撞组和遮罩照抄目标原来那个。
  Eve 的头部碰撞体是下巴处一个半径 6.1 cm 的球，Tifa 刘海的物理段在球外 7–8 cm，低头时刘海垂到眼睛上；
  换成 Tifa 的两个胶囊后刘海贴在额头上（头部近景同帧对比）。ROE 之间换头也换（a08 的头带 a08 的碰撞球）。
- 例子 `E:\game_export\RiseOfEros\_混搭\跨游戏换头_Eve_CoolingSuit换Tifa头\`：
  - 身体：星刃 Eve 的 Cooling Suit（`CH_P_EVE_Nikke_06`，高清材质版 PMX）；
  - 头：`E:\Downloads\tifa_good\Tifa Lockhart FFVII Advent Children 18-2` 的 Tifa（`V2 头发细分`），
    包括脸、眼睛、睫毛、眉毛、牙齿、口腔、头发（7×8 股的头发物理）和 19 个表情；
  - 附手势舞视频、脖子近景、全身、头部对照、表情图。

**修复**

- 骨骼表情：认骨骼表情的条件写成了 `location`（mmd_tools 里叫 `location_offset`）。骨骼表情原样照抄、骨号没换，
  会去动目标身上不相干的骨头。现在骨号按配对换，偏移随头的摆放一起转。ROE 的头只有顶点表情，以前没碰到。
- 被源的骨骼表情驱动的骨，不再按位置配给目标的旧头骨：Tifa 的 `Jaw Bone` 原来会成了 Eve 的 `Hair_Root`。
  源「頭」下面只有小权重的骨（眼皮辅助骨，权重 < 0.3）和表情用到的骨，也一起带过来。
- 「投影 + 切边」按顶点号找要切的三角形，UV 接缝上的双胞胎顶点找不到，目标顶点就切不进去。
  Tifa 脖子一圈 101 个位置里有 41 个是这样；0.2 的 Eve → a08 也漏了 1 个。现在按位置找。

**用法**

- 面板「换头」多了「源的脖子材质」：Genesis 8 一类填 `Body`，头部材质里不勾 `Body`。
- 接缝在衣服下面时，「肤色」选「不动」。领子不用管。
- 命令行和例子的完整参数见 `docs/pmx-head-swap-usage.md` 第八节。

**原理与兼容**

- 头的摆放、接缝焊接、过渡带都不变。新步骤只在填了「源的脖子材质」或认出领子时才走；ROE 的身体到接缝圈就停，认不出领子。
- 骨骼表情的修正只影响带骨骼表情的源。
- 插件 0.3.0。Blender 3.6 里的插件是目录联接到仓库的：重启 Blender，或在偏好设置里关掉再打开，就是新版。

**验证**

- 回归：g05 full 换 a08 头（10-24 的 ROE 例子）用 0.3 重做，和交付的 PMX 按段比对：顶点、面、材质、骨骼、表情、显示枠、关节全同，
  只有「頭」上的两个碰撞球换成了 a08 的（半径差 0.01–0.04 单位，位置差 1–2 mm）。
- Tifa → Eve 的接缝：两边 84 / 44 个顶点，43 个目标顶点全部切进，缝隙最大 0.0003 mm，没有折返。
- 领子：1378 个顶点贴合，最多挪 6.7 mm。射线检查领子正面先打到衣服，脖子在里面 1.5–2 mm。
- 插件命令行做的 PMX 和分步调试脚本做的逐字节相同。
- 表情：19 个用到的骨名和 Tifa 原版逐个一致。
- 胸部物理：Eve 的 左胸 / 右胸 刚体和关节按名字逐项比对没变（衣服物理也是），胸部近景视频和原版同帧一样。
- 渲染：
  - 脖子近景：Eve 原版和换头后各 6 个角度，正面放大对比修之前 / 修之后；
  - Tifa 原版下巴对照：下巴上两道浅线原版就有；
  - 表情图、视线（両目左右上下）、手势舞（头发物理正常）。
- 渲染的坑：`--factory-startup` 的 Blender 里，mmd_tools 找不到 MMD 的共用 toon，Tifa 的皮肤渲成洋红色（原版也一样）。
  渲染前要把 mmd_tools 偏好 `shared_toon_folder` 设成 `E:\tools\MikuMikuDanceE_v932x64\Data`，
  而且要设在脚本自己的 `read_factory_settings` 之后。MMD 里打开没有这个问题。

## 2026-10-31 — Vindictus 北美服：19 位女主角的高清版（AI 放大贴图）和对比画廊；7 个剧情 NPC / 女性 Boss；贴图 Alpha 修正（PMX 在 MMD 里脸发虚、Blender 里眼睛发黑 / 脸偏暗），19 个 PMX 重导；Eire 的标准表情

**新增**

- `export_model.py --upscale`：高清版 `<外观>_HD`（PMX 名字带「·高清」），原版不动。颜色贴图和服装 / 头发的染色遮罩用 4x-UltraSharp 放大 4 倍
  （最大 4096；`esrgan.py` 自带 ESRGAN 网络，PyTorch + CUDA，权重在仓库外 `E:\tools\upscale\models`），法线和各种遮罩保持游戏原尺寸，
  透明通道用 Lanczos 普通放大；放大结果按文件名缓存，叠了眉毛的脸按内容哈希缓存。19 位都导了（.blend / XPS / PMX）。
- `html/make_hd_gallery.py` → `html/hd.html`：每位女主角的原版和高清版同机位渲脸、眼睛、衣服、全身（`compare_views_blender.py`），
  页面上拖动分界线对比；`html/index.html` 链过去。
- 剧情 NPC 和女性 Boss：`looks.NPCS` + `export_model.py <键>` / `--npcs`，一个完整的游戏模型直接导出（`make_config_npc`、`looks.note_npc`）。
  7 个：Ceara、Eire、Iset（NPC 版）、Dwyn（露脸 / 戴头盔）、Lady、Iset（Boss 版）。Ceara 的发色用游戏的外观预设
  `csf/npc_ceara.csf`（`looks.csf_colours`）；Dwyn 露脸版的头盔是过场里拿在手上的道具，挂在 `bone_helmet` 上飘在头旁边，默认隐藏（`hide`）。
- Eire 的脸是 HL2 式的面部动作单元（`lid_droop`、`mouth_drop`、`corner_puller` ……），没有 `blink` 这类整脸表情：
  `export_pmx_blender.FACS_MORPHS` 给她做出 13 个 MMD 标准表情（单眼眨眼只取一侧，じと目 = 闭眼 × 0.5），原始 15 个仍在「その他」。
- `outfit_names.py`：451 套女性服装的中文名。

**修复**

- 贴图 Alpha：Source 把高光 / 次表面遮罩放在贴图的 Alpha 里（脸上平均 0.7–0.9，Iset 的身体约 0.05），只有透明材质的 Alpha 才是透明度。
  - PMX：MMD 把贴图 Alpha 乘进材质，脸发虚、Iset 身体几乎看不见、Dwyn 的眼睛消失。现在只被不透明材质用到的贴图导出后 Alpha 填成 1
    （`fill_mask_alpha`，颜色逐像素不变，报告 `opaque_textures`）。19 位女主角的 PMX 已重导（只动 PMX；PMX 文件夹里的预览图保留）。
  - Blender：Straight 模式下 EEVEE 把颜色贴图的 Alpha 乘进颜色，Dwyn 的眼睛全黑，女主角脸上眼周、唇线、鼻孔偏暗。
    `build_blend.py` 把不透明材质用的贴图设成 Channel Packed。法线等非颜色数据不受影响（实测改不改逐像素相同）。
- NPC 的「贴图齐全」改按网格实际画出的材质算：MDL 的贴图表里还有眼球的虹膜材质和引擎的 `glint`，按表数 Eire 像是缺两只瞳孔，
  其实齐全。
- `fix_eye_pivots` 允许没有眼球网格的模型（眼睛画在脸上的 NPC / Boss）。

**用户如何操作**

- 高清版：`python export_model.py lynn --upscale --xps --pmx`；对比页 `python html\make_hd_gallery.py`（`--render` 全部重渲）。
- NPC：`python export_model.py --npcs --xps --pmx`，或单个 `python export_model.py eire --xps --pmx`。
- 文件：`E:\game_export\VindictusNA\<角色>\{blend,xps,pmx}\<外观>_HD\`；NPC 在 `Ceara`、`Eire`、`Iset`、`Dwyn`、`Lady` 文件夹；
  总览图在 `_overview\`（剧情NPC和女性Boss、PMX透明通道修正_对比、旧版blend脸部Alpha_对比、金属原样_blend和PMX对比）。

**实现原理与兼容性**

- `FACS_MORPHS` 只在脸上没有 `blink`、有 `lid_droop` 时启用；19 位女主角和 Dwyn 都有 `blink`，表情和以前逐项相同（复制形态键的路径没变）。
- 对比渲染时两边都按新的 Alpha 规则设置，差别只来自贴图。10-31 之前做的 19 个原版 `.blend` 没有重做，脸部仍略偏暗（README 已知限制）。
- 高清导出单个 Blender 峰值约 4 GB；别的窗口也在跑 Blender 时最多并行 2 组。

**已执行的验证**

- 19 位女主角的 PMX 重导：全部成功，撕裂面 0，表情数和重导前一样；每位的脸部贴图 Alpha 填成 1（卡莉亚另有手部金属，露米艾尔另有借来的一小块脸）。
  按 MMD 的方式混合（导入后所有材质 HASHED）渲琳、芈璃的脸：不再发虚。
- 高清版 19 位：XPS 全部 ok，PMX 撕裂面 0；`verify_hd.py` 和原版逐项对比（PMX 骨骼 / 刚体 / 关节 / 表情数 / 眼骨，XPS 骨骼 / 网格）19 位全部一致；
  三种格式合计 3.56 GB；高清 PMX 的脸部贴图抽查 Alpha 全是 255。对比页 19 套原版 + 19 套高清对比图（每套 4 张）渲染无报错。
- NPC 7 个都有 .blend / XPS / PMX，撕裂面 0。Eire：1.70 m，两只眼骨（球面拟合半径 16.3 mm），13 个标准表情在 PMX 上逐个渲图检查，
  带物理跳舞无穿插；Dwyn 戴头盔版 2.12 m（含羽饰），头盔戴在头上。
- Alpha：琳、芈璃、菲欧娜、露米艾尔的原版 .blend 同机位比 Straight 和 Channel Packed（脸部特写 1–10% 的像素有差别，琳最多）；
  只切换法线贴图的模式，渲染逐像素相同。

---

## 2026-10-31 — PMX Head Swap 0.2：别家游戏的头 / 身体（星刃 Eve ↔ Inase a08），修好脖子接缝顶点数不同时的小洞

**新增 / 修复**

- 待做清单第 3 项的换头部分：星刃 Eve 的头换到 Inase a08 的裸体身体上，反方向也试过。
  成品 `E:\game_export\RiseOfEros\_混搭\跨游戏换头_a08身体换Eve头\`（`脖子近景.jpg`、`静止_全身.jpg`）。
- 修好的 bug：两边脖子接缝的顶点数不同时（Eve 44、a08 60）走「投影 + 切边」。
  - 原来源的接缝顶点各自放到目标接缝线上最近的点，插进来的目标顶点却按角度分到边上，两种顺序对不上，
    边折回去，接缝上留下五六个小三角形的洞；
  - 现在源的接缝顶点也按角度插到目标接缝线上，洞没了。这条路以前没有实际用过。
- 新选项「源的脸材质」「目标的身体材质」（命令行 `--face`、`--body`）。目标没有 ROE 的 `*_nk_body` 时按 body / skin 认身体（`SkinEve`）。
- 插件 0.1.0 → 0.2.0。

**用户如何操作**

- Blender 3.6 重启。别家的材质名默认勾不对：头部材质手动勾（脸放第一个，或填「源的脸材质」），目标是别家模型时「目标去掉的材质」手填。
- 步骤见 `docs/pmx-head-swap-usage.md` 第七节。

**实现原理与兼容性**

- `swap_head()`：接缝点数不同时，源的接缝顶点用 `interp_ring()` 按自己的角度落到目标接缝线上（位置、法线、权重都按角度插值），
  目标顶点照旧按角度切进源的边。
- 顶点数相同（ROE 之间）的路不变：g05 full 换 a08 头的结果和以前逐字节相同。

**已执行的验证**

- Eve 头 → a08 身体：60 个目标接缝顶点切进去 59 个，脖子 6 个角度的近景没有洞、接缝看不出；肤色增益 [1.19, 1.21, 1.29]。
- a08 头 → Eve 身体：44 个切进去 43 个，近景接缝看不出；肤色增益 [0.84, 0.85, 0.82]。
- g05 full 换 a08 头（ROE，60 对 60）：重做的 PMX 和交付的 md5 相同。
- 没做：脸只到下巴的模型（这次的星刃、ROE 都不是这种）。

---

## 2026-10-31 — PMX Outfit Transfer 0.4：别家游戏的衣服也能穿（源身体可以来自另一个 PMX）；新增「和皮肤的最小间隙」

**新增 / 修复**

- 待做清单第 3 项的跨游戏部分：星刃 Eve 的 Nikke_06 套装穿到 Inase a08 的裸体模型上，
  成品 `E:\game_export\RiseOfEros\_混搭\跨游戏_a08穿Eve_Nikke06\`（PMX、`静止_原版对比.jpg`）。
- **源的身体在另一个 PMX**（面板新字段，命令行 `--donor-body-pmx`）：星刃的套装、Vindictus 的连衣裙里没有衣服底下的身体。
  填同一个角色的裸体 PMX，插件先把它摆成衣服模型的休息姿势，再拿它量衣服；
  那个裸体文件里也有的材质（头发、脸、眼睛、牙齿）读取时自动不勾。
- **和皮肤的最小间隙 mm**（默认 1，0 = 关）：贴身衣服离目标皮肤不到 1 mm 或陷进去的往外推，皮肤从衣服三角形中间顶出来的地方也推。
  - 推出量记在皮肤上，同一处的几层衣服推同样的量，前后顺序不乱；
  - 陷进超过 1 cm 的、鞋、离皮肤 2 cm 以外的零件不推。
- 身体材质可以写几个，逗号隔开。
- 插件 0.3.0 → 0.4.0。

**用户如何操作**

- 别家的衣服：「衣服来自」填衣服模型，「源的身体在另一个 PMX」填同一个角色的裸体，点「读取源模型的材质」，再「换装」。
  步骤见 `docs/pmx-outfit-transfer-usage.md` 第十节。
- 鞋常常拉扭（两边脚的姿势不同），不要就用「挑零件」删掉鞋那几块。
- 想要和以前完全一样的结果：「和皮肤的最小间隙」填 0。

**实现原理与兼容性**

- `core.transfer(donor_body_pmx=...)`：用 `Transfer(裸体, 源)` 把裸体的骨对到源的骨上（按名字 / 位置，方向对齐），按它自己的权重蒙皮到源的姿势，
  权重换成源的骨；之后和源自带的身体一样参与拟合。
- `core.push_out()`：拟合之后、算权重之前。衣服顶点对皮肤的有向距离 + 落在衣服三角形内部的皮肤顶点对衣服的有向距离，两种要求记到皮肤顶点上，
  在皮肤上扩散，离皮肤 2 cm 以内的衣服顶点按它下面皮肤的值沿法线推，三轮，最后逐点补齐。
- `auto_outfit_materials(model, body)`：有裸体文件时去掉它也有的材质。
- 默认值 1 mm 让 ROE 之间的换装结果也会变（变好）；`--min-gap 0` 的结果和 0.3 逐字节相同（a08 full 穿 g05 衣服 v2 重做，md5 一致）。

**已执行的验证**

- Eve → a08：骨骼 241 根全部按名字配上；紧身衣主体陷进 a08 皮肤的顶点 49.8% → 0.4%；渲染看过正面、侧面、背面、大腿近景，紧身衣完整；
  面板（Blender 3.6 不开界面）和命令行结果顶点逐个相同，读取材质自动勾的正好是 4 个衣服材质（以前按 ROE 的规则勾 16 个）。
- 中间版本的问题都实测过再改：推到正好 1 mm 让紧身衣和光泽层重合闪烁 → 推出量改记在皮肤上；皮肤从衣服中间顶出 → 加反向检查；
  鞋被撑到 15.8 cm 宽（拟合后 10 cm）→ 深度限 1 cm、鞋不推；光环被推 2 mm → 只推离皮肤 2 cm 以内的。
- g05 → a08 full（ROE 之间）：上衣陷进裸体 9.6% → 0，裸体顶出衣服 17% → 8%。
- Vindictus Fiona PCF_002 → a08：衣服整体能搬，但连体衣的罩杯是照着托高的胸做的，罩杯落在 a08 胸部上方；
  试过胸骨跨骨架配对（罩杯被撕开）和按胸部中心平移（只差 1.4 cm，没用），都撤掉了，文档里记作限制。

---

## 2026-10-31 — 表情批量（「18」系列 ウィンク、对魔忍 Squad 补标准表情、FF7 三作表情移植）；剑星 NPC 和 HoneySelect 2 转 PMX 的样品（Raven、Akina Obata）；AION2 七位的 AI 高清版；PMX 贴图透明度共用模块

**新增**

- `scripts/pmx_tools/`（新文件夹，说明见其中的 `README.md`）：
  - `fix_wink_sides.py`：按 ウィンク / ウィンク右 实际动的是哪只眼（顶点、骨骼、组合表情都算）判断左右，反了就对调名字，
    写成新文件；`--skip-existing` 用于中断后接着跑。
  - `fill_standard_morphs.py`：用模型已有的顶点表情按配方混出缺的 MMD 标准表情（じと目、びっくり、なごみ、はぅ、真面目、上、下、
    にこり、∧、口角上げ、口横広げ、にやり、ワ、ん），写成原文件旁边的 `*_表情补全.pmx`。
  - `texture_alpha_blender.py`：导出脚本在 Blender 里调用。MMD 会把贴图透明度乘进材质：只被不透明材质用的贴图透明度补成 1，
    只被裁切材质用的贴图按源材质的裁切值重新映射（±0.05 过渡）。只改 PMX 自己文件夹里的贴图。
- `scripts/stellarblade/npc/export_npc_pmx.py`（新）：剑星 Eve 以外的女角色造型转 PMX。把 `../export_pmx_blender.py` 当模块原样调用，
  前后加：脸 / 头发骨架并入身体骨架；用脸上游戏自己的 180 个形态键（不是 ARKit 名字）混出 28 个 MMD 表情；
  `HBN_*` 头发骨改名 `Hair_*` 才有头发物理；挂在扭转辅助骨上的饰品链改挂到肢体骨上；贴图透明度（见上）；
  `--collider-skin` 按皮肤 / 紧身衣重新贴合身体碰撞体（`scripts/mmd_physics/cloth_collision_pmx.py`）。
- `scripts/honeyselect2/export_pmx_blender.py`（新）：HS2 角色卡 `.blend` 转 PMX。Illusion `cf_J_*` 骨架的槽位对照；
  缩放 / 阻尼辅助骨的蒙皮并回主关节（手臂由 Convert_to_MMD5 分到捩骨），膝肘垫骨按位置分一半左右；脸部骨并到 頭；
  单骨发束拆成骨骼链；平铺 UV 按整格移回 0–1 再烘焙；只有红色通道的睫毛遮罩 MIN 改 MAX；共用材质的网格先合并再烘焙；
  `e*` / `g*` / `k*` 形态键在头、睫毛、泪膜上同名混出 29 个 MMD 表情，牙齿和舌头按每个嘴型的下巴下降量张开。
- `scripts/aion2/export_pmx_blender.py`：写完 PMX 后调用 `texture_alpha_blender`。

**修复**

- `fill_standard_morphs.py`：一个配方的原料都在、但混出来什么都不动时（smile_face 不动眉毛），改试下一个备选（にこり 多补了 11 个）。
- `fix_wink_sides.py` / `fill_standard_morphs.py`：先写成目标旁边的 `*.tmp`、读回检查后才改名。第一次 ウィンク 批量在后台任务时限被强制停下时，
  `Tifa Majestic Glamour 18 V1_winkfix.pmx` 只写了一半（7.3 MB / 15 MB，读不出骨骼和表情），接着跑时 `--skip-existing` 把它当成已完成跳过；
  ROE_g05 窗口的全盘 PMX 体检发现后重做了这一个。
- 剑星 Raven：长发贴图透明度中位数 0.25，游戏在 0.333 处裁切，原样写进 PMX 又稀又透；眼睛贴图有透明度 0 的地方；
  前发静止时就在上身碰撞体里，物理插件让它不和上身碰撞，跳舞时沉进胸口；右大腿的饰品链把带大腿肉的扭转辅助骨当第一节去甩。
- HS2：刘海、后发、睫毛、眼镜框原来烘出来是空的（见上面三条原因）。
- AION2 已导出的 14 个 PMX（7 位 + 7 个 AI4x）补做贴图透明度：Hadar 的身体和裤子、Leda 的披风、Urd 的身体、Siel 这 5 种裁切材质
  按游戏裁切值处理；不透明材质的贴图本来就没问题。

**结果（都是新文件，原文件不动）**

- 「18」系列：`E:\Downloads` 里路径带「 18」的 306 个 PMX → `E:\game_export\_18系列_ウィンク修正\`（目录照原样、文件名加 `_winkfix`，
  贴图仍指向原文件夹）：293 个对调，11 个没有 ウィンク，2 个判断不出左右没改（Keleira Pure Temptation 18、
  Tifa Lockhart Remake 18 None）。
- 对魔忍 Squad：151 个 PMX 写出 142 个 `*_表情补全.pmx`；9 个没有 まばたき 补不了。示例对照图
  `E:\game_export\TaimaninSquad\Yuzuriha\pmx\17_yuzuriha\表情补全一览.jpg`。
- FF7 三作：FF7R Tifa 试做的 43 个表情经表情移植插件的 `cli.py` 写成每个 PMX 旁边的 `*_表情移植.pmx`。86 个里 40 个做完
  （CCFF7R 20 个全部、FF7 Rebirth 20 个），0 个出错；批量跑到后台任务的 2 小时上限被停下，进度存在 `results.json`，可以接着跑。
- AION2 AI 高清版：其余 6 位也做了（`E:\aion2_exports\pmx\NPC_*_AI4x\`，每个带对比图）；Yustiel 那张 2×2 的纯色贴图会让放大程序崩溃，跳过。
- 样品（等用户看过再做批量）：剑星 `E:\game_export\StellarBlade\Raven\pmx\Raven\`；HS2 `E:\game_export\HoneySelect2\Akina Obata\pmx\HS2_ill_F_000\`。
  各带 PMX、贴图、`表情一览.jpg`、手势舞视频。

**用户如何操作**

```powershell
cd E:\code\othercode\ripper_tpose\scripts\pmx_tools
python fix_wink_sides.py E:\Downloads --contains " 18" --base E:\Downloads --out E:\game_export\_18系列_ウィンク修正 --skip-existing
python fill_standard_morphs.py E:\game_export\TaimaninSquad
```

剑星 NPC、HS2 的转换命令见 `scripts/stellarblade/npc/README.md`「导出 PMX」和 `scripts/honeyselect2/README.md`「转 PMX」。

**实现原理与兼容性**

- 两个新导出脚本都按模块载入剑星 / ROE 的脚本（一份实现，不复制），对它们的改动只在本次运行里生效（例如 `sb.RECIPES` 换成 NPC 配方、
  ROE 的辅助骨名字规则加上 `elbo`、物理插件的辅助骨规则排除 `cf_J_`）。剑星 Eve 自己的导出流程不变。
- 检查视频：EEVEE 里把材质改成裁切透明度重渲时，Raven 的长发整片消失（Cycles 里是在的），检查视频改成保留抖动透明、48 采样重渲。

**已执行的验证**

- Raven：28 个 MMD 表情的一览图逐个看过（ウィンク 闭的是模型自己的左眼）；碰撞体贴合后 143 个头发 / 布料刚体里 138 个和全身每个部位都碰撞，
  跳舞时前发尖端一直在胸前 9–21 cm；按三角形中心采样，长发的透明度和游戏的发丝遮罩一致。
- HS2：29 个表情的一览图逐个看过；刘海三角形中心有头发的比例从 6% 升到 47%，后发 82% → 98%；没有撕裂的边（`torn 0`）。
- Squad 抽一个（Yuzuriha）渲了表情一览；「18」系列修好的副本抽 6 个检查贴图全部能找到。

## 2026-10-31 — NARAKA：转 PMX（`export_pmx_blender.py`），样品宁红夜默认外观；眼部表情由眼皮骨生成；拼音名的骨链不再被并掉

**新增**

- PMX 覆盖面（`docs/pmx-todo.md` 第 4 项）做到第二个游戏。`scripts/naraka/export_pmx_blender.py`：把存档里的 NARAKA
  `.blend` 转成 PMX。和 TFD、星刃走同一条链（Convert_to_MMD5、mmd_cloth_physics、blender2xps 烘焙、mmd_tools 导出），
  只补 NARAKA 的差别：
  - 骨名：`gMan ` / `MotionRoot` 改成 `Bip001 ` / `Bip001`，ROE 的骨骼对照直接能用；
  - 游戏运行用的节点（碰撞体，武器、瞄准、镜头挂点等）不带蒙皮，删掉；
  - 眼球骨 `Face_*_Yanqiu` → 左目 / 右目 + 両目；`L_breast` / `R_breast` → 左胸 / 右胸 + 胸部物理；
  - 表情：战斗脸没有形态键，也没有嘴和眉毛的骨骼，只有上下眼皮骨。按睁眼时上下眼睑边缘的夹角转眼皮骨，生成
    eyeBlink / eyeWide / eyeSquint（左右各一）形态键，再混出 9 个 MMD 眼部表情；
  - 骨链保住：Convert_to_MMD5 会把挂在脊柱上、在中线上、名字不像布料或头发的骨并掉。NARAKA 用拼音命名的链
    （`belt_`、`piaodai_`、`daizi_` ……）都会这样丢；脚本里改成链上的骨一律保留。
  - 睫毛染黑：游戏的睫毛着色器用 `_EyelashColorL` / `_R`（战斗脸是纯黑）给睫毛上色，`_MainTex` 里的睫毛丝本身是纯白的。
    存档 `.blend` 直接拿 `_MainTex` 当颜色，所以上下睫毛都是白的。导出前按 mrav 红通道（睫毛遮罩）把
    `scene.json` 里的睫毛颜色混进去，再烘焙。
- `scripts/stellarblade/preview_pmx_blender.py` 新选项 `--morphs`：指定表情预览图里放哪些表情，默认不变。
- `scripts/stellarblade/export_pmx_blender.py` 新函数 `opaque_materials` / `fill_opaque_alpha`：导出后，把只给不透明材质用的
  贴图的 alpha 填成 1。MMD 会把贴图的 alpha 乘进材质，而游戏贴图的 alpha 常放遮罩（高光、SSS），原样写出 PMX 会半透明。
  NARAKA 和 TFD 的导出都调用；星刃自己的导出流程不变。
- 同一脚本里再加两个函数，烘焙前调用：
  - `join_meshes_sharing_materials`：`bake_node_colours` 只按第一个用到某材质的网格烘，其余网格采到空白。
    胡桃的百褶裙因此看不见，迦南的腰布、披布填 alpha 后成了纯黑。现在共用材质的网格先合并。
  - `wrap_uv_tiles`：烘焙只填 0–1 那一格。胡桃的头皮 UV 在 v 1.13–1.93，烘成全透明后被隐藏。
    现在先把格子外的面整格挪回来（贴图重复平铺，颜色不变）。
  另有 `transparent_at_faces`：导出后、填 alpha 前，量每个材质在贴图上 alpha < 0.5 的三角形占比，
  报告里的 `opaque_holes` 列出不透明材质上烘空的地方。
- 用户点名的另外两个样品：胡桃、迦南的默认外观（`E:\game_export\NARAKA\胡桃|迦南\pmx\`），各带预览图和手势舞视频；
  宁红夜也按最终脚本重导了一遍。
- 样品 `E:\game_export\NARAKA\宁红夜\pmx\ch_f_ming_mangjianke_lv_a0\`：PMX、贴图、报告、4 张预览图、手势舞视频。

**用户如何操作**

```powershell
& "D:\Program Files\blender-3.6.15-windows-x64\blender.exe" -b E:\game_export\NARAKA\宁红夜\blend\ch_f_ming_mangjianke_lv_a0\ch_f_ming_mangjianke_lv_a0.blend `
  --factory-startup --python scripts\naraka\export_pmx_blender.py -- --out E:\game_export\NARAKA\宁红夜\pmx --model-name 宁红夜_lv_a0
```

在 MMD 或 Blender（mmd_tools）里打开 `ch_f_ming_mangjianke_lv_a0.pmx`。

**实现原理与兼容性**

- 星刃、ROE 的脚本按模块载入（一份实现，不复制）。以下改动都只影响这次运行：
  - `sb.BUST` / `sb.EYE_MAT_RE` / `sb.RECIPES` 载入后按 NARAKA 改；
  - Convert_to_MMD5 的辅助骨分类函数换成保留骨链的版本。
- 眼皮绕眼球中心、沿两眼连线的轴转。闭眼时上眼皮走 3/4、下眼皮走 1/4，再多转 0.5° 合严。
  笑い、ウィンク、はぅ 里的眯眼成分减少，免得上下眼皮互相穿过。
- 所有女英雄共用一张战斗脸，眼皮骨的名字都一样，其余外观可以直接用这个脚本。

**已执行的验证**

- 宁红夜 lv_a0 导出约 3 分钟：
  - 26,931 顶点、179 骨；9 个 MMD 眼部表情 + 6 个 ARKit 眼部形态键；
  - 62 刚体 / 44 关节：裙摆 6 条、腰前带子、头发 3 条、胸；
  - 撕裂 0，零权重洞 0，`stray_recipients` 为空，付与顺序检查通过。
- 填 alpha：宁红夜 5 张贴图（外套、裙片、眼睛、脸、身体）只改了 alpha（RGB 最大差 0），头发、睫毛、头皮不动；
  PMX 本体逐字节不变。
- 睫毛：贴图里睫毛丝 RGB 全是 255、mrav 红通道 255；睫毛下的眼窝阴影圈红通道约 20。眼部特写对比
  （存档 `.blend` / 之前的 PMX / 修好的 PMX）放在 PMX 旁边 `睫毛修复对比.jpg`。PMX 本体逐字节不变，只换了睫毛贴图。
- 合并 / 挪 UV 之后，三个样品的 `opaque_holes` 都为空，没有材质被当成空壳：
  - 胡桃：百褶裙回来了，头皮正常；
  - 迦南：腰布和披布恢复白底、蓝底金纹；
  - 宁红夜：外套接缝处的 alpha 0 采样点没了。
  三人的预览图都和存档 `.blend` 的预览对照过，手势舞视频每秒 2 帧看过：没有撕裂，物理没有炸开。
- 原 `.blend` 和 PMX 从正面、侧面、背面同角度渲染对比，外形一致。
- `preview_pmx_blender.py`：
  - 正面、9 个眼部表情、视线 5 个方向都对，ウィンク 闭的是模型的左眼；
  - 静止 150 帧，链根最大位移 4.9 cm（腰前带子的结）。
- 手势舞视频（MMD 式物理，11.2 s）每秒 2 帧看完：没有撕裂，物理没有炸开。
- 495 套女性外观的 `scene.json` 骨名都扫过，链名有 hair、skirt、ribbon、piaodai、daizi、belt、sleeve、xiuzi、
  pifeng、qunzi 等。所以脚本按结构判断骨链，不按名字。

## 2026-10-31 — 挑零件能「拆开」一个材质（只留 a08 的头饰）；e01 / f01 魔化套耳朵重出；游戏材质缓存搬家后旧 .blend 重出丢贴图的 bug

**新增 / 修复**

- 换装插件「挑零件」面板加「**拆开选中的这个零件**」（拆法：按挂的骨头 / 按连通块）。
  - ROE 自己的衣服整套在 `body1` / `body2` 两个材质里，按材质删衣服会把 a08 头上的金色翼冠一起删掉；
  - 拆开把一个材质按连通块分组、按主要挂的骨头归类，一类一个材质：`pc_a08_hd_body2` → 32 块（`_頭` 就是翼冠）；
  - 写出 `<模型>_拆开.pmx` 并导入，列表换成小零件，再挑。顶点、权重、物理不动；指向原材质的材质表情项复制给每一块。
  - 示例 `_混搭\挑零件示例_a08只穿g05衣服\pc_a08_hd_full_穿g05衣服_v2_挑零件_留头饰.pmx`（+ `静止_留头饰.jpg`）。
- e01 / f01 魔化套（`pc_e01_fm`、`pc_f01_fm`）的耳朵：10-25 修好的脚本在存档 .blend 上跑过，.blend、PMX、bust B、XPS、预览图都换了新的；
  画廊两张卡片去掉「缺图」，缩略图换新。旧文件在 `E:\game_export\RiseOfEros\_meta\backup_替换前_20261031\`。
- 修出来的 bug：游戏材质缓存 10-17 从 D 盘搬到 E 盘，之前做的 .blend 上记的 PMX / XPS 贴图路径还指向 D 盘；
  重出时「上次已经换好」的材质被跳过，PMX 全退回原始颜色贴图（脸没有贴图），XPS 没有 AO / 凹凸 / 高光。
  现在 `hq_cache.relocate()` 把这种路径换到现在的缓存。

**用户如何操作**

- Blender 3.6 重启，挑零件面板列表里点要拆的材质 → 选拆法 →「拆开选中的这个零件」→ 去掉不要的小零件 →「删掉没勾的零件」。
- 命令行：`python scripts\blender_addons\pmx_outfit_transfer\pick_cli.py 模型.pmx --split "材质名" [--split-mode bone|island]`。
- e01 / f01 魔化套直接用 E 盘的新文件。

**实现原理与兼容性**

- `parts.split_material()`：连通块（共用顶点）→ 按权重最大的骨归类（和换装「按挂的骨头」一样）；面按新材质重排；材质表情项按块复制、
  后面的材质编号顺移。`split_parts()` 写到原文件旁边（贴图按相对路径找）。
- `hq_cache.relocate(path)`：文件不在、路径里有 `_hq_materials` 时，换成现在缓存下的同一个相对路径，那里也没有就原样返回。
  `hq_materials_blender.apply()` 跳过上次的材质前调用（`relocate_recorded`，报告 `relocated_export_paths`），
  `use_pmx_textures()`、`export_suit_pmx_blender.pmx_colour_materials()` 读路径时也用。新做的 .blend 不受影响。

**已执行的验证**

- 拆开：按骨头 32 块、按连通块 62 块，索引检查全对，「衣服非表示_材質」2 项 → 33 项；留头饰的例子面板和命令行结果完全相同
  （47 个材质、300 根骨、66 个刚体、42 个关节、60 个表情）；渲染看过，翼冠在头上，其余 a08 的衣服、贴身身体、大剑都没了。
- e01 / f01：两只耳朵换成本角色魔化脸的游戏材质；每套 60 条旧路径改到 E 盘；PMX 0 个退回、全部有贴图，XPS 48 个文件、渲染组 24 / 25；
  新旧预览对比：e01 白耳朵变成肤色带红尖，f01 看不出变化（她自己的耳朵挡着）；e01 瞳孔变红（10-02 以后的瞳孔颜色修正第一次用在这个文件上）；
  e01 PMX 关节 23 → 25（头发物理用现在的工具）。

---

## 2026-10-31 — PMX Outfit Transfer 0.3：「挑零件」面板，删零件时连同只给它用的骨骼、刚体、关节、表情项、贴图一起删

**新增 / 修复**

- 用户从 PMX 待做清单挑了第 3 项（换装 / 换头的后半程），先做挑零件。
- 以前的说明让用户在 PMXEditor / Blender 里删材质：只删网格，那件衣服的骨骼、刚体、关节都还在，
  看不见的布照样算物理、还可能挡别的刚体，表情里也留着指向它的项。
- 新面板「挑零件（删掉不要的零件）」（侧栏 MMD 页签，换装面板下面），任何 PMX 都能用：
  - 读取零件（一个材质一个零件）→ 去掉不要的勾（直接点 / 按名字一批 / 在网格上选面）→「删掉没勾的零件」；
  - 写出 `<模型>_挑零件.pmx`（不覆盖，原文件不动），导入场景，原来的模型藏起来，列表换成新模型的，可以接着挑。
- 一起删的：
  - 只有它用的顶点；
  - 只挂在它上面的骨骼，连同链尾、链根上没有权重的骨，MMD 标准骨除外；
  - 这些骨上的刚体，碰到这些刚体的关节；
  - 表情里指向它的项，变成空壳的表情和显示枠；
  - 只有它用的贴图。
- 留下的：留下的骨的父骨、IK、付与亲；留下的物理链挂着的刚体。
- full 版的两份身体：删掉贴身那份，裸体那份自动改成默认显示；删掉裸体那份，「衣服非表示」不再藏贴身那份。
- 示例 `E:\game_export\RiseOfEros\_混搭\挑零件示例_a08只穿g05衣服\`：v2 成品删掉 a08 自己的衣服、贴身那份身体和大剑，
  打开就是 a08 的裸体穿 g05 的衣服。
- `scripts/README.md` 换装那条的路径里 `\a` 在 10-25 被 shell 写成了响铃符（0x07），改正并指向 v2。
- 插件 0.2.0 → 0.3.0。

**用户如何操作**

- Blender 3.6 重启（插件已经勾上），侧栏 MMD 页签往下找「挑零件（删掉不要的零件）」。
- 步骤见 `docs/pmx-outfit-transfer-usage.md` 第四节；教程网页 `scripts/riseoferos/html/换装教程_g05衣服穿到a08_full.html` 第 11 步也改成了这个面板。
- 命令行：`python scripts\blender_addons\pmx_outfit_transfer\pick_cli.py 模型.pmx --list`，
  `... 模型.pmx [输出.pmx] --remove "a,b" [--remove-like wp_] [--keep "x,y"] [--dry-run] [--keep-bones] [--keep-empty-morphs]`。

**实现原理与兼容性**

- `parts.py`：
  - `plan()` 只算要删的顶点、骨、刚体，不改模型（`--dry-run` 用它）；
  - `remove_parts()` 删，并按新编号改所有引用：顶点权重（权重 0 的占位改指同一顶点的主骨）、骨的父骨 / 尾端（尾端骨删了换成偏移量）/ IK / 付与、
    刚体的骨、关节的刚体、各类表情、显示枠、材质的贴图；
  - `check()` 删完和写出后各查一遍所有索引；`pick_parts()` 读写文件，输出换了文件夹就拷贴图。
- 骨骼：先取权重只在删掉的顶点上的骨，加上它们下面没有权重的链尾、子骨全删了的没有权重的链根。
  再放回下面这些，直到不变：MMD 标准骨名；留下的骨要用的骨；留下的物理链挂着的刚体
  （删之前连得到跟骨骼走的刚体、删之后连不到的动态刚体，沿最短的关节路径留下）。
- 换身体的表情：同一个材质表情里既有透明度 ×0、又有透明度 + 的，按上面的规则处理（把 + 的偏移并进材质本身）。
- 换装本身（`core.py` / `cli.py`）和换头插件都没改。

**已执行的验证**

- v2 成品删掉 g05 的 37 个零件 = 换装前的 a08 full：
  - 86484 个顶点的位置、法线、UV、权重，面，13 个材质，8 张贴图，335 根骨，95 个刚体，97 个关节，62 个表情和每一项，11 个显示枠，全部相同；
  - 只有 a08 的 22 个碰撞体的碰撞组设置不同：那是换装时为两套衣服互不碰撞改的，删完那两组已经没有刚体。
- 删 a08 的衣服、贴身那份身体、大剑（5 个材质）：
  - 78 根骨、59 个刚体、85 个关节、4 个表情、1 个显示枠、2 张贴图跟着删；
  - `左手捩1/2/3` 只有 a08 的袖子用，但它们是标准骨，留下；
  - g05 的 30 个刚体不少，没有悬空的物理链；留下的 64135 个顶点，位置和权重（按骨名比）不变。
- 只删光环、只删叶子：分别带走 1 根、4 根骨；两样原来都没有物理，刚体、关节不变。
- 面板在 Blender 3.6 里不开界面整套点过（按名字去掉、选面去掉、删除、导入、原模型藏起来）。
- 渲染（mmd_tools，MMD 着色）：
  - 示例和 v2 拉「衣服非表示」「武器非表示」= 1 比，五个角度的静止图只差身体的影子：v2 里裸体那份文件里透明，mmd_tools 不让它投影；
  - 把它改成不透明再比，54 万个像素里不超过 126 个不同，最多差 6 个色阶（只有 1 个像素差得多）；
  - 手势舞 304 帧，飘带、披帛的物理和 v2 一样正常。

---

## 2026-10-31 — The First Descendant：转 PMX（`export_pmx_blender.py`），样品 Viessa；PMX 待做清单第 4 项（PMX 覆盖面）开始

**新增**

- 用户从 PMX 待做清单（`docs/pmx-todo.md`）选了第 4 项「PMX 覆盖面」：7 个游戏的存档里只有 `.blend`。先摸底，按难度排了
  表（写进 `docs/pmx-todo.md`），从最容易的 TFD 开始，每个游戏先做一个样品给用户看。
- `scripts/firstdescendant/export_pmx_blender.py`：TFD 的 `.blend` → PMX。复用星刃 / ROE 那条链（Convert_to_MMD5、
  mmd_cloth_physics、ARKit 表情配方、blender2xps 烘焙、mmd_tools 导出），只补 TFD 的差别：
  - 眼球骨 `Bn_FEye_L1` / `_R1`（按眼球材质的权重选）→ 左目 / 右目 + 両目；
  - `Bn_Shape_Chest_L/R` → 左胸 / 右胸 + 胸部物理；
  - 整个角色一个网格带 ARKit 形态键：借 ROE 的 `keep_shape_keys_in_rest_bakes`，A 姿势连形态键一起烘；
  - 表情配方去掉 TFD 没有的 `TeethLowerDown`（否则あいうえお 整个被跳过）；
  - `Bn_Shape_*` / `Bn_Twist_*` / `Pt_*` / 挂点不当布料；挂在骨骼上的头盔改成蒙皮；预览用的 `Cube` 不导出。
- 样品 `E:\game_export\TheFirstDescendant\Viessa\pmx\Viessa\`：PMX + 贴图 + 报告 + 4 张预览图 + 手势舞视频。
- 同日下午修：牙齿在 MMD 里半透明。牙齿贴图 `PC_003_A0101_T_Mouth_C.png` 的 alpha 是遮罩，在牙齿 UV 上平均 0.75；
  MMD 会把贴图 alpha 乘进材质，Blender 的预览里只看得出一点颗粒。导出脚本现在把只给不透明材质用的贴图 alpha 填成 1
  （星刃脚本里新加的 `fill_opaque_alpha`），Viessa 已按新脚本重导，对比图 `牙齿修复对比.jpg` 放在 PMX 旁边。

**用户如何操作**

```powershell
& "D:\Program Files\blender-3.6.15-windows-x64\blender.exe" -b E:\game_export\TheFirstDescendant\Viessa\blend\Viessa\Viessa.blend `
  --factory-startup --python scripts\firstdescendant\export_pmx_blender.py -- --out E:\game_export\TheFirstDescendant\Viessa\pmx
```

在 MMD / Blender（mmd_tools）里打开 `Viessa.pmx`。

**实现原理与兼容性**

- 星刃、ROE 的脚本按模块载入（一份实现，不复制）；`sb.EYE_MAT_RE` / `sb.RECIPES` / `sb.BUST` 在载入后按 TFD 改，
  mmd_cloth_physics 的 `LIMB_HELPER` 加上 TFD 的辅助骨前缀，只影响这次运行。
- 扭转骨和带皮肤的修形骨由 ROE 的辅助骨规划按皮肤位置分到肢体上（Viessa 19 根，例如 `Bn_Shape_Hip_L` 跟 左足 转 53 %）。
- 已知限制：Gley、Harris、Nell 没有胸部骨，没有胸部物理；`Bunny_CMN_001`（三个网格）和 Monster 没试；Blender 里打方向光
  时皮肤 / 头发上有零星小白点——是 MMD 材质的高光（黑背景、无灯光、纯白材质三种渲染对比过：不是破洞，关掉高光就没了），
  星刃转出的 Eve 的 PMX 预览里也有。

**已执行的验证**

- Viessa：约 5 分钟导出；98,530 顶点、739 骨、26 个 MMD 表情 + 111 个 ARKit、42 刚体 / 26 关节，零权重洞 0，
  没有骨骼权重被交给不相干的骨（`stray_recipients` 空），撕裂 1 条边，付与顺序检查通过。
- `preview_pmx_blender.py`：正面、12 个表情（眨眼、笑、单眼眨、あいうお、にやり、困る、怒り、びっくり）、视线、跳舞 4 帧都对。
- 手势舞视频（MMD 式物理，11.2 s）每秒 2 帧看完：没有撕裂、物理没有炸开。
- 法线检查：反向的 366 个顶点大多在睫毛 / 头发片上（游戏模型本来如此），脸上 4 个在鼻孔里。
- 填 alpha 后重导：PMX 本体和之前逐字节相同；4 张贴图（牙齿、眼睛、两块服装）只改了 alpha，RGB 最大差 0；
  头发、眉毛、睫毛的贴图不动。重出的表情预览里，あ / お 的嘴里不再有半透明颗粒。

## 2026-10-31 — Vindictus：其余 12 套 UE 身体服装也有了「手臂修正_肩部辅助骨」PMX；批量脚本 `arm_fix_batch.py`；今天的布料物理比 10-17 的好

**新增**

- 用户（PMX 待做清单之外的旧事项）：「Vindictus 剩下的 12 套服装」。PCF_001、PCF_001_Temp、PCF_002、003、004、006、007、
  008、009、010、012、067 照 PCF_005 / Fiona 的试验文件做了 `<id>_手臂修正_肩部辅助骨.pmx`（抬臂 40°、手指拉直、肘部和肩部
  辅助骨、不做腋窝平滑），放在 `E:\game_export\Vindictus\Fiona\pmx\<id>\` 原文件旁边；存档的 `<id>.pmx` 没动。
- `scripts/vindictus/arm_fix_batch.py`：一套一套跑 `export_pmx.py` → `cloth_collision_pmx.py`（Fiona_full 的碰撞体）→
  `pmx_elbow.py` → `pmx_shoulder.py`，再和存档的 `<id>.pmx` 对比（顶点 / 面 / 材质 / 贴图文件 / 骨骼只多 10 根辅助骨 /
  手臂以外的顶点 / 表情偏移 / 刚体数），`--stand` 加站立物理检查，`--copy` 全部通过才放进存档（同名文件不覆盖，复制后核对
  md5）。10-11、10-17 用的是临时脚本，这次收进仓库。

**用户如何操作**

```powershell
cd scripts\vindictus
python .\arm_fix_batch.py PCF_001 PCF_002 --stand --copy        # 每套 3–8 分钟
```

在 MMD / Blender 里打开 `<id>_手臂修正_肩部辅助骨.pmx` 就是新版；`<id>.pmx` 还是原来的。

**实现原理与兼容性**

- 和 10-17 PCF_005 的流程一样，几何、权重、骨骼、表情逐字节相同；不同的是头发和布料的物理：
  - Blender 3.6 里的 `mmd_cloth_physics` 是指向本仓库工作区的链接，10-24 / 10-25 升到了 0.2.4（链与链在网格相连处系住，
    关节变多：PCF_001 246 → 259，PCF_008 169 → 223）；
  - 装在 Blender 里的 `Convert_to_MMD5` 10-24 换了 `convert/skirt.py`（布箱坐标架原来是镜像，箱子绕骨乱转）。
  - 先在 PCF_005 上新旧各导一份比过：站立 150 帧裙摆最多 12.0 → 8.7 cm、头发 5.2 → 5.5 cm；手势舞里每帧穿进身体的顶点
    118 → 39（裙子 100 → 21），头发两边都约等于 0。新的更好，所以 12 套用今天的工具；PCF_005、Fiona 的两份试验文件没动。
  - 从 10-17 的提交 `git archive` 出来跑并不能复现旧文件：Blender 不加 `--factory-startup` 时先按用户设置加载工作区的
    `mmd_cloth_physics`，旧代码没被用上。逐字节复现要 `--factory-startup` + 旧仓库代码 + `skirt.py` 为 10-24 之前版本的
    `Convert_to_MMD5` 副本（README 写了）。
- PCF_010 多 7 个刚体：跟骨的身体碰撞体（上半身4/5、腕捩、足D、頭2），别的服装都有，它的存档版没有（`--accept-rigids PCF_010`）。

**已执行的验证**

- 12 套全部导出，每套 153–370 s（同时有别的窗口 10 个 Blender 在跑）。对比存档：贴图 10–16 张全部逐字节一样；顶点、面、
  材质、表情数一样；多 10 根辅助骨；手臂以外顶点最多移动 0.09 cm、表情偏移差 0.02 cm（重新烘焙的误差）；刚体数一样
  （PCF_010 见上）。
- 站立物理（`checks/physics_standing.py`，MMD 单位）：12 套都没炸开，头发最多 5.5 cm，裙摆最多 6.5–9.0 cm。
- `arm_fix_batch.py` 在做好的文件上重跑（步骤跳过、只检查）：PCF_001 / PCF_010 / PCF_067 检查通过，`--copy` 认出存档里
  已是同一文件；不给 `--accept-rigids` 时 PCF_010 被拦下。
- 12 个文件复制进存档后 md5 和工作目录一致。

## 2026-10-31 — AION2：转 PMX / XPS（7 位有名字的女角色）；表情用游戏自己的 ARKit 姿势；没骨骼的长发生成骨骼链；Satia（幽灵）、Snotra、Urd、Siel 的特殊处理

**新增**

- 用户：「三位女角色转 PMX」，看过 Yustiel 样品后「头发加物理，Leda 和 Siel 也做，Leda、Hadar、Satia、Snotra、Urd、Siel 都导出一个模型，材质要高清的」。
- `scripts/aion2/export_pmx_blender.py`：`.blend` → PMX，复用 FF7 / Stellar Blade / ROE 那套（Convert_to_MMD5 + mmd_cloth_physics + mmd_tools），
  只补 AION2 的差别：连字符 Biped 名、眼球骨、脸部骨骼并进头、胸部两节并一节加胸部物理、肌肉辅助骨不当布料、裙子 / 长袖 / `cloth` 链改名选对物理预设。
- **表情**（`facs_morphs.py` + `face_data.py`）：游戏女性头部的 ARKit 姿势表 `GF_Head_006_FACS_PA`（52 个，脸部骨骼的叠加姿势，UE 5.3 稀疏存储）
  在骨骼还在时逐个摆出来存成形态键，转换后混合成 26 个标准 MMD 表情（Stellar Blade 的配方），再加过场动画的 11 个整脸表情
  （`GF_CineFacial_PoseAsset_01`，游戏动画师调的 ARKit 比例）和 52 个 ARKit 原样，全是顶点表情；头发、头箍也挂了脸部骨骼的，跟着一起动。
  姿势表用 CUE4Parse CLI + 给 Vindictus 拼的 UE 5.3 类型映射（`E:\tools\aion2\vdf53_patched.usmap`）读出。
- **头发骨骼链**（`hair_chains.py`）：Yustiel 的长发在游戏里没有骨骼（挂在头、脊椎、锁骨上），按方位角生成 7 条 × 5–7 节，原来挂在身体上的权重分过去，加头发物理。
- **贴图**：衣服把法线贴图的凹凸明暗乘进颜色（Yustiel 的裙子在游戏里是纯色缎面，刺绣和褶皱全在法线贴图里），衣服、皮肤、脸补乘 AO（`.blend` 已乘过的部分扣掉，合起来乘一次）。
  游戏里贴图最大就是导出的这么大（NPC 衣服 1024，身体和脸 2048，实测包头）；`--albedo-dir` 可换成 AI 放大的颜色贴图（Leda 的样品 `NPC_Leda_01_AI4x`，4096）。
- `scripts/aion2/export_xps_blender.py`：Blender2XPS，骨骼改成 XPS 标准名。
- **Satia** 在游戏里是幽灵（材质只有 `CM_Mob_Phantom` 一套，头上眼睛也是皮肤）：`bake_materials.py` 新增 `phantom` 类按盔甲烘；
  `export_model.py NPC_Satia_01 --head GF_Head_006`（给 NPC 指定 `--head` 就换掉它自己的头）。
- **Urd** 肩上的松鼠（第二套 Biped `Bip002`）并成一根骨骼；**Siel**（过场模型，头高 2.73 米）缩到正常身高，武器球去掉，背后披帛当飘带。
- **身体碰撞体按实际的腿拟合**（写完 PMX 后调 `scripts/mmd_physics/cloth_collision_pmx.py --skin 皮肤+脸+裤子 --thigh-halves`，靴子管小腿）：
  Hadar 前面开口的裙子原来压在大腿上却不撞大腿，两腿一分开大腿就穿出来；拟合后一直挡在腿前（插件的 `legs_inside="collide"` 对她没用）。
- 画廊卡片多了 PMX / XPS 的位置（读两个转换脚本留在输出文件夹里的报告）。

**怎么用**（详见 `scripts/aion2/README.md`「转 PMX / XPS」）

```powershell
python face_data.py
& $blender -b E:\aion2_exports\blend\NPC_Leda_01\NPC_Leda_01.blend --python export_pmx_blender.py -- --out E:\aion2_exports\pmx --model-name Leda
& $blender -b E:\aion2_exports\blend\NPC_Leda_01\NPC_Leda_01.blend --python export_xps_blender.py -- --out E:\aion2_exports\xps
```

结果在 `E:\aion2_exports\pmx\<模型>\` 和 `xps\<模型>\`：Yustiel、Leda、Hadar、Satia、Snotra、Urd、Siel。

**验证**

- 7 个 PMX 全部转换成功：没有缺权重的顶点；脸部 PSK 骨骼和 Blender 骨架核对误差 0.0000 cm；转换前后脸没有移动（形态键原样放回）。
- 撕裂的边：Leda 披风 3 条（最多 16 mm，报警线 20 mm），其余 0（Siel 原来 13 条，披帛改名后 0）。
- 表情一览（导出的 PMX 用 mmd_tools 读回来逐个渲）：Yustiel 的 26 个标准表情和 11 个过场表情方向、幅度都对；眨眼闭对眼（ウィンク = 左眼）。
- 跳舞视频（手势舞，MMD 式物理）：Yustiel 裙子、长袖、头发物理正常，背面看头发沿后背摆动不穿背。
- 7 位全部用最终版重新渲了手势舞视频和表情一览（放在各自的 PMX 文件夹里）：Hadar 的裙子按腿拟合后从头到尾挡在腿前（拟合前第 110 帧起整条腿露在前面）；
  Urd 的松鼠坐在肩上不动；Siel 缩到正常身高后披帛、长裙物理正常；Snotra 脸上的金属饰件不再发黑。
  `cloth_check_pmx.py`：挨着腿却不撞腿的刚体 Hadar 4 → 0、Leda 7 → 0、Yustiel 6 → 0、Satia 2 → 0、Snotra 1 → 0（Siel 皮肤和衣服共用材质，没拟合，39 个照旧）。
- Leda 的 AI 放大版：衣服的布纹、缝线、镶边更清楚，深色布条上多了原图没有的细线（AI 补画的）；脸部变化不大（`贴图对比_游戏原图_AI放大.jpg`）。

## 2026-10-31 — Vindictus 北美服：新导出流程 `scripts/vindictusna`（19 位女角色，高清材质 `.blend` + XPS + PMX，带各自体型和表情）；眼睛修好：补全眼白、眼球转动中心、4 位两只眼挂在同一根眼骨上

**新增**

- 用户 10-25 自己装好北美服（`D:\vindictus\appdata\en-US`），要一个导出模型的脚本：高清材质，Blender、XPS、PMX 三种格式。
- `scripts/vindictusna/`（详见该目录的 `README.md`）：
  - `hfs.py` / `hfs_emu.py`：包是加密压缩的 `.hfs` v4。用 Unicorn 模拟器跑游戏自己的 `bin\FileSystem_Stdio.dll`，由它解出目录和文件；
    目录共 4,369 个包、205,934 个文件（`python hfs.py --catalog`，10 个进程约 11 分钟）。
  - `source_mdl.py`：Source `.mdl` v44/45 + `.vvd` + `.dx90.vtx`，包括表情（flex）。
  - `looks.py`：19 位女角色各一个默认外观（脸、发型、服装、颜色）。游戏里缺贴图的脸借别人的，逐条写进 `.blend` 的「说明」。
  - `build_blend.py`：按游戏着色器还原材质（染色遮罩 → `VindDye` 节点组、皮肤次表面散射、头发各向异性高光、眼睛投影虹膜）；
    每位角色的体型文件 `csf/bodyshape_<角色>_default.fig` 烘进网格；flex 做成形态键。
  - `export_model.py`：`python export_model.py <角色> [--xps] [--pmx]`，`--all` 导全部；另有 `--outfit` `--hair` `--head` `--nude`
    `--variant` `--redo` `--prepare-only` `--no-figure`。
  - XPS：`export_xps_blender.py`，经 blender2xps，骨骼改成 XPS 标准名。
  - PMX：`export_pmx_blender.py`，走星刃 / ROE 那条 Biped 链（IK、身体刚体、胸部和衣摆物理）；flex 做成 MMD 标准表情
    （まばたき、笑い、ウィンク、あいうえお 等，原始 flex 也保留）。
  - `html/make_gallery.py` → `html/index.html` 画廊；`overview.py` → `E:\game_export\VindictusNA\_overview\女性角色_效果总览.png`。
- 导出结果：`E:\game_export\VindictusNA\<角色>\{blend,xps,pmx}\<外观>\`，19 位，约 0.9 GB。

**修复**（用户 10-25：「眼睛的材质好像有问题」）

- **PMX 转眼时眼眶发黑**：游戏的眼球贴图只有眼皮露出的杏仁形是白的，其余是黑的。眼皮阴影烘在了贴图里；游戏里眼球不转，只移动投影的虹膜，
  所以看不出来。`textures.fill_sclera` 另做一张完整眼白，`.blend` 的眼睛材质用节点 `FullSclera` 切换（默认 0 = 游戏原样），
  XPS / PMX 导出时自动切到 1。
- **转眼时眼球从眼皮里甩出来**：眼球网格只是前半个球壳，共用脚本按整球估的转轴落在角膜上。`fix_eye_pivots` 改用球面拟合的球心，
  多数角色往后挪 17–21 mm。
- **艾莉莎、萨恩、纱妮娅、泰莎的两只眼挂在同一根眼骨上**：`scripts/stellarblade/export_pmx_blender.add_eye_bones` 按「在头骨哪一侧」
  分左右眼，头骨位置是在循环里读的。第一只眼建骨时切过一次编辑模式，Blender 重建了骨骼，之前拿到的头骨引用就指向已释放的内存
  （在艾莉莎上实测读出 (-0.55, -0.03, 1.08)，是别的骨骼的位置）。Vindictus 每只眼球是单独的网格，第二只眼就按这个乱值分了边。
  现在头骨位置在循环前读一次；两只眼在同一个网格里的模型（星刃 Eve）结果不变。`fix_eye_pivots` 加了检查：必须正好两只眼、
  拟合半径 5–30 mm，否则报错，不会悄悄导出坏眼睛。
- 泰莎补上表情（她是第一批导出的，当时还没有表情代码）。

**用户如何操作**

- 单个角色：`cd scripts\vindictusna`，`python export_model.py lynn --xps --pmx`。
- 全部：先单进程 `python export_model.py --all --prepare-only --redo`，再分几组并行 `python export_model.py <几位角色> --redo --xps --pmx`；
  完了 `python html\make_gallery.py --force`、`python overview.py`。
- 已导出的 19 位都换成了修好眼睛的版本，直接打开即可；画廊是 `scripts\vindictusna\html\index.html`。

**实现原理与兼容性**

- 北美服和国服的 `FileSystem_Stdio.dll` 逐字节相同，设置 `VINDICTUS_DIR` 也能读国服。
- 共用脚本只是把一行挪到循环前，星刃的导出结果不变。

**验证**

- 18 位用最终代码重导（4 组并行约 17 分钟），XPS、PMX 全部成功，网格没有撕裂。修正眼骨后，那 4 位只重导了 PMX：
  左右眼各 161 个顶点，拟合半径 17–19 mm。
- 19 个 PMX 都用 `scripts/stellarblade/preview_pmx_blender.py` 渲染了视线、表情、带物理跳舞：两只眼一起转，眼白完整，没有报错；
  刚体离胯部最远 1.16 m，是丹雅拖地的和服下摆，没有飞出去的。

---

## 2026-10-25 — AION2：导出三位有名字的女性（Yustiel、Leda、Siel）；新画廊页（页首写好导出脚本怎么用）；`list_models.py` 能判断 NPC / 怪物的性别；修好 NPC 眼睛全黑、头发套错材质、眉毛重复

**新增**

- 用户问 AION2 有多少个女性角色，然后要导出 Yustiel、Leda、Siel 看看，再建一个画廊，画廊里写好导出脚本怎么用。
- 导出：`E:\aion2_exports\blend\NPC_Yustiel_01\`（Yustiel，白发、金色礼服）、`NPC_Leda_01\`（Leda，绿袍披风、浅金长发、头冠）、
  `NPC_Siel_01\`（Siel，过场动画里的金色女神，光环头冠、面纱、发光的眼睛）。
- `list_models.py`：
  - 游戏只给玩家部件标了性别（GF / GM）。NPC、怪物、过场模型按四条依据判断，先成立的算数：
    名字里的 `F` / `M` 词，以 F / M 结尾的词（`VillagerF`、`ShugoAF`），网格引用了玩家女性部件（包头的导入表），骨架里有女性胸部骨；
  - 名字或文件夹里有 Kid / Child 的标成儿童，不算女性；
  - 结果缓存在 `_meta\aion2_genders.json`，按类名缓存的签名失效；
  - 新选项 `--women`（只列女性）、`--find 词…`（按名字找，支持通配符）、`--regender`（重新判断）；
  - `--catalogue` 写出的总目录每个模型多了 `sex` / `child` / `why`；写文件改成先写临时文件再替换，失败时不会留下半个文件。
- 新 `scripts/aion2/html/make_gallery.py` → `scripts/aion2/html/index.html`：
  - 页首「怎么导出模型」：最短的三条命令，然后第 0–4 步（准备什么、带「本机已有 / 本机没找到」标记；怎么找模型、id 规则、「女性」怎么认的；
    导出命令做了什么和实测的终端输出；结果在哪、怎么打开；出问题时终端里的话是什么意思），最后是已知的不足；
  - 已导出的模型一张卡片：预览图、部件、骨骼数、顶点数、重做命令、`.blend` 位置，背面 / 脸部 / 近景图的链接；
  - 全部 6,426 个模型一张表：搜索、类别按钮、「只看女性」「只看已导出」，每行一个「复制命令」；
  - 缩略图写在 `E:\aion2_exports\_meta\gallery\thumbs\`，页面用 `file://` 链接，不往仓库放游戏素材。

**修复**

- **NPC 的眼睛全黑**（Yustiel）：材质参数 `Iris_Scale` 越大虹膜越大，原来当成了 UV 缩放（虹膜半径 = 0.47 / Iris_Scale）。
  - 只有默认脸 `GF_Head_001`（1.75）看起来对；材质的默认值 0.7、`GF_Head_002` 的 0.98、Yustiel 的 0.8 都让虹膜比眼睑开口还大。
    用射线测过头部网格：眼球能看见的部分在 UV 上横向约 ±0.25、上下约 0.1，玩家和 NPC 的眼球 UV 一样；
  - 现在虹膜半径 = `IRIS_UV_PER_SCALE` × Iris_Scale（常数按 1.75 时保持原样来定）；瞳孔用材质的 `Pupil_Color`（Yustiel 是深灰）。
- **NPC 用玩家发型时头发套成了衣服的材质**（Leda）：
  - UE Viewer 给出 `material_0` 时，原来到网格文件夹里猜材质，猜中了裙子；
  - 现在先看网格包头的导入表：Leda 的头发引用 `GF_Hair_402/Materials/MI_GF_Hair`；
  - 游戏包里这个文件实际叫 `MI_GF_Hair_402`（导入名和文件名对不上），同文件夹按名字前缀找到它；
  - 同名的材质实例（每款发型都有一个 `MI_GF_Hair`）按路径区分，`bake_materials.bake(..., rels)` 用路径找，不再按名字取第一个。
- **眉毛**：NPC 的脸有自己的贴图时材质里 `Use_EyeBrow = 0`（Leda），眉毛已经画在贴图上，不再按继承来的编号再画一对；
  `EyeBrow_NUMBER_Texture` 是单张眉毛贴图时直接用，不当成贴图数组去找第 N 张。

**用户如何操作**

```powershell
cd E:\code\othercode\ripper_tpose\scripts\aion2
python list_models.py --women --kind npc                 # 女性 NPC
python list_models.py --find yustiel leda siel           # 按名字找
python export_model.py NPC_Yustiel_01                    # 导出一个
python html\make_gallery.py                              # 生成 / 刷新画廊：scripts\aion2\html\index.html
```

**实现原理与兼容性**

- 默认脸 `GF_Head_001` 的眼睛贴图和改之前逐像素相同；天使时装 + 308 号发型在新目录重导，材质名和类型和原来一致（头发现在从导入表找到同一个材质）。
- 以前导出的玩家模型都用默认脸，不用重做。
- 判断性别不改原有的 `gender` 字段（只有 GF / GM），另加 `sex`。

**验证**

- 三个模型的预览图都看过：Yustiel 银灰虹膜、深灰瞳孔；Leda 长发是发型材质（浅金），不再是布料；Siel 一个网格 110,125 个顶点、294 根骨骼。
- 按说明在一个全新的空导出目录里从头跑：`list_models.py --scan` 53 秒，`export_model.py NPC_Yustiel_01` 111 秒，终端输出原样放进了画廊。
- 画廊：用无界面的 Edge 截整页图检查版面；用测试脚本点按钮：搜 `leda` → 1 张卡片、22 行；「只看女性」+「NPC」→ 83 行；
  再加「只看已导出」→ 2 行。
- 性别判断：NPC 里成年女性 83 个（含修果族、Shulack 等非人类），怪物 / Boss 22 个；
  对比第一版规则，改顺序后修正了 4 个修果族男性的过场发型（原来按引用的部件误判为女），`Child` 文件夹里的 `NPC_Common` 改标为儿童。

---

## 2026-10-25 — ROE Game Materials：一个模型上几个角色的材质都能换成游戏材质（换装混搭、full 的身体），换成游戏材质后「衣服非表示」照样管用

**新增 / 修复**

- 用户：「把 `_混搭\a08_full_穿g05衣服_v2\` 这个模型恢复材质的时候，只把 a08 变高清材质了，g05 的材质没变」。
- 原因：
  - 插件只按模型名认一个角色（a08），只读 a08 的游戏材质数据；
  - g05 的 37 个材质（贴图 `pc_g05_hd_body_1__pmx_diffuse`）在里面找不到；
  - 身体 `pc_a01_nk_body`（a08 用的是家族底模 a01 的身体）也找不到；
  - 这些都留成了 MMD 着色，50 个材质只换了 7 个。
- 修好：本角色数据里找不到、贴图名又写着别的角色的材质，去那个角色的数据里找。这个模型现在换了 46 个，面板显示「角色 a08 + a01×2 + g05×37」。
  - full / 裸体版的身体（家族底模的）以前没换上游戏材质（查过 a08 full：两份身体都是 MMD 着色），现在也换。
- 「衣服非表示」：游戏材质以前不管 mmd_tools 的透明度。
  - 拉表情时，换过游戏材质的衣服不会消失；
  - 身体换上游戏材质以后，裸体那份默认就会露出来。
  - 现在游戏材质跟着 mmd_tools 的透明度和材质表情走。
  - 「换上游戏原始材质」会先绑定 mmd_tools 的表情滑块。
- 插件 0.1.0 → 0.1.1。

**用户如何操作**

- Blender 要重启，或者在插件列表里把 ROE Game Materials 关掉再打开，再点「换上游戏原始材质」。
- 自己在 mmd_tools 里解绑、重新绑定过表情滑块的话，点一下「游戏材质」按钮重新接上。
- b08_outfit1、k03、k07 的 full / 裸体版，换上游戏材质后脖子可能有色差（补全身体时调过的肤色游戏材质里没有），这几个用 MMD 着色或存档的 .blend。

**实现原理与兼容性**

- `hq_materials_blender.apply()`：
  - 先按模型的角色找；
  - in_place 模式下，没找到的材质按贴图名里的角色代号（`pc_<代号>_`）读那个角色的数据再找；
  - 每个角色一份数据、一个 Builder；
  - 报告里多了 `characters`（每个角色多少个材质）。
- 批量导出（非 in_place）不做这一步，行为不变。
- 游戏材质的透明度乘一个 `hq_alpha_mmd` 节点，接 mmd_tools 着色器的 Alpha 输入（绑定后是 `mmd_bind*` 表情节点，没绑定时是材质透明度）。
  - mmd_tools 绑定、解绑会换掉这些节点，所以 `set_mode()` / `apply_params()` 每次都调 `sync_mmd_alpha()` 重新接上；
  - 没有 mmd_tools 着色器的材质（XPS、FBX）不加这个节点。

**已执行的验证**

- 混搭模型：
  - 改前 7 个、改后 46 个，g05 的 37 个材质全部是游戏材质（`pc_g05_hd_body 1/2` 是 pbr，`pc_g05_hd_skin` 是 skin），错误 0；
  - 默认状态两套衣服都显示、裸体那份不露；拉「衣服非表示」= 1，a08 的衣服消失、裸体穿 g05，全是游戏材质；
  - 先换材质、解绑、重新绑定、点「游戏材质」，结果一样。
- 普通 a08 full：7 → 9 个（两份身体）。
- 普通 g05（没有别的角色、没有材质表情）：改前改后四个角度的渲染逐像素相同。
- 对比图：`_混搭\a08_full_穿g05衣服_v2\游戏材质_改前改后.jpg`。

---

## 2026-10-25 — 换装：g05 的衣服穿到完整 a08 full 里的裸体那份身体上，用插件 0.2 重做（`_混搭\a08_full_穿g05衣服_v2\`）

**新增 / 修复**

- 用户更正：要的是完整的 a08 full（贴合自己衣服的身体、裸体、a08 自己的衣服都在），g05 的衣服贴在裸体那份身体上。
  上一条的 a08 裸体模型版是我理解错了，文件留着，不要可以删。
- 成品在 `E:\game_export\RiseOfEros\_混搭\a08_full_穿g05衣服_v2\`：
  - `pc_a08_hd_full_穿g05衣服_v2.pmx`：a08 full 裙子碰撞修正版原样保留，加上 g05 的整套衣服（37 个材质）；
  - `textures\`、`静止_两套衣服.jpg`、`静止_只穿g05衣服.jpg`、手势舞视频（「衣服非表示」= 1）；
  - 胸部修正前后的放大图和对比视频，文件名带「在a08裸体模型上渲染」：同一个裸体网格、同一套衣服、同样的修法。
    在 Blender 里渲 full 版，旧版的问题只在胸带边上有一点粉，所以改用 a08 裸体模型那组，那里看得清楚。
- 和 10-24 的 `a08_full_穿g05衣服` 比，衣服位置一样，贴身部分换成了跟着裸体那份皮肤动的权重：
  「衣服非表示」= 1 跳舞时，胸带下面顶出来的皮肤从每帧 108.3 个顶点（最深 6.3 mm）降到 1.0 个（最深 1.0 mm）。

**用户如何操作**

- 默认两套衣服都显示，挑零件同 10-24（PMXEditor 按材质删，或 Blender 删面再导出）。
- 拉「衣服非表示」= 1：a08 自己的衣服藏起来、换成裸体那份身体，g05 的衣服穿在上面。

**实现原理与兼容性**

- 换装插件 0.2 的默认设置；目标身体自动认 `pc_a01_nk_body_nude`。
- 10-24 用 0.1 做的那份留着没动。

**已执行的验证**

- a08 full 的 86484 个顶点位置、权重全没变，62 个表情、95 个刚体、97 个关节都在；g05 衣服顶点位置和 10-24 版一致，7532 个换了权重。
- 胸部（`chest_clip_blender.py --body pc_a01_nk_body_nude`，手势舞）：10-24 版 108.3 → 新版 1.0 个 / 帧。
- 腿（`skin_clip_blender.py --surface pc_a01_nk_body_nude --bones riband`）：手势舞 24.4 → 24.3，八方来才 31.8 → 31.6，没变坏。
- 看过默认、「衣服非表示」= 1 两种状态的静止图，和「衣服非表示」= 1 的手势舞视频。
- 胸带画成不透明的纯绿色再渲：两个模型都看不到皮肤盖在胸带上面。
  粉色是皮肤穿过双层胸带的里层，隔着半透明的外层透出来的；测量算的也是穿过里层。
- 贴衣服那份身体画成绿色、拉「衣服非表示」= 1：一点绿都看不到，确实藏住了，看到的是裸体那份。
  full 版旧版在 Blender 里粉色淡的原因没有查清。

---

## 2026-10-25 — Rise of Eros：抽奖开场的女孩（pc_gacha01）导出 .blend + PMX

**新增**

- 用户：「目前ROE抽奖的动画是用的谁的身体」→ 查了游戏的抽奖场景 `scene_meta3d_gachaintro.ab`：模型 `pc_gacha01` 是拼的——
  身体和头是 Miri（e01）的裸体网格（逐顶点一样，去掉了狐狸耳朵），皮肤、脸、眉眼是 Lynn（j）的材质，头发是 Keleira（k01）的发型，
  泳衣是 Miri 那套泳衣的网格换了抽奖专用贴图，再加一条项链。10-17 的更新没动它。
- 用户：「导出blend和pmx看一下」→ **`scripts/riseoferos/gacha_model/`**：`export_gacha_model.py` 一条命令出 .blend（游戏原始材质）
  + PMX（和套装、裸模同一套转换；泳衣带「衣服非表示」）+ 可选跳舞预览；`inspect_bundle_renderers.py` 读一个场景 / 预制体里每个渲染器
  画的网格、材质、贴图各在哪个包。成品 `E:\game_export\RiseOfEros\_抽奖模型\`。
- 牙齿单独一个材质（`pc_common_tooth`）；之前导出的 ROE 模型都没有，牙齿和脸共用贴图（这次只改了这个模型）。

**踩过的坑**（README 里有细节）：包里模型的渲染器挂的是占位材质，真材质在场景 / 预制体上；两件泳衣是单独的根、各带一小段骨架；
ROE 插件导入时把小于 0.5 m 的零件当厘米单位放大 100 倍；上衣 FBX 的网格停在 Y 轴朝上（躺在地上），按离身体表面最近的摆法转回；
裸模拆身体槽按网格名找身体贴图；`hq_material_data.py` 按角色编号挑包，换成固定清单；空场景存的 .blend 没有活动物体，PMX 那步报错。

## 2026-10-25 — PMX 待做清单；新插件 PMX Expression Transfer：把一个 PMX 的表情移到另一个 PMX 的脸上（FF7 系第一批）

**新增 / 修复**

- 用户：「检查一下现在的对pmx的处理，还有哪些是关键的方向还没做的」→ 盘点后列成 `docs/pmx-todo.md`（8 项：MMD 本体验证、MMD 里的材质、
  换装换头的后半程、PMX 覆盖面、表情、SDEF、动作适配体型、标准化小缺口 + 整批体检）；用户：「每次问下我再挑着做」。
- 用户：「表情单独写个blender插件来做吧，继续做表情」→ 选了「新插件：PMX 表情移植」。
- **新插件 `scripts/blender_addons/pmx_expression_transfer/`**（侧栏 MMD 页签「表情移植」；命令行 `cli.py`；共用 `pmx_outfit_transfer/core.py`
  的底层；本机已用目录联接装进 Blender 3.6）：
  - 两张脸各自从正面找眼睛开口（眼球比皮肤靠前的区域，眼睛是洞或眼窝封闭都行）、眼皮边缘、嘴唇缝（又窄又深的谷）、鼻尖；
    上下眼皮、上下唇按沿皮肤的距离分区；
  - 来源的脸经二维特征对应 + 三维薄板样条弯到目标上，目标每个皮肤顶点取同区最近点，位移乘弯折的雅可比；
  - 眨眼按「上下眼皮距离 / 睁眼距离」逐点对齐来源，眼皮不比原样更深地进眼球（按眼球网格，离得远的留 0.8 mm）；
  - 找不到可靠对应的皮肤（嘴唇内侧卷进嘴里很深的那片）用调和插值；
  - 睫毛眉毛一根一块跟根部的皮肤，挂在眼皮上的绕眼球中心随眼皮转；下牙、舌头随来源下牙的刚体运动（绕中心的转角不变，中心按比例换算）。
- 成品 `E:\game_export\_表情移植\`：FF7R Tifa 试做的 43 个游戏表情 → CCFF7R Aerith、FF7 Rebirth Tifa（mod1083），各带对照图和跳舞视频；
  另有 Vindictus Fiona → FF7R Tifa 的跨游戏对照图；`说明.md`。
- 顺手修：`scripts/README.md` 里 10-24 加的换衣、换头两行，路径 `scripts\blender_addons` 的 `\b` 被写成了退格符。

**用户如何操作**：Blender 侧栏 MMD →「表情移植」，填来源 / 目标 PMX，「读取表情」，「移植表情」；
或 `blender -b --factory-startup --python cli.py -- 来源 目标 输出`。用法见 docs/pmx-expression-transfer-usage.md，原理见 docs/pmx-expression-transfer.md。

**原理与兼容性**：只读写 PMX，普通 Python（numpy）也能跑；源和目标不动，输出不覆盖。要有眼球网格；材质表情、UV 表情、伸舌头不搬。

**验证**：
- 自检（Tifa → Tifa，29 个标准表情和游戏原版逐顶点比）：脸皮中位 0.00 mm；睫毛眉毛中位 0.06–0.54 mm、95% 2.25 mm 内；口腔中位 0.01–0.33 mm。
- 跨游戏（Fiona → Tifa）：眨眼合眼后眼球露出的像素 17 / 0，游戏原版自己是 54–95。
- 插件的按钮在无界面 Blender 里跑通（读取 43 个 / 默认勾 29 个、勾选、移植、导入、面板绘制）。

## 2026-10-25 — 换装插件 pmx_outfit_transfer 0.2：g05 的整套衣服穿到 a08 的裸体模型上；新选项「贴身部分跟着皮肤动」（默认开）；裸体模型也能有「衣服非表示」

**新增 / 修复**

- 用户：「g05的衣服，穿在a08的nude的body上面，再做一个」。成品在 `E:\game_export\RiseOfEros\_混搭\a08_nude_穿g05衣服\`：
  - `pc_a08_hd_nude_穿g05衣服.pmx`：a08 的裸体模型（`pc_a08_hd_nude.pmx`）加上 Luf g05 的整套衣服，按挂的骨头拆成 37 个材质；
  - a08 的大剑也在，表情「武器非表示」可以藏；
  - 新表情「衣服非表示」：拉到 1，g05 的衣服全部藏起来；
  - `textures\`（实拷贝）、两张静止图、一张胸部放大对比图、手势舞视频、胸部修正前后对比视频。
- 换装插件新选项「贴身部分跟着皮肤动」（`follow_body`，默认开）：
  - 离目标皮肤 1.5 cm 以内的衣服改用皮肤在那里的权重，再往外 2 cm 渐变回衣服自己的；
  - 挂在衣服物理骨上的份额（前片、披帛、吊坠）不变，目标的身体一点不动。
  - 原因：沿用 g05 胸带的权重时，跳手势舞，胸带下面的 a08 皮肤每帧有 111.6 个顶点顶出来（最深 6.4 mm，乳头从白色胸带里露出来）；
    开了以后每帧 1.5 个，最深 1.3 mm，都在吊坠根部（那里的胸带有 0.35 挂在吊坠链上，照旧保留）。
  - full 版的修法（`pmx_body_follows_cups` / `pmx_body_cover_cups`）改的是身体。在裸体模型上，删掉胸带或者拉「衣服非表示」以后胸会变形，所以这里不用。
- 「加进『衣服非表示』」：目标没有这个表情（裸体模型）时，新建一个只管新衣服的材质表情，放在表情面板「其他」里。
- 插件 0.1.0 → 0.2.0；命令行加了 `--no-follow-body`、`--follow-reach`、`--follow-fade`。

**用户如何操作**

- 打开成品 PMX 挑零件，做法同 10-24：PMXEditor 里按材质删，或者在 Blender 里删面再导出。
- 想看裸体：表情「衣服非表示」拉到 1。
- 插件面板「换装（服装移植）」多了「贴身部分跟着皮肤动」和两个距离；「穿到」可以直接选裸体模型。
  关掉「贴身部分跟着皮肤动」，结果和以前完全一样。
- 10-24 的 `a08_full_穿g05衣服` 是用旧版做的，胸带下面还会顶出来，要修就用新版重新换一次装。

**实现原理与兼容性**

- `core.transfer` 在拟合之后，对每个衣服顶点：
  1. 找目标裸体上最近的点（三角形 + 重心坐标）；
  2. 按距离算跟随比例 r（1.5 cm 以内 1，再往外 2 cm 降到 0）；
  3. 挂在衣服物理骨上的份额原样保留，其余份额按 r 从衣服自己的骨头换成皮肤的权重（三个顶点按重心坐标混合）；
  4. 取最大的 4 根骨，写成 BDEF1 / 2 / 4。
- 衣服物理骨 = 跟着衣服搬过来、挂着动态刚体的骨，以及它下面的骨。胸骨配到了目标的胸骨上，不算衣服物理骨，所以胸带会跟着皮肤走。
- 物理骨的份额一开始也跟着换过（试做的第二版）：胸部能到 0 个，但吊坠根部那几排胸带挂吊坠链的 0.35 被冲淡成 0.12，前片顶端也一样，
  吊坠、前片就带不动衣服了，没有采用。
- 换头插件 `pmx_head_swap` 用到的 `core.py` 函数没有改。
- 碰撞体：插件不动碰撞体。试过换装后再跑 `cloth_collision_pmx.py --skin pc_a01_nk_body,pc_a_nk_face --thigh-halves`：
  - 前片、披帛穿进腿反而变多，每帧从 10.8 / 14.8 个变成 26.2 / 41.1 个（手势舞 / 八方来才）；
  - a08 裸体原来的腿部碰撞体比皮肤胖，小腿半径大 2 cm，能把布挡在外面；
  - 没有采用。

**已执行的验证**

- 静止：衣服陷进 a08 皮肤超过 2 mm 的顶点 169 个。g05 原版对自己贴身那份身体是 110 个，最深的都是缠在前臂上的披帛，两边一样。
  胸、腰、小腿、脚、前臂近景都没有皮肤露出来。
- 胸部（`chest_clip_blender.py`，手势舞）：111.6 → 1.5 个 / 帧（最多 5 个，最深 1.3 mm），851 对。
- 腿（`skin_clip_blender.py --bones riband`）：手势舞 10.7、八方来才 14.5 个 / 帧。g05 full 修正版自己是 21.6 / 13.2。
- 不动目标：a08 的 45875 个顶点位置、权重全没变；衣服顶点的位置和不开新选项时一样。
- 权重：7532 个衣服顶点的权重变了，没有一个权重和不为 1 或骨头越界。
- 「衣服非表示」：37 个偏移全是 g05 材质，透明度 ×0，在表情显示枠里。
  Blender 里用 mmd_tools 的滑块拉到 1，g05 的衣服全部消失（`静止_衣服非表示.jpg`）。
- 回归：
  - `--no-follow-body` 做 g05 → a08 full，和 10-24 交付的 PMX 逐字节相同；
  - full 目标用默认选项、加 `--hide-morph 衣服非表示_材質` 都正常；
  - Blender 3.6 后台启用插件 0.2.0，「读取源模型的材质 → 换装 → 导入场景」都通过。

---

## 2026-10-25 — 新游戏 AION2（永恒之塔 2）：全游戏模型清单 + 一条命令导出带材质的 .blend（`scripts/aion2/`），测试角色：女性天使时装；裸体版本 `GF_Nude`（游戏没有裸体，用时装皮肤和商店人台拼出来）

**新增**

- 用户问 AION2 有多少个模型，要写成提取脚本并导出一个女性角色做测试。
- `aion2_pak.py`：读 282 个 IoStore 容器（245 个 AES 加密），合并成一张路径表（共 710,336 个文件）；解析 UE 5.3 zen 包头，
  类名从 `global.utoc` 的脚本对象表查，不需要 usmap。
- `list_models.py`：`--scan` 读全部 480,500 个包头（6 个进程约 30 秒），按游戏的拼装方式分类：
  全游戏 9,822 个骨骼网格、9,610 个静态网格，归成 6,426 个模型。其中：
  - 女性：编号盔甲 145、时装 97、帽子 99、发型 103、脸 59；
  - 男性：盔甲 150、时装 100、发型 102、脸 61；
  - 武器 1,013、怪物 820、NPC 268。
  - `--resolve` 列出一个模型的部件，`--catalogue` 写出全部清单。
- `export_model.py <模型>`：UE Viewer 逐个导出部件 → `bake_materials.py` 烘焙材质 → Blender `build_blend.py` 拼成 `.blend`，
  渲染正面、背面和脸部预览。`--head` / `--hair` / `--variant` / `--keep-hair` / `--force` 可调。
- `bake_materials.py`：把运行时合成的角色材质烘成普通 PBR 贴图：
  - 盔甲染色：`Cstm` 遮罩 × `CustomMask*_Color`，金属和粗糙度按遮罩通道调，`SE` 自发光；
  - 皮肤；
  - 脸加眉毛（眉形图集按编号取，贴到估算位置再镜像）；
  - 程序化虹膜；
  - 睫毛壳；
  - 头发（发片颜色，透明度按 `OpacityFar` 放大）。

**修复（开发中发现并已写进脚本）**

- 头发图集上半张是发片、下半张是头皮，游戏材质把 UV 的 v 压成一半。直接用原 UV 时发片下端会落在头皮色块上，出现深色方块
  （203 / 208 / 412 号发型）。`build_blend.py` 改写头发 UV：`v' = 0.5 + 0.5·v`。
- 很多发型的材质槽 UE Viewer 只给出 `material_0`。`export_model.py` 到网格旁边的 `Materials\MI_<网格名>` 找材质实例，导出并改名。
- 全封闭头盔里长发穿模：读头盔 `EPS_*_Helmet` 的名字表。
  - 写了发型（如 `GF_Hair_009`）就换成那款；
  - 写了 `_Clip` 平面就删掉平面头顶一侧的头发。

**裸体版本（用户选了"4 做裸体版本"）**

- 游戏里没有裸体模型：
  - 底模是默认衣服和紧身裤；
  - `GF_RootMesh` 是 1,120 面的低模代理；
  - 商店人台是完整裸体，但网格不同（差 0.7–1.4 cm），手臂截断。
- 实测（172 个女性时装部件）：
  - 时装的皮肤来自同一个原始身体，内部顶点位置相同；
  - 但每套都沿自己的布料边缘切开，切口顶点各不相同，三角剖分也不同。合并所有时装的面会得到 23,734 条非流形边，所以只能"一件做底子，补洞"。
- 新 `nude_survey.py`：量底子（内衣时装）的开口，把各套时装露出的皮肤按部件存成参考（`_meta\aion2_nude_GF_guides.npz`）。
- 新 `nude_body.py`（`build_blend.py` 调用）：
  - 罩杯、背带缝：封口、细分、平滑，再投影到洞口偏差最小、能覆盖洞的那一套时装皮肤上；
  - 内裤区：切人台的面，DTW 对应后拉链式缝合，贴回露出最多那块皮肤的时装，整片平滑；
  - 颜色：内裤区跨 UV 岛，用洞口贴图色扩散成顶点色（单独材质 `GF_BaseBody_fill`）；
  - 清理：重复面、退化面、非流形边。
- 开发中试过、留成开关并在注释里写明问题的做法：
  - 多套时装下身混拼：碎片、乱洞；
  - UV 覆盖去重：锯齿；
  - 全部皮肤当一个参考：罩杯坑洼；
  - 从零封口再投影：碎片；
  - `bridge_loops`：裆部扭；
  - 按序号配对：剪切；
  - 纯弧长对应：整片滑动。

**用户如何操作**

```powershell
cd E:\code\othercode\ripper_tpose\scripts\aion2
python list_models.py --scan
python list_models.py --kind costume --gender GF
python export_model.py GF_Angel_01 --hair GF_Hair_308
python nude_survey.py --gender GF --write
python export_model.py GF_Nude --hair GF_Hair_308
```

结果在 `E:\aion2_exports\blend\<模型>\`。详细说明见 `scripts/aion2/README.md`。

**实现原理与兼容性**

- 密钥放在仓库外：`E:\tools\aion2\_keys\aes_key.txt` 或环境变量 `AION2_AES_KEY`。
  - exe 带 NCGuard 壳，代码在磁盘上是加密的，扫不出密钥；用的是 SCSKiller issue #158（2026-10-12）里公开的那把。
  - 2025-11 Pastebin 上那把对当前版本无效。
- 属性是无版本格式。生成 usmap 要往带反作弊的游戏里注入，有封号风险，没做；模型用 spiritovod 的 UE5 特制版 UE Viewer 导出。
- 新建目录，没改其他游戏的脚本。

**验证**

- 全部 245 个加密容器解开；包头扫描 480,500 个，0 个出错。
- 天使时装 `GF_Angel_01` 导出两份：默认头发和 308 号长卷发。
  - 9 个部件、341 根骨骼；
  - 13 个材质全部烘好；
  - 32 张贴图在 Blender 里全部找得到。
- 9 种发型的头像对比图检查过，没有色块。
- 编号盔甲 GF_0001_T04（换成 009 号发型）和 GF_0010_T05（裁切平面）的预览检查过，头发不再从头盔里穿出来。
- 裸体 `GF_Nude__Hair_308`：
  - 除脖子外没有开口，非流形边 0 条；
  - 胸部、骨盆、裆部都从正面、背面、侧面、下方，以带贴图和纯几何两种方式看过近景。剩下的是后腰内裤线和臀沟顶端很淡的痕迹。

## 2026-10-25 — ROE 画廊：魔化套装卡片上过时的「缺图」去掉 8 张，生成脚本不再把它带回来；`fix_suit_slots_blender.py` 修好 e01 / f01 魔化耳朵没有材质的 bug

**新增 / 修复**

- 用户问 a01_fm 是什么模型，看到卡片上的「缺图 1」，同意去掉过时的角标并改生成脚本。
- 查明：12 张魔化（fm）卡片都标着尖耳朵 `FMRear_L/R` 缺基色贴图。用 Blender 逐个打开 E 盘的 .blend 看：
  - a01 b01 c01 d01 g01 j01 l01 m01 这 8 套，耳朵早就是本角色脸部的游戏材质（10-01 / 10-02 修的），角标是拼装记录留下的；
  - e01、f01 两套耳朵**没有材质**（空槽），是 `fix_fm_body_textures` 的 bug，见下；
  - h01、i01 两套当时没转高清（用户的决定），耳朵还是灰色占位材质、还挂在脸颊骨上，角标是真的；
  - k01 的魔化套只有 2 个部件，没有耳朵。
- 画廊：这 8 张卡片的角标去掉，「有缺图告警」35 → 27；e01、f01、h01、i01 保留。
- `make_gallery.py`：
  - 新做的套装卡片：`fix_suit_slots_blender.py` 会补上的部件（它的 `BORROWED`：魔化耳朵、偶像装双丸子，从脚本里读），
    在套装有了 XPS / PMX 以后不再算缺。export_hq 总是先修槽再出 XPS / PMX，而拼装清单里的缺图列表是修槽之前写的；
  - `--recheck-slots <卡片名/通配符>`（新选项）：页面上留着的套装卡片，按卡片链接的 .blend 用 Blender 重查角标里的部件
    （新脚本 `slot_textures_blender.py`，只读），已经有颜色贴图的去掉；`--blender` 指定 Blender。
- `fix_suit_slots_blender.fix_fm_body_textures`：
  - 原来每换一个槽就新建一个叫 `face` / `hair` 的材质。插件的 `albedo_mat()` 建材质前会删掉同名的，
    前面换好的槽、还在共用那个材质的槽都跟着变空；
  - e01、f01 的耳朵（物体名排在身体前面）就这样空了：e01 预览里是白耳朵；f01 的魔化身体自带位置相同的耳朵，挡住了看不出来；
  - 现在先收齐要换的槽，每种材质只建一次。

**用户如何操作**

- 打开画廊，魔化卡片里只剩 e01 / f01 / h01 / i01 标着「缺图」。
- 以后要重查某些套装卡片：`python scripts\riseoferos\html\make_gallery.py --relayout --recheck-slots "*_fm"`。
- e01、f01 两套要修，得重出 .blend / PMX / XPS，会覆盖 E 盘文件，等用户决定。

**实现原理与兼容性**

- `recheck_slots()` 只查角标里列出的部件（物体名去掉 `_obj001`）。每个材质槽都有颜色贴图才算：
  游戏材质看 `hq_albedo` 节点，其他材质看接到 Principled「Base Color」上游的图片；空槽不算；找不到的物体留在角标里。
- 新卡片的规则只去掉 `BORROWED` 的部件；镜片、乳胶第二层这些本来就没有颜色贴图的照旧标出。
- `fix_fm_body_textures` 改成两步：先收集，再按材质类型各建一次。换出来的材质名和以前一样。
  后面的游戏材质步骤按（游戏材质, UV 层）各建一份，耳朵（UVMap）和身体（UV0）不会串。

**已执行的验证**

- Blender 逐个打开 13 套魔化 .blend 查耳朵：8 套是脸部游戏材质，e01 / f01 空槽，h01 / i01 灰色占位，k01 没有耳朵。
- 在页面副本上跑 `--recheck-slots "*_fm"`：正好清掉那 8 张，其余 4 张不动。
  - 页面差异只有这 8 张卡片、头部「有缺图告警」35 → 27 和附录一行；
  - 352 张卡片、1829 个文件链接都在。
- 新卡片规则用合成清单测过：有 XPS 的魔化套不再标耳朵，没有 XPS 的照旧标，镜片照旧标。
- `fix_fm_body_textures` 用合成场景测过（耳朵和脸共用家族的 `face`）：
  - 旧版换第一个槽就报 `StructRNA of type Material has been removed`；
  - 新版两只耳朵、脸、头发都换成了魔化贴图。
- 在 e01 / f01 魔化 .blend 的副本上跑修好的脚本：两只耳朵都换成了各自魔化脸的游戏材质。E 盘文件没动。

---

## 2026-10-25 — ROE 画廊：68 个套装集中到页面下方的「套装」区；`make_gallery.py --relayout` 不读导出目录，只按页面上已有的卡片重排

**新增 / 修复**

- 用户：「68个套装放到一起 / 放到画廊的一起」。
- `scripts/riseoferos/html/index.html`：
  - 套装卡片不再夹在各自角色的卡片后面，全部放进角色模型和裸模下面的「套装 · 68 套」一节；
  - 按编号排，同一角色的套装挨在一起（13 个角色）；
  - 顶部统计「68 套装 ↓」和工具栏「套装区 ↓」都跳到这一节；
  - 裸模卡片照旧紧跟在各自角色的卡片后面。
- `make_gallery.py --relayout`（新选项）：
  - 不做卡片、不读导出根目录，只把页面上已有的卡片按现在的版面重排；
  - 头部数字重算，「生成于 / 导出根目录」保持页面原样；
  - `--recount` 照样能用；`--fresh` / `--only` 和它不能同时用。
  - 为什么要它：D:\roe_exports 归档后已经清空，原来的合并模式要读 `D:\roe_exports\character_models_manifest.json`，
    没有就退出。E 盘 `_meta` 里那份清单是 10-01 的旧版，拿它跑，页头日期会退回 10-01。

**用户如何操作**

- 打开 `scripts\riseoferos\html\index.html`，点顶部「68 套装 ↓」或工具栏「套装区 ↓」。
- 筛选照旧，两个区一起筛：字母（体型）、角色模型 / 套装 / 裸模、搜索、只看告警。
  - 一个区的卡片全被筛掉，这个区连标题一起隐藏；
  - 在「角色模型」或「裸模」筛选下点「套装区 ↓」，会先把种类筛选换回「全部」再跳。
- 以后只改版面：`python scripts\riseoferos\html\make_gallery.py --relayout`。D 盘有新导出时照旧不加参数（合并模式）。

**实现原理与兼容性**

- `render()` 把 suit 卡片单独放进 `<section class="group" id="suits">` 里的第二个网格。
- 卡片 HTML 本身和缩进都没变，`page_records()` 重读页面时两个区的卡片都读得到，所以合并模式和 `--relayout` 都能接着用。
- 页面脚本：
  - 一个区里的卡片全被筛掉时，整个区 `hidden`；
  - 点 `a[href="#suits"]` 时，种类筛选若是角色模型 / 裸模，先点「全部」；
  - `.group` 有 `scroll-margin-top`，跳过去标题不会被吸顶的工具栏挡住。

**已执行的验证**

- 重排前后同为 352 张卡片（135 模型 + 68 套装 + 149 裸模），卡片 HTML 逐张相同（多重集比较）。
  - 套装区正好 68 张，上面的网格里 0 张套装；
  - 套装按编号排序；
  - 头部数字和 17 个无网格 ID 不变。
- 1829 个 `file://` 链接全部存在。`--relayout` 连跑两次，输出逐字节相同。
- 无头 Chrome 里点筛选（上面的网格 + 套装区）：
  - 初始 284 + 68；
  - 「角色模型」135 + 0，套装区隐藏；
  - 再点「套装区 ↓」恢复成 284 + 68；
  - J 23 + 9；J + 套装 0 + 9；J + 裸模 12 + 0；
  - 搜不到的词 0 + 0，显示「没有匹配的模型」。
- 截图看过页头、工具栏和套装区。

---

## 2026-10-25 — 做裙子物理的插件 mmd_cloth_physics 0.2.3：头发撞不撞身体、碰撞链的限位放宽做成选项；重建默认只建原来有物理的骨头；新工具 `chain_motion_blender.py`（量链尾摆动和抖动）、`cloth_batch_fix.py`（批量另存修正版）

**新增 / 修复**

- 用户：「遇到不同的问题解决后都记录到文档里，并且应该在插件和脚本里想办法兼容或者做成选项」。
- 插件 0.2.3 新增两个选项，默认值等于 0.2.2：
  - `api.setup(hair_collision="none")`（面板「Hair hits nothing」）：头发什么都不撞，和 ROE 导出的原版一样。
    不再贴着肩背打颤，但会穿肩膀、后背；
  - `api.setup(loosen=1.5)`（面板「Loosen colliding」）：会碰撞的链，关节转角限位 × 倍数（最多 90°）。被腿推开的
    裙摆不再撞上限位弹回，代价是摆得更开；
  - `api.setup(legs_inside="collide")`（面板「Inside legs: collide」，同日稍后加，版本号 0.2.4）：一开始就陷在腿部碰撞体里、削细
    也出不来的布照样撞腿，开头几帧被推出来。紧身裙穿腿少很多，但个别模型会拉断关节，要做掉落测试。
- `cloth_rebuild_blender.py`：
  - 默认只重建原来就有动态刚体的骨头（原来的 `--same-bones`，参数仍然接受）；`--new-bones` 才按 `--body-regex`
    重新找衣服；
  - 汇总里列出物理骨头的增减（`physics_bones_added` / `physics_bones_dropped`），有变化时打印
    `PHYSICS BONES CHANGED`；
  - 新参数 `--hair-collision`、`--loosen`、`--legs-inside`。
- 新工具 `scripts/mmd_physics/chain_motion_blender.py`：跳一段舞，逐个链尾量平均偏转、摆幅、每帧变化、抖动指数，
  `--bones auto` 取全部链尾，`--series` 写逐帧转角好画曲线；角度取最短旋转。
- 新工具 `scripts/mmd_physics/cloth_batch_fix.py`：把 10-24 起临时脚本里的批量做法收进仓库。
  - 按检查工具的 JSON 逐个重建（ROE 归档的 `_bustB` / `_full` 布局），布挨着腿、有 full 版的再按裸体贴合碰撞体，
    量原版 / 重建 / 贴合三版，留好的那版，另存 `<名字>_裙子碰撞修正.pmx`，原文件不动；
  - 选项：`--refit auto|always|never`、`--legs-inside auto|never`（陷腿照撞的版本先做掉落测试，稳定才参选）、
    `--margin`、`--legs-min`、`--skin`、`--suffix`、`--addon-dir`（长批量用插件拷贝）、`--skip-worse`（选出的版本
    比原版还穿就不写；默认照写并标记）、`--dry-run`、`--report` / `--report-only`（中文汇总表：每个模型的测量和选择、
    检查工具前后对比、还剩很多的、修完反而更穿的）；
  - 可续跑；Blender 中途被结束会重试一次；已有手工修正版的目录跳过。
- 文档：`scripts/mmd_physics/README.md` 第 8 节末一张表，列这两天的问题、原因、工具里怎么处理；插件 README 0.2.3。

**用户如何操作**

- Blender 面板（N 侧栏 MMD → Cloth Physics）在「By body part」时多三项，默认不变。重启 Blender 即 0.2.3。
- 在 MMD 里看修正版时，如果裙摆、发梢抽得明显，用
  `cloth_rebuild_blender.py -- 原.pmx 新.pmx --loosen 1.5`（或 `--hair-collision none`）重建那个模型对比。

**实现原理与兼容性**

- `collide.assign` 多了关键字参数 `no_collide`、`legs_inside`；新函数 `collide.loosen_colliding`；默认都不生效。
- 重建工具的默认行为变了：原来默认按身体骨正则重新找衣服，现在默认保留原来的物理骨头。这个默认对「修已归档的文件」
  才对：10-24 用旧默认重建时，Amano 的脚趾、乳头被加了物理，d05 / g04 导出时没做物理的头发也被加上了。要旧行为用
  `--new-bones`。
- 正在跑的批量（临时脚本 + 插件 0.2.2 快照 + `--same-bones`）不受这些改动影响；它中途调用的是新版重建脚本，
  兼容旧参数，结果相同。

**已执行的验证**

- d07（手势舞，15 个链尾，`chain_motion_blender.py`）：

  | 版本 | 抖动中位数 | 抖动 > 1.0 的链尾 | 摆幅中位数 |
  |---|---|---|---|
  | 0.2.2 | 1.15 | 11 | 10.5° |
  | `--hair-collision none` | 0.90 | 7 | 9.3° |
  | `--loosen 2` | 0.71 | 1 | 26.4° |
  | 归档原版 | 0.72 | 2 | 9.2° |

  新版重建没有打印「物理骨头变化」，物理骨头和原版一致。
- `--legs-inside collide`（手势舞每帧穿腿顶点，60 帧掉落测试）：ROE h05 913 → 310，静置稳定；ROE a09 702 → 543，
  但静置时拉断 2 处。所以只当选项，批量里要先过掉落测试。
- 批量里改用新版重建脚本之后的模型（pc_a05_hd 等）：四个变体的物理骨头都和原版相同，`physics_bones_added` /
  `dropped` 都是空的。
- `cloth_batch_fix.py --dry-run` 跑完整扫描：96 个待做 + 38 个已有修正版跳过，合计正好 134 个。

---

## 2026-10-24 — 新插件 PMX Head Swap：给一个 PMX 模型换上另一个模型的头，脖子接缝顶点对顶点焊接、看不出来（g05 full 换 a08 的头）

**新增 / 修复**

- 用户：「做一个模型换头的 blender 插件，脖子要修正得完美的看不出来，比如给 g05 换上 a08 的头」。
- **新插件 `scripts/blender_addons/pmx_head_swap/`**（侧栏 MMD 页签「换头」；命令行 `cli.py`；共用 `pmx_outfit_transfer/core.py` 的底层；本机已用目录联接装进 Blender 3.6）：
  - 选源 PMX 的头材质（脸、眼睛、睫毛、眉毛、头发默认勾上），连同骨骼、头发物理、贴图、表情换到目标身体上；目标自己的脸、头发、脸部表情、只给旧头发用的刚体去掉。
  - ROE 的脸网格带着脖子到锁骨，和身体在脖子根同一圈顶点相接（两家都是 60 个、角度分布一致）。头先刚性摆到圈心对圈心、脖子轴对脖子轴，
    再把头的接缝顶点**直接挪到**身体对应顶点上（顶点数相同按角度配对；不同时投到折线上并把身体圈的顶点切进头的边）；
    位移在接缝以上 4 cm 里衰减、在脸网格上平滑；接缝顶点取身体的法线和权重，带子里渐变；
    脸贴图按接缝两侧皮肤的平均色乘增益，每个接缝顶点剩下的差别烘成带子里的渐变（`*_toned.png`）。
  - 目标 頭 下面同名的骨头挪到源的位置（眼睛绕新眼睛转），源独有的骨头搬过来，头发刚体换到目标没用的碰撞组。
- 成品 `E:\game_export\RiseOfEros\_混搭\g05_full_换a08头\pc_g05_hd_full_换a08头.pmx`：g05 女神装 full + a08 的头；脖子近景（穿衣 / 藏衣）、全身图、手势舞视频；`说明.md` 0b 节。

**用户如何操作**：Blender 侧栏 MMD →「换头」，填头 / 身体 PMX，「读取源模型的材质」，「换头」；或 `blender -b --factory-startup --python cli.py -- 头 身体 输出`。
一步一步的用法（面板、选项、换完要做的、常见问题）见 docs/pmx-head-swap-usage.md，原理和数字见 docs/pmx-head-swap.md。

**原理与兼容性**：只读写 PMX；Blender 里贴图读写用 bpy，普通 Python 用 Pillow；源和目标不动，输出不覆盖。
坑：UV 接缝处重合的两个顶点要当一个算，否则平滑后后颈正中裂一条细缝（脸的边界环从 60 个点变成 66 个）。
没做的：脸只到下巴、脖子长在身体上的模型；顶点数不同的「投影 + 切边」路径没有实例验证；源的材质表情不搬。

**验证**：g05 ← a08：接缝 60 对 60 顶点，最大缝隙 0.0000 mm，法线点积 1.000；接缝顶点平均挪 0.7 cm、最多 1.5 cm；肤色增益 [1.03, 1.02, 1.00]；
穿衣 / 藏起衣服头发各 6 个角度的近景看不出接缝；插件的两个按钮在无界面 Blender 里跑通，结果能被 mmd_tools 导入。

## 2026-10-24 — 做裙子物理的插件 mmd_cloth_physics 0.2.2：链尾缝在几处就连几处，头发不再削细，脚趾 / 乳头不再当衣物；碰撞带来的链尾抽动实测；Convert_to_MMD5 的布箱镜像坐标系修好

**新增 / 修复**

- 用户：「推送，并且该改的都改一下」（0.2.1 推送后，把上一条列出的待办都处理掉）。
- 链尾缝在几个刚体上就连几个，最多 `GLUED_PER_END` = 3 个，共用最多的先连，每加一个都重新检查不围成三角形。
  - 例子：Eve 的前发尾同时缝在发根和旁边那束的第 2 节上。0.2.1 只连第一个，检查工具会把第二个报成链尾悬空。
  - 18 个测试模型里只有 Eve +2、Fiona +1；ROE 13 个不变。
- 头发刚体不再削细：出生时陷进哪个部位，就不撞那个部位（`collide.assign(keep_size=…)`，`api.setup` 按 `hair`
  预设给名单）。削细后的发梢压在肩上、背上，每帧都在碰撞体上打颤。
- 脚趾、手指、乳头、胸部辅助骨永远不当衣物（`analyze.NOT_CLOTH`）。
  - ROE Amano 只有大脚趾带 `Bip001` 前缀，`ToeFourth_L` 光着挂在 `左足先EX` 下；胸骨下的 `Breast_L03`、`Nipple_L`
    也是。用默认正则重建时，它们被当成衣物链加了物理。
  - 212 个 ROE 主 PMX 和其他游戏的测试模型里，没有一根现有的布骨匹配这条规则。
- `cloth_rebuild_blender.py` 的说明写明：修已归档的文件要用 `--same-bones`，只改物理怎么搭，不改哪些骨头会动。
  默认正则会给导出时没做物理的骨头也加上物理（ROE d05 / g04 的几束头发）。
- Convert_to_MMD5（用户自己的插件，另一个仓库，提交 6caea28）：`convert/skirt.py` 的 `_box_frame` 原来是镜像坐标架
  (x, y, y × x)，箱子绕骨乱转，薄面偏转中位数 43°、最大 90°。
  - 改成右手系；段沿径向水平伸出时备用轴取 `y.orthogonal()`。
  - 文档补了踩坑记录 19i、设计文档一段说明。
  - Blender 3.6 里装的是拷贝，`skirt.py` 也同步换了。
  - 那个仓库里 10-06 没提交的「贴身判定」草稿没有一起提交。

**用户如何操作**

- 插件是目录链接装的，重启 Blender 即 0.2.2。Convert_to_MMD5 要重启 Blender（或在偏好设置里重新勾选）才用上新的
  `skirt.py`。
- 碰撞带来的抽动（见下）如果在 MMD 里看着明显，可以考虑把碰撞的链的关节限位放宽。这一步会让衣服、头发整体变松，
  所以没有默认打开，要看过实际效果再定。

**实现原理与兼容性**

- `collide.assign` 多了关键字参数 `keep_size`，默认空，不传时和以前一样。`api.setup` 参数不变。
- 抽动实测：手势舞里逐帧比较链尾转动方向，算「抖动指数」（0 = 平滑摆动，约 2 = 每帧来回翻），原版 → 0.2.1 的
  中位数如下：

  | ROE 模型 | 原版 | 0.2.1 |
  |---|---|---|
  | j07 | 0.57 | 1.04 |
  | d07 | 0.72 | 1.15 |
  | b14 | 0.80 | 0.99 |
  | e10 | 0.81 | 0.92 |
  | a08 | 0.94 | 1.03 |

  - 逐帧曲线上看得到原因：链尾被腿、身体推过关节限位，又被限位弹回。
  - 对照：只有退回旧碰撞规则（布照旧穿身体）才回到原版水平；不撞手臂、削细下限 35% → 70% 基本没用；只让头发不撞，
    d07 抖动超过 1 的链尾从 11 根降到 5 根；关节限位放宽一倍能压下去，但头发、布的摆幅也翻倍。
  - 0.2.2 只改了头发不削细（d07 11 → 9）。测量用的是 Blender 模拟，和 MMD 本身可能有出入。

**已执行的验证**

- 0.2.2 重建 ROE 13 个 + 其他游戏 5 个：
  - ROE 13 个关节数和 0.2.1 完全相同；Eve +2、Fiona +1 个 `A.` 关节；
  - 5 个其他游戏的掉落测试全部稳定；
  - 检查工具：链尾悬空 3 → 1，其余各项不变。
- 用 `--same-bones` 试跑 Amano pc_m01_doctor / pc_m01_fm、Erin pc_d05_hd 的批量修正：动态骨骼和原版一一相同。
- Convert_to_MMD5：在 Blender 里直接 import 修好的模块跑 2000 个随机段，沿骨轴偏差 ≤ 0.03°，薄面偏差中位数
  43° → 0°；两种退化段正常。

---

## 2026-10-24 — 新插件 PMX Outfit Transfer：把任意 PMX 的衣服贴身穿到另一个 PMX 上（g05 整套衣服 → a08 full）；混搭两个试做 PMX；大腿两半碰撞体在中间重叠（`cloth_collision_pmx.py --half-overlap`）、只挪挂着的部分（`pmx_graft.py --hang-offset`）、衣服下的身体照抄衣服（`pmx_body_cover_cups.py --garment`）

**新增 / 修复**

- 用户 10-24：「做一个通用的 Blender 插件，任何一个模型的衣服都能贴身穿到另外一个模型上，主要是给 PMX 的模型之间换衣服和组装衣服使用……
  把 g05 Luf 这个女神的衣服给到 a08 full 的裸体上，两件衣服刚体不要碰撞，我拿到这个合成的模型后，还要去选取哪些衣服零件要、哪些不要」。
- **新插件 `scripts/blender_addons/pmx_outfit_transfer/`**（侧栏 MMD 页签「换装（服装移植）」；命令行 `cli.py`；本机已用目录联接装进 Blender 3.6）：
  - 选源 PMX 的材质（身体 / 脸 / 头发 / 眼睛 / 武器默认不选），连同骨骼、刚体、关节、材质、贴图搬到目标 PMX 上，写出新的 PMX，再导入场景。
  - 贴身拟合三步：骨骼重定向（同名骨；目标没有的按位置配，g05 `chest_L02` → a08 `Breast_L02`；再配不上的连父链搬过来）→
    源身体变成目标身材（最近点位移场，平滑后吸回表面）→ 衣服按它在**源空间**里相对身体面的偏移放到新身材上，离身体远的部分（光环、法杖）按距离渐变回骨骼结果。
  - 刚体隔离：新衣服的动态刚体换到目标没用的碰撞组，两套衣服互不碰撞，新衣服只碰目标的身体碰撞体；挂在源身体刚体上的关节改挂目标同名骨头的刚体。
  - 材质按挂的骨头拆开（g05 3 个 → 37 个），方便挑零件；贴图实拷贝。
- 成品 `E:\game_export\RiseOfEros\_混搭\a08_full_穿g05衣服\pc_a08_hd_full_穿g05衣服.pmx`：a08 full（裙子碰撞修正版）加 g05 整套衣服，两套都在；
  两张静止图、手势舞视频、`说明.md`。
- 10-18 那句「g05的裙子能加到a08上么…a08的裙子给到a05的」当时理解成了「只搬裙子」和「a05」，先做了两个 PMX（下面两条），用户 10-24 纠正。
  文件留在 `_混搭\`，用户不要可以删：
  - `a08_full_加g05裙子\pc_a08_hd_full_加g05裙子_碰撞修正.pmx`
  - `a05_full_加a08裙子\pc_a05_hd_full_加a08裙子_碰撞修正.pmx`
  - 各自的 `textures\`（实拷贝）、对比视频 `*_碰撞_修正前后对比_手势舞.mp4`。
- `cloth_collision_pmx.py --half-overlap`（默认 1.0）：分两半的肢体（足 + 足D、腕 + 腕捩），两半都以满半径伸到中点，圆头再往外伸 1.0 × 半径。
  - 以前两个圆头只在中点相碰，a08 大腿中段的皮肤露在碰撞体外 2–3.5 cm，g05 的前片就从那里陷进去。
  - 现在露出 0.3–0.6 cm，碰撞体不戳出皮肤。
- `pmx_graft.py --hang-offset dx,dy,dz`：只挪挂在衣服骨骼上的部分。骨骼、刚体、关节整段挪，顶点按它在这些骨骼上的权重挪。
  - a08 的大腿和小腹比 g05 往前约 2 cm，前片往前挪 1.6 cm，和它在 g05 身上离大腿一样远。
  - 和前片同一块网格的 g05 小腹布不动，继续藏在 a08 小腹里。
- `pmx_body_cover_cups.py`：
  - 胸带折角下面、投影落不进任何三角形的身体顶点，改用胸带表面上最近的点，条件和量具配对一致。a08 左胸那个点最深 2.7 → 1.0 mm。
  - 新参数 `--garment 材质`：整件衣服正下方的身体照抄衣服的权重，挂在物理骨上的部分除外。
  - 用在 a05 full 上：原档腿一弯，身体就从黑色长裤里大块顶出来（身体用裸体底模的权重，长裤主要挂在游戏的大腿辅助骨 `Bip001 Xtra02/04` 上）。
- `chest_clip_blender.py`：结果里多了 `worst_vertices`，列出最常顶出的顶点（PMX 序号）；`--bones REGEX` / `--radius` 可以量任意一块衣服。

**用户如何操作**：
- 换装：Blender 侧栏 MMD →「换装（服装移植）」，填源 / 目标 PMX，「读取源模型的材质」勾选，「换装」；或 `blender -b --factory-startup --python cli.py -- 源 目标 输出`。
  一步一步的用法（面板、挑零件、拼几套衣服、选项、常见问题）见 docs/pmx-outfit-transfer-usage.md，原理和两个坑见 docs/pmx-outfit-transfer.md。
- 成品直接在 MMD / PMXEditor 里打开，按材质删不要的零件；拉「衣服非表示」= 脱掉 a08 自己的衣服、显示裸体，g05 的衣服留着。
- 试做的两个 PMX：「衣服非表示」会把移植过去的裙子一起藏起来。做法见 docs/pmx-garment-graft.md、scripts/mmd_physics/README.md 第 7、9 节。

**原理与兼容性**：
- 插件只读写 PMX（mmd_tools 的 pmx 模块），Blender 里只用 BVH 做最近点，普通 Python 也能跑；源和目标文件不动，输出不覆盖。
- 两个坑：衣服相对身体的偏移必须在源模型自己的空间里量（骨骼重定向后衣服和皮肤可能已经错开：大腿环挂 `左足D`、皮肤挂 `ThighTwist`，第一版 948 个顶点陷进身体，改后 174 个，g05 原版自己 129 个）；
  位移场平滑之后要再吸回目标表面。
- `--half-overlap 0` 和以前的输出逐字节相同：a08 full 的拟合 md5 一致。
- 默认值 1.0 只影响分两半的肢体：`--thigh-halves`，或者模型本来就有 足D / 腕捩 碰撞体。
- 已经交付的 a08 / g05 文件没有重做。
- a08 + g05 前片另做了两处只针对这条前片的调整（scratch 脚本，没进仓库）：上面三节前后摆 ±25° / ±20° / ±15°（原来约 ±5°），碰撞盒全厚 2.2 → 3.2 cm。
- a05 穿长裤：腿部碰撞体按长裤量，其余按裸体量。

**验证**：
- 换装 g05 → a08 full：13 s；37 新材质、42 骨、30 刚体、30 关节（没丢）；衣服陷进 a08 裸体 > 2 mm 的顶点 174 个（g05 原版 129）；
  碰撞矩阵：新刚体只和 a08 的身体碰撞体（0–4 组）碰，和 a08 的衣服刚体（5–7、15 组）都不碰；插件的面板和两个按钮在无界面 Blender 里跑通，结果能被 mmd_tools 导入。

试做的两个 PMX（每帧穿进腿里的布料顶点，不算 a08 的两块金色胯甲；括号里是 g05 前片）：

| | 手势舞 | 八方来才 |
|---|---|---|
| a08 + g05 前片：直接移植 | 79.4（50.4） | 199.3（162.4） |
| a08 + g05 前片：交付 | 37.2（11.3） | 39.6（12.0） |
| 参考：a08 full 单独（10-18 修正版） | 30.5 | 35.7 |
| a05 + a08 裙子：直接移植 / 10-18 试做 / 交付（量长裤） | 0.8 / 4.3 / 1.3 | 0.6 / 3.3 / 0.9 |

- 胸部（手势舞，每帧顶出胸带的顶点）：a08 + g05 从 20.4 降到 0.4（1 个点，最深 1 mm）；a05 + a08 一直是 0。
- a05 衣服下的身体（手势舞，每帧顶出的顶点）：
  - 长裤 205（最深 1.7 cm）→ 8.0（最深 6.8 mm）；
  - 外套 209（最深 4.1 cm）→ 48，剩下的在手肘里面。
- 直接移植时 a05 + a08 裙子的数字低，是因为 a05 导出时按穿衣网格量的碰撞体比长裤还胖（小腿那根的半径比贴着裤子量的大 2.4 cm），裙子被撑开了。

## 2026-10-24 — 做裙子物理的插件 mmd_cloth_physics 0.2.1：链尾不再被误拴在上两节或旁边的链上；检查工具同一规则；ROE 13 个模型修前修后实测

**新增 / 修复**

- 用户：「继续」，即接着跑 10-18 没跑完的 ROE 抽样实测和汇总表。跑的时候在重建日志里发现了 0.2.0 自己的错误。
- 0.2.0 的 `build.attach_loose_ends`（链尾缝在别的刚体上时补一个 `A.` 关节）把最后一节和上一节共用的顶点也算作
  「缝在上面」。
  - 那只是链自己的平滑蒙皮：一个顶点同时挂在上下两三节上。
  - 结果隔一节的祖父骨、旁边那条链的上一节都像「粘着」，被补上零位移的 `A.` 关节，和已有关节围成三角形。
  - 三个刚体只剩绕顺着链的那根轴转，扭转限位只有几度，于是发梢、披肩、丝带、袖口、裙摆最下面那节基本摆不起来。
- 0.2.1：
  - 只数**上一节不带**的共用顶点：新 `analyze.SkinIndex.driven()`，`shared_points` / `shared_counts` 加
    `without=`，不传时和以前一样；
  - 只隔两个关节的刚体不连，免得围成三角形。四边以上的环照样连，比如卷发发梢缝回本链往上 3–4 节、a08 链尾缝回
    链根的胯甲。
- `cloth_check_pmx.py` 的「链尾悬空」换成同一规则：远端按这一节自己顶点的 70% 分位，方向按 `bone_direction`。
  10-18 报的「链尾悬空 817 个」「180 个模型至少有一类毛病」多算了，重扫是 235 个（70 个模型）和 134 个。

**用户如何操作**

- 插件是目录链接装的，重启 Blender（或 Reload Scripts）就是 0.2.1；各导出脚本自动用新版。
- 用 0.2.0 重建或导出过的 PMX，用 `cloth_rebuild_blender.py` 再重建一次就能放开链尾。
- 归档里没有误加的关节：10-18 推送后写进 `E:\game_export` 的 PMX 只有 4 个（`_混搭` 两件、剑星 Reika 分层两件），
  逐个查过，只有 a08 胯侧挂链那 2 个真的 `A.` 关节。

**实现原理与兼容性**

- `api.setup` 参数不变；各导出脚本对插件打的补丁照常生效。
- 插件仍然每个链尾只连一个刚体。缝在两个刚体上的少数链尾（Eve 前发、Fiona 一束头发），第二个仍是悬空，检查工具会
  报出来。

**已执行的验证**

- 18 个重建模型（ROE 13 个 + Aerith / Tifa / Anemone / Fiona / Eve）：
  - `A.` 关节 198 → 34（ROE 95 → 8，其他游戏 103 → 26）。保留的都是真缝着的：几层裙片的下摆、整片缝在一起的发束、
    大腿丝带缝在下半身上；
  - 其余关节、刚体逐个相同，a08 重建和 0.2.0 逐字节相同；
  - 5 个其他游戏模型的掉落测试全部稳定。
- 链尾摆动实测（手势舞，被误焊的链尾相对上一节的转角，0.2.0 → 0.2.1）：

  | 模型 | 平均偏转 | 摆幅 |
  |---|---|---|
  | ROE j07 | 8.4° → 20.1° | 13.1° → 23.9° |
  | ROE b14 | 11.3° → 16.1° | 18.3° → 26.3° |
  | Anemone | 6.6° → 19.3° | 9.2° → 13.7° |
  | Fiona | 9.3° → 18.7° | 11.4° → 16.1° |

  同一模型里没焊过的链尾两版差不到 1–4°。
- ROE 抽样（13 个布挨着腿最多的模型；手势舞每帧陷进腿里的布料顶点，腿上穿的什么都算）的平均值：

  | 版本 | 每帧顶点 |
  |---|---|
  | 归档原版 | 380 |
  | 0.2.0 | 93.0 |
  | 0.2.1 | 90.6 |
  | 0.2.1 + 按 `_full` 裸体贴合的碰撞体 | 71.4 |
  | 每个模型取较好的一版 | 67.4（−82%） |

  - 贴合碰撞体对重建后还有布不撞腿的模型有用（f08 / d06 / a08 / g04 再少 28–37%）；对已经没有不撞腿的模型反而变多
    （b14 / d07 / e09 …），因为按裸体量的碰撞体比穿着丝袜、靴子的腿细。
  - 0.2.0 和 0.2.1 的差别在物理随机性范围内：a08 两版内容相同、只有文件名不同，测出来 182.6 / 179.4。
  - 逐个模型的数字见 `scripts/mmd_physics/README.md` 第 8 节末。
- ROE 全部 212 个主 PMX 用新规则重扫：134 个至少有一类毛病，链尾悬空 235 个（70 个模型）。归档文件都没改。

---

## 2026-10-24 — 爆衣插件 2.1：几层衣服一层一层爆（Reika A → B → 裸体）；剑星游戏材质插件 0.2：分层模型每层用自己的高清材质、跟着步骤滑块藏层（Blender 里的细黑线没了）；Eve 赤足裸体的高清 .blend

**新增 / 修复**

- 用户 10-18：「Mod_GantzReika_A 和 Mod_GantzReika_B 和nude的版本合并成一个pmx，后续做爆衣的时候可以一层一层的爆」（合并当晚做好，
  见下面 10-18 那条），之前还问过 Reika 能不能在 Blender 的插件里换高清材质。10-24「继续」：把剩下的做完。
- **爆衣插件 2.1**（`scripts/blender_addons/clothes_burst`）：导入 `pmx_layers.py` 做的分层模型，插件认出步骤滑块
  （`1_A脱ぎ`、`2_B脱ぎ`），每层的衣服各切一份碎片，表情 `k_爆衣` / `k_爆衣落下` / `k_爆衣碎片_材質`。
  - 第 k 层在「第一层爆开帧 + (k-1) × 每层间隔」爆开（面板新设置「每层间隔」，默认 90 帧）；
  - 碎片在爆开那一帧出现在原位，步骤滑块下一帧才拉到 1。第一版同一帧换层，里面那层从还在原位的碎片里穿出来（B 大腿的
    皮肤、裸体的光脚从高跟靴碎片里伸出来）；
  - 皮肤不碎：名字带 skin / 肌 的（B 的 `EveSKin`）默认不切碎片，跟着步骤滑块直接换成裸体的皮肤。第一版它也碎了，飞出一片片
    肉色。面板按材质可改；
  - 碎片飞的方向只看这层里面的东西；不加 `衣服非表示_材質`、不换身体，藏层换层都用模型自己的步骤滑块；
  - 命令行 `scripts/riseoferos/burst_pmx_blender.py` 对分层模型不用 `--outfit`，新参数 `--interval`。
- **剑星游戏材质插件 0.2**（`scripts/blender_addons/stellarblade_game_materials` + `scripts/stellarblade/game_materials_blender.py`）：
  - 分层模型每层从自己的高清 .blend 拿材质（按 PMX 备注 `layer=` / `source=`）：Reika 的 A、B、裸体分别从
    `Eve_Mod_GantzReika_A_HQ`、`…_B_HQ`、`Eve_Nude_Barefoot_HQ`；头、头发、眼睛跟最外层；一个 .blend 缺的材质去别的找；
  - 被材质表情藏起来的材质：游戏材质的透明度乘上 MMD 着色器那一刻的透明度，步骤滑块照样藏层、换层（原来一换游戏材质，
    藏着的 B 和裸体全露出来）；
  - 两个处理函数（场景变化、每帧开始前）按表情滑块算每个层材质的透明度：藏着时换成 Blend、显示背面、不投影、次表面 0，
    显示时换回原设置。10-18 只用 mmd_tools 时 B 状态皮肤上的细黑线（藏着的裸体贴在 B 的皮肤下，Alpha Hashed）没了；
    游戏材质、MMD 着色都管；
  - 爆衣插件的碎片材质 `<材质>_burst` 也认得（先换材质还是先生成爆衣都行）。
- **Eve 赤足裸体的高清 .blend**（`scripts/stellarblade/hq_mod_outfits.py --only Nude_Barefoot`）：EveOriginalProportions 赤足 mod
  没装进游戏，脚本从下载的压缩包读它的 .pak / .utoc / .ucas（Windows 自带 tar 解 RAR5），旁边建目录联接指向游戏 Paks，
  一起交给 CUE4Parse，mod 的身体实例 `SkinEve` 才找得到父实例 `MI_Basebody_V02_F2`。身体接 mod 的 ORSS（粗糙度、高光）和法线，
  次表面和脸一样。新文件 `E:\game_export\StellarBlade\Eve\blend\Nude_Barefoot\Eve_Nude_Barefoot_HQ.blend`（原 .blend 不动）。
- 产物：`E:\game_export\StellarBlade\_爆衣插件\Eve_Mod_GantzReika_Layers_burst\`：
  - `Eve_Mod_GantzReika_Layers_burst.pmx` + `textures\`：三层模型加两层碎片（A 159 块、B 108 块）；
  - `爆衣_第120帧开始_每层隔90帧.vmd`：第 120 帧 A 爆开，第 210 帧 B 爆开（36 个表情帧）；
  - `手势舞_加一层一层爆衣_第120帧开始_每层隔90帧.vmd`：默认测试舞（适配瓦雷莎.vmd）合上这些帧，MMD 里读一个就行；
  - 视频（Blender、游戏材质、手势舞、仿 MMD 物理）：`…_一层一层爆_手势舞.mp4`（+ 场景 `.blend`）、`…_一层一层爆_胸部特写.mp4`；
  - `说明.txt`。

**用户如何操作**

- MMD：读入 `Eve_Mod_GantzReika_Layers_burst.pmx` → 舞蹈 VMD → `爆衣_第120帧开始_每层隔90帧.vmd`。
- Blender：先重开（或在偏好设置里把「爆衣」和「Stellar Blade Game Materials」关掉再打开），导入分层 PMX →「剑星游戏材质」→
  「换上游戏原始材质」→「爆衣」页签「MMD 表情」→「生成爆衣表情」→「在时间轴上预览」。一步步见 `docs/clothes-burst-tutorial.md` 例 6。
- 别的分层模型：先 `pmx_layers.py` 合并（`scripts/clothes_burst/README.md`），再同样做。

**原理与兼容性**

- 分层模型只认表情数据：组合表情名 `数字_层名脱ぎ`，零件里 alpha 乘 0 或加负数的是这一步脱掉的层，加正数的是换上的层。
- 一件衣服的爆衣（ROE 的 full 版、Fiona、Eve 09）流程和输出都不变；`vmd.burst_keys` 多一个不用的 `interval` 参数，
  `vmd.merge` 也替换 keys 里新表情名的旧帧。
- 剑星插件对没有分层、没有材质表情的模型照旧（一个家）；透明度只乘在材质表情能改透明度的材质上——PMX 里本来透明的眼睛遮挡、
  泪膜这些，游戏材质照样画。
- 处理函数只在有材质需要时干活，没变化时不写任何东西；渲染动画时直接读这一帧的动画曲线。

**验证**

- 插件流程（scratch `test_layers_burst.py`，用插件自己的按钮）25/25：两步认出、每层材质对、碎片透明度加回 1、皮肤不碎、
  表情进显示框、VMD 帧、面板能画、撤掉后表情和显示框原样。
- 剑星插件（`test_layers_addon.py`）：19/19 个材质、6 个跟滑块；三个状态的正面、背面、劈腿胯部特写，游戏材质和 MMD 着色
  都没有细线；滑块打关键帧渲染动画，每帧都是这一帧的状态。单独的 A、B、Cooling Suit、裸体 PMX 照旧全部换上（15 / 16 / 17 / 14）。
- 爆衣 PMX 和原分层 PMX 比：多 6 个表情、4 个碎片材质，步骤滑块和它们的零件原样，新表情名都在 15 字节以内。
- 视频逐帧看过爆开前后：爆开那一帧和前一帧一样，下一帧才露出里面那层，没有穿模。
- 另外几条路（`test_layers_extra.py`）12/12：剑星插件面板、「去掉游戏材质」后节点清零且 MMD 设置还原、皮肤点选后也碎、
  分层模型「直接消失」只拉步骤滑块、合进舞蹈的 VMD 保留舞蹈的骨骼帧和表情帧。
- 一件衣服的爆衣没变：Eve 09（`Eve_CH_P_EVE_09_full_bustB.pmx`）重做，1053 块碎片，顶点 / 面 / 材质 / 骨骼 / 表情 / 刚体 / 关节数和
  10-05 归档的爆衣 PMX 一样，VMD 的表情帧逐字节一样。

## 2026-10-18 — MMD 物理：一整片头发拆成多股（新工具 `scripts/mmd_physics/pmx_hair_strands.py`）；Tifa AC 18 的长发和刘海

**新增**

- 用户：「E:\Downloads\tifa_good\Tifa Lockhart FFVII Advent Children 18 的pmx的模型，头发加更细的物理效果」。
- 原来三个 PMX（V1 / V2 / None，头发共用）背后齐腰的长发整片挂在一条 6 节的骨链 `hair back a-f` 上，配 6 个又宽又扁的刚体，
  跳舞时整片像一块板子甩；刘海 `hair front A-C` 也是一条 3 节的链。
- `pmx_hair_strands.py`（后台 Blender 跑，用 mmd_tools 的 PMX 读写）：按正则选一条头发骨链，拆成 N 股 × M 节：
  - 每个顶点在原链上的长度位置和左右位置算出来，宽度按每一高度左右各自归一，股沿着头发自己的轮廓分；
  - 新骨链放在每股每节头发的重心上，沿链平滑，父骨骼接原链的父骨骼（頭）；
  - 原链上的权重分给最近的两股 × 两节；顶点挂在别的骨骼（頭……）上的权重一点不动，头皮不跟着飘；
  - 每节一个胶囊刚体，组、碰撞掩码、质量、阻尼、模式照原链同一层抄；关节和原来一样（世界坐标轴，±限位，无弹簧）；
    原链的刚体、关节删掉，骨骼留着（不再有权重）。
- Tifa：长发 1 × 6 → 7 股 × 8 节，刘海 1 × 3 → 3 × 3；两侧的鬓发链本来就是左右各一条，没动。
- 产物：`E:\game_export\_downloaded\Tifa Lockhart FFVII Advent Children 18 头发细分物理\`（三个 `… 头发细分.pmx` + 贴图 + README.txt +
  对比视频 `Tifa_AC18_V1_头发物理_原版vs细分.mp4`）；按用户的话又全部复制到 `E:\Downloads\tifa_good\Tifa Lockhart FFVII Advent Children 18-2\`。
  下载的原文件没动。

**用户如何操作**

```
blender -b --factory-startup --python scripts\mmd_physics\pmx_hair_strands.py -- 原.pmx 新.pmx ^
    --chain "^hair back [a-f]$=7x8:後髪" --chain "^hair front [A-C]$=3x3:前髪" [--limit 10]
```

`--chain` = 骨骼名的正则 = 股数 x 节数 : 新骨骼的名字前缀，可以写几个。

**原理与兼容性**

- PMX 一个顶点最多 4 根骨骼：顶点原来的别的权重原样保留，新骨骼只占空出来的位置，按大小取，再按原链的份额放大。
  第一版把 816 个顶点上很小的 頭 权重挤掉了，已改。
- mmd_tools 写 PMX 的两个坑：`pmx.save` 不给 `add_uv_count` 会丢掉附加 UV（照文件头第 10 字节给）；读的时候贴图路径变成绝对路径、
  写的时候按输出文件夹算相对路径，所以先把路径换回「输出文件夹 + 原来的相对路径」。两样都处理后，什么都不改的模型写回去逐字节一样
  （三个 Tifa PMX 都试过）。
- PMX 刚体的旋转 = Blender 刚体矩阵的 YXZ 欧拉角取负、换轴（Blender 坐标 = PMX 的 xzy）；胶囊的轴是 Blender 的局部 Z。

**验证**

- 除了这两条链，别的全一样；别的骨骼上的权重变动 0；65 个胶囊的朝向和骨骼差不到 0.02°。
- 视频（手势舞，背面 / 正面 × 原版 / 细分）：原版整片甩成一块板，细分后沿着背垂下来，发梢分股；抖动的 95 分位相同（1.02 / 0.99）。
- 用户还没在 MMD 里试。

## 2026-10-18 — Luf g05：裙子碰撞修正、眼睛按游戏公式重烘（新工具 `pmx_game_eye.py`）、full 版胸部穿模（新工具 `pmx_body_cover_cups.py`、`pmx_bust_chain_nocollide.py`、量具 `chest_clip_blender.py`）；服装移植工具 `pmx_graft.py`

**新增 / 修复**

- 用户：「g05是否有 full版，裙子物理碰撞修正，瞳孔修正，这些是否都可以做」→「1」（先做 g05 的四个文件）；
  之后「pc_g05_hd_full 这里的pmx导入手势舞后，胸部似乎穿模了，是否是pmx的胸部刚体等有问题，排查一下」。
- 新文件（原版不动），在 `E:\game_export\RiseOfEros\Luf\pmx\` 下：
  - `pc_g05_hd\pc_g05_hd(_bustB)_裙子碰撞修正_瞳孔修正.pmx`
  - `pc_g05_hd_full\pc_g05_hd_full(_bustB)_裙子碰撞修正_瞳孔修正.pmx`
  - 两个文件夹的 `textures\pc_g05_hd_Head_eye_game.png`
  - 对比视频 `pc_g05_hd_裙子碰撞_修正前后对比_手势舞.mp4`、`pc_g05_hd_full_胸部_修正前后对比_手势舞.mp4`
  - 眼睛对比图 `pc_g05_hd_瞳孔_修正前后对比.jpg`
- 裙子：
  - g05 没有一圈的裙子，会穿腿的是两处：腰前垂到脚踝的长布片（`Riband_M`），和两只袖子垂下来的长披帛（`Riband_BL/BR`）。
  - 归档里它们在什么都不碰的 10 组，头发也不碰身体。
  - 用 a08 的做法修：`cloth_collision_pmx.py` 在 full 的裸体里量碰撞体，大腿分两半；`pmx_skirt_fix.py --bones riband` 把披帛上横着的 9–12 个盒子转回布上；再按碰撞体的类别分组。
- 眼睛：`scripts/riseoferos/pmx_game_eye.py` 按 2.6 按钮同一个公式，从正面把游戏眼球烘成贴图（docs/pmx-game-eye.md）：瞳孔从虹膜的 11% 变为约 27%，加上角膜缘圈、眼白，虹膜换成游戏颜色。
- 胸部：
  - full 版衣服下的身体权重和胸带对不上，乳头从胸带里顶出来。
  - 修法：`pmx_body_follows_cups.py` 对齐摆动比例；新的 `pmx_body_cover_cups.py` 让胸带正下方的身体照抄胸带权重；新的 `pmx_bust_chain_nocollide.py` 让胸前吊坠不碰撞（裙子修正给它开了碰撞，手一碰就拽胸）。
  - 新量具 `chest_clip_blender.py`。详见 docs/roe-full-chest-fix.md。
- 新工具 `scripts/mmd_physics/pmx_graft.py`：把一个 PMX 的服装接到另一个模型上（scripts/mmd_physics/README.md 第 9 节）。试验中：a08 full + g05 长前片、a05 full + a08 裙子，还没交付。

**用户如何操作**：命令见 docs/pmx-game-eye.md、docs/roe-full-chest-fix.md、scripts/mmd_physics/README.md 第 9 节。都只改 PMX，用普通 Python 就行（量具要后台 Blender），不会覆盖已有文件。

**原理与兼容性**：
- 眼睛只换 `eye_portable` 的贴图。
- 胸部只改胸带下面那部分身体的权重、胸前吊坠刚体的碰撞掩码；网格、法线、表情、骨骼不动，裸体那份不动。
- 裙子修正和 a08 一样，只改刚体和碰撞组。
- 逐个核对过：bustB 和普通版的差别与原版相同（胸前吊坠的质量和胸部关节）。

**验证**（每帧平均；裙子按腿的皮肤量，胸部按胸带量）：

| | 手势舞 腿 | 八方来才 腿 | 手势舞 胸 |
|---|---|---|---|
| 穿衣版 原 → 修 | 89 → 24 | 199 → 23 | 0.2 → 0 |
| full 原 → 修 | 85 → 22 | 188 → 13 | 165 → 0 |
| full bustB 原 → 修 | – → 21 | – → 13 | 122 → 0 |

- 八方来才里穿衣版 bustB 有一个尖峰（第 203–206 帧，每帧最多 557 个顶点）：大腿高抬时，右胸的轻吊坠穿过大腿。归档原版同样有这个问题（第 201 帧 105 个顶点），不是这次带进来的。
- `pmx_game_eye.py` 重算的贴图和交付的那张逐像素一致；在 a08 上也试过。

## 2026-10-18 — 爆衣：几层衣服叠在一个 PMX 里，一次显示一层（新工具 `scripts/clothes_burst/pmx_layers.py`）；Gantz Reika A + B + 裸体合成一个

**新增**

- 用户：「Mod_GantzReika_A 和 Mod_GantzReika_B 和nude的版本合并成一个pmx，后续做爆衣的时候可以一层一层的爆」。
- `pmx_layers.py`：以外层 PMX 为底子，骨骼、头、头发、表情、物理都用它的，里层只拿列出的材质。
  - 拿法用的是 `pmx_add_nude.add_nude()`：按骨骼名对上，骨架不同的地方摆到外层的骨架上；
  - 权重保留模型自己的；
  - 骨架完全一样时法线也原样保留。
- 里层在文件里透明度为 0。表情面板里只有「步骤」滑块，按顺序拉到 1，拉上去的不用放回：
  - `1_A脱ぎ`：A → B；
  - `2_B脱ぎ`：B → 裸体。
- 每一步由几个零件组成，零件不在面板里，VMD 照样能用：
  - 上一层隐藏：外层用 `A非表示`（乘算透明度 0），里层用 `B消去`（把加上的透明度再减掉）；
  - `<层>収納`：顶点表情，把这一层收到它跟随的标准骨骼中轴的 10%，在身体里面；
  - `<下一层>表示`：把下一层的透明度加回来。
- 以后一层一层爆衣时，每一段就打一个步骤滑块。
- 第一版用的是「每层一个状态滑块」（`B状態` / `裸体状態`），当晚就改了：用户把两个同时开着，B 的袖子和长筒袜盖住了裸体的胳膊和腿，以为裸体不完整。
- 产物：`E:\game_export\StellarBlade\Reika\pmx\Mod_GantzReika_Layers\`，包括
  - `Eve_Mod_GantzReika_Layers.pmx`：外层 Reika A，中层 Reika B 的衣服和皮肤，里层完整的赤足裸体；
  - `textures\`、`三层切换预览.jpg`、`说明.txt`。

**用户如何操作**：在 MMD 或 Blender 里打开，默认穿 Reika A。
- `1_A脱ぎ` 拉到 1：换成 B；
- 再把 `2_B脱ぎ` 也拉到 1：换成裸体。

其他像 Reika 这样的分层模型，照 `scripts/clothes_burst/README.md`「`pmx_layers.py`」那节的命令做。

**原理与兼容性**

- MMD 算材质表情是「底色 × 乘算 + 加算」。所以里层靠加算显示，脱下时用一个负的加算把它减回 0（1 − 1），而不是用乘算去抹。
- 收进身体：
  - 只往标准骨骼的中轴收，辅助骨用它上面的标准骨骼。第一次往辅助骨的线段上收，靴子、长筒袜有几块露在裸体小腿上；
  - 收进去后，顺序拉反了，那层也在身体里，不会以负透明度留在皮肤上；
  - Blender 里藏起来的 A 也不再在裸体手腕上画出黑圈。
- 表情名按 Shift-JIS 15 字节检查过，写得进 VMD。
- 赤足裸体的胯和腿比 Reika 的骨架高 1.1 cm，UE 里就是这样（mod 网格的绑定姿势）。按 A 的骨架摆正后，腿挪了约 1.1 cm，形状不变。
- 已知（10-24 两个都解决了，见上面 10-24 那条）：
  - Blender（mmd_tools 默认 Alpha Hashed）里，被藏的层贴着显示的层，交界处 EEVEE 会画出细黑线；MMD 里不画透明度为 0 的材质，没有这个问题；
  - 剑星游戏材质插件还没适配这个模型。

**验证**：

- 和三个原版逐项比对：
  - A 的顶点、材质、骨骼、刚体、关节、79 个表情都没变；
  - B 那层的 30827 个顶点和原版 B 一样（位置差 9e-6、法线差 0.03°，权重只有一处第 7 位小数的舍入）；
  - 裸体的权重和原版一样；
  - 14 张贴图都在。
- Blender 里用两个步骤滑块切换三种状态，正面、背面、手脚都完整。
- 站立、深蹲、劈腿、抬手（关掉 IK、正向摆姿势）时：
  - 合并版的裸体和原版裸体 PMX 看不出差别，身上没有 B 的东西露出来；
  - B 状态也正常。

## 2026-10-18 — 做裙子物理的插件 mmd_cloth_physics 0.2：盒子不再横在布上，裙片按网格连，碰撞组按身体部位；全部 ROE 模型查了一遍（新工具 `cloth_check_pmx.py` / `cloth_rebuild_blender.py`）

**新增 / 修复**

- 用户：「修做裙子物理的插件 mmd_cloth_physics，再检查别的 ROE 模型的裙子」（a08 裙子穿腿修完后的遗留问题）。
- 根源：`build.box_frame` 造的坐标架是 (x, y, y×x)，**左手系（镜像）**。`to_euler('YXZ')` 还原后盒子长轴还在骨头上，
  但绕骨头随机转了 0–90°：ROE 44% 的盒子薄面朝侧面，像鱼鳍插在裙子上，大腿从旁边滑进布里。现在是右手系，盒子的厚度方向
  = 这根骨头驱动的那片布的法线。
- 同时修了：
  - 盒子按布量（横跨布面、沿布面都取 5–95% 分位），挪到布上但不比在骨头上时更深地陷进身体；链的最后一节盖到裙摆；
  - 横向关节按网格连：两条链在布接触的地方连（共用顶点 + 跨两根骨头的网格边）。网格上分开的布条才按「布在身体周围的位置」
    相邻逐行连，连线不能穿过身体碰撞体。以前按链根角度排序：a08 前片隔着大腿连到后片，共用开头几节的链连到了自己
    （ROE 47 个模型共 424 个）；
  - 碰撞组（新模块 `collide.py`）：身体碰撞体按头 / 颈 / 躯干 / 手臂 / 腿分组；每个布刚体测出生时陷进各部位多深，先削薄，
    不行才只关掉那个部位。以前贴身的布什么都不撞。挂在胸部物理刚体上的布一律不撞（对魔忍窗口实测：撞了反而扯胸）；
  - 链尾在网格里缝在别的刚体上时补一个 `A.` 关节（a08 胯侧挂链）；
  - 游戏骨骼 1–2 cm 的骨尾短桩不再当骨头长度（CCFF7R Aerith 的裙子盒子原来只有 2–3 cm 长）；
  - 位置写在名字前面的裙子（`CB_skirtA`、`LF_skA`）不再每条链算一件衣服：同一锚骨下、网格相连的合成一件。
- 新工具 `scripts/mmd_physics/cloth_check_pmx.py`（只读，普通 Python）：数上面这些毛病，每个模型一行，可出 JSON / CSV。
- 新工具 `scripts/mmd_physics/cloth_rebuild_blender.py`（Blender 后台）：用插件重建现成 PMX 的布料物理，只换刚体和关节，
  其余数据逐字节不变；`--same-bones`、`--addon-dir`（新旧对比）、`--drop-test`。
- `skin_clip_blender.py`：`--surface "*"`、`--bones auto`。

**用户如何操作**

- Blender 里插件面板（N 侧栏 MMD → Cloth Physics）多了「By body part / Old: near = none」和「Boxes on the cloth」，默认就是新做法。
  插件是目录链接装的，重启 Blender（或 Reload Scripts）就是 0.2。
- 以后用 ROE / 剑星 / FF7 / CCFF7R / 对魔忍 / 洛奇英雄传的导出脚本导 PMX，自动用新插件。
- 已归档的 PMX：`blender -b --factory-startup --python scripts/mmd_physics/cloth_rebuild_blender.py -- in.pmx out.pmx`，
  有 full 版时再 `cloth_collision_pmx.py out.pmx final.pmx --colliders-from <full 版按裸体贴合的>`。

**实现原理与兼容性**

- `api.setup` 的参数只加不改（`collision="classes"|"near"`、`seat`、`attach_ends`）；各导出脚本对插件打的补丁
  （Vindictus 的 `candidate_bones` / `classify`、对魔忍的 `NAME_HINTS` / `HAIR_NAME` / `setup` 包装、CCFF7R / FF7 的
  `LIMB_HELPER`）都照常生效。`analyze.find_garments(mode="legacy")` / `collision="near"` 可回到旧做法对比。
- 碰撞阈值 2 mm，和 ROE / 剑星导出之后跑的 `release_rest_overlaps` 一致。
- 插件自己做不到碰撞体贴合裸体（碰撞体是 Convert_to_MMD5 按穿衣网格量的），这一步仍是 `cloth_collision_pmx.py`。
- 没改：Convert_to_MMD5 `convert/skirt.py` 的 `_box_frame` 有同一个左手系（用户自己的插件，只在找不到本插件时用）。

**已执行的验证**

- 2000 个随机坐标架：旧 `box_frame` 行列式全是 −1，99% 转偏 1° 以上，最多 90°；新的 0°。
- a08 穿衣版（手势舞，裙子顶点进腿部皮肤 / 护腿，每帧）：原版 705 / 45；旧插件重建 695（重建流程能复现原版）；
  新插件 78 / 2.2；新插件 + full 版裸体贴合的碰撞体 20.8 / 2.1（10-18 手工修的 27 / 2.5）。
- 别的游戏（旧 → 新，每帧进腿的布料顶点）：CCFF7R Aerith 72.9 → 53.9，对魔忍小队 Anemone 57.7 → 9.4，洛奇英雄传
  Fiona PCF_003 239 → 38.2，FF7 Tifa 0 → 0；静置掉落测试 Tifa 2 处拉断 / Anemone 3 处 / Fiona 1 处 → 全部稳定，
  剑星 Eve 稳 → 稳。
- ROE 全部 212 个主 PMX 检查：198 个带物理，180 个至少有一类毛病；81 个布贴着腿的模型全部一半以上不撞腿；盒子不贴布
  1032 / 2366；穿过身体的横向关节 172 个（39 个模型）。归档文件都没改。
- 重建工具输出的 PMX 只有刚体和关节和原文件不同。

---

## 2026-10-18 — 剑星：Gantz Reika A / B 有了高清 .blend，插件能把它们的全部材质换成游戏材质（新工具 `hq_mod_outfits.py`）；插件按模型大小换算次表面散射半径，脸不再糊

**新增 / 修复**

- 用户：「E:\game_export\StellarBlade\Reika\pmx 这个现在有高清材质么，能在blender里的mmd插件里添加高清材质么」。
  - Reika 的 PMX 只有 MMD 材质，每个材质一张颜色图。
  - 剑星游戏材质插件只换得上头、头发、眼睛 13 个，借的是 Cooling Suit 的高清 .blend。
  - mod 的衣服（A：`SuitA_Body`、`SuitA_Mesh`；B：`SuitB`、`SuitA_Body`）和 B 的皮肤 `EveSKin` 保持 MMD 着色。
- 新工具 `scripts/stellarblade/hq_mod_outfits.py`：
  - 用 CUE4Parse 从装好的 mod 读材质实例，顺着 `Parent` 读到游戏的父实例和母材质，按 UE 的规则合并（子实例优先，母材质的默认值兜底）；
  - 交给 `hq_materials.py` / `hq_materials_blender.py`，这两个脚本都不改；
  - 在存档文件夹里生成 `Eve_Mod_GantzReika_A_HQ.blend` / `_B_HQ.blend`，原来的 .blend 不动。
- 两套衣服：
  - 都继承 Planet Diving Suit 的 `MI_P_EVE_09_Metal02_Layered`（母材质 `MA_CH_P_EVE_09`），接 ORM、DirectX 法线、发光。
  - 这个母材质的发光走 GlowEmissive 层（静态开关 `UseGlowEmissive`）：发光贴图的红通道 × `ML_GlowEm_EyeCoreHDRTint`。
    mod 把这个颜色从游戏的黄绿 (117, 271, 2.36) 改成了蓝色 HDR (0, 0.56, 271)，原样保留。
- B 的皮肤：
  - 继承 Eve 身体的 `MI_Basebody_V02_F2`（`MA_Skin_EVE`），`hq_materials.py` 不认它的参数名，由本工具在 Blender 里自己接；
  - `ORSS Mask` 的 G 映射到 0.229–1.108 当粗糙度，B 当高光；DirectX 法线；
  - 次表面照抄脸，和脸的接缝对得上。
- 存档 .blend 原来按文件名猜着接的 ORM / 法线 / 发光节点被新接线顶掉后，删掉。
- 插件 `stellarblade_game_materials`（`scripts/stellarblade/game_materials_blender.py`）：
  - 搬过来的次表面散射半径乘「导入模型的高度 ÷ 172」。存档 .blend 是厘米单位，PMX 按 0.08 导入后差不多是米。
  - 之前脸的 1 cm 散射变成 1 m，游戏材质下整张脸糊成一片蜡色，Cooling Suit 也一样。

**用户如何操作**

- Blender 里用 mmd_tools 导入 `E:\game_export\StellarBlade\Reika\pmx\Mod_GantzReika_A|B\*.pmx`。
- 在 N 侧栏 MMD 页「剑星游戏材质」点「换上游戏原始材质」。面板显示「Eve_Mod_GantzReika_A_HQ：换了 15 个材质，没找到 0 个，错误 0」（B 是 16 个）。
- 已经开着的 Blender：
  - 新的高清 .blend 直接找得到；
  - 次表面的修正要在偏好设置里把插件关掉再打开，或者重开 Blender。
- 重做高清 .blend：`python scripts\stellarblade\hq_mod_outfits.py [--only Mod_GantzReika_B]`。

**原理与兼容性**

- 插件按「含这个 PMX 的材质最多的高清 .blend」选来源：
  - Reika 现在从自己的高清 .blend 搬全部材质，头、头发、眼睛的网络和 Cooling Suit 那份一样，眼睛按游戏参数；
  - Cooling Suit、Fiona 等其他 PMX 的来源不变。
- PMX 没有重导：mod 的 ORM 红通道（AO）全是 1，`--hq-materials` 的「底色 × AO」等于原图。
- 没照做：发光层的菲涅耳 / Boost 项；皮肤的 `MicroNormal`（毛孔）和 `NC_E Mask`，记在 `skin.json` 里。
- 数据：`E:\game_export\StellarBlade\_meta\hq_materials\Mod_GantzReika_A|B\`（原始 JSON、合并后的实例、`materials.json`、`skin.json`、日志）。
  两个存档文件夹的 `README.txt` 各加了「高清版 / HQ」一节。

**验证**

- 用插件自己的按钮（后台 Blender 3.6）测：
  - A 换上 15/15、B 16/16，贴图不缺，没留下库条目；
  - 两种着色状态下各导出一次 PMX：A 逐字节一致；B 差 12 个字节，是肚脐上一个退化顶点的法线。不装插件连着导出，这个法线也在两个值之间随机变，是 mmd_tools 的问题；
  - 「去掉游戏材质」后插件节点为 0；
  - Cooling Suit 复测 17/17，导出一致。
- 对比图（全身 / 胸 / 腿 / 脸，MMD 着色和游戏材质并排）：`E:\game_export\StellarBlade\Reika\pmx\Mod_GantzReika_A|B\插件效果_游戏材质对比.jpg`。
- 脸放大比：修之前糊成蜡色，修之后皮肤和法线细节都在，和 MMD 着色的色调接近。

## 2026-10-18 — ROE 插件 v1.1.17：新按钮「2.6 游戏原版眼睛」，眼睛换成游戏自己的眼球着色器（新模块 `roe_eye_blender.py`）

**新增**

- 用户：「目前blender 3.6里的ROE是哪个插件……在这里也就加个按钮，可以把眼睛材质修复成游戏里一模一样的」。插件就是
  `scripts/riseoferos/roe_xps_addon.py`（Blender 3.6 里装的是这个文件的一份拷贝，不是链接）。
- 「2.6 游戏原版眼睛」：用游戏的 5 张眼睛贴图（虹膜、眼白、虹膜遮罩、眼睑遮蔽、眼白凹凸）现场合成眼球，瞳孔缩放、角膜视差、
  角膜缘颜色、眼睑阴影、金属度 / 光滑度都按游戏材质的数值和游戏着色器的算法（照 `roe_fighter_unity` 里从编译后代码还原的
  `RoeEye.shader`）。旁边的「瞳孔」滑条默认 0 = 游戏展示视频里的大小。
- 节点加在原眼睛材质里（`hq_` 前缀 + `hq_output`），「ROE 游戏材质」面板的 MMD / 游戏切换、移除对眼睛同样有效；PMX 再导出不变。
- 第一次用到 a 族眼睛时，`hq_material_data.py` 从游戏包读出了 `pc_a_nk_eye_iris_rgbx_Albedo`，存进 E 盘的材质缓存。

**用户如何操作**：Blender 3.6 的 N 面板 → ROE 页签，导入 FBX 挂好材质或导入 PMX 后点「2.6 游戏原版眼睛」。已经开着的 Blender
要在「偏好设置 → 插件」里把「Universal XPS / ROE」关掉再打开（或重启）才会出现新按钮。

**原理与兼容性**：PMX / XPS 的眼睛是一张烘好的图（纯色眼白 + 原尺寸虹膜，瞳孔只有虹膜的 11%）；游戏每帧用 5 张贴图合成，
瞳孔约占虹膜的 29%、有角膜缘颜色、眼白血丝和凹凸、眼睑阴影、角膜下的景深。切线空间用常量法线贴图颜色从 mikktspace 取 T / B，
镜像的那只眼方向也对。光照用 Blender 的 Principled BSDF（游戏的粗糙度、金属度、4% 反射），游戏重塑的圆斑高光、Unity 的光照
探针和色调映射没有一比一复刻。安装时旧版留了备份 `roe_xps_addon.py.bak-v1.1.16-20261018`。

**验证**：后台 Blender 里导入 a08 PMX，先 2.5（换 9 个槽、错误 0）再 2.6（1 个槽、错误 0，`hq_output` 激活）；装好的插件拷贝
（v1.1.17）在 a06 上直接点 2.6 也成功。侧 40° 渲染测瞳孔位置：视差 0 / 游戏值 / 4 倍时，瞳孔朝镜头一侧依次移动，左右两只眼
方向都对；游戏值下的偏移约为虹膜半径的三分之一，和格斗游戏工程的记录一致。

## 2026-10-18 — Inase a08 的裙子不再穿腿：裙子刚体转回布上、裙片按网格重连（新工具 `pmx_skirt_fix.py`），大腿分两半、小腿按护腿量；新量具 `skin_clip_blender.py`

**新增 / 修复**

- 用户：「inase变身后的衣服的裙子和腿的碰撞有问题，穿模了，修复一下变成一个碰撞自然的pmx」。归档的 `pc_a08_hd.pmx`
  跳哪段舞都穿腿、穿进金色护腿。找到四个原因：
  1. 裙子上半截和胯部链子在 10 组，腿不碰 10 组（`cloth_collision_pmx.py` 早能修，只修过 full 版）；
  2. 两边前片整条链的盒子横在布上，和布面差 60–73°，布在盒子两边各多出 4–7 cm，大腿从盒子旁边直接进到布里；
  3. mmd_cloth_physics 按链根绕腰的角度给裙片排序连 `H.` 关节，a08 的侧、前、后片挂在同一块胯甲下，顺序乱了：前片隔着大腿连到
     后片、右前片横穿右大腿连到后中、4 个关节一头一尾是同一个刚体；胯部链子后端粘在胯甲上却没挂；
  4. 腿的碰撞体按裸体量，大腿根细了 2 cm，小腿比护腿细 1.3 cm。
- 新文件 `E:\game_export\RiseOfEros\Inase\pmx\pc_a08_hd\pc_a08_hd_裙子碰撞修正.pmx` 和 `pc_a08_hd_bustB_裙子碰撞修正.pmx`
  （两者只差胸部参数），原版不动。对比视频在同一文件夹。
- 新工具 `scripts/mmd_physics/pmx_skirt_fix.py`：`--boxes` 把差 35° 以上的盒子转回布上（法线 = 顶点最薄的方向，靠里那面放在布
  最靠里的点上），`--links` 按「两根骨头至少 8 个顶点共用权重」重连链与链之间的关节（a08：删 19、补 13、留 13，左右对称），
  `--seat` 把方向对、但布往里多出来的盒子往里挪（不挪进身体）。
- `cloth_collision_pmx.py`：`--thigh-halves`（给 足D 补碰撞体，大腿分上下两半量；a08 大腿根 5 → 6.8 cm），`--shins-from <材质>`
  （小腿按护腿 / 靴子量，分两半，下半在新加的 ひざD 上；a08 0.40 → 0.56）；输入、输出不在同一个盘时复制贴图的那一步不再报错。
- 新量具 `scripts/mmd_physics/skin_clip_blender.py`：拿模型自己的腿（皮肤或护腿）当尺子，逐帧数裙子陷进去的顶点；
  ROE 的 ThighTwist / CalfTwist 也算腿骨（a08 一半的大腿皮肤、整个护腿在它们上面）。

**用户如何操作**

```powershell
cd scripts\mmd_physics
python cloth_collision_pmx.py pc_a08_hd_full.pmx full_fit.pmx --skin "pc_a01_nk_body_nude,pc_a_nk_face" --thigh-halves
python pmx_skirt_fix.py pc_a08_hd.pmx step1.pmx --seat 0.06
python cloth_collision_pmx.py step1.pmx pc_a08_hd_裙子碰撞修正.pmx --colliders-from full_fit.pmx --shins-from pc_a08_hd_body1_01_body_mat
```

**原理与兼容性**：只改刚体的位置、朝向、大小、碰撞组和链与链之间的关节，骨骼、权重、网格不动；不写新参数时
`cloth_collision_pmx.py` 的输出和原来逐字节相同。胯甲（两半裙子的链根）保持会动：改成跟骨头走试过，更差。
mmd_cloth_physics 插件本身的排序和盒子朝向没改，它做的别的 ROE PMX 裙子多半有一样的问题。

**验证**（`skin_clip_blender.py`，仿 MMD 物理，每帧陷进腿里的裙子顶点，胯甲在大腿根褶子里的那部分另算）：

| 舞 | 腿 | 原版 | 修好后 |
|---|---|---|---|
| 手势舞 | 皮肤 | 705 | 27 |
| 手势舞 | 护腿 | 45 | 2.5 |
| 野狼disco | 皮肤 | 524 | 41 |
| 野狼disco | 护腿 | 12.9 | 4.5 |

两个修正版的 PMX 在 Blender 里导入，贴图都在（相对路径）；`--skin` 和 `--colliders-from` 两种用法对 HEAD 版逐字节回归通过；
用仓库里的工具重做和 scratch 里逐步做的结果一致（数值差 < 1e-6）。

## 2026-10-18 — 剑星：眼睛按角色读游戏参数（色调、色相、母材质默认值、角色自己的贴图），高清材质脚本和 PMX 导出都认；Eve 的存档按游戏材质重导；自发光按 `Emissive_CH` 取通道；画廊加「其他角色」

1. **起因**：ROE_pmx 窗口要用这套高清脚本导剑星另外 17 个女角色，可 10-17 的脚本给所有眼睛都套 Eve 的参数。
2. **做了什么**（`scripts/stellarblade/`）：
   - **`eye_material.py`**：
     - 参数补全：
       - `IrisHueShift`：UE 的 HueShift，绕灰轴旋转，Blender 里用 Vector Rotate 节点；
       - `IrisHueTint`、`ScleraTint`。
     - 实例没写的参数取母材质 `M_EyeRefractive` 自己的值（`M_EYE_REFRACTIVE`），不再取 Eve 的。
     - 新函数：
       - `eye_from_mi_json()`：一个眼睛实例 → `{material, params, textures}`；
       - `rewire_eye(mat, eye, roots, load)`：按记录换眼睛，材质里缺贴图可从文件加载。
     - Eve 的默认值也乘上她自己的色调 (0.656, 0.598, 1)。
   - **`hq_materials.py`**：
     - 眼睛实例写进 `materials.json` 的 `eyes`（按实例名）和 `eye`（游戏里用的那个），带贴图路径；
     - 找不到的贴图到 `E:\game_export\StellarBlade\_meta\hq_materials\_eye_textures\` 去找。那里是母材质的两张默认贴图和 Eve 的虹膜，CUE4Parse 导出。
   - **`hq_materials_blender.py`**：按 `eyes` / `eye` 换眼睛。
   - **`export_pmx_blender.py`**：
     - 读 `--hq-materials` 里的眼睛；
     - 新参数 `--eye-mi <实例 JSON>` 和 `--keep-eye`；
     - 名字对得上眼睛实例的材质也当眼球：加眼球骨骼，加高光球面贴图。
   - **`html/make_gallery.py`**：
     - 新分类「其他角色」（kind `npc`）；
     - 标题改为「剑星角色导出总览」；
     - 统计项改成「服装编号 / 角色」，`npc` 单独计数。
3. **怎么用**（详见 README「眼睛」里的「其他角色」）：
   - 把角色眼睛实例的 JSON 放进 `hq_materials.py --mi-json` 的文件夹；
   - 或者给 `export_pmx_blender.py` 加 `--eye-mi <json>`。
4. **原理与兼容性**：
   - **算法来源**：反汇编游戏的着色器确认：虹膜 = HueShift(虹膜贴图) × `IrisHueTint` × `IrisBrightness`。
     - Eve 的实例和 `MI_MetaEyes_BlueEyes` 是同一个编译好的着色器。蓝眼就是靠色调把橙棕色的共用贴图变蓝的。
     - 工具在 `E:\tools\sb_shaders\`。
   - **覆盖范围**：游戏里 31 个 `M_EyeRefractive` 实例全部能解析，女角色的眼睛都用这个母材质。
   - **接口**：
     - 旧调用 `rewire_eye(mat)` 和 `link_eye_colour(...)` 不变，默认仍是 Eve 的参数；
     - `params_from_scalars` 改为 `params_from_values(scalars, vectors)`。
   - **Eve 的眼睛**：乘上色调以后，贴图上的虹膜从 (133, 86, 56) 变成 (114, 68, 56)，略暗，橙色少一点。
     - 游戏截图屏幕上的虹膜约 (91, 46, 16)：比两者都暗、偏金，差在游戏的光照、反射和色调映射上。
     - 用户在「不乘色调、更像截图」和「严格按游戏材质」之间选了后者（对比图 `E:\game_export\StellarBlade\Eve\pmx\CH_P_EVE_Nikke_06\眼睛色调对比.jpg`），存档已按它重导，见第 5 点。
   - **自发光改按游戏的规则**（`hq_materials.py`、`hq_materials_blender.py`；ROE_pmx 发现）：
     - 只取自发光贴图里 `Emissive_CH` 选的那一个通道，Ver03 默认红通道。原来取 RGB 最大值 / 整张图，Iberis 的丝袜遮罩蓝通道几乎是空的，却整片发了光。
     - `EmissivePower` 为 0 或 `EmissiveColor` 是黑色（母材质的默认值）时不发光；原来实例没写颜色就当白色。
     - Cooling Suit 的自发光贴图三个通道一样：`UV2` 的 PMX 颜色贴图只有暗处 475 个像素变了（最多 27/255），高清 .blend 的 `UV2` 多一个分离通道节点。
5. **验证**：
   - **Blender 单元测试全过**：
     - Eve 默认；
     - Lily 的记录从文件加载她自己的贴图；
     - 材质里已有贴图时按名字找到；
     - 非眼睛材质不动。
   - **Cooling Suit 重导到草稿**：
     - 烘出的眼睛和 numpy 按同一公式算的参考图比，虹膜平均差 0.07/255，眼白 0。
     - PMX 其余部分（顶点、UV、面、权重、骨骼、表情、刚体、关节）和存档完全一致，只有眼睛贴图变了。
   - **`hq_materials.py`**：加入 Eve 和 Lily 的眼睛实例后，`eyes` 列出 4 个，`eye` 选对；Eve 的贴图在服装文件夹里找到了。
   - **画廊**：
     - 用临时清单加一条 npc，生成到草稿。分类按钮、徽章、统计、标题都对。
     - `index.html` 没动：它归 ROE_pmx 管，那边已经用新脚本重新生成。
   - **存档按新眼睛重导并替换**（旧文件备份在草稿 `eye_iris\backup_1017\`）：
     - Cooling Suit：PMX 只有眼睛贴图变了，其余（顶点、UV、面、权重、骨骼、表情、刚体、关节）不变；4 张回读预览重拍，链根漂移仍是 1.1 cm。
       高清 .blend 只有眼睛材质变了（21 → 24 个节点）；自发光修正后 `UV2` 再多一个节点。
     - Fiona、Reika A / B 的 PMX：只有眼睛贴图变了，权重按骨名比完全一致，预览正常。
     - 三个 mod 的 XPS：骨骼、网格位置完全一致，只有眼睛贴图变了，法线差最后一位（浮点抖动）。
     - `眼睛修复对比.jpg` 换成最终版，新增 `眼睛色调对比.jpg`；`_meta\pmx_logs` 换成这次的日志。
   - **插件**：剑星材质插件从新的高清 .blend 搬材质，17 个都换上了；眼睛的色相旋转、色调、亮度节点和连线都对，`UV2` 的自发光接上了。

---

## 2026-10-17 — 剑星：Eve 的眼睛按游戏材质的参数重做，虹膜大小和颜色与游戏一致（新模块 `eye_material.py`；PMX 导出、高清 .blend 都用它）

1. **起因**：用户：「这个eve的眼睛眼仁有点小，看看游戏里究竟是什么样子的，修复一下导出脚本」。
2. **查到的原因**：
   - 眼睛颜色是 `validate_eve.py` 的 `link_eye_color()` 拼出来的，虹膜半径凭目测写死成 UV 0.07，亮度提 2.6 倍。
   - 游戏的眼睛材质实例 `MI_EyeRefractive1`（母材质 `M_EyeRefractive`）：`Iris UV Radius` 0.145、`ScaleByCenter` 0.849798、`PupilScale` 0.862、`LimbusUVWidthColor` 0.045、`IrisBrightness` 5、`ScleraBrightness` 1.6。
   - 在眼球网格上，游戏的虹膜外缘是 UV 半径 0.145 × 0.85 = 0.123。旧的 0.07 只有它的 57%，虹膜宽度只有游戏的约 41%（眼球 UV 不是线性的），颜色也偏暗偏灰。
3. **做了什么**（`scripts/stellarblade/`）：
   - **新 `eye_material.py`**：
     - 按游戏的算法用 Blender 节点算眼睛颜色：整只眼的 UV 绕中心缩到 85%；虹膜贴图铺满半径 0.145 的圆，瞳孔按 PupilScale 收小；角膜缘往里 0.045 内过渡到眼白；虹膜 ×5、眼白 ×1.6。
     - `rewire_eye()` 把材质里旧的眼睛节点换成这一套：只删掉只给底色用的节点，法线那一路不动。
   - `validate_eve.py` 的 `link_eye_color()` 改用它，以后导出的 .blend 直接是对的。
   - `export_pmx_blender.py` 新增 `rewire_eyes()`，烘焙前把 .blend 里的眼睛换掉。从存档里的旧 .blend 导出的 PMX 也对，报告字段 `eyes_rewired`。
   - `hq_materials_blender.py` 做高清 .blend 时也换，剑星材质插件拿到的就是新眼睛。
4. **怎么用**：导出命令不变。已经导出的 PMX 重导一次就好。
5. **原理与兼容性**：
   - UE 的 ScaleUVsByCenter 是 `(uv - 0.5) / s + 0.5`，所以 0.85 是把内容缩小。
   - 一开始反过来理解成 UV × 0.85，算出 0.1706，正好落在眼球网格角膜凸起的边缘那圈顶点上；但渲染出来虹膜几乎占满眼裂，和游戏对不上，排除了。
   - 没做角膜折射（游戏里瞳孔会被放大一点）和眼角阴影。
   - 只动眼睛的底色，其余材质、骨骼、权重、物理都不变。
6. **验证**：
   - **游戏参照**：游戏自带的引擎渲染图 `ClearReward_Nikke_01`（DLC_2 UI 贴图）。
     - 尺寸：虹膜宽 ÷ 眼角到眼角宽，游戏 0.49，新 0.50，旧约 0.38。虹膜上下都碰到眼皮，和游戏一样。
     - 颜色：虹膜中位色游戏 (98, 50, 21)，新 (105, 62, 36)，旧 (76, 46, 32)。
   - **烘焙**：节点版烘出的贴图和 numpy 按同一公式算的参考图比，虹膜平均差 0.09/255，眼白 0。
   - **Cooling Suit 重导**（同样的参数）：只有 `MI_EyeRefractive1_baked.png` 变了。PMX 的顶点位置、UV、面、权重、材质、骨骼、表情、刚体、关节全部一致，法线差 1.8e-7（浮点抖动，和以前一样）。
   - **高清 .blend 重建**：只有眼睛材质变了（17 → 21 个节点），其余材质节点数一致，22 张贴图都在。
   - **已替换的存档**：`E:\game_export\StellarBlade\Eve\pmx\CH_P_EVE_Nikke_06\` 的 PMX、贴图、预览，以及 `Eve\blend\CH_P_EVE_Nikke_06\Eve_CH_P_EVE_Nikke_06_HQ.blend`。对比图 `眼睛修复对比.jpg` 放在 PMX 文件夹里。
   - **两个 mod 也重导了**（用户：「重导，画廊也更新」）：Fiona、Reika A / B 的 PMX 和 XPS 都已重导并替换存档。
     - PMX：只有眼睛贴图变了。另外多了两根脚尖骨 `左つま先` / `右つま先`（Fiona 313 → 315，Reika 286 → 288 骨）：这是 Convert_to_MMD5 09-26 修的，09-25 那版的 `つま先ＩＫ` 导出后其实不是 IK。权重按骨名比完全一致。
     - XPS：骨骼、网格完全一致，眼睛变了。口腔颜色从浅灰 (231, 231, 231) 变成材质本来的暗红 (97, 29, 36)。原因是 blender2xps 的 `material_base_color()` 只要 mmd_tools 加载了，就优先取 MMD 材质默认的 0.8 灰；09-25 导出时没带 `--factory-startup`，这次带了。
     - 旧文件都有备份。
   - **画廊**：
     - 存档清单里的路径换成 E:（用存档工具的 `build_resolver`）；
     - `make_gallery.py` 在 D: 没有清单时自动读存档，新增「高清材质」徽章和「高清版」一行，附录补了高清材质和插件；
     - 页面重新生成，634 个链接只有一个已知的测试探针失效。
   - **还是旧眼睛**：存档里 148 个 Eve 的 .blend（就地改要用户同意）。从它们导 PMX 时会自动换成新眼睛。

---

## 2026-10-17 — 新插件「Stellar Blade Game Materials」：导入剑星 Eve 的 PMX 后一键换成游戏原始材质（和 Vindictus、ROE 的插件一样，可切回 MMD 着色）

1. **起因**：Cooling Suit 的 PMX 导出以后，用户问「blender哪个插件能导入高清材质」。当时没有：Vindictus 和 ROE 的插件只认自己游戏的存档。用户说「做」。
2. **做了什么**：
   - **新插件 `scripts/blender_addons/stellarblade_game_materials`**（3D 视图侧栏 → MMD → 剑星游戏材质），按钮和另外两个材质插件一样：
     - 「换上游戏原始材质」；
     - 「游戏材质 / MMD 着色」切换；
     - 六个实时滑块：法线强度、粗糙度、金属度、清漆、绒毛光泽、自发光；
     - 「参数恢复默认」「去掉游戏材质」；
     - 「高级」里可以改存档目录、直接指定高清 .blend，还有「重新扫描存档」。
   - **新核心 `scripts/stellarblade/game_materials_blender.py`**：
     - 按材质名在存档所有 `*_HQ.blend` 里找同名材质。同名最多的那个 .blend 是这个模型的「家」，打平时看模型名里的服装包名。PMX 的 `<名>_gloss` 跟着 `<名>` 走。
     - 把游戏材质追加进来，整套节点复制进 PMX 的材质（`sbhq_*`，带自己的输出节点），再删掉追加的那份和空库条目。
     - 有贴图驱动的输入，前面插乘法节点；常数输入（头发粗糙度等）原值记在节点上直接乘。
   - 插件按文件路径加载核心，模块名单独起（`sb_game_materials_core`），和 Vindictus 插件的 `game_materials_blender` 不冲突。
3. **怎么用**：
   - 本机已经用目录联接装进 Blender 3.6；在「编辑 → 偏好设置... → 插件」里搜 `Stellar Blade Game Materials` 勾选。Blender 已经开着时，先点右上角的「刷新」。
   - 用 mmd_tools 导入 PMX，选中模型，点「换上游戏原始材质」。
   - 详见插件的 README 和 `scripts/stellarblade/README.md`「高清材质」第 5 步。
4. **原理与兼容性**：
   - 材质从存档的高清 .blend 里搬（`hq_materials_blender.py` 做的），不读游戏文件；贴图引用存档里的原文件，不复制。
   - mmd_tools 的节点一个不删，切换只改激活的输出节点和混合模式，所以再导出 PMX 和原来一样。
   - 只在 Blender 3.6 上测过。现在存档里只有 Cooling Suit 一个 `_HQ.blend`。
   - 其他套在 Eve 身上的 PMX（Reika、Fiona mod）只能换上和原版同名的头、头发、眼睛；mod 自己的衣服保持 MMD 着色。
5. **验证**（Blender 3.6，无界面）：
   - **Cooling Suit 的 PMX**：
     - 17 个材质全部换上，0 没找到、0 错误。混合模式对：贴花是 alpha 裁切，头发是 alpha hashed，`_gloss` 不透明。
     - EEVEE 渲染：游戏材质下连体衣有乳胶清漆，夹克有针织纹理和褶皱法线，腿上贴花是透明的白字。对比图：`E:\game_export\StellarBlade\Eve\pmx\CH_P_EVE_Nikke_06\插件效果_游戏材质对比.jpg`。
   - **滑块**：清漆调到 0、法线调到 2 都看得到变化。头发粗糙度 0.28 → ×1.5 = 0.42，「参数恢复默认」回到 0.28。
   - **再导出**：游戏材质和 MMD 着色两种状态下各用 mmd_tools 导出一次 PMX，都和原文件一致：17 个材质的贴图、sphere、颜色、面数，以及顶点 131087、面 178364、骨骼 256、表情 79。
   - **去掉游戏材质**：17 个材质恢复原样，`sbhq_` 节点剩 0。
   - **库条目**：空库条目当场删掉；用户自己从高清 .blend 链接了材质时，库条目保留，链接的材质照常可用。
   - **和另外两个插件一起用**：从 3.6 的插件目录同时启用 mmd_tools、Vindictus、ROE 和这个插件，三个面板都在 MMD 标签页，互不冲突。
   - **Reika A**（`Mod_GantzReika_A`）：13 个换上，2 个是 mod 的衣服（`SuitA_Body`、`SuitA_Mesh`），没找到。同名贴图和原版逐像素一样（Reika A / B、Fiona 都查了）。

---

## 2026-10-17 — 剑星：Eve 的 Cooling Suit（Alice）导出 PMX，带游戏完整材质（新工具 `hq_materials.py` / `hq_materials_blender.py`，`export_pmx_blender.py --hq-materials`）

1. **起因**：用户问「eve的Cooling Suit 之前导出过pmx么」。答案是没有，存档里只有 9-26 的 .blend。接着用户说「导出来，带高清材质的」。
   - 存档的 .blend 只接了底色：服装自己的法线、ORM、遮罩、自发光贴图都在 `textures\extra\`，但没接上。
2. **做了什么**（`scripts/stellarblade/`）：
   - **新 `hq_materials.py`**（普通 Python）：读服装的材质实例（CUE4Parse 导出的 JSON），整理出每个材质用哪张贴图、哪些参数，写成 `materials.json`。同时生成 PMX 用的颜色贴图，原尺寸 4K：底色 × AO + 自发光。
   - **新 `hq_materials_blender.py`**：按游戏的接法把 .blend 接成完整的 Principled 材质。包括 ORM（粗糙度、金属度、AO 高光遮蔽）、法线（翻绿通道）、清漆、绒毛、自发光、针织花纹法线，贴花按 1/3 透明度裁切。另存一份 `_HQ.blend`，原 .blend 不动。
   - **`export_pmx_blender.py --hq-materials`**：
     - 转换前，底色换成上面那几张 4K 颜色贴图；
     - PMX 写出后，有清漆遮罩的材质拆成哑光和光泽（`_gloss`）两份，光泽那份加高光和加算球面贴图，看起来是乳胶；
     - 判断光泽区之前先把遮罩模糊，免得缝线上的面被分成哑光、留下斑点。
   - **`anchor_skin_helpers()`**：有的服装在手臂的 UE 辅助骨下面挂了细绳或小布片，布料物理会把辅助骨本身也做成摆动的第一节，连带整只袖子一起甩。这种链根改成跟随骨骼。
   - **存盘修正**：用 PMX 模块改完存盘时带上附加 UV 的个数。以前按 0 写，顶点数据会错位。
3. **怎么用**：
   ```powershell
   cue4parse.exe -i <Paks> -g GAME_UE4_26 -m StellarBlade_1.1.0.usmap -f json -o <dir> -p "SB/Content/DLC_2/Art/Character/PC/<包名>/Mat/*"
   python scripts\stellarblade\hq_materials.py --mi-json <dir> --textures <服装文件夹>\textures --out <dir2> [--pattern Knitted_N=<png>]
   blender -b <服装.blend> --python scripts\stellarblade\hq_materials_blender.py -- --materials <dir2>\materials.json --save <服装文件夹>\<名>_HQ.blend
   blender -b <服装.blend> --python scripts\stellarblade\export_pmx_blender.py -- --out <dir3> --hq-materials <dir2>\materials.json
   ```
   详见 `scripts/stellarblade/README.md`「高清材质」。
4. **原理与兼容性**：
   - 服装材质都继承 `MA_CH_Standard_Ver03`。实例没写的参数（比如花纹平铺 8 次）取母材质的默认值，从它的 `CachedExpressionData` 读。
   - 遮罩通道由实例里的通道向量决定，例如 `Shading_ClearCoat_CH`、`Fuzz_01_CH`。
   - MMD 一个材质只能有一张贴图，所以 AO 和自发光烘进 PMX 的颜色贴图；清漆的光泽改用拆分材质 + 高光 + 球面贴图来表现。
   - 不带 `--hq-materials` 时，导出和以前一样。`anchor_skin_helpers()` 只动名字是 `Ab-L-` / `Ab-R-`、蒙皮至少是下面 3 倍的链根，头发链不受影响。
5. **验证**（Cooling Suit，`CH_P_EVE_Nikke_06`）：
   - **文件位置**：
     - PMX：`E:\game_export\StellarBlade\Eve\pmx\CH_P_EVE_Nikke_06\`；
     - 高清 .blend：`E:\game_export\StellarBlade\Eve\blend\CH_P_EVE_Nikke_06\Eve_CH_P_EVE_Nikke_06_HQ.blend`，22 张贴图都是相对路径；
     - 游戏数据：`E:\game_export\StellarBlade\_meta\hq_materials\CH_P_EVE_Nikke_06\`。
   - **回读**：324 骨 / 70 刚体 / 52 关节，26 个 MMD 表情加 ARKit 表情；撕裂 0、权重空洞 0、付与顺序违规 0；15 条物理链的链根站 60 帧最多漂 1.1 cm；套「来杯好茶」跳舞正常。
   - **光泽拆分**：连体衣 36280 个面是光泽，袜子、鞋等 23716 个面是哑光。肩部细绳和袖下小布片照常摆动，袖子本身不再甩。
   - **贴花修正**：存档原版的贴花被画成黑色方牌（材质不透明）。游戏里是白字直接印在衣服上，高清版和 PMX 都改对了。
   - **可复现**：用 `_meta` 里的数据重新导出，和检查过的那份比，只有法线差 2e-7 以内。重新生成的高清 .blend，材质节点和存档的完全一样。
   - 对比图：`E:\game_export\StellarBlade\Eve\pmx\CH_P_EVE_Nikke_06\高清材质对比.jpg`。

---

## 2026-10-17 — Rise of Eros：10-17 游戏更新的新内容导出——e11（Miri 第 11 套，新 SSR）、c09_outfit1（Misa 9 觉醒版）、e01 新套装 sm；套装工具也读游戏的运行时缓存

1. **起因**：用户：「ROE有新角色了，捞下来」。
2. **查到的新内容**：游戏 10-17 14:06 下载的更新在运行时缓存（`LocalLow\Pinkcore\Rise of Eros\AssetBundles`）里，安装目录没变。
   - 编号没有新增：141 个，存档里没有的 19 个和 10-06 一样（a00 + 18 个只有骨架 / 没有独立网格的）。
   - **e11**：10-06 时只有骨架，这次第一次带上网格（4.8 MB）和贴图（57 MB），还有技能特效和抽卡视频，是新 SSR。
   - **c09_outfit1**：Misa 9 的觉醒版。只换贴图和材质，网格用 c09 主包，预制体只在 `meta_armor_pc_c09_outfit1` 包里。
     提取脚本按名字带上它，AssetStudio 照常导出 `pc_c09_outfit1_hd.fbx`，导出脚本当成 outfit 变体，不用改。
   - **e01 sm**：Miri 的一套新部件服装（`accessory/vertex_map/chara_tex_components_pc_e01_suit_sm`，部件网格包从
     3.6 MB 变成 6.2 MB）。
   - 小更新没重导：h09 的贴图、e01 latex 的贴图（update_3）、k04 的网格包（HD 只差 3 字节）、m01 swim 的部件包。
3. **做了什么**：
   - e11、c09_outfit1：提取 + 主导出（游戏材质 `.blend`、XPS、PMX + 胸部 B 版）。`complete_nude.py` 补全裸体：
     `_nude` / `_full` 各出 blend + XPS + PMX + B 版，带衣服版的身体跟着罩杯晃（`pmx_body_follows_cups.py`）。
   - e01 sm：`export_hq.py e01:sm`，拼装 + 游戏材质 + PMX + B 版 + XPS。
   - 7 个造型 21 个产物归档到 E 盘，画廊加 5 张卡片。
   - 用户：「高清材质留着」「可用的都放到E盘的相应位置」。这次顺带重导的 c09 主模型和重建过的 e01 / c01 家族裸模，
     头部是 10-02 以后的画法（描边眉毛 `*_eyebrow__stroke`，c 家族还有新虹膜）。E 盘的旧版（10-01 / 10-02）还是旧眉毛贴图，
     这三样也放进 E 盘替换（c09 补了胸部 B 版，两个裸模从新 `.blend` 重出 PMX / XPS，成套替换）。旧版整体挪到
     `E:\game_export\RiseOfEros\_meta\backup_替换前_20261017\`。
   - 清理：清单、日志、套装部件清单存进 `E:\game_export\RiseOfEros\_meta\roe_exports_leftovers_20261017\`
     （47 个文件，370 KB）。D 盘的提取和导出临时文件夹删掉，腾出 4.21 GB。
   - **材质缓存搬到 E 盘**（用户：「_hq_materials移动到E盘的相应位置吧」「blender的插件能自动找到这个高清材质么」）：
     `D:\roe_exports\_hq_materials`（1.51 GB，401 个文件，含别的窗口 10-11 留的 a08）逐个比 md5 后搬到
     `E:\game_export\RiseOfEros\_meta\_hq_materials\`，空的 `D:\roe_exports` 删掉。缓存里的 json 只记相对路径，整个搬走不坏。
     新的 `scripts/riseoferos/hq_cache.py` 统一决定缓存在哪：`ROE_HQ_CACHE` → E 盘这个文件夹（有的话）→ `<导出根目录>\_hq_materials`。
     `hq_materials_blender.py`（批量导出的 worker、「ROE 游戏材质」插件、roe_xps_addon 的 2.5 按钮都走它）、`add_weapon_blender.py`、
     `hq_slot_survey.py`、`pmx_add_weapon.py` 都改用它。插件里自己填了缓存目录的，仍以填的为准。
4. **在哪**：
   - `E:\game_export\RiseOfEros\Miri\{blend,xps,pmx}\`：`pc_e11_hd`、`pc_e11_hd_nude`、`pc_e11_hd_full`、`pc_e01_sm`；
   - `E:\game_export\RiseOfEros\Misa\{blend,xps,pmx}\`：`pc_c09_outfit1_hd`、`_nude`、`_full`；
   - 画廊 `scripts\riseoferos\html\index.html`。
5. **原理与兼容性**（这次顺手修的 4 处）：
   - **套装工具只读安装目录**：新套装的部件包只在运行时缓存里（安装目录的 e01 部件包还是 5 月的），
     `export_suits.py --list` 看不到 sm。现在 `suit_bundle.bundle()` / `bundle_names()` 把缓存一起读，同名包取较新的，
     和 `extract_character.ps1` 一样；`--list` 67 → 68 套。
   - **`export_hq.py` 的清单原来只认 D 盘拼过的套装**：D 盘清空以后连旧套装都不认识，`export_hq.py e01:sm` 报
     「unknown model」。现在也读游戏的套装列表。
   - **`pmx_copy_face_morphs.py` 认不出补全版的脸**：补全版保留衣服自己的头时，脸的材质叫 `pc_e11_hd_face` /
     `pc_c09_hd_outfit1_face`，原来的正则不认，直接报错退出。这两个模型自带 58 个表情，结果不受影响；以后没有脸部骨骼的
     头遇到这种名字也能补了。现在 `pc_…_face` 都算脸。
   - **画廊的「无网格」名单**：合并模式会保留旧记录，e11 有了模型卡片还挂在名单里。现在有模型卡片的编号不再列进去（18 → 17）。
   - 胸部：e11、c09_outfit1 的主模型和带衣服版用导出脚本加的胸部刚体（`bust=True`，ROE_pmx 的改动），
     B 版用 `tune_bust_pmx.py`；裸体版的 B 版是 `complete_nude.py` 做的。
6. **验证**：
   - 导出：e11 PASS（5 网格 / 11 槽 / 6 贴图，游戏材质 7 槽 0 错误，PMX 366 骨、93 刚体、110 关节、58 表情、
     手臂下垂 37°、权重空洞 0）；c09 + c09_outfit1 PASS（5 网格 / 12 槽 / 7 贴图）；e01 sm 拼装 PASS、游戏材质 14 槽 0 错误、
     PMX 撕裂 0、付与顺序违例 0、XPS 17 网格无缺贴图无零权重。
   - 补全：e11 身体 20148 顶点（5796 个新补的皮肤），c09_outfit1 19751 顶点；每个 PMX 都有 58 个表情（带衣服版 61，
     多 2 个材质形态 + 1 个组形态管衣服隐藏），胸部刚体都在。
   - 预览图都看过：e11 狐耳金紫舞娘装，裸体版没有衣服那层半透明纹路；c09_outfit1 银发蓝眼、袖子紫绿、刀发粉光，
     和 c09 主模型并排对比确认是换了贴图；e01 sm 漆皮短外套、吊袜带、渔网袜、靴子都在原位。
   - 套装工具改完：`--list` 多出 `e01:sm`，别的 67 套不变；`export_hq.py e01:sm --dry-run` 列出完整步骤。
   - 认脸正则对已知的 10 个材质名逐个测过：几种脸都认，`..._face_mat`、头发、身体这类不认。
   - 替换前比过：c09 主模型新旧 PMX 的顶点、面、材质、骨骼、58 个表情、67 个刚体 / 50 个关节完全一样，差的只是头部画法；
     两个裸模重建时修正项为空。替换归档 9 个产物 101 个文件，9/9 自检 OK。两次归档后画廊 2181 个链接全部存在，没有 D 盘链接。
   - 缓存搬家后实测：Blender（用户自己的插件设置）mmd_tools 导入 E 盘的 `pc_e11_hd.pmx`，点「ROE 游戏材质」：
     换了 7 个材质，保留 4 个（眼睛 / 睫毛 / 眉毛），错误 0。默认缓存就是 E 盘那个，`e11.json` 没被重写（没回头读游戏包），
     D 盘也没被重新建出 `roe_exports`。
   - **Inase / Luf 全部模型查了一遍**（用户：「检查下所有inase和luf的模型是否都有高清材质，放到可以用blender插件给pmx补上高清材质的位置」）：
     - 106 个 `.blend` 逐个打开：100 个身体 / 衣服 / 头发全是游戏材质。a01 teacher、g01 secretary、g01 sleepwear 三套的眼镜不是，
       这三套 10-01 导出，比 10-04 的玻璃规则早。a00 两个通用体里的 `liquid` 和 `pc_g05_hd_pmd`（带刚体显示材质的测试场景）
       不算常规模型。头部 106 个里 19 个是 10-02 的新画法（描边眉毛 / 新虹膜），87 个是旧画法。
     - 104 个 PMX（不含胸部 B 版）逐个用 mmd_tools 导入，点「ROE 游戏材质」：104 个全部成功、0 错误，每个换 1–15 个材质。
       第一次遇到的 27 个角色（a00–a12、a_swimsuit01、g01–g13）读游戏包把数据写进 E 盘缓存（46 次，共 29 分钟），
       之后同角色的 PMX 直接走缓存。缓存现在 31 个角色、9.0 GB，Inase / Luf 的 PMX 在 Blender 里补高清材质不用再读游戏包。

## 2026-10-17 — Vindictus：肩部加游戏矫正骨的辅助骨（新工具 `pmx_shoulder.py`），手往前举、举高时三角肌不再塌，离游戏的样子少一半以上

1. **起因**：10-11 查肩膀时，去掉转换插件的腋窝平滑（方案 A）以后，手往前举、举高时三角肌和后腋窝离游戏还差 3–7 cm。
   那是游戏肩部矫正骨的作用，用户选了「先做 A 试试」，这次接着做方案 B：像肘部那样用辅助骨补上。
2. **做了什么**：
   - **新工具 `scripts/vindictus/pmx_shoulder.py`**：每边加 3 根隐藏辅助骨（`左腕補1–3` / `右腕補1–3`）。它们挂在 肩C 下，用「回転付与」
     跟 腕 转 63 % / 70 % / 30 %，支点都在手臂轴线上（往外 150 cm / 往身体里 60 cm / 往外 12 cm）。
   - 肩关节 17.6 cm 以内、游戏挂在锁骨 / 上臂上的顶点重新分权重：
     - 身体那部分不动；
     - 一共不超过 4 根骨；
     - 目标是游戏 15 个肩部矫正姿势的形状，按舞蹈里常见的程度加权；
     - 腕 自转时和原来一样。
   - 顶点位置、表情、刚体、关节、材质都不变。
   - 试验文件 `PCF_005_手臂修正_肩部辅助骨.pmx`、`Fiona_手臂修正_肩部辅助骨.pmx` 放在各自 PMX 文件夹，等于
     `*_手臂修正_去腋窝平滑.pmx` 再加肩部辅助骨。存档里的 PMX 没动。
3. **怎么用**（普通 Python，在 `pmx_elbow.py` 之后跑，约 20 秒）：
   ```powershell
   python scripts\vindictus\pmx_shoulder.py <原.pmx> <新.pmx> --xps <导出这个 PMX 用的 XPS> [--report r.json]
   ```
   游戏数据（4 个姿势资源 JSON）已放进 `E:\game_export\Vindictus\_meta\elbow`，和肘部的放在一起。
4. **原理与兼容性**：
   - **游戏怎么做的**：`pcf_upperarm` 驱动 `upperarm_correctiveRoot`（转一半）和它上面平移的 `upperarm_out / fwd / bck / in`。
     比如往前上方举时，fwd 移 16 cm。
   - **辅助骨怎么学它**：辅助骨只能跟着 腕 转一部分。两个远处、方向相反的支点，角度小时几乎抵消，角度大时叠起来，肉就沿手臂
     摆动的方向滑一段。
   - **支点为什么放在手臂轴线上**：腕 自转时辅助骨和手臂转得一样，肩膀不被甩开。支点不在轴线上时，扭 90° 会甩出 2–3 cm。
   - **默认不加锁骨辅助骨**：它能把「肩往后拉」从 4.0 cm 降到 1.9 cm，但肩往前时会在肩胛骨上折出一道。
   - **去掉零碎权重**：拟合前把肩部小于 2 % 的零碎权重去掉。肘部工具留下的 0.00x ひじ補 权重占了骨数名额，手举高时在后腋窝
     挤出一道折痕。
   - **算作一根的身体骨**：动作不会单独转的身体骨（上半身4/5、首1、脸部的颈部骨）算一根。用户的 535 个 VMD 查过：244 个给
     上半身3 打了关键帧，全是 0°；其余这几根都没有关键帧。
   - **Blender 和 MMD**：比例不是 1 的付与，mmd_tools 是欧拉角缩放，MMD 是四元数插值。游戏姿势上两边差不到 0.1 cm，
     《最佳男主角》244 个关键帧最多差 1.2 cm、平均 0.004 cm。
5. **验证**：
   - **离游戏的形状**（左肩一带，最多 / 平均 cm，PCF_005；Fiona 见 `scripts/vindictus/README.md`「肩部辅助骨」）：
     - 往前上方举 7.08 / 0.55 → 2.68 / 0.22（Fiona 7.29 / 1.26 → 2.91 / 0.53）
     - 往前平举 5.80 / 0.46 → 2.38 / 0.19
     - 举高 55° 4.16 / 0.39 → 3.09 / 0.22
     - 手臂水平 1.99 / 0.20 → 1.80 / 0.14
     - 下垂往前 1.85 / 0.12 → 1.36 / 0.11
     - 往后摆不变；手臂放低的几个姿势差不到 0.25 cm；锁骨的姿势不变。
   - **Blender 里实测**（mmd_tools 导入，转 左腕 / 左肩：单轴、组合和《最佳男主角》全部关键帧）：和工具按 mmd_tools 方式算的一致到
     0.0001 cm。
   - **超出游戏数据的姿势**（手举到竖直再往后、往前 150°）：变形随角度平滑增大，不失控。
   - **折痕**：游戏姿势上每个顶点相对邻居的局部弯曲，往前上方举、往前平举比原来小（1.28 vs 1.79、1.03 vs 1.43 cm），举高 55° 持平。
     《最佳男主角》举得最高的几帧也不比原来深（Fiona 有盔甲，几个顶点多弯 1 cm，渲染图上看不出）。
   - **文件结构**：只多了 6 根骨，其余骨、顶点、法线、UV、表情、刚体、关节、材质、贴图都相同，每个顶点最多 4 根骨。
   - 对比图在 `E:\game_export\Vindictus\_disperse\肘部检查\`。
   - 剩下没做的：举高时游戏后腋窝那个圆的大褶、肩往后拉、Fiona 肩甲的位置。

---

## 2026-10-17 — 胸部限位可以上下分开设（`tune_bust_pmx.py --pitch-down / --pitch-up / --twist-down / --twist-up`）；乳奶模板的两个改法做成 PMX + 场景给用户比

1. **起因**：10-11 用户问「乳奶模板 限位能再大点么」，又说乳奶模板「控制胸部不是很平滑」。当时答的是：没有弹簧，胸压在限位最底下，
   限位放大就是多垂；想多晃又不多垂，可以只放大往上和两侧的限位，或者加一点弹簧。这次把这两个改法做出来。
2. **做了什么**：
   - **`tune_bust_pmx.py`**：俯仰、扭转的限位可以上下分开设。重力拉向的那一侧算「下」，每个关节、每根轴自己算，左右胸自动镜像。
     胸刚体在关节外侧时（Vindictus：往外 0.36、往前 0.47），重力还会让胸往外侧倒，所以扭转也要分。
   - 没有重力力矩的轴，不再误报「弹簧托不住」。
   - **PCF_005 上做了三个**（`E:\game_export\Vindictus\_胸部六种对比\PCF_005\`，PMX + `.blend` + 胸部特写，并排成
     `0_乳奶模板改法对比.mp4`）。三个的下限都还是 10°；往上 25°；扭转往外 10°、往里 20°；左右 ±20°：
     - `2a_乳奶模板_下限不变_上和左右放大`：没有弹簧；
     - `2b_乳奶模板_加弱弹簧`：弹簧按「下垂 20°」算（132），胸静止时还压在下限上，只压一半的重量；左右也有往回拉的力；
     - `2c_乳奶模板_加弱弹簧_阻尼0.8`：同 2b，阻尼 0.8。
3. **怎么用**：
   ```powershell
   python scripts\mmd_physics\tune_bust_pmx.py in.pmx out.pmx --sag 20 --twist-sag 20 --pitch-down 10 --pitch-up 25 ^
       --twist-down 10 --twist-up 20 --yaw-limit 20 --mass 1 --lin-damp 0.5 --ang-damp 0.5
   ```
   或者用 `bust_variants.py --add` 连 `.blend` 和视频一起做（`scripts/mmd_physics/README.md` 第 6 节末）。
4. **原理与兼容性**：
   - **哪边是「下」是量出来的**：按推导（mmd_tools 把 PMX 的 [最小, 最大] 读成 Blender 的 [−最大, −最小]，重力把胸往
     Blender +X 转）先放反了。Blender 里胸压在 25° 那边，静止下垂 35°。现在的规则是：在 PMX 坐标里用右手公式算出重力力矩，
     「下」放在和力矩符号相反的那一侧。反过来以后静止下垂 16°，和 ±10° 的模板一样。
   - 原因多半是 Bullet 的 6DOF 关节量的是第一个刚体（PMX 关节的刚体 A）相对第二个的角度，和胸自己的转动反号；MMD 用的也是这个关节。
   - MMD 那边也核对了：E 盘 268 个 MMD 模型里，4 个有明显不对称的裙子 / 头发限位（至少两个作者），共 104 根轴，
     往外摆（离开腿、离开脸）的大限位全在同一个方向，和上面的规则一致。
   - 不分开设时，输出的 PMX 和改之前逐字节相同（六种预设和另外三组参数比过）。仓库里别的写关节的代码都是对称限位，不受影响。
5. **验证**（从 `.blend` 里量，左 / 右；静止 = 第 20–29 帧，跳舞 = 第 31 帧以后）：

   | | 静止往下 | 静止偏外 | 跳舞上下幅度 | 跳舞左右 | 急停 |
   |---|---|---|---|---|---|
   | 2 模板 ±10° | 15.2° / 15.6° | −1.8° / 6.4° | 5.3° / 4.4° | ±12° | 21 / 22 |
   | 2a | 16.4° / 17.5° | −3.8° / 16.5° | 9.1° / 9.4° | ±21° | 17 / 21 |
   | 2b | 14.1° / 14.8° | −1.1° / 2.4° | 20.2° / 15.0° | ±21° | 8 / 5 |
   | 2c | 14.2° / 14.9° | −1.2° / 3.1° | 15.1° / 13.8° | ±21° | 5 / 6 |

   - 模板跳舞时最多往上翘 5°，碰不到上限，所以只放大上限在这段舞里不会多晃。
   - **更正 10-11 的说法**：模板的急停不是「落回下限时磕一下」，按方向分开数，21–22 次全是左右方向的：左右没有弹簧也没有重力，
     胸滑到 ±10° 的侧面限位一下停住。2b 剩下的 5–8 次也都是左右方向。README 第 6 节那段已改。
   - 2a：垂度不变，左右放大近一倍，急停没怎么少；左右没有往回拉的力，胸会偏到一边停住（静止时右胸偏外 16.5°）。
   - 2b / 2c：静止和模板一样居中，上下幅度约 3 倍，急停少六到八成，比 1「现在」（上下 34–40°）安静得多。
   - 四格视频截图看过（静止、跳舞中几帧）：2b、2c 静止时和模板一个样，2a 的偏移看得出来，没有穿模和炸开。
   - 1_现在.pmx 重新写出后 md5 不变，之前的九个版本不受影响。

## 2026-10-11 — 新插件「Vindictus Game Materials」：导入 Vindictus 的 PMX 后一键换成游戏原始材质（和 ROE 的插件一样，可切回 MMD 着色）

1. **起因**：用户：「fiona的材质高清怎么也像ROE那个插件一样，blender导入pmx后，可以把模型修复成高清材质的」。
2. **做了什么**：
   - **插件 `scripts/blender_addons/vindictus_game_materials`**（3D 视图侧栏 → MMD → Vindictus 游戏材质），按钮和 ROE 的一样：
     - 换上游戏原始材质；
     - 游戏材质 / MMD 着色切换；
     - 法线强度、粗糙度、金属度、皮肤透光四个滑块，实时生效；
     - 去掉游戏材质；
     - 高级里可以改存档目录、重新扫描。
   - **核心 `scripts/vindictus/game_materials_blender.py`**：材质从存档的 `.blend` 里搬（`build_blend.py` 按游戏材质实例做的：
     颜色 + 色调、法线、ORM / ARM、皮肤透光、头发三色和透明、眉毛睫毛、眼睛），不用再读游戏文件。
   - 已用目录联接装进本机 Blender 3.6，需要在偏好设置里勾选一次。
3. **怎么用**：mmd_tools 导入 PMX（缩放 0.08）→ 选中模型 → 「换上游戏原始材质」。说明在插件的 `README.md`。
4. **原理与兼容性**：
   - **认材质**：PMX 材质名是 Blender2XPS 改的（`4_Face-MI-Fiona-Face01-EyeBall_0.1_0_0` ← `PCF_005_Face` 上的
     `MI_Fiona_Face01_EyeBall`），按规则倒回去，在存档 30 个 `.blend` 的材质里找。
     - 只剩部件名的（`4_Head`）：读存档 `.blend` 里那个网格用的材质，物体短暂链接进来，读完马上移除，不留在文件里。
     - 同一材质的第 2、3 个槽（` 2`、` 3`）、两个部件共用时拆出的副本、爆衣版加的 `_burst` / `_nude`、被 63 字符截断的名字，都能认。
     - 每套衣服都有同一张脸，所以模型名里写着的 `.blend` 优先。修这条之前，PCF_067 会错拿 PCF_009 的衣服。
   - **搬材质**：追加游戏材质，整套节点复制进 PMX 材质（`vhq_*`，自己的输出节点），MMD 节点一个不删；切换靠激活的输出节点。
     再导出 PMX 和原来一样。
   - **爆衣版的隐藏身体**：
     - 游戏材质的透明度乘上 MMD 的透明度，表情绑定后接 mmd_tools 的 `mmd_bind` 节点。
     - 能被藏起来的材质用 mmd_tools 的混合模式，关掉次表面散射。
     - 原因：试过 alpha clip / hashed、让透明度驱动次表面散射，EEVEE 都会把藏起来的那张脸画成黑的，盖住真正的脸。
5. **验证**：
   - 存档里 Fiona 的 19 个 PMX（16 套 + `Fiona_full` / `Fiona_burst` + 胸部对比版）材质全部找到。
   - PCF_005 和 PCF_067 跑完整流程，各项都通过：
     - 全部材质换上，MMD 节点都在；
     - 两种着色来回切、滑块、恢复默认、去掉都对；
     - 游戏贴图 30 / 25 张都读得到；
     - mmd_tools 再导出的 PMX 材质、颜色贴图、颜色和原来一样。
   - `Fiona_full`：
     - 穿衣服时游戏材质下脸正常，不露里面的裸体；
     - 绑定表情、打开「衣服非表示_材質」后，游戏材质和 MMD 着色显示、隐藏的部分一样。
   - 对比图在 `E:\game_export\Vindictus\_游戏材质插件\`。
6. **用它做的视频和手动教程**（用户：「用这个新的材质的，利用两个fiona的模型，和mmd_diperse的毒液的变身效果……做个视频我看看」，
   「在blender里应该如何操作写个简易的一步步的教程」）：
   - 视频 `E:\game_export\Vindictus\_disperse\Fiona_to_PCF_005_毒液共生体_最佳男主角_北方遗迹.mp4`：
     - Fiona 盔甲 → PCF_005 白裙，两个都换上游戏材质，mmd_disperse 的「毒液共生体」，舞蹈 `最佳男主角.vmd`，北方遗迹背景；
     - 用 10-06 变身视频的脚本，换材质放在生成变身之前（变身插件会把节点接到每个连着的材质输出前，游戏材质的输出也算）；
     - 720 × 1280，9.1 秒，渲染 81 分钟。
   - 手动教程 `scripts/vindictus/html/手动变身教程_毒液共生体.html`：一步步在 Blender 里点出同样的变身。
     - 按教程顺序在本机装的插件上跑过一遍：先换材质后生成，和先生成、换材质、再生成，两种做法结果一样；
     - 两套相机数值都渲染核对过，北方遗迹附加后 299 张贴图不缺。
   - 教程类网页移到 `scripts/vindictus/html/`（用户：「这些教程类的html都移动到 script下的游戏目录的html文件夹下吧」），
     10-06 的 `手动变身教程_魔法少女.html` 也在这里。图片还留在 E 盘，网页里改成指向 E 盘的绝对路径，游戏角色的渲染图不进仓库。

## 2026-10-11 — 六种胸部设置一键做成 PMX + 打开就能播的 Blender 场景（新工具 `scripts/mmd_physics/bust_variants.py`）；Vindictus Fiona PCF_005 先做

1. **起因**：用户：「PCF_005用这个，再做一下6种效果，生成pmx和blender吧，我打开blender运行能看到胸部效果的」。
2. **做了什么**：
   - **`bust_variants.py`**：给一个 PMX 做 10-06 那六种胸部设置（1 现在、2 乳奶模板、3 PmxTailor胸大、4 Q弹、5 夸张、
     6 普通物理）。2–6 用 `tune_bust_pmx.py` 改，贴图拷一份进输出文件夹。
   - **`bust_scene_blender.py`**：每个 PMX 做一个 `.blend`，打开按空格就能看：
     - mmd_tools 导入（带物理）+ 默认测试舞（带音乐，前面空 1 秒）；
     - 关节按 MMD 的方式（`mmd_like.py`）；
     - 物理烘焙进文件；
     - 视图对着跟着上半身的胸部特写相机，带贴图的实体显示，骨骼隐藏，播放跟音乐同步；
     - 贴图用相对路径；
     - PMX 里谁都不碰的刚体，Blender 里也不参与碰撞（见第 4 条「手肘撞胸」）。
   - **PCF_005**：从存档的 `PCF_005.pmx` 做（10-06 修过碰撞的版本）。vindictus 窗口的手肘 / 手臂修正版还在等确认，没用。
     输出到 `E:\game_export\Vindictus\_胸部六种对比\PCF_005\`：
     - 六个 PMX、六个 `.blend`（各 143 MB）；
     - 六段胸部特写和 `0_六种并排.mp4`。
   - **乳奶模板放大限位**（用户：「乳奶模板 限位能再大点么」）：用 `--add` 做了 ±15 / 20 / 25° 三个，和 ±10° 的并排成
     `0_乳奶模板限位对比.mp4`。
3. **怎么用**：
   ```powershell
   python scripts\mmd_physics\bust_variants.py <in.pmx> <输出文件夹> [--video] [--only 2,6]
   ```
   打开 `<编号>.blend` 按空格播放。手肘的 SDEF 是 Python 驱动，Blender 会提示允许脚本；不允许的话手肘按线性弯。
4. **原理与兼容性**：
   - 设置和 10-06 一样（`scripts/mmd_physics/README.md` 第 6 节有表）。
   - 6「普通物理」：弹簧按 PCF_005 自己的胸算「静止只垂 1°」，是 2636 / 2636 / 4047。Fiona 爆衣版算出来是 1955 / 1955 / 7042，
     胸不一样，数也不一样。
   - Blender 的关节限位是硬的，MMD 是软的，所以同一个 PMX 在 MMD 里会稍微更弹。
   - PCF_005 的胸比 Fiona 爆衣版重：3「PmxTailor」和 5「夸张」的弹簧托不住，静止时就垂在限位上（工具估算的静止下垂是 65°，
     限位只有 14° / 25°）。
   - **手肘撞胸（只在 Blender 里）**：用户问「0A0_breast_physics_02_l 控制胸部不是很平滑，是什么原因」。
     - PCF_005 的胸部刚体在 PMX 里 16 个组都不碰，MMD 里手臂会直接穿过去。
     - mmd_tools 只给静止时挨得近的「不该碰」的刚体对加不碰撞约束，手肘离得远就漏了。
     - 手势舞第 263–289 帧，手肘交叉扫过胸前，把胸撞到 38°、顶开 4.4 cm。
     - 现在这种刚体（PCF_005 有 143 个）移出 Blender 所有碰撞集合。九个 `.blend`、视频和两个并排视频都重做了，PMX 不变。
   - 乳奶模板没有弹簧，胸压在限位上，落回去时是「磕」一下停住。试过 60 Hz 步长：大的磕碰少了，小抖动更多，没采用。
   - 场景每帧要算 45–50 ms（11.7 万顶点的模型占三分之二），Blender 里播不到 30 帧会跳帧，看动作以 mp4 为准。
5. **验证**：
   - **六个 `.blend`**：
     - 都是 385 个刚体、414 个关节按 MMD 的方式转过、SDEF 绑好；
     - 打开后视图在胸部特写相机里，0–334 帧，播放跟音乐同步；
     - 缓存已烘焙，贴图 15 张都是相对路径；
     - 直接跳到某一帧和从头逐帧播放，胸骨的角度一样（缓存显示「已过期」只是提示）。
   - **胸部偏离「跟着身体走」的角度**（从 `.blend` 里量，左 / 右，第 1 秒以后；修了手肘撞胸以后）：

     | | 平均 | 最大 | 每帧变化 |
     |---|---|---|---|
     | 1 现在 | 12.2° / 11.7° | 28.4° / 26.9° | 3.2° / 3.7° |
     | 2 乳奶模板 | 15.9° / 15.8° | 17.6° / 17.4° | 0.5° / 0.6° |
     | 2 乳奶模板 ±15° | 24.0° / 23.5° | 26.2° / 26.3° | 0.6° / 0.7° |
     | 2 乳奶模板 ±20° | 32.1° / 31.4° | 35.3° / 35.3° | 0.7° / 0.9° |
     | 2 乳奶模板 ±25° | 40.3° / 38.8° | 45.2° / 45.0° | 1.0° / 1.0° |
     | 3 PmxTailor胸大 | 28.0° / 28.3° | 29.6° / 29.6° | 0.4° / 0.4° |
     | 4 Q弹 | 21.5° / 21.3° | 25.9° / 25.6° | 1.4° / 1.2° |
     | 5 夸张 | 38.6° / 38.3° | 45.4° / 45.0° | 1.3° / 1.2° |
     | 6 普通物理 | 1.4° / 1.4° | 3.7° / 3.3° | 0.6° / 0.5° |

     - 修之前的「最大」一列都是手肘撞出来的：1 是 47.8°，2 是 38.5°，6 是 24–28°。
     - 1 是唯一一直在晃的，每帧 3–4°；2、3 基本压在限位上不动，最大只比平均多 2°；4、5 介于中间；6 一直只有一两度。
     - 2、3、5 的平均值比限位还大：PCF_005 的胸重，这几种又没有弹簧或弹簧托不住，胸一直压在限位上；Blender 的关节在这么重的
       负载下会超出限位一些。
     - 乳奶模板放大限位：每大 5°，平均多垂约 8°，晃动只多一点（每帧 0.5° → 1.0°）。±25° 静止时胸上压出折痕。
   - **视频**：并排视频看过，相机取景正确，六种之间的差别看得出来。

## 2026-10-11 — Vindictus：肩部按游戏的矫正数据查过，UE 身体不再做转换插件的腋窝平滑（`export_pmx.skip_armpit_smoothing`，导出默认做）

1. **起因**：用户问「对于这个姿势，肩膀是正确的么，再检查一下」（抬到 40° 的静止姿势）。
2. **查的结果**：
   - 游戏自己的肩部矫正数据：姿势资源 `pcf_upperarm_l/r_pose`（12 个）、`pcf_clavicle_l/r_pose`（5 个），和肘部同一条
     CUE4Parse 命令导出。`upperarm_correctiveRoot` 转上臂角度的一半，`in / out / fwd / bck` 在上面平移。
   - **静止姿势是对的**：游戏正好有一个上臂在水平线下 39.7° 的姿势，和抬到 40° 的 PMX 逐顶点比，左肩一带最多差
     0.45 cm、平均 0.05 cm。法线也跟着转了。
   - 手一动就和游戏差开，原因有两个：MMD 没有肩部矫正骨（手举高、往前举时三角肌和后腋窝差 3–7 cm）；转换插件的
     腋窝平滑（`complete.py` 沿 肩 → 腕 把 肩 的权重再加一份给 腕）让肩头、上胸、后背被手臂带着走，游戏里这些地方只跟
     锁骨走。
   - 另外量过、不算错：肩 骨就是游戏的锁骨，占两肩距离 0.41（原生 MMD 模型 0.23–0.27），《最佳男主角》的 肩 关键帧
     大，肩膀会被抬高最多 3–4 cm；肩P 挂在 上半身2 下，用户的 63 支动作都不转 上半身3 以上，没影响。
3. **改了什么**（用户：「先做A试试」）：`export_pmx.py` 转换时把插件这一次 `split_chain_weights(肩, 腕, …,
   src_keep_floor=1.0)` 换成空操作，转换完换回，插件文件不改；找不到这次调用时照旧做并写进日志和报告。只对 UE 身体
   （`RIGS["ue"]["armpit_smoothing"] = False`），`--armpit-smoothing` 保留插件的做法，报告里有 `armpit_smoothing`。
4. **验证**（PCF_005、Fiona 默认装：重新导出 → 布料碰撞 → `pmx_elbow.py`，和上一版试验文件比）：
   - 只有离肩关节 18 cm 以内的权重变了（PCF_005 4807 个顶点、Fiona 5317 个）；顶点位置、骨骼、刚体、关节、贴图相同，
     表情偏移只差重新烘焙的 0.08 mm。
   - 左肩一带离游戏形状的平均误差：手臂水平 0.44 → 0.20 cm，举高 55° 0.92 → 0.39，放低到 64.5° 0.20 → 0.04
     （Fiona 0.90 → 0.53、1.81 → 1.01、0.34 → 0.11），静止不变；和「游戏自己的权重、不带矫正骨」几乎一样。耸肩稍差
     （0.58 → 0.62）。
   - Fiona 手抬平、举高时腋下后侧盔甲层撕开的洞没有了。《最佳男主角》跳舞 8 帧：PCF_005 肉眼差别很小，Fiona 没有新的问题。
   - 对比图 `E:\game_export\Vindictus\_disperse\肘部检查\`：`PCF_005_肩部_静止姿势_和游戏对比.jpg`、
     `*_肩部_去掉腋窝平滑_游戏姿势.jpg`、`*_肩部_去掉腋窝平滑_最佳男主角.jpg`、`Fiona_肩部_腋下破洞_去掉腋窝平滑前后.jpg`。
5. **状态**：试验文件 `PCF_005_手臂修正_去腋窝平滑.pmx`、`Fiona_手臂修正_去腋窝平滑.pmx`（抬臂 + 手指拉直 + 肘部 +
   去腋窝平滑），存档原文件没改；等用户确认。肩部辅助骨（补抬手时的 3–7 cm）没做。

## 2026-10-11 — Vindictus：手指在转换前拉直（`limbs.straighten_fingers`，导出默认做），MMD 动作里张开的手不再半握、握拳不再压进手心

1. **起因**：用户问「手指是否需要变直」。这套 UE 身体绑定时手指是弯的。
   - 游戏骨架：指根 11.8–24.4°、第二节 11.7–26.4°、拇指 21.1°。
   - PMX 里（指１ 对「手首 → 指１」连线）：指１ 27–30°、指２ 12–26°、親指 21°。
   - MMD 动作把静止姿势当成手指伸直，所以张开的手只张到半握，握拳多握 20–30°。
   - 对照：用户 `E:\4090` 里几个 MMD 模型静止时指１ 2–19°、指２ 0–6°。
2. **改了什么**：
   - `limbs.py`：新增 `straighten_fingers()` / `finger_plans()` / `XPS_FINGERS`。一个关节一个关节从指根往外拉直：四指的 01
     顺着掌骨、02 顺着 01，拇指的 02 顺着 01。顶点按各自在关节以外那几根骨上的权重比例转。
     - 游戏的半角骨（`*_half_*`，游戏里只转关节的一半）上的权重算一半。
     - 最末一节量不出方向，保持原样（0.1–4.6°，拇指 8.4°）。
     - `turn_by_share()` 多了每根骨的权重系数（不给时和以前一样）。18 个关节一共不到 1 秒。
   - `export_pmx.py`：UE 身体在辅助骨并回父骨之前拉直（要用半角骨自己的权重），`--keep-fingers` 不拉直，报告里有
     `fingers_straightened`。
   - `pmx_elbow.py`：从 左人指１–３ 是否在一条线上认出手指拉直过，匹配网格时同样拉直 XPS；没拉直的 PMX 结果逐字节不变。
3. **验证**（PCF_005：重新导出 → 布料碰撞 → `pmx_elbow.py`）：
   - PMX 手指角度：指１ 12° / 8° / 10° / 16°（掌骨相对手腕连线的角度），指２ 0°，親指 0°，和对照模型一个范围。
   - 只有挂在手上的顶点动了（5190 个，指尖最多 5.5 cm）。别的顶点、表情、刚体不变；手上权重最多差 0.008。
   - 肘部工具匹配仍然逐点对上（117569 个，最大 0.00003），肘部结果和不拉直时相同。
   - 手势舞：第 252 帧张开的手张开了，第 150 帧握拳圆了（原来指尖压进手心），第 295 帧摇滚手势的食指、小指伸直。
     手背的花饰和中指上的环跟着皮肤走。
   - Fiona 默认装（板甲护手）：同样的角度，只有手上的顶点动了（6002 个），甲片保持形状。
   - 对比图 `E:\game_export\Vindictus\_disperse\肘部检查\{PCF_005,Fiona}_手指拉直_*.jpg`。
4. **状态**：试验文件 `PCF_005_手臂修正.pmx`、`Fiona_手臂修正.pmx` 换成「抬臂 + 手指拉直 + 肘部（权重平滑）」的版本，
   存档原文件没改；等用户确认后批量重导。

## 2026-10-11 — Vindictus：手臂在转换前抬到 MMD 动作用的角度（40°，`limbs.raise_arms`，`export_pmx.py --arm-angle` 默认），捩骨在抬好的手臂上建

1. **起因**：用户看完肘部的结果说「手臂下垂也改一下吧」。这套 UE 身体的上臂在水平线下 52.9°。
   - 用户的 62 支动作，从 腕捩 / 手捩 的转轴算，都是按 36.7°–42.3° 的手臂做的（中位数约 40°）。
   - Convert to MMD 5 的标准手臂（从真实 PMX 量的）是 37.2°。
   - 手臂垂得低，所有手臂姿势跟着低一截，弯肘的一部分变成前臂扭转。
   - 第一版在做好的 PMX 上整条手臂转过去，腕捩1–3 / 手捩1–3 跟着歪了 12.9°。用户：「手捩骨的方向不是直上直下了，是不是应该
     先修正胳膊的角度，再加旋转骨好一点」——改成转换前抬，那一版的工具删了。
2. **改了什么**：
   - `limbs.py`：新增 `raise_arms()`。每条胳膊绕肩关节、在过手臂的竖直平面里抬到目标角；顶点按各自在手臂上的权重比例绕肩关节转，
     肩膀和腋下平滑过渡、不变细。和 `straighten_forearms()` 共用新抽出来的 `turn_by_share()`（拉直前臂的结果不变）。
   - `export_pmx.py`：UE 身体在拉直前臂之后、插件之前调用它，`--arm-angle 40` 默认（给 0 保持 52.9°），报告里有 `arms_raised`。
     插件随后在抬好的手臂上建 腕捩 / 手捩 和它们的 1–3 号辅助骨。
   - `pmx_elbow.py`：从 PMX 的上臂和游戏骨架比出手臂抬了多少，网格匹配、游戏的目标形状、肘轴都按同样的抬法换算；
     没抬过的 PMX 结果和以前逐字节相同。
3. **验证**（PCF_005、Fiona 默认装：重新导出 → 布料碰撞 `--colliders-from Fiona_full` → `pmx_elbow.py`）：
   - 两边 52.9° → 40.00°；腕捩1–3 / 手捩1–3 离竖直 0.0°（上一版 12.9°）。
   - 不挂手臂的顶点和存档逐个相同；表情偏移最多差 0.19 mm（重新烘焙的浮点误差）；胸部刚体差 0.008 mm。
     变的只有手臂上的刚体（PCF_005 手背羽毛、Fiona 肩下布、手臂碰撞体，碰撞工具让它们沿关节连线跟到新角度）。贴图和存档逐字节相同。
   - 肘部和抬臂前一样（PCF_005 弯 149° 离游戏最多 1.5 cm）；Blender 里肘部辅助骨单纯弯 / 扭和公式一致到 0.0001 cm。
   - 手势舞 ひじ 关键帧带的前臂扭转：中位数 51–57° → 38–39°，最大 78–84° → 61°。
   - 静止姿势肩膀、腋下平滑，Fiona 肩甲跟着抬、不变形；手势舞里手的位置整体更高更开。
   - 对比图在 `E:\game_export\Vindictus\_disperse\肘部检查\`：`PCF_005_捩骨方向_三版对比.jpg`、`*_手臂抬到40度_*.jpg`、
     `*_新版_手势舞_肘部_对比_*.jpg`。
4. **状态**：试验文件 `PCF_005_手臂修正.pmx`、`Fiona_手臂修正.pmx`（重新导出 + 碰撞 + 肘部）放在各自 PMX 文件夹，存档原文件没改，
   等用户确认后批量重导 14 套 UE 身体的服装。

## 2026-10-11 — Vindictus：肘部换成游戏自己的矫正骨（新工具 `pmx_elbow.py`），Blender 默认导入弯肘不再捏成 V 形、扭转不再拧细，MMD 和 Blender 一个样

1. **起因**：10-06 用户试完折线修正版（`pmx_sdef.py --fold`）说「这个肘部还是有问题」，今天补充：是在 Blender 里
   （mmd_tools 导入）看到「弯曲时内侧塌陷 / 穿插」。
   - Blender 不跑 SDEF，肘部是线性蒙皮：弯越深越捏成 V 形，PCF_005 弯 149° 离游戏的样子差 6.1 cm。
   - 动作的 ひじ 关键帧带前臂扭转：手势舞最多 87°。动作是给手臂下垂约 42° 的模型做的，这套身体是 53°。线性蒙皮一扭，
     肘部一圈缩 29 %，像拧糖纸。
   - MMD 的 SDEF 是圆的，但蕾丝袖口和下面的皮肤错开，露出黑洞。
2. **游戏的做法**（CUE4Parse 导出 `BaseBody_PCF/Poses/pcf_lowerarm_l/r_pose` 和 `ABP_PCF_Corrective` 的名称表查到）：
   PoseDriver 按 9 个姿势（肘部弯 3.7°–148.7°）驱动矫正骨。`lowerarm_correctiveRoot` 转弯曲的一半，`lowerarm_in / out /
   fwd / bck` 在上面平移（148.7° 时肘窝那根移 9 cm），`upperarm_bicep / tricep` 鼓起。MMD 没有这种驱动，导出时这些骨都并掉了。
3. **新增 `scripts/vindictus/pmx_elbow.py`**（普通 Python，`python .\pmx_elbow.py <原.pmx> <新.pmx> --xps <id>.xps`，约 15 秒）：
   - 每条胳膊加两根「回転付与」辅助骨，挂在 腕捩 下、不显示：`ひじ補1` 跟 ひじ 转 100 %，支点在手臂轴线上往肩方向 32 cm；
     `ひじ補2` 跟 50 %，支点在肘关节。
   - 离肘 20 cm 以内的顶点（袖套等衣服层一起）重算权重和静止位置。拟合目标有三组：
     - 弯曲：XPS（游戏绑定网格 + 权重）套上 9 个角度的矫正骨后的形状；
     - ひじ 扭转：肘部一圈不缩；
     - 腕捩 扭转：和原来分配一样。
   - 原来的 腕捩1–3 / 手捩1–3 扭转比例保留，一共不超过 4 根骨。这些顶点的 SDEF 去掉，MMD 和 Blender 算法一样。
   - 静止位置的改动在网格上平滑过，UV 接缝两边保持重合；法线跟着面转。
   - PMX 顶点按材质 + UV + 复现 `limbs.straighten_forearms` 后的位置和 XPS 一一对上（117569 个全部对上，最大偏差
     0.00003）。注释加一行标记，做过的拒绝再做。
   - 游戏数据（姿势资源 + 骨架 JSON，1.4 MB）不进仓库，在 `E:\game_export\Vindictus\_meta\elbow`，重导命令写在
     `scripts/vindictus/README.md`「手臂权重」第 4 条。
4. **为什么是这两根**：
   - 远支点配小数比例能贴游戏更近（149° 时 0.7 cm）。但 mmd_tools 的付与是把欧拉角按比例缩放，不是 MMD 的四元数插值；
     又弯又扭时角度差几度，乘上 32 cm 力臂，在 Blender 里鼓出 2 cm 的包。
   - 跟 100 % 的骨原样复制旋转；跟 50 % 的骨支点在关节上。手势舞最狠的几帧 Blender 和 MMD 最多差 1.3 cm，平均 0.03 cm。
   - 辅助骨带「ローカル軸」，和 mmd_tools 给 ひじ 自动设的轴一样，单纯弯曲时 Blender 和 MMD 完全一致。
5. **验证**（PCF_005，按游戏的肘轴弯）：
   - 离游戏的样子：弯 89° / 117° / 149° 最多 0.5 / 0.6 / 1.4 cm（原来线性 2.8 / 4.4 / 6.1，SDEF 2.2 / 3.4 / 4.6）。
   - 扭转：ひじ 扭 90° 肘部最多缩 13 %（原来 29 %）；腕捩 扭 80° 和原来平均差 0.07 cm；手捩 最多 0.14 cm。
   - 静止位置最多动 0.6 cm，相邻顶点高低差不到 0.6 mm。
   - 手势舞全部 ひじ 关键帧（最深 147°、带 84° 扭转）变形量不超过纯弯曲的 1.05 倍。
   - Blender 3.6 + mmd_tools 实际导入、摆姿势逐点对过，单纯弯 / 扭和公式一致到 0.0001 cm。
   - Fiona 默认装：离游戏 6.7 → 1.4 cm，板甲护肘保持形状。
   - 对比图：`E:\game_export\Vindictus\_disperse\肘部检查\`（四方对比：现在线性 / 现在 SDEF / 新 / 游戏；手势舞深弯 6 帧新旧对比；
     扭转加弯曲放大）。
6. **状态**：试验文件 `PCF_005_肘部矫正骨.pmx`、`Fiona_肘部矫正骨.pmx` 放在各自 PMX 文件夹，存档原文件没改。
   等用户确认后，再批量做 14 套 UE 身体的服装、放进 `export_pmx.py` 的默认步骤。
7. **补充：权重往相邻顶点靠**（用户问「肘部的权重是否有一小块缺失了，所有的部分都能被控制么」）：
   - 查下来没有缺权重，也没有不受控制的顶点：每个顶点权重合计 1；肘部 20 cm 内只用手臂骨，加上物理驱动的蕾丝骨。
   - 「缺的一块」是肘窝的一条细线：每个顶点单独拟合时，这些顶点几乎全挂在隐藏的辅助骨上（最多 100 %），在 Blender
     权重绘制里看 ひじ 或任何能操作的骨都是空的。辅助骨靠付与跟 ひじ 转，所以它们一直跟着动。
   - `pmx_elbow.py` 拟合时把每个顶点的权重往相邻顶点拉（`WEIGHT_SMOOTH = 3`，`--weight-smooth` 可改，0 = 以前的结果，
     逐项相同）：辅助骨最多约 0.7，每个顶点至少 0.3 在能操作的骨上，相邻顶点最多差 0.18（原来 0.47），和游戏自己矫正骨的
     权重一样宽而柔和。
   - 贴游戏几乎不变：PCF_005 平均 0.114 → 0.117 cm；Fiona 默认装平均 0.135 → 0.146 cm，最大多 0.3 cm（护肘甲片整块平均
     0.5 挂在辅助骨上）。Blender 和 MMD 在手势舞最狠的帧差距 1.34 → 1.00 cm；单纯弯 / 扭仍然一致到 0.0001 cm。
   - 两个试验文件 `*_手臂修正.pmx` 已换成平滑后的；对比图 `*_肘部权重_缺口原因和平滑.jpg`。

## 2026-10-11 — Rise of Eros：OPAI / Xtra01 的 14 套衣服重新补全，身体和衣服的胸一起晃（新工具 `pmx_body_follows_cups.py`）；主模型补上胸部刚体，Inase a03–a06 补上表情；Fen 的裸模换成游戏材质版

1. **起因**：用户对 10-06 留下的问题回答「1. 重做，2 替换，3. 按你的来」。
   - **问题一**：10-04 补全的 Inase a03–a06、Kart b01–b06、Misa c03–c06 在 E 盘上一个个查过，14 套一样：
     - 带衣服版：身体的胸挂在新加的 `Breast_*` 骨上，有会晃的刚体；衣服挂在服装自己的 `OPAI` / `Xtra01` 骨上，没有刚体。
       MMD 里一晃，身体就穿出衣服；
     - 主模型：胸骨上没有会动的刚体，完全不晃。
   - **问题二**：Fen 的 h01 裸模在 E 盘上还是 10-01 没换游戏材质的版本，而且没有 PMX / XPS。
2. **做了什么**（详细见 `docs/roe-complete-nude.md` 第 19 节）：
   - **重新补全 14 套**：
     - D 盘 10-06 清过。清单条目从清 D 盘前存在 E 盘的那份补回，主模型 `.blend` 直接读 E 盘的存档；
     - 游戏材质的贴图缓存按当时选中的材质重新解出来，14 个编号，b01 套装用的 37 张没解，主模型用不到；
     - 跑 `complete_nude.py`：身体的胸按 10-06 加的别名挂到服装自己的胸骨上，每套 1–3 分钟。
   - **PMX 后处理**（主模型、`_nude`、`_full` 和它们的 `_bustB`）：
     - **表情**：Inase a03–a06 的头没有脸部骨骼，PMX 原来一个表情都没有。`pmx_copy_face_morphs.py --family` 从 a01 搬来
       58 个，截图对比过张嘴、眨眼、笑；
     - **胸部刚体**：ROE_pmx 的 `pmx_add_bust.py`（它同意一起提交）；
     - **c06 右胸**：只有一根骨，上面是饰品链的静止挂点，`pmx_add_bust.py` 跳过这一边。新工具
       `scripts/riseoferos/pmx_breast_anchor_swing.py` 把挂点改成会晃的球，用同样的模板和 ±10° 关节挂到上半身3，饰品链
       跟着罩杯晃；补全版先把身体新加的右胸骨权重并到这根骨上（`--merge`）。
   - **新工具 `scripts/riseoferos/pmx_body_follows_cups.py`**：
     - 问题：骨头对上以后，身体（裸模的权重）和罩杯（游戏的权重）分给晃动骨的比例还是不同。比如 b01 罩杯 14%、身体
       26%；Inase 罩杯 46–67%、身体 23–49%。胸一垂一晃，两边就错开；
     - 做法：衣服下那份身体跟罩杯取一样的晃动权重，差的挪到根骨；
     - 只改带衣服时显示的那份身体，「衣服非表示」以后换上的裸体不动。
   - **归档和总览页**：`archive_exports.py roe --only` 归档 42 个产物；总览页重做 14 张补全卡，主模型卡用
     `--recount` 重数（下一条）。
   - **Inase a03–a06 的爆衣**：
     - 照 10-06 的做法，用新的带衣服版 `_bustB` 重做：第 120 帧爆开，配默认测试舞，仿 MMD 物理；
     - 碎片分别是 224 / 186 / 185 / 91 块；
     - 11 格并排视频和过程图也重做了（`E:\game_export\RiseOfEros\_hq_trial\爆衣插件\Inase\`）。
   - **Fen h01 裸模**：`export_hq.py pc_h01_nk_bs --formats pmx,xps` 补出 PMX（58 个表情、胸部物理、`_bustB`）和 XPS
     （6 个网格，不缺贴图），连同 10-06 做的游戏材质 `.blend` 归档到 E 盘，替换旧版；总览页加了卡片。
3. **怎么用**：
   - E 盘 `Inase|Kart|Misa\{blend,xps,pmx}\pc_<编号>_hd{,_nude,_full}\` 里的文件已经换好。主模型只换了 PMX（多了
     `_bustB.pmx`），`.blend` / XPS 没动。
   - 别的补全想同样处理带衣服版：
     ```powershell
     python scripts\riseoferos\pmx_body_follows_cups.py <full.pmx> <out.pmx>    # _full 和它的 _bustB 各跑一次
     ```
4. **原理与兼容性**：
   - **只改权重**：位置、法线、表情、骨头、刚体、关节都不动。
   - **工具怎么算**：
     - 罩杯 = 衣服里有 ≥ 0.3 权重挂在这边胸骨上的顶点；
     - 身体顶点取最近 4 个罩杯顶点的晃动权重，按距离平均；
     - 1.5 cm 内完全跟随，往外 2 cm 渐变回原样；
     - 挂着自己刚体的饰品链不算罩杯。
   - **XPS 和 .blend 的身体权重没改**：XNALara 里没有物理，用不到。
   - **其他补全也有同样的比例差，这次没动，等用户定**：
     - 抽查 10-04 的其他补全，超过空隙的比例：a01 33%、a08 61–64%、g04 42–44%、c01 53–67%、d03 51%、f03 60%；
     - 10-06 的 9 套节日服装：48–68%。
5. **验证**：
   - **14 套 × 3 个 PMX + `_bustB`**：左右各一个会晃的胸部刚体，表情 56–58 个，贴图都在（检查脚本 0 个问题）。
   - **错开估算**（胸摆到 25° 时，罩杯和正下方身体错开的距离是否超过静止时的空隙）：
     - 改之前 28–58% 的罩杯顶点超过；
     - 改之后 0–11%（多数 0–4%），错开的中位从 0.3–0.7 cm 降到 0.08 cm 以下。
   - **新旧对比视频**：Kart b05 带衣服版的 `_bustB`，默认测试舞，胸部特写，仿 MMD 物理，左旧右新并排：
     - 旧版：身体在罩杯下面另外垂、另外晃，胸垂到罩杯边外面；
     - 新版：罩杯和胸一起垂、一起晃；
     - 视频：`E:\game_export\RiseOfEros\_hq_trial\补全样本\胸部重做_b05带衣服版_旧vs新_胸部特写.mp4`。
   - **归档**：98 个产物、940 个文件（4.09 GB），自检 98/98；h01 裸模 3/3。
   - **总览页**：2150 个链接全在 E 盘，没有打不开的。

## 2026-10-11 — 爆衣：Fiona 胸部第 6 种也做成 PMX，六种都能在 MMD 里试；旧的网格对比视频删掉

1. **起因**：用户：「Fiona 做成6个pmx，告诉我位置，我来测一下再说，，旧的视频删掉」。
2. **做了什么**：
   - `E:\game_export\Vindictus\_爆衣插件\Fiona_burst\胸部六种对比\` 原来有 `1_现在.pmx` … `5_夸张.pmx`。6「普通物理」
     只是 Blender 里的参考：同一个模型，Blender 原样的关节是硬限位，几乎不晃。
   - 新做 `6_普通物理.pmx`，按 6 号视频的幅度：
     - 限位 ±4 / ±4 / ±2°（视频里左胸最大 3.6°）；
     - 弹簧按「静止时只垂 1°」定：1955 / 1955 / 7042；
     - 阻尼 0.5，和 1 一样。
   - 删掉上一级的 `Fiona_胸部_MMD普通方式_六种对比.mp4`（碰撞修复前的旧版，已被 `0_六种并排.mp4` 取代）。
3. **怎么用**：六个 PMX 在 MMD 里各自打开，跳同一段舞比。贴图指向上一级的 `textures\`。
4. **原理**：`scripts/mmd_physics/tune_bust_pmx.py --sag 1 --twist-sag 0.5 --pitch-limit 4 --yaw-limit 4 --twist-limit 2
   --lin-damp 0.5 --ang-damp 0.5 --hanging-scale 1`，从修过碰撞的 `Fiona_burst.pmx`（md5 7f7cd314）做，和 2–5 同源。
5. **验证**：六个 PMX 都能读回，19 张贴图都找得到，胸部两个关节的弹簧、限位、阻尼和上面一致（`docs/clothes-burst-guide.md`
   8.11）。还没在 MMD 本体里打开过，等用户测。

## 2026-10-11 — Rise of Eros：总览网页加上 9 套节日服装；`make_gallery.py` 改成合并进现有页面（D 盘清掉以后整页重建会丢卡片）

1. **起因**：10-06 导出的 9 套节日服装没进总览网页（`scripts/riseoferos/html/index.html`）。`make_gallery.py` 只会
   按 D 盘整页重建，而 D 盘的导出 10-06 归档后清掉了，现在只剩这 9 套：直接重建，页面会从 328 张卡片掉到十几张。
2. **改了什么**（`html/make_gallery.py`）：
   - **默认合并**：
     - D 盘上有的模型做成卡片，换掉页面里同名、同类型的卡片，其余卡片原样保留；
     - 合并后按名字重排，页头的数字按全部卡片重算；
     - 「无独立网格」的 ID 列表也合并；
     - `--fresh` 是以前的做法，只按 D 盘整页重建。
   - **`--only`**：只做这几张卡片。写卡片上的名字，可以用通配符；`"[a-z]_*"` 就是全部节日服装。
   - **`data-size`**：每张卡片记上 .blend 的字节数，合并时体积直接读。以前的卡片在第一次合并时，按链接的 E 盘 .blend
     量一次。
   - **PMX 那行的刚体、关节、表情数按 PMX 文件现在的样子数**：
     - 读取器是 mmd_tools 的 PMX 读取器，加载方法借 `clothes_burst/pmx_nude_switch.py`；
     - 为什么要重数：导出后的步骤会改这些数，导出报告不会跟着变。这些步骤是补胸部物理（`pmx_add_bust.py`）、搬表情
       （`pmx_copy_face_morphs.py`）和碰撞（`cloth_collision_pmx.py`）；
     - 例子：Inase 泳装的报告写着「表情 0」，PMX 里其实有 58 个；
     - 骨数照旧用报告里的；读不了 PMX 时退回报告的数。
   - **节日服装的 ID**：
     - 「覆盖角色」按 `a08`、`a_swimsuit01` 这样的编号数。以前按第一个下划线截，节日服装会被数成 `a`；
     - 补全裸模卡片的编号也按同样的规则取。
   - **`--recount`**：PMX 在 E 盘上就地改过、D 盘上又没有整套文件时用。不重做卡片，只按卡片链接的那个 PMX 重数刚体、
     关节、表情（14 套 OPAI / Xtra01 的主模型，见上一条）。
3. **怎么用**：
   ```powershell
   python scripts\riseoferos\html\make_gallery.py                  # D 盘有的合并进页面
   python scripts\riseoferos\html\make_gallery.py --only "[a-z]_*" --thumb-dir E:\game_export\RiseOfEros\_meta\gallery\thumbs
   python scripts\riseoferos\html\make_gallery.py --only "a0[3-6]_hd_nude" --recount "a0[3-6]"   # 重做补全卡，主模型只重数
   python scripts\archive\archive_exports.py --relink roe          # 新卡片的 D 盘链接改到 E 盘（归档时会自动做）
   ```
   `export_hq.py --archive` 和 `complete_nude.py --archive` 调的就是默认的合并，不用改。
4. **兼容性**：
   - 合并只认本脚本写出的卡片格式（`<article class="card" …>` 到 `</article>`）。
   - D 盘还是全的时候，合并和整页重建结果一样，因为所有卡片都会重做。区别只有一点：已经删掉的模型的卡片会留着，要去掉
     就用 `--fresh`。
   - Fen 的 h01 裸模：E 盘换成游戏材质版以后（见上一条）加了卡片。
5. **验证**：
   - **空合并**（`--only` 写一个不存在的名字）：
     - 328 张卡片逐字相同、顺序相同，只多了 `data-size`；
     - 页头数字相同；体积按 E 盘算是 29.4 GB，以前按 D 盘算是 29.7 GB。
   - **合并 9 套**：
     - 加了 9 张角色卡和 9 张补全裸模卡，带衣服版在裸模卡的「带衣服」几行里；
     - 页头：模型 124 → 133，裸模 137 → 146，编号 114 → 123；
     - 360 个 D 盘链接全部改到 E 盘，页面 2145 个链接没有打不开的。
   - **新卡片的数和 PMX 一致**：a_swimsuit01 是表情 58、刚体 26、关节 8，刚体和关节是补了胸部物理以后的数。
   - **之后又更新两次**：
     - 加 h01 裸模卡片：裸模 146 → 147；
     - 14 套重做后：14 张补全卡重做，14 张主模型卡重数，比如 a03 从「刚体 43 · 关节 40 · 表情 0」变成「47 · 42 · 58」；
     - 两次都是全部链接在 E 盘、2150 个没有打不开的。

## 2026-10-06 — Rise of Eros：9 套节日服装导出（带衣服 / 补全裸体 / 两用完整版，blend + XPS + PMX），归档到 E 盘；Inase 泳装的头没有脸部骨骼，表情从家族的脸搬过来（新工具 `pmx_copy_face_morphs.py`）

1. **起因**：用户问「ROE里现在有新的角色没导出的么」「衣服呢，有没有没倒出来过的新衣服」。查下来：
   - 132 个角色 ID 里，带模型的 114 个都导出了，剩下 18 个是 H 场景包和只有骨架的包；
   - 67 套 suit 都在 E 盘；10-01 那次更新没加新模型；
   - 9 套按家族发的节日服装 8 月 1 日就进了游戏，一直没导：提取脚本只认带编号的 ID。
   用户：「9套」。
2. **做了什么**：
   - **认节日服装的 ID**：`pc_a_swimsuit01` 这种名字里没有角色编号。各脚本认 ID 的规则（`[a-z]\d+`）都加了
     `[a-z]_[a-z]+\d+`，原来的编号匹配结果不变。改到的文件：
     - 提取和批量导出：`extract_character.ps1`（家族共用贴图按首字母找）、`export_character_models.ps1`；
     - 导出流程：`export_character_model_blender.py`、`blender_face_materials.py`、`roe_xps_addon.py`、
       `hq_material_data.py`、`hq_materials_blender.py`、`export_suit_xps_blender.py`、`export_hq.py`；
     - 归档：`scripts/archive/games.py`。
   - **9 套都走完整流程**：提取 → 主导出（游戏材质 .blend、XPS、PMX）→ `complete_nude.py`（_nude / _full）→ PMX 补
     表情、胸部物理和 `_bustB` → `archive_exports.py roe --only` 归档到 E 盘。每套主导出 1.5–2.5 分钟，补全 2–7 分钟。

     | key | 角色 | 胸部物理 | 表情 |
     |---|---|---|---|
     | a_swimsuit01 | Inase | 补加（Xtra01） | 从 pc_a01_hd 搬来 58 个 |
     | b_halloween01 | Kart | 补加（OPAI） | 自带 58 个 |
     | c_swimsuit01 | Misa | 补加（OPAI） | 自带 56 个 |
     | d_halloween01 / d_swimsuit01 | Erin | 导出器自带 | 自带 56 个 |
     | e_xmas01 | Miri | 导出器自带 | 自带 56 个 |
     | f_swimsuit01 / f_xmas01 | Rana | 导出器自带 | 自带 56 个 |
     | h_xmas01 | Fen | 导出器自带 | 自带 56 个 |

   - **家族裸模**：D:\roe_exports 当天下午刚删了。a–f 的高清裸模从 E 盘拷回来；E 盘上 h01 的是 9 月 5 日的旧版，
     所以从游戏重新导出。然后 7 个都重建游戏材质（`export_hq.py pc_<x>01_nk_bs --formats blend`），把补全版
     XPS / PMX 要用的贴图缓存补回来。E 盘上的裸模没动。
   - **补全身体时胸部挂到服装自己的胸骨上**（`complete_nude_body_blender.py` 的 `ALIASES`）：
     - 新认 Kart / Misa 的 `OPAI_L` 和 Inase 的 `Xtra01Opp` / `Xtra01`；
     - 胸骨的别名允许差 5 cm（别的骨头还是 3 cm）：Kart 万圣节的 `OPAI_L` 离裸模 3.3 cm，按 3 cm 认不出，被当成第二根
       胸骨加进去，导出器只让它晃，泳衣不动；
     - 然后 `scripts/mmd_dances/pmx_add_bust.py` 给这些骨头加刚体，一个刚体同时带动身体和泳衣。
   - **新工具 `scripts/riseoferos/pmx_copy_face_morphs.py`**：
     - 给没有脸部骨骼的 PMX 从同家族的 PMX 搬顶点表情。`--family` 自动用 E 盘上的 `pc_<字母>01_hd.pmx`，主导出的
       `face` 和补全版的 `pc_a_nk_face` / `pc_a_nk_face_nude` 都认；
     - 每个顶点找对应点：先找贴图坐标相同、离得不远的（Inase 泳装的牙齿和舌头整体偏了 2.6 mm，只按位置找，
       上牙会跟着下巴动）；再找重合且朝向相同的（闭嘴时上下唇重合）；其余按距离和朝向加权；
     - 已有同名表情的不动，所以另外 8 套什么都没加。
3. **用户怎么用**：
   ```powershell
   .\extract_character.ps1 a_swimsuit01 -ExportTextures
   .\export_character_models.ps1 -Only a_swimsuit01 -Format blend,pmx,xps -Force
   python complete_nude.py a_swimsuit01
   python pmx_copy_face_morphs.py --family <in.pmx> <out.pmx>      # 头没有脸部骨骼时
   python ..\mmd_dances\pmx_add_bust.py <in.pmx> <out.pmx>          # 胸骨是 OPAI / Xtra01 时，同时出 _bustB
   ```
   详见 `scripts/riseoferos/README.md` 第 5 节「节日服装」。E 盘位置：`E:\game_export\RiseOfEros\<角色>\{blend,xps,pmx}\
   pc_<key>_hd`、`_nude`、`_full`。HTML 总览页还没加这 9 套：D 盘的工作目录删过，重新生成总览页会只剩这 9 套。
4. **原理与兼容性**：
   - 新 ID 规则放在旧规则后面，已有的模型解析结果逐个不变；`model_cid()` 让 `a08_outfit1` 还是 `a08`，
     `a_swimsuit01` 整个当 ID。
   - 别名表的变化会影响以后重跑的 a03–a06、b01–b06、c03–c06 补全：它们的胸部会挂到服装的胸骨上（10-04 那批挂在
     新加的 Breast 骨上）。现在 E 盘的文件没动。
5. **验证**：
   - 9 套主导出都 PASS。主导出、裸体版、完整版的预览图 27 张都看过：材质、脸、头发都对，裸体版没缺块，帽子、泳圈、
     礼物盒这些道具在裸体版里去掉了。
   - 表情：10 个表情（眨眼、单眼、あいう、笑、怒、困、惊、にやり）在 pc_a01_hd 原版和泳装的主导出、裸体版、完整版上
     各渲一行对比，四行一致。只按位置找对应点时，张嘴会露出锯齿状的牙；加上贴图坐标规则后正常。
   - 补全时胸骨别名：9 套都对上了服装自己的胸骨（6.7–32.7 mm）。
   - 归档：81 个产物（9 套 × 3 版 × blend / XPS / PMX），799 个文件 2.62 GB；27 个 .blend 自检通过，其中 9 个原来引用
     文件夹外的贴图，已经打包进去；自检 81/81 OK。D 盘工作目录 `D:\roe_exports` 因此又建了起来（5.09 GB 原始解包和
     缓存），删不删由用户定。

## 2026-10-06 — Vindictus：北方遗迹关卡还原成 Blender 场景（`scripts/vindictus/levels`），变身视频换上游戏自己的背景；存档 15 套 PMX 的头发、布料碰得到身体了

1. **起因**（用户原话）：
   - 10-05「背景换一个，vindictus里面有什么场景可以挖下来么」。选了北方遗迹，路线选「手工解关卡数据」：这个 Pre-Alpha
     启动约 2 秒就自己退出，没法从游戏里导出类型映射（usmap）。
   - 10-06 另一个窗口（爆衣插件那边）查出这些 PMX 的头发、布料刚体和身体碰不到，用户说「修」；看过 Fiona 的修前修后
     对比视频，又问了原理，然后说「继续」。
   - 10-06 晚上，用户看了北方遗迹版的变身视频 1：「裙子穿模，胳膊肘的位置还是有缺陷」。见第 6 条。
2. **关卡还原**（新目录 `scripts/vindictus/levels/`，命令、原理和坑见里面的 `README.md`）：
   - 类型映射：在《第一后裔》的 UE 5.2 usmap 上，按关卡数据核出 5.3 多出来的属性补上（`patch_usmap.py`）。不补的话，
     CUE4Parse 解出的模型组件没有位置和旋转。
   - 摆放（`level_extract.py`）：66 个分块共 50721 件，其中模型组件 11007、植被实例 34800（组件的原生数据，从包的字节里扫出来）、
     打包 Actor 的实例 4284、样条模型 630；另有地形 64 个组件（高度图 + 6 层权重图）。新的 `list_templates.py` 列出分块引用的
     蓝图模板包（当时是临时写的一段 Python）。
   - 搭场景（`build_level.py`，Blender 3.6）：按 UE 材质参数还原颜色（`Color_Tint` 的 A 是混合量；`Albedo Controls` 取亮度和
     饱和度，饱和度上限 1.5）；游戏运行时才撒的草按 LandscapeGrassType 解出来，用几何节点撒；天空用关卡自己的 HDRI
     （`kloofendal_48d_partly_cloudy_puresky_4k`，× 1.5），太阳方向取图里最亮的点；再加一层空气透视。
   - 视频版（`shrink_textures.py` + `cull_set.py`）：完整场景每帧 50–120 秒（几百张 4K/8K 贴图撑爆显存，3367 个物体每帧都要同步）。
     只留变身视频镜头看得到的部分（物体留 1734、删 1463，实例 6020 → 1896），贴图缩到 1K，之后每帧 8–13 秒。
   - 路径（`relocate_scene.py`、`verify_append.py`）：图片一律写绝对路径，用 `relative_remap=False` 保存。否则变身脚本
     从另一条路径追加场景时，草、藤蔓和天空都会变成品红。
   - 成品：`E:\game_export\Vindictus\_disperse\场景和材质\北方遗迹场景\northruin_v3v.blend` + 277 张贴图（1.2 GB）。
     中间数据 10-06 清理磁盘时删了，换角度要从头做，约 1 小时。
3. **碰撞**（工具是另一个窗口写的 `scripts/mmd_physics/cloth_collision_pmx.py`，这里只是对存档跑了一遍）：
   - 原因：身体碰撞体是按穿着盔甲的顶点量的，太粗；布料和头发一开始就在碰撞体里面，被放进不和身体碰撞的组 10。
     存档套装里 85–99 % 的动态刚体在组 10。
   - 做法：14 套 UE 骨架的服装用 `--colliders-from Fiona_full.pmx`，把按 Fiona 裸身量过的碰撞体按骨骼复制过来；
     Fiona_BaseBody 是旧 Bip001 骨架，用 `--skin` 按它自己的裸身量；PCF_010 只有胸部是动态的，跳过。每个动态刚体按碰撞体
     类别分组，开始就在某类碰撞体里的先变细，还不够才不和那一类碰。
   - 原地改。原文件逐字节备份在 `E:\game_export\Vindictus\_meta\backup_碰撞修复前_20261006\`，另有每套的工具日志和
     md5 清单 `manifest.json`。新文件先写在原文件旁边（mmd_tools 保存 PMX 时会按输出位置重写贴图的相对路径），核对后再替换。
   - PCF_008 胸前的衬衫布片名字里带 breast，被当成胸部跳过，用 `--bust "^breast_physics|bust|胸|乳|oppai"` 重修了这一套。
     工具当晚也改了默认的胸部正则，以后不用再加。
   - 批量脚本和量法：`scripts/vindictus/README.md`「头发和布料碰到身体」一节。
4. **怎么用**：
   - 场景：直接在 Blender 里打开 `northruin_v3v.blend`；或者在变身视频的驱动脚本里用
     `--bg "set|<northruin_v3v.blend>|842.0,-355.0,-40|100"`。要重做或换地点，照 `levels/README.md` 的命令做。
   - PMX 照常用。要回到修复前，从备份文件夹把原文件拷回去。
5. **验证**：
   - 场景：`verify_append.py` 按变身脚本的方式追加，277 张图 0 张缺。静帧 `北方遗迹_静帧测试.jpg` 给用户看过；变身视频 1
     （`01_Fiona_to_PCF_005_魔法少女_手势舞_北方遗迹.mp4`）和乳摇演示（`01b_…_乳摇_北方遗迹.mp4`）都在这个场景里渲完了。
   - 碰撞：每套新 PMX 和原来比，顶点、面、材质、贴图路径、骨骼、表情、关节都相同，刚体只在末尾追加；改完以后没有动态刚体
     还留在组 10。手势舞（MMD 式物理）里，物理顶点每帧有多少在身体里 5 mm 以上，修前修后都用修好的碰撞体当身体量：
     PCF_067 51.6 → 12.9 个（同一文件另一次是 8.75，每次跑会有出入），最深 7.4 → 2.8 cm；PCF_009 10.0 → 0.9 个，最深
     4.8 → 2.9 cm。同一次烘焙里还查了每个关节两端的错开距离：最大 7.9 → 9.7 cm、5.3 → 7.5 cm，都在相邻布链之间的横向
     关节上，没有炸开。其余各套没测完，渲染按用户的话停了，下次补。
6. **用户看视频 1 发现的两处**：
   - 裙子穿模：视频 1 是修碰撞之前渲的，PCF_005 的裙子不和腿碰撞，胯和大腿从裙子里穿出来，灰色的是裙子底下的部分。用修好
     碰撞的模型渲的乳摇演示（`01b`）里，裙子没有破洞。手势舞结尾的跪姿还没重渲确认，用户说先不渲。
   - 肘部折线（**还没解决**）：弯到 110–145° 时肘部外侧有一道折线。SDEF 只给了正好挂在 腕捩 + ひじ 上的顶点，紧挨着的一圈
     还带着扭转骨 手捩1 / 腕捩3（三根骨，只能线性混合），弯肘时往里瘪，交界处就折出一道线；所有 UE 身体的服装都这样。
     `pmx_sdef.py` 加了试验选项 `--fold`：横跨肘关节的顶点把扭转骨的权重并回同一段的主骨，也做成 SDEF；前臂扭转在这圈
     下面逐渐恢复。Blender 里折线小了很多（`E:\game_export\Vindictus\_disperse\肘部检查\肘部折线_修前修后_*.jpg`），
     但用户用试验文件 `PCF_005_肘部修正.pmx` / `Fiona_肘部修正.pmx` 自己测完说还有问题，所以默认不开，存档没改，下次接着查。
     不开 `--fold` 时，输出和以前逐字节相同。

## 2026-10-06 — Inase「女神」的巨剑插到她右边（新工具 `pmx_place_prop.py`）；Fiona 胸部六种设置逐个列出

1. **起因**：用户：「1 巨剑插在右边的某个地方吧，不参与爆衣，2. fiona的胸部的6种都列出来我比较一下效果」。
2. **做了什么**：
   - **新工具** `scripts/clothes_burst/pmx_place_prop.py`：把道具整块转一下、挪到别处。道具 = 选中的材质，加上只带这些顶点的
     骨骼和它们下面的骨骼。`--floor` 把落到地面以下的顶点压平在地面上，看起来是插进地里。
   - **Inase 的巨剑**（`wp_a08_l/r`，骨骼 Point007_L / Point007_R、chain_ALL、chain01–04）：原来剑尖朝下立在原点，挡在她
     身后。现在挪到她右边 52 cm、身后 20 cm，往地下插 16 cm，转 -20°、往后仰 3°、往外歪 3°，链子跟着挂在护手上。
     剑不在 `衣服非表示_材質` 里，爆开时不动。然后重新生成爆衣（700 块碎片），重渲全身和胸部特写两段视频，文件名不变，
     都在 `E:\game_export\RiseOfEros\_hq_trial\爆衣插件\Inase_女神\`。`物理修正_前后对比` 那段没重渲（剑还在身后）。
   - **Fiona 胸部六种**：在修过碰撞的爆衣 PMX（md5 7f7cd314）上重做 4 种 MMD 刚体设置（乳奶模板、PmxTailor 胸(大)、Q弹、
     夸张），各渲一段胸部特写。放在 `E:\game_export\Vindictus\_爆衣插件\Fiona_burst\胸部六种对比\`：
     - `1_现在.mp4` … `6_普通物理.mp4`，每种一段；
     - `0_六种并排.mp4`，3 × 2 并排；
     - `1_现在.pmx` … `5_夸张.pmx`，能直接在 MMD 里比。
     数字见 `docs/clothes-burst-guide.md` 8.11。
3. **用户怎么用**：
   ```
   python scripts\clothes_burst\pmx_place_prop.py in.pmx out.pmx --materials "wp_a08_l,wp_a08_r" --at=-6.5,-2,2.5 --turn=-20,3,3 --floor 0
   python scripts\mmd_physics\tune_bust_pmx.py Fiona_burst.pmx out.pmx --spring-pitch 150 --spring-yaw 150 --spring-twist 150 ^
     --pitch-limit 15 --yaw-limit 15 --twist-limit 15 --lin-damp 0.3 --ang-damp 0.3 --mass 1 --hanging-scale 1
   ```
   - 第一条在 full 版上、爆衣之前跑。`--at` 是道具底面中点挪到的位置（PMX 单位，x 朝模型左边，1 单位 = 8 cm）；
     值以负号开头时要写成 `--at=` 这样带等号。详见 `scripts/clothes_burst/README.md`「武器挪到旁边」。
   - 第二条是 Q弹 那组；其余三组的数值见 8.11 的表。
4. **原理与兼容性**：
   - 道具绕底面中点转，再整体平移。以下这些都跟着改：
     - 法线、SDEF 参数；
     - 道具的顶点表情（a08 的「武器非表示」把剑缩进骨骼里，缩到的位置跟着挪）；
     - 这些骨骼上的刚体、关节、骨骼表情。
   - 骨骼还带着别的顶点，或者顶点和别的材质共用时，工具停下，不会把模型撕开。
   - 舞蹈 VMD 不动「全ての親」，剑的骨骼挂在它下面，所以整段舞剑都插在原地。
   - 跟拍镜头把剑的骨骼也算进画面宽度，往后退了 2.5%（6.05 → 6.2 m）。
   - 剑还是导出时的左右两半、两根骨骼。在 MMD 里要挪剑，得两根一起挪。
5. **验证**：
   - **剑**：
     - 「武器非表示」缩到的位置和挪之前一模一样（原数据里本来就有 5 个点差 0.2）；
     - 爆衣地面 -0.002 m、身高 1.76 m；
     - 全身和胸部特写的检查帧都看过：剑整个在画面里，碎片从剑前面飞过，手碰不到剑。
   - **Fiona**：
     - 5 个 PMX 的 19 张贴图都找得到；
     - 六种的晃动和碰撞修复前的旧模型只差零点几度；
     - 六格视频抽帧看过，标签和画面都对。

## 2026-10-06 — Inase「女神」试做：物理修正 + 乳摇 + 爆衣 + 游戏背景；碰撞工具适配 ROE 的身体

1. **起因**：用户：「结合物理处理，乳摇，爆衣，默认背景也找一个，做个inase 女神的实验一下」。
   「女神」取的是 a08（白金盔甲、带翅膀的头饰、背后插着巨剑的女武神造型）。
2. **做了什么**（会话草稿 `inase_goddess.sh`，归档只读）：
   - 底子是 `pc_a08_hd_full_bustB.pmx`（胸部关节带弹簧，会乳摇）；
   - `cloth_collision_pmx.py --skin "pc_a01_nk_body_nude,pc_a_nk_face"`：69 个会动的刚体里 65 个和所有部位都碰；
   - `pmx_twist_axes.py`：捩骨轴偏 3.81°，也是同一个插件 bug；
   - 用修好的 full 版做爆衣（第 120 帧），配手势舞；
   - 背景是游戏剧情背景 `cloud_avg01`（云上天宫），用 Taimanin Squad 的舞蹈渲染器：竖屏、跟拍、仿 MMD 物理。
   输出在 `E:\game_export\RiseOfEros\_hq_trial\爆衣插件\Inase_女神\`：
   - 全身 `Inase_女神_爆衣_手势舞_天宫.mp4`，胸部特写 `Inase_女神_爆衣_胸部特写_天宫.mp4`；
   - 物理修正前后并排 `Inase_女神_物理修正_前后对比.mp4`（爆开前的 4 秒）；
   - `pc_a08_hd_full_fixed.pmx`（修好的 full 版）、`pc_a08_hd_burst.pmx`、两个 VMD。
3. **穿模**（手势舞，陷进身体超过 5 mm 的顶点，每帧平均）：504.7 → 55.8，95% 分位 684 → 124。原来主要是两片长裙摆一直从
   腿里穿过去（右 235、左 164），修后各 13–15。对比视频里，原版抬腿时腿从布里戳出来，修后裙片绕着腿垂下。
4. **工具改动**（`scripts/mmd_physics/cloth_collision_pmx.py`，Fiona 的结果逐字节不变，md5 90a730ee）：
   - 和上下邻层差太多的截面不算：Inase 的网格稀，有的切片只采到前胸，算出来的上胸碰撞体只有 0.28；
   - 下半身可以往上找到骨盆：原来在两腿分叉处，半径 0.53 → 1.13；
   - 下巴球露出皮肤太多时，把脖子的皮肤也算上重新找；剩下的是口腔内部的顶点；
   - 原来的碰撞体已经在皮肤里面、又不比新量的小，就保留（Inase 的脖子）。
5. **巨剑**：武器 `wp_a08_l/r` 不在「衣服非表示」里，爆开后还插在她身后。用户后来定了：插到她右边，不参与爆衣。
   做法见上一条。

## 2026-10-06 — Inase 11 套衣服的爆衣试做；爆衣插件按脚底定碎片落地的高度

1. **起因**：用户：「inase的多个模型都实验下爆衣效果」。
2. **做了什么**：
   - ROE Inase 的 11 个 full 版（pc_a01–a10、a08_outfit1，用胸部调过的 `_bustB`），照白虎 g04 的做法逐个生成爆衣 PMX、
     爆衣 VMD（第 120 帧爆开），配默认测试舞、仿 MMD 物理渲视频。每套 1.5 分钟左右，碎片 91–700 个。
     输出在 `E:\game_export\RiseOfEros\_hq_trial\爆衣插件\Inase\`：每套一个文件夹，外加 11 格并排视频
     `Inase_11套爆衣_手势舞.mp4` 和过程图 `Inase_11套爆衣_过程.jpg`（每套 5 个时刻）。归档只读。
   - **修复**（`scripts/blender_addons/clothes_burst/mmd.py`）：碎片落地的高度原来取整个模型的最低点，a09 的武器（`wp_a_09`，
     2 米长的杆子）在静止姿势里垂到脚下 1 米，地面算成 -1.03 m、身高 2.83 m，碎片穿过舞台往下掉，也飞得太远。
     现在取脚底（最强权重在脚踝、脚尖骨上的顶点），身高量到头顶；找不到时退回全部顶点。a09 重做：地面 0、身高 1.80 m。
3. **看到的**：11 套都是穿着 → 炸开 → 裸体，衣服不残留、身体不缺块。武器不在「衣服非表示」里，爆开后还在：
   a05 脚上的黑色和胯边的长条、a08 / a08_outfit1 背后的巨剑、a09 腿边的杖。要不要也炸掉或淡出，等用户定。
4. **验证**：插件回归两份身体 14/14、界面 30/30、缩放 9/9、原理化 15/15、导入的爆衣 18/18 和 19/19，Inase a08 的爆衣 PMX
   导出审计干净（六个爆衣表情都在显示框里，不缺贴图，没有坏权重）。

## 2026-10-06 — Fiona 的权重、骨骼、物理一起查：衣服和头发碰得到身体了（新工具 `cloth_collision_pmx.py`）；捩骨固定轴摆正；腿和胯换游戏权重试过、没采用；胸部六种 MMD 刚体对比

1. **起因**：用户：「综合看一下，彻底解决这个权重和物理的问题吧，检查权重和骨骼和物理，fiona游戏里的权重是否都存在，
   是否匹配mmd，尤其肘部等关键环节，mmd的旋转骨是否都用blender的插件加了，胸部物理就用mmd的普通方式先实验一下，
   衣服的物理效果是否正常，是否有穿模，这些都统筹一下」。
2. **查出来的和改的**：
   - **衣服、头发不碰身体（穿模的根源）**：头发、裙子、肩布、背后长围巾共 171 个刚体，一个都不和身体碰撞。
     - Convert_to_MMD5 的身体碰撞刚体、mmd_cloth_physics 的锚点刚体，都是按「这根骨头带的所有顶点」量的，穿着盔甲导出时
       盔甲也算进去了：上臂碰撞体是手臂的两倍粗，上半身5 的锚点是半径 15 cm 的球，把脖子和后脑的头发都包在里面；
     - 布一开始就在碰撞体里，mmd_cloth_physics 就把它放进「贴身组」（10 组，什么都不碰）。Fiona 的头发用「饰品」预设，
       没被当成头发，也走了这条路。
     - 新工具 `scripts/mmd_physics/cloth_collision_pmx.py`：
       - 按裸体皮肤重新量身体碰撞体：大腿、上臂借 足D / 腕捩 拆成上下两段；头取头骨里最大的球，另加一个下巴球；
         胸口补一个碰撞体；
       - 每个会动的刚体，能碰的部位都碰：静止时陷在里面的先削薄，还不行才只对那一类部位（头 / 脖子 / 躯干 / 手臂 / 腿）
         关掉碰撞，每种组合单独一个碰撞组。
       - 不加、不删、不挪会动的刚体，关节一个不动。
   - **捩骨**：骨骼本身没问题，捩骨是导出时 Convert_to_MMD5 加的，规格和社区标准模型一样。只有固定轴前后分量的正负号
     反了（偏 3.2°）：插件 `convert/semistandard.py` 写成了 Blender `(x, z, -y)`，mmd_tools 要的是 `(x, z, y)`。新工具
     `scripts/clothes_burst/pmx_twist_axes.py` 把 PMX 里的轴设成关节连线。插件那一行由 Convert_to_MMD5 窗口改了（用户同意，
     build「2026-10-06 twist-axis+inner-colliders」，还没提交）：以后新转换的模型不用再过这个工具，之前导出的 PMX 还要。
     同一个 build 里，身体碰撞体也改成只量最里面一层（盔甲片、手镯这些不算），只会变小不会变大。
   - **权重**：盔甲是游戏原权重，裸体手臂是游戏的（10-05）。`pmx_add_nude.py` 的 `--weights-from` / `--weights-mats`
     现在可以重复，几套服装的皮肤一起当来源。8 套服装的身体皮肤能盖住胯 93%、大腿 79%。试了腿和胯也换成游戏的：
     侧抬腿 60° 时胯两侧出台阶，没采用，腿、胯、躯干保持原样。
   - **胸部**：Fiona 的胸本来就是 MMD 刚体。按 MMD 常见的几套数值（乳奶模板、PmxTailor 胸(大)、Q弹、夸张）各渲一段胸部
     特写，和现在的设置、普通物理拼成六格视频。数字见 `docs/clothes-burst-guide.md` 8.11。用哪套等用户定。
     后来按用户要求，在修过碰撞的模型上重做、逐个列出（见「巨剑插到她右边」那条）。
3. **用户怎么用**：
   ```
   python scripts\mmd_physics\cloth_collision_pmx.py in.pmx out.pmx --skin "<裸体的材质>"
   python scripts\mmd_physics\cloth_collision_pmx.py 服装.pmx out.pmx --colliders-from <同骨架、已修好的 full.pmx>
   python scripts\clothes_burst\pmx_twist_axes.py in.pmx out.pmx
   blender -b --factory-startup --python scripts\mmd_physics\clip_test_blender.py -- <pmx> <vmd> <参照 pmx> <out.json>
   ```
   - 没有裸体的服装用 `--colliders-from`：从同骨架、修好的模型（Fiona_full）一根骨头一根骨头抄碰撞体。
   - `clip_test_blender.py` 逐帧量穿模。
   - vindictus 窗口的用户同意了，由那个窗口拿这两个工具去修 15 套归档服装：先修一套给用户看前后对比，再修其余的。
   Fiona 的完整步骤见 `scripts/clothes_burst/README.md`「再整理物理和捩骨」。E 盘的 Fiona full 版和爆衣 PMX 已经按这两步
   重做；爆衣视频（全身、胸部特写、普通物理胸部特写）重渲了。另加了胸部对比视频
   `E:\game_export\Vindictus\_爆衣插件\Fiona_burst\Fiona_胸部_MMD普通方式_六种对比.mp4`。
4. **原理与兼容性**：
   - 两个工具都只改 PMX 数据，不用 Blender，写新文件，不覆盖输入。
   - `cloth_collision_pmx.py` 的刚体朝向公式和 mmd_tools 导入后的对象逐个核对过，误差 1e-7。
   - mmd_tools 在 Blender 里不按组过滤碰撞，而是给「不该碰」且离得近的刚体对加约束。离得远的两块布在 MMD 里不互撞，
     在 Blender 里会撞。
   - `pmx_add_nude.py` 只给一套来源时，结果和以前逐字节一样。
5. **验证**：
   - **静止时**：会动的刚体陷在碰撞体里的从 169 / 173 降到 4 个只关掉一类；碰撞体陷进皮肤超过 6 mm 的顶点，上半身5 从
     4,778 降到 72，手臂从 850 多降到 0。
   - **跳舞**（手势舞、仿 MMD 物理，会动的顶点陷进身体超过 5 mm 的数量，按新碰撞体算）：

     | | 每帧平均 | 最深 | 长围巾 | 肩布 | 头发 |
     |---|---|---|---|---|---|
     | 原来 | 37.7 | 7.5 cm | 23.6 | 11.6 | 2.5 |
     | 现在 | 5.4 | 4.4 cm | 1.4 | 3.4 | 0.6 |

     修前修后三帧三个角度的截图也对比过。换一段有踏步的舞（野狼disco）再测：14.1 → 5.8，最深 7.5 → 5.0 cm。裙子
     0.2 → 0.9：现在碰得到腿了，被腿顶开时网格会挤进胯部一点。
   - **E 盘文件**：Fiona_full md5 c2ef90dc → 4c1cc5f3，Fiona_burst 59458d54 → 7f7cd314（碎片还是 791 个，爆衣 VMD 不变）。
     两个文件都是 337 个刚体，171 个会动的头发、裙子、布料刚体全部碰得到身体碰撞体。新视频抽帧看过：穿着、爆开、
     裸体三段都没有乱飞。
   - **重复运行**：`cloth_collision_pmx.py` 在修过的 PMX 上再跑一次，刚体参数不变，也不会再加 頭2。
   - **骨骼**：捩骨轴 3.15° → 0.0°，付与 24 个、变形顺序 0 处违规。
   - **权重**：`pmx_add_nude.py` 用旧参数重建 → md5 c2ef90dc，和 E 盘原文件相同。腿和胯的游戏权重做了屈膝 120°、深蹲、
     侧抬腿 60° 三个姿势的对比。
   - **还没做到的**：8 缕头发离最近的碰撞体还有 2–3 cm（挡在鼻子前、下巴下、贴着左耳的），脸前的形状用球填不准。
6. **10-06 晚补充**：vindictus 窗口拿 `cloth_collision_pmx.py` 修归档服装时发现，PCF_008 衬衫上的 16 个布料刚体
   （`Outfit008_upper_breast_shirt_*`）名字里带 breast，被默认的 `--bust` 当成胸部跳过了，还是什么都不碰。默认规则
   改成：breast 只在名字开头或第一个词后面才算（`Breast_L02`、`breast_physics_02_l`、`Point_breast_UL`），另外认 ROE
   的 `chest_L02`、`OPAI_L02`、`Xtra01Opp02` / `Xtra0102`（以前 `oppai` 认不出 `OPAI`）。Fiona 和 Inase a08 用新旧规则
   跑出来的文件逐字节相同。

## 2026-10-06 — 爆衣再检查：Fiona 举手时肩部的折痕（法线跟着表面转）；插件生成时把 VMD 要用的表情登记进显示框

1. **起因**：用户：「还有哪些可优化的，再检查一下」。三个爆衣 PMX（Fiona、白虎、Eve）查了结构、MMD 会卡住的地方，
   又摆了这段舞用不到的极限姿势。
2. **修复**：
   - **爆衣插件**（`scripts/blender_addons/clothes_burst/mmd.py`）：爆衣 VMD 直接给 `衣服非表示_材質`、`裸体形状` 打帧，
     生成时它们都登记进「表情」显示框（MMD 的表情面板和时间轴只列显示框里的表情）。ROE 的 full 版只把组合表情
     `衣服非表示` 放进显示框，零件 `衣服非表示_材質` 不在，从它做的爆衣 PMX（白虎）也没有。撤掉时把补登记的拿掉。
     E 盘的白虎爆衣 PMX 用二进制补丁只补了这一条（其他字节不动，碎片和视频不变）。
   - **Fiona 举手时肩部**（`pmx_add_nude.py`）：锁骨一带皱痕、腋下暗带。皱的是盖到肩膀的脸网格（围兜）和肩部，原因是
     法线：摆姿势时关节挪动（脖子差距分摊、四肢对准）把权重混合的肩部网格拉斜，法线只跟着骨头转，和表面差到 70°。
     改成按表面在摆姿势前后的转向来转法线（`--normals surface`，默认；`bones` 是旧做法）：肩部偏差从中位数 7.9° / 15.6°
     回到原版的 0.3° / 2.7°，整块身体超过 20° 的从 179 个降到 6 个。静止时锁骨的起伏也回来了。
   - **游戏权重的边缘**（`--weights-from`）：最近点落在游戏皮肤的开口边上（顶点已经出了那块皮肤，比如手腕），1.5 cm 内
     退回自己的权重（`--weights-cm` 第三个数）；挂在胸部物理骨上的顶点保留自己的（`--weights-keep`，默认 `breast|胸|bust`）。
   - 试过、没采用：游戏权重扩到上半身（PCF_007 的皮肤也盖着后背）。腋下更像游戏，但腰侧多了一道接缝。
3. **用户怎么用**：插件照常「生成」；Fiona 的命令不变（README 的例子补全了 `--weights-from` 那行）。
   E 盘的 Fiona full 版、爆衣 PMX 和两个视频按新做法重做了。
4. **其他发现**（没改）：Fiona 带着 1,245 根没用的游戏骨头（`unused_*`）；Eve 有 10 个 ARKit 表情名超过 15 字节，
   VMD 打不了帧。
5. **验证**：
   - 爆衣 PMX 结构检查三个各 11/11；MMD 审计没有缺贴图、坏权重、退化面。
   - 插件回归：两份身体 14/14（新加显示框三项）、界面 30/30、缩放 9/9、原理化 15/15、导入的爆衣 18/18 和 19/19；
     Inase 的 full 版真导出一次，六个爆衣表情都在显示框里。
   - 极限姿势（肘弯 135°、腕弯 ±70°、前臂扭 90°、举手、膝弯 120°、深蹲、侧抬腿、转头），五个模型对比；
     跳舞里肘部、手腕弯得最厉害的几帧特写。Fiona 修后都和修前一样好或更好。

## 2026-10-05 — Vindictus：PMX 肩到腋下的暗线消掉了（贴图扩边 `pad_textures.py`）；皮肤、布料改哑光，金属照旧发亮（`pmx_materials.py`）；存档 16 套已改

1. **起因**（用户原话）：看完变身视频 1 问「fiona这个模型的肘部是不是还有问题」；后来又说「材质，皮肤可以换得不这么发亮，
   盔甲可以保持发亮」。肘部那一半是渲染时没绑 SDEF（PMX 里 10-04 起就有，见下面 10-04 一条）；另一半是下面这条暗线。
2. **暗线**（新 `scripts/vindictus/pad_textures.py`；`export_pmx.py` 在 SDEF 之后默认调用，`--no-pad` 不做）：
   - 现象：抬手时肩膀到腋下一条锯齿状的细暗线（PCF_005 举手、盔甲 Fiona 露出腋下），Blender 和 MMD 里都有。
     不是权重：接缝两边被拆开的顶点权重完全相同（`chunk_seam` / `split_seam` 查过）。
   - 原因：烘焙出来的颜色贴图（`*_baked.png`）在 UV 岛边上直接从皮肤色跳到透明黑 (0,0,0,0)。Blender2XPS 设了 8 像素的
     margin，但那一圈透明度是 0，存成了黑色。贴图采样插值、mipmap 一缩小，岛外的黑就沿着每条 UV 接缝混进来；
     `MI_PCF_Upper01` 的手臂岛边正好绕肩一圈。
   - 做法：按 PMX 里用到这张图的三角形画出 UV 覆盖范围。范围内（往里缩 2 像素）全不透明的贴图（皮肤、脸、布料），
     透明度整张改成 255；有镂空的（头发、睫毛、眉毛、蕾丝）透明度不动。有颜色的像素一个不改，其余的用金字塔填色，
     每一层先往外长 2 圈再缩小。只按 2×2 分块的话，紧挨岛边的像素会拿到远处小岛的平均色，PCF_005 躯干岛下面一开始就成了
     暗棕色。只有像素真的变了才重写，先写临时文件再替换，文件名大小写不变；一张 4K 贴图 4–8 秒。
   - 已经导出的单独做：`python pad_textures.py <id>.pmx --mirror <XPS 文件夹>`（`--mirror`：XPS 里同名且逐字节相同的副本
     一起换；`--dry-run` 只统计）。
3. **材质高光**（新 `scripts/vindictus/pmx_materials.py`；`export_pmx.py --blend` 默认调用，`--no-tune-materials` 不做）：
   - Convert to MMD 5 给每个材质的高光都是 (1, 1, 1)、光泽度 11.9。MMD 里是一大片白色高光；Blender 的 mmd_tools 把它当成
     接近镜面的反射，皮肤像抹了油。
   - 按烘焙前的游戏材质分类（build_blend 的 `build.log`）。衣服再看 ARM / ORM 贴图的 B 通道，只算这个材质自己的 UV 范围里
     金属像素占多少：皮肤和布料（金属占比 < 0.2）高光 0.15、光泽度 4；混合（0.2–0.5）0.5、8；金属（≥ 0.5）、眼睛、头发、
     眉毛睫毛、牙齿不动。皮肤的值是用户在三档静帧里选的（原样 / 0.35·6 / 0.15·4，
     `E:\game_export\Vindictus\_disperse\场景和材质\皮肤高光_三档对比.jpg`），布料跟着皮肤；分类表用户看过（「照表改」）。
   - 已经导出的单独改：`python pmx_materials.py <id>.pmx --blend-dir <build_blend 的 <id> 文件夹> [--dry-run]`，
     只改高光、光泽度两个字段，注释里加一行。
   - README「材质高光」一节有完整的分类表。
4. **其它**：`checks/bust_video.py --kawaii` 让胸部改由用户的 MMD Physics 插件的弹簧骨（KawaiiPhysics 算法，
   Vindictus 游戏里的参数）来动，胸部刚体改成跟随骨骼；`--kawaii-carrier`、`--kawaii-capsules` 是它的选项。
5. **验证**：
   - 扩边：先在副本上演练，可见的像素逐字节不变，XPS 的 15 份副本都对得上。存档 16 套 PMX 文件夹里 228 张图改了 222 张
     （另外 6 张是游戏原图 `T_*` 或整张填满的图，没有要填的地方），XPS 里逐字节相同的 222 份副本一起换了。
   - 变身视频 1 的第 211 帧（PCF_005 举手）修前修后对比：肩上的线没了，绑上 SDEF 后肘部是圆的
     （`E:\game_export\Vindictus\_disperse\肘部检查\肘部和肩线_修前修后.jpg`）。视频 1 用扩边后的贴图重渲，
     第 85 / 211 / 253 / 449 帧看过（`新版视频1_抽帧.jpg`）。
   - 材质：先在一份副本上跑，前后比对只有这两个字段和注释一行不同；然后原地改存档的 16 套主 PMX。
   - 存档账本里这些文件的 md5 已经过时：D 盘的源文件已删，归档重跑不会覆盖它们。

## 2026-10-05 — 爆衣：Fiona、Luf「白虎」、Eve 三个试做；新工具给衣服底下没有身体的模型先放进裸体（`scripts/clothes_burst`）

1. **起因**：用户：「fiona做个爆衣效果，luf的白虎也做个爆衣效果，还有eve，这三个都做个爆衣我看看」。
2. **三个模型**：
   - Luf「白虎」= g04（盔甲裙配大扇子）。客户端里没有中文名，Luf 的服装里只有 g04 的特效包带 `tiger`，扇子上画着青花白虎。
     full 版本来就是两份身体，直接生成。大扇子是单独的材质，不炸。
     - 用户看了第一版：「g04 似乎没有乳摇效果」。原因是源文件用了普通 full 版，胸部关节 ±10°、没有弹簧。
       改用 `pc_g04_hd_full_bustB.pmx`（胸部关节带弹簧），渲染物理改成按 MMD 的方式算，和 ROE 的跳舞视频一样。
     - 三个视频都按这个设置重渲。教程例 5 也注明：要乳摇就导入 `_bustB` 版。
     - Eve 的胸部关节限位 ±15°、弹簧 120，扛不住重力，也停在限位上，每帧只变 0.6°。用 `tune_bust_pmx.py` 调成
       `Eve_CH_P_EVE_09_full_bustB.pmx`（弹簧 403、限位 ±25°）后重做，每帧 1.9°，和 g04 的 2.0° 相当。Fiona 本来就有 3°。
   - Eve = 剑星 09 号潜水服（格斗游戏里用的那套），衣服底下没有身体。
   - Fiona = Vindictus 默认盔甲，盔甲底下只有肩膀和大腿两块皮肤。
3. **新增**（`scripts/clothes_burst/`）：
   - `pmx_nude_switch.py`：PMX 里已经有裸体时，加「衣服非表示」开关。裸体文件里透明，`衣服非表示_材質` 藏衣服，`裸体形状`
     换身体（衣服模型自己的皮肤 ×0、裸体加回来），组表情一拉就脱。和 ROE full 版的结构一样，爆衣插件只加碎片。
   - `pmx_add_nude.py`：裸体在另一个 PMX 里、骨架不同时，先摆到衣服模型的姿势再放进来。
     - 按 MMD 骨名把裸体正向运动学摆过去：只转不扭，保留自己的骨长；骨盆这类根部骨头不转；
     - 脖子差距分摊到脊柱上；
     - 同一个网格的脸直接贴合，表情复制过来；
     - 权重重新绑到衣服模型的骨头上，胸骨可以挪到带物理的胸骨上；
     - `--weights-from`：手臂换成游戏的权重（见下面「肘部」）；
     - 最后加开关。
   - README 写了两个例子的完整命令。
   - **肘部**（用户：「fiona的肘部还是有问题，看看游戏里有权重什么的么」）：
     - Fiona_BaseBody 在游戏里是静态网格，权重是我们做的，肘弯时外侧尖、小臂根部塌。
     - 游戏的权重在光胳膊衣服的身体皮肤上（PCF_007 的 `MI_PCF_Body01`，新骨架，肩到手腕和盔甲模型完全一样）。
       在它的表面上找最近点，用重心坐标插值权重转到裸体手臂上：2,309 个顶点整份换、649 个过渡。
     - 抄 SDEF 参数、按最近顶点抄权重、插值后再加 SDEF，都在弯肘处开出台阶。用户：「你看看inase的模型效果，肘部还是
       不对」。真正的原因：摆完姿势后裸体整条手臂比盔甲骨架的关节靠前 2.7 cm，肘部绕错了支点。`pose_transforms` 加四肢
       对准后手臂离游戏皮肤 0.17 cm，游戏权重 + 肘部 SDEF 弯得平滑又圆（采用）。
     - 盔甲自己的肘部是 SDEF，视频改为绑上 mmd_tools 的 SDEF 驱动再渲（之前没绑，盔甲肘部也折）。
   - **手腕**：修好肘部后，胸部特写里握拳弯腕时手背翻出一片皮肤。原因是 Fiona_BaseBody 自己的蒙皮里，每只手约 40 个
     手腕顶点挂在 `小指１` 上（离骨头 7 cm）。`pmx_add_nude.py --finger-cm`（默认 2.5）：指节骨上离骨头太远的权重去掉，
     其余重新归一（Fiona 左 40、右 43 个顶点）。E 盘的 Fiona full 版、爆衣 PMX 和视频都按最终做法重做了。
     - Fiona 的胸部特写镜头原来对准了肚子（她的胸骨叫 `breast_l/r`），一起修了。
4. **怎么做的**：
   - Eve：裸模（EveOriginalProportions Mod）和服装同一副骨架，在 Blender 里放进服装的 .blend 再用 `export_pmx_blender.py`
     导出，然后 `pmx_nude_switch.py`。
   - Fiona：`pmx_add_nude.py` 把 Fiona_BaseBody（旧版 Bip001 骨架）的身体和脸摆到盔甲模型上。
   - 三个都用 `burst_pmx_blender.py` 生成碎片，配默认的手势舞渲染。
   - 文件放在：
     - `E:\game_export\RiseOfEros\_hq_trial\爆衣插件\pc_g04_hd_burst\`
     - `E:\game_export\StellarBlade\_爆衣插件\`
     - `E:\game_export\Vindictus\_爆衣插件\`
5. **兼容**：插件、`burst_pmx_blender.py` 没改。新工具只要 Python 和 mmd_tools 的 PMX 模块。
6. **验证**：
   - Fiona 每一版都渲染穿衣、脱衣两种状态（正面、侧面、背面、脖子两个角度、脚）：
     - 第一版骨盆歪 30°、腿外撇；改成标准骨对应表后正常；
     - 第二版脖子压了 5 cm 差距；摊到脊柱后为 0，脸贴合前差中位数 1 cm。
   - Eve：两副骨架最多差 1.3 mm，衣服的皮肤离裸体 1.65 mm。
   - 爆开前后各取 8 帧检查：衣服碎开、落地、淡出，露出完整身体。
     - g04：221 块，生成 20 秒、渲染 77 秒；
     - Eve：1,053 块，生成 49 秒、渲染 139 秒；
     - Fiona：791 块，生成 33 秒、渲染 146 秒。
   - 三人并排视频：`E:\game_export\RiseOfEros\_hq_trial\爆衣插件\三人并排_Fiona_白虎_Eve_爆衣_手势舞.mp4`。

## 2026-10-05 — 爆衣插件：两份身体的带衣服版（full）照常生成爆衣（之前被当成做好的爆衣 PMX，生成按钮不见了）

1. **起因**：准备一步步教用户在 Blender 里做爆衣时发现，归档的 full 版换成两份身体以后，插件看到材质表情
   `裸体形状` 就当成导入的爆衣 PMX：第 3 栏只给预览，不让生成。
2. **修改**（`scripts/blender_addons/clothes_burst`）：
   - `mmd.imported_burst` 只看碎片的表情（`爆衣`、`爆衣碎片_材質`）；新增 `mmd.two_bodies`：`裸体形状` 是材质表情、
     有加算条目。
   - 面板第 2 栏：两份身体的模型写「身体已经有两份（「裸体形状」换身体，不用再换）」，不显示「换成完整身体」和
     nude 版 PMX；生成后的状态栏写「身体本来就是两份」。
   - `burst_pmx_blender.py --only-bodies` 遇到已经是两份身体的模型，退出码 3（`the two bodies are there already`）。
3. **怎么用**：和原来一样：导入 full 版 →「按「衣服非表示_材質」选」→「生成爆衣表情」。
4. **兼容**：身体只有一份、带形状键 `裸体形状` 的模型照旧勾「换成完整身体」；导入的爆衣 PMX 照旧认得出来。
5. **验证**（a08）：
   - 两份身体的 full 版走面板（11/11）：
     - 认成两份身体，不是爆衣 PMX；材质列表里没有 `_nude`；
     - 生成 700 块碎片，不换身体，`裸体形状` 和组合表情 `衣服非表示` 不变；
     - 预览各帧的表情值对，撤掉后表情列表和导入时一样。
   - 命令行出爆衣 PMX（11/11）：
     - 脱衣身体还是原来那一份，`裸体形状` 换的材质不变；
     - 加了 `爆衣` / `爆衣落下` / `爆衣碎片_材質`，组合表情不变；
     - 脱衣身体的法线差最多 0.06°。
   - 原理化BSDF 材质：两份身体的 full 版生成、预览时透明度和 MMD 一样（15/15）。
   - 回归：
     - 一份身体的 full 版：走面板 30/30、缩放 9/9、原理化BSDF 15/15；
     - 新做的爆衣 PMX 导入：一个网格 18/18、按材质分开 19/19。
   - 在用户开着的 Blender 里重新加载了插件。

## 2026-10-05 — Rise of Eros：带衣服版（full）身体放两份，「衣服非表示」以后 MMD 里光照对了；归档的 123 个 PMX（含胸部 B 版）和 XPS 全部改好

1. **起因**：用户："表情「衣服非表示」拉到 1，衣服消失，身体同时变回裸体形状……既要防止穿模，又要nude后不要变形"；
   看过两种做法的对比后定："普通full版用两个身体"。
2. **问题**：MMD 的顶点表情只挪位置、不重算法线。一份身体靠 `裸体形状` 变回去，光照还是收在衣服里那个形状的：
   a08 有 2,670 个身体顶点差 10° 以上，胸部有凹坑、指甲有黑口。
3. **新增 / 修改**：
   - 新工具 `scripts/riseoferos/pmx_two_bodies.py`，在 PMX 文件里直接改，不经过 Blender：
     - 身体材质（62 个模型连脸一起）复制一份，紧跟在原材质后面，成 `<名字>_nude`，文件里透明；
     - 复制的顶点：位置是 `裸体形状` 的，法线从 nude 版 PMX 拿，权重、UV 照抄；
     - 表情位移、材质表情条目照抄到复制的部分上；
     - `裸体形状` 原地改成换身体的材质表情，「衣服非表示」一拉，衣服藏起、换上裸体那份身体；
     - 其余字节不变（mmd_tools 导入再导出会多动几处，见 `docs/roe-complete-nude.md` 第 18 节）。
   - `export_suit_xps_blender.py`：XPS 的带衣服版把整个身体写两份（`+outfit` / `-nude`），各带各自形状的法线。
     原来只把动过的那块写两份，脖子的切口两边有一条明暗线。
   - `complete_nude.py`：出完带衣服版的 PMX、打完补丁以后，自动跑 `pmx_two_bodies.py`，胸部 B 版从它再做。
   - `burst_pmx_blender.py` 加 `--only-bodies`：插件那条路的两份身体，不做爆衣。
   - 删掉被取代的 `burst_morphs_blender.py`、`pmx_burst_patch.py`（从没提交过）。
4. **怎么用**：
   - 在 MMD 里：读入带衣服版的 PMX，拉「衣服非表示」。
   - 单独转一个 PMX：`python scripts\riseoferos\pmx_two_bodies.py <pmx 或文件夹> --backup <目录> --base <起点>`；
     已经是两份身体的会跳过。
5. **兼容**：
   - 文件大 20–50%（a08 5.6 → 6.8 MB）。
   - 滑块拉到一半时，两层身体各半透明。
   - 原来的一份身体版先备份在 `E:\game_export\RiseOfEros\_meta\full_one_body\`，用户确认后删了。
6. **验证**：
   - 逐项对比原文件和新文件：原来的东西一样不少、一样不变（坐标、法线、UV、权重、骨骼、表情、刚体、关节、显示框）。
   - Blender 拉滑块渲染：a08、d01（脸复制了）穿衣时和原来一样，脱衣、脱衣加眨眼都对。
   - 批量：PMX 246 个全部转好。XPS 123 个只换 .mesh，读回检查都通过；贴图不动：重新导出的贴图和原来逐字节一样，
     只有 k03 的身体贴图差 1/255 的取整（10-04 调色那一步后来又存过一次）。

## 2026-10-05 — 爆衣 2.0：一个插件几种爆衣，新增「MMD 表情」（碎片飞散 / 直接消失，导出 PMX + VMD），ROE 的爆衣 PMX 改用同一套代码；在用户开着的 Blender 里走了一遍，改掉 7 处问题

1. **起因**：用户问"目前爆衣效果是怎么做的，能做成blender插件么"，看了方案说"可以，爆衣效果统一做到一个代码里吧，
   可以是多种方式的爆衣"；做完后"我打开了blender，导入了inase，也打开了blender-mcp，你再测一下"。
2. **新增**：
   - 面板最上面「方式」：「布料撕裂」（1.x 原样）|「MMD 表情」。
   - 「MMD 表情」做在 mmd_tools 导入的模型上：选衣服的材质 →「生成爆衣表情」：
     - 碎片飞散：碎片（每块挂一根主骨骼）+ 顶点表情 `爆衣` / `爆衣落下` + 材质表情 `爆衣碎片_材質`；
     - 直接消失：只有 `衣服非表示_材質`；
     - 可选「换成完整身体」：两份身体，`裸体形状` 改成换身体的材质表情；填了 nude 版 PMX，法线从它拿。
   - 「在时间轴上预览」「导出爆衣 VMD」（可合进一段动作）「撤掉爆衣表情」。
   - 新模块 `clothes_burst/shards.py`（切碎片、挂骨头、两个形状键）、`mmd.py`（接 mmd_tools、两份身体、预览、撤掉、
     Blender 里的透明节点）、`vmd.py`（表情帧，纯 Python）。
   - ROE：新的 `scripts/riseoferos/burst_pmx_blender.py`（PMX → 爆衣 PMX，后台 Blender，调用上面的代码），
     `burst_vmd.py` 改成调用 `vmd.py`。
3. **在用户的 Blender 里发现、已改**。用户导入的是插件做的 a08 爆衣 PMX：按材质分开了、材质转成了原理化BSDF、缩放 1.0、骨骼改了名。
   - 导入的爆衣 PMX 不认：预览是灰的，生成还会再叠一层。现在认得出，不再生成，直接预览、导出 VMD。
   - 侧栏默认宽度下一半的字被截断：改成一行一个数值框、标签写短、长材质名单列。
   - 材质转成原理化BSDF 后，材质表情看不出来（衣服不消失、碎片不淡出）：在材质输出前插一个「CB 爆衣透明」节点，
     透明度按 MMD 的算法由表情滑块驱动；撤掉或清除预览时拿掉，不进 PMX。
   - nude 版 PMX 的法线在缩放 1.0 的导入上一个角都对不上（原来按 0.08 算）：缩放改从两边共有的骨骼算，取两两距离之比的中位数。
   - 骨骼改名（mmd_tools 默认）后，碎片不挂手臂和腿：主骨骼改按 mmd_tools 存的日文原名认。
   - 爆开前衣服上有碎片形状的黑块：碎片和脱衣身体的材质改成 BLEND、不显示背面（HASHED 叠在重合的面上，EEVEE 画成黑色）。
   - 点了预览，活动物体变成 `.dummy_armature`：现在保留原来的。关掉再启用插件会重新载入子模块。
4. **怎么用**：
   - 一步步的例子见 `docs/clothes-burst-tutorial.md` 例 5（a08）：导入 full 版 → 方式「MMD 表情」→「按「衣服非表示_材質」选」
     → 选 nude 版 PMX →「生成爆衣表情」→ 在材质预览里「在时间轴上预览」→ 用 mmd_tools 导出 PMX，再「导出爆衣 VMD」。
   - 命令行：`blender -b --factory-startup --python scripts/riseoferos/burst_pmx_blender.py -- <full.pmx> <out.pmx> --vmd <out.vmd>`。
5. **原理与兼容性**：
   - 原理见 `docs/clothes-burst-guide.md` 第 8 节：怎么切碎片、挂骨头、做表情，两份身体的法线，透明节点，VMD 时间表。
   - 插件 README 的「给 MMD 用（2.0）」一节。
   - 「布料撕裂」的代码没动。
   - 今天的改动只影响 Blender 里的用法和显示：命令行出的 a08 爆衣 PMX、VMD 和改之前逐字节一样。
   - 已知限制：碎片一直跟着挂的骨头走。手臂抬着时爆开，手臂上的碎片会停在半空，到淡出才消失。
6. **验证**：
   - 在用户的 Blender 里（blender-mcp）：
     - 导入的爆衣 PMX：预览后各帧的滑块值和 VMD 时间表一致，截图里衣服消失、碎片淡出；
     - 新场景导入 full 版、加手势舞：生成 7 秒，700 块碎片，法线对上 108426 / 108426 个角；碎片从跳舞的手臂上飞出去，+30 落地，+40 淡出；
     - 面板截图上字都完整。
   - 后台：
     - 流程 30/30，导入的爆衣 PMX 18/18、19/19，原理化BSDF 15/15，缩放和骨骼改名 9/9；
     - 布料撕裂回归 68/68；
     - 命令行 a08 15.6 秒。

## 2026-10-04 — Vindictus：PMX 胸部物理按 MMD 的重力重定（默认大摆幅）、手臂权重修好、肘部 SDEF、表情改顶点表情；15 套重导

1. **起因**（用户原话，按时间）：
   - 胸部：「导出的pmx目前带胸部骨骼么，有乳摇的物理么，衣服的物理是否有」。按 MMD 的重力（98 单位/s²）把 15 套都测了：
     14 套有胸部物理、衣服都跟着动，但晃得小（±10° 限位卡住，胸前最多动 1.0–1.7 cm），站着已经下垂 7–12°
     （09-26 的弹簧 450 是按重力 9.8 定的）；PCF_008 帽衫胸前的布料挂在胸部刚体上，重量是胸的 10 倍，胸贴在下限。
     →「换成c方案试一下，先做一个，用PCF_005做一个看看效果，沉淀成代码再考虑是否其他的也做」→ 在用户自己的 Blender 里
     实时调（「乳摇不是很明显…你帮我做一下试试」）→「晃得大一些的再导出一个，这些都生成视频我对比下看看」→
     「sdef的好一点，导出一个我看看吧， 胸部摆动大一点」→ 看完视频「继续」。
   - 手臂：「目前导出的pmx还是有一些问题，比如手臂肘部的权重」→「可以参考 游戏里自带的骨骼是什么，也参考
     Convert_to_MMD5 blender里是什么做的，找个最优的，且可复用的方案修复」。
   - 表情：「做成表情是顶点的pmx吧，后续默认做出的pmx表情都是顶点的」。
2. **胸部**（新 `scripts/vindictus/bust_physics.py`，`export_pmx.py` 在所有刚体建好后调用）：
   - 弹簧 = 重力力矩 ÷ 静止下垂角（8°）+ 重力刚度。重力刚度来自骨骼位置：UE 身体的胸部刚体在 `breast_physics_02`
     上方 1.5–7.6 cm，像倒立摆；不算这一项，按 8° 算的弹簧实际停在 11°。挂在胸上的刚体先减重（质量和关节弹簧 ×0.2）再计入。
   - 默认（用户定的）：限位俯仰 / 左右 / 扭转 ±25° / ±15° / ±5°，阻尼 0.5。先做的「C 方案」是 ±18°、0.99，
     `--bust "lin_damp=0.99,ang_damp=0.99,pitch_limit=18"` 还能用；`--bust-template` 保留旧模板（450 / ±10°）。
   - 只认挂在静态刚体上的胸部刚体（PCF_008 名字带 breast 的布料不算）。命令行 `python bust_physics.py 原.pmx 新.pmx`
     直接改已有 PMX（几秒，原样读写逐字节相同），改过的注释里有标记，不会改第二遍。
   - 手势舞里 PCF_005 的摆幅（10%–90% / 最大）：模板 8.1–8.9° / 16–17.5°，C 11.4–13.1° / 23–24°，现在 14.2–15.9° / 29–30°。
   - 代价：静止姿势里胸骨直接转到 ±25°，默认装、PCF_003 / 005 / 006 / 008 领口会有皮肤穿出（最多 57 个顶点、1.7 cm），
     ±18° 时最多 0.8 cm。重导后每套的数字见第 7 条的表。
3. **手臂**（`export_pmx.py` + 新 `scripts/vindictus/limbs.py`）：
   - 原因：游戏是 MetaHuman 身体，`upperarm_l` / `lowerarm_l` 不带皮肤，整条胳膊挂在扭转骨和矫正骨上（运行时由
     `ABP_PCF_Corrective`、`Rig_proc_ControlRig`、`PA_female_base` 驱动）。Convert to MMD 5 不接手 UE 的扭转骨，自己建
     腕捩 / 手捩，`unused_` 扭转骨的权重逐顶点给「骨头起点最近的骨」，再按线性蒙皮拉直 36.7° 弯着的前臂：上臂靠肘约
     八分之一跟着 ひじ 走，直臂站着肘上方 S 形扭折（最多 2.6 cm），腕捩 扭 80° 肘部撕开，手捩 扭 80° 前臂起皱。
     14 套 UE 身体都有；Biped 身体（Fiona_BaseBody、Shiningwill_legacy）正常。
   - 修法：`UE_HELPERS` 把扭转骨、矫正骨、`bicep` / `tricep`、`wrist_inner` / `outer`、`calf_knee` / `kneeBack` 全部并回
     所属那一段；`limbs.straighten_forearms()` 转换前自己拉直前臂，每个顶点按它在前臂及以下骨上的权重比例绕肘关节转
     （到关节的距离不变），形状键一起转；插件看到已经是直的就跳过它的线性烘焙。骨链名是参数，别的骨架也能用。
   - 结果（PCF_005）：沿手臂每一格上臂 / 前臂 / 手的权重占比和游戏相同（`ARM_SHARES` 0.021，原来 0.60），转换后非 MMD 骨
     多出的权重 3159 → 0；弯 90° / 130° 和游戏一致，扭 80° 不再撕裂。插件的腋窝平滑和手腕回收照原样保留。
4. **肘部 SDEF**（新 `scripts/vindictus/pmx_sdef.py`，导出默认做）：
   - PMX 写好以后，只挂在 腕捩 + ひじ 两根骨上的顶点改成 SDEF（C = R0 = R1 = ひじ 的位置），弯肘时绕关节转、外侧不变平、
     内侧不挤。护臂锯齿边和下面的皮肤在游戏里权重略有差别，两层交叉处会露出几点；用户比过带和不带的视频，选了带的。
   - `--no-sdef` 不做，`--sdef-joints` 换关节（膝盖没测过）；`python pmx_sdef.py 原.pmx 新.pmx` 单独给任何 PMX 加。
   - 只改 PMX 文件，转换后的 `.blend` 里没有 SDEF。Blender 里要手动绑定（侧栏「杂项」→「MMD SDEF驱动器」→「绑定」）。
5. **表情默认改成顶点表情**：`export_pmx.py --morphs vertex`（默认）走 Expression Kit，烘焙时从脸的原始网格包
   （`SK_Fiona_Face01.uasset.bin`）补回游戏的完整权重（每顶点最多 12 个），烘完把 PMX 用的 4 权重蒙皮放回；
   `--morphs bone` 是原来的 26 个骨骼表情（4 个权重带不动，张嘴时脸颊起包：あ２ 偏 7.8 mm）。56 个表情
   （ω、ω□、歯無し上 / 下 没有对应控制），PMX 8.5 → 17.7 MB。
6. **其它**：
   - `--xps` 导出的转换后 `.blend` 也改指向 PMX 旁边的 `textures\`；归档里的高清 XPS 可以直接 `--xps` 重导，不用重烘。
   - 新检查脚本（`scripts/vindictus/checks/`）：`bust_check.py`（姿势测试 + 原地跳）、`bust_dance.py`、`bust_video.py`
     （`--physics mmd|addon`、`--fixed` 全身固定机位、`--sdef`）、`bust_grid.py`（拼图 + 配乐）、`mmd_scene.py`
     （仿 MMD 物理、用户插件的预览物理）、`test_motion.py`（默认测试动作：用户指定的手势舞）、`arm_shares.py`、
     `arm_stills.py`、`arm_sheet.py`、`arm_video.py`。
   - 用户的 MMD Physics 插件（`E:\code\othercode\mmd_physics`）在这批模型上试过：它把静态锚点 `breast_physics_01` 也认成胸，
     套预设会把锚点改成物理演算；预览重力是 9.8（MMD 兼容实现是 98）；预览里手会撞到胸。已告知用户，没改插件。
   - 归档说明（`scripts/archive/games.py`）改成「DNA 顶点表情、肘部 SDEF」。
7. **重导 15 套**（用户看完 PCF_005 的视频说「继续」）：从归档的高清 XPS（`E:\game_export\Vindictus\Fiona\xps\<id>\<id>.xps`）
   直接 `--xps` 导，不重新烘贴图（贴图 md5 和存档相同），一套 1–3 分钟，3 条并行，连预览、检查、视频共约 2 小时。
   每套：PMX + 报告 + 转换后的 `.blend`（贴图改指向 `//textures`）+ `preview.png` + `<id>_dance.mp4`。`<id>_dance.mp4`
   换成三格视频：全身（固定机位、SDEF 已绑定）｜胸口特写｜左肘特写，手势舞 + 配乐（原来是「来杯好茶」全身视频）。
   PCF_005 的 `PCF_005_expressions.jpg` 换成 56 个顶点表情的总图（原来是 10-02 的 26 个骨骼表情）。

   | 服装 | 肘部 SDEF 顶点（左 / 右） | 刚体 / 关节 | 胸骨转到 25° 时穿出的顶点（最深） |
   |---|---|---|---|
   | Fiona（默认装） | 1021 / 1015 | 335 / 344 | 33（1.55 cm） |
   | PCF_001 | 371 / 373 | 264 / 246 | 1（0.16 cm） |
   | PCF_001_Temp | 204 / 203 | 58 / 68 | 2（0.16 cm） |
   | PCF_002 | 766 / 766 | 264 / 246 | 3（0.27 cm） |
   | PCF_003 | 439 / 219（左臂长手套） | 358 / 350 | 56（1.73 cm） |
   | PCF_004 | 230 / 230 | 264 / 246 | 1（0.11 cm） |
   | PCF_005 | 235 / 232 | 381 / 414 | 47（0.88 cm） |
   | PCF_006 | 219 / 219 | 264 / 246 | 9（1.32 cm） |
   | PCF_007 | 219 / 219 | 264 / 246 | 4（0.38 cm） |
   | PCF_008 | 601 / 601 | 142 / 169 | 30（1.91 cm） |
   | PCF_009 | 279 / 279 | 290 / 292 | 2（0.23 cm） |
   | PCF_010 | 204 / 204 | 20 / 2 | 2（0.13 cm） |
   | PCF_012 | 219 / 219 | 264 / 246 | 0 |
   | PCF_067 | 4472 / 4469（肘部钢甲） | 97 / 133 | —（钢胸甲，没有胸部物理） |
   | Shiningwill_legacy | 0 / 0（Biped：肘部顶点挂 3 根以上的骨） | 289 / 282 | 145（0.74 cm，两份重复的衣服） |

8. **验证**（Blender 3.6.15 后台）：
   - 新默认值导出的 PCF_005 和用户看过的 `PCF_005_arms_bouncy_sdef.pmx` 除注释里的导出名外逐字节相同；
     `pmx_sdef.py` 命令行对 `PCF_005_arms_bouncy.pmx` 的输出和它逐字节相同。
   - 15 套：56 个顶点表情；UE 身体 14 套两条前臂都拉直；付与顺序 0 问题；转换后多出的非 MMD 权重只剩 PCF_009 的
     脚趾（→ 足先EX）和 legacy 的斜方肌 / 披风（→ 肩，和以前一样）。
   - 站立 150 帧（MMD 单位）：没有物理崩掉的；胸部原地跳：站立下垂 3–12°，跳的时候到 26–30°，停下约 2 秒静住
     （C 方案约 1 秒）。胸骨静止转到 25° 时，最明显的 5 套领口附近穿出几十个顶点，侧面看不出来。
   - 15 个三格视频都看过抽帧；PCF_067 没有胸部刚体，镜头一开始瞄到了腰下（`bust_video.py` 退回「上半身2」的起点），
     改成瞄准胸骨后重渲了这一套。
   - 归档 `archive_exports.py vindictus`：295 个文件 2.55 GB 拷到 `E:\game_export\Vindictus\Fiona\pmx\<id>\`（逐个 md5），
     15 个转换后的 `.blend` 自检 15/15，画廊没有 D 盘链接；`D:\vindictus_exports` 按用户的话删了。
9. **删除**：`E:\game_export\Vindictus\Fiona\blend\Fiona\Fiona_xps.blend`（23 MB）和 `Fiona_xps.pmx`（6 MB，都是 09-26 的
   XPS→PMX 测试），全量复查 63/63。PCF_005 文件夹里的 9 个试验文件（`PCF_005_arms*.pmx`、`_bustC`、`_bone_morphs`、
   `_vertex_morphs` 和 `_arms_bouncy_sdef.mp4`，0.12 GB）2026-10-06 清理磁盘时按用户的话删了。
10. **没动的**：
    - mmd_disperse 插件（另一个窗口在开发）的「共用骨架」判断：一个网格 80 % 以上的顶点组在旧骨架里，就整个绑到旧骨架上，
      PCF_005 的头冠、耳环、手臂羽毛（Fiona 没有这些骨）停在原位，拉出长条。变身视频的驱动脚本绕开了，插件本身没改。
    - Shiningwill_legacy 里两份重复的衣服、8 张没用到的贴图，以前就有，这次没动。

## 2026-10-04 — MMD 舞蹈视频：ROE 的服装来跳 Squad 剩下的 119 支舞（`scripts/mmd_dances`），用调过乳摇的 PMX、游戏的剧情背景；查出 11 套 PMX 有不跟身体走的部件

1. **起因**：用户要用 ROE 的模型把动作合集里 Taimanin Squad 没用到的舞做成视频，最后所有舞放进一个公共页面；先做 2 个看效果。
   看过后又问"ROE 的 PMX 有乳摇吗"，并要视频也随机配背景。
2. **新目录 `scripts/mmd_dances/`**：
   - `roe_dances.py`：ROE 归档里穿衣服的服装（主模型 + 时装）轮流分到合集里还没人跳的舞，13 个角色每轮各出一套；
     每套再随机分一张背景图，所有图用完前不重复；分配存在 `plan.json` 里不再变。渲染直接用 Squad 的
     `dance_video.py` / `render_dance_blender.py`，视频和列表在 `E:\game_export\RiseOfEros\_videos\`。一次一个，默认低优先级，
     内存不够就等。
   - **乳摇**：默认跳 `<id>_bustB.pmx`（`scripts/mmd_physics/tune_bust_pmx.py` 做的，胸部关节有弹簧）。原版 `<id>.pmx` 的胸部
     挂在一个 ±10°、没有弹簧的关节上，重力把它压在限位上，几乎不晃。`--bust-pmx main` 改回原版。
   - `roe_backgrounds.py`：从游戏的 `avg_background_image_*.ab`（剧情场景背景，149 个普通 Unity 包）取出背景图到
     `E:\game_export\RiseOfEros\_backgrounds\`：写出 419 张，剧情插画和重复版本 19 张不写，看过缩略图后再排除 16 张
     （界面底图、全黑、回忆特效、带黑边的重复版、特写、俯视平台、怪物），可用 403 张。
   - `pmx_rig_check.py`：找 PMX 里绑在**没有父骨骼**的骨骼上的部件。VMD 只移动 `全ての親` 下面那棵树，这些部件整支舞都停在
     静止姿势的位置（MMD 里也一样）。ROE 173 套穿衣服的里有 11 套：Miri e08 裙子上的花、e07 的两把枪、Lynn j01 / j03 的武器、
     j07 的戒指、Rana f09 的酒杯酒瓶、Misa c08 的脚甲、Sera i04 的脚链、Kart b12 的球和蕾丝、Fen h04 的球。
     这些默认不参加跳舞（`--keep-loose` 可以让它们照跳），PMX 重新导出后自动重查。
3. **Squad 渲染器的三处改动**（`scripts/taimaninsquad`，Squad 自己的结果不变）：
   - 胸部测量（`tsquad_blender.bust_bodies`，`render_dance_blender.py` 报告里的 `bust_motion`）：`左胸` / `右胸` 上的刚体是跟着骨头
     走的固定锚点时，量挂在它下面会摆的刚体。ROE 正是这样（会摆的叫 `Bip001 Breast_L02`），原来报告里永远是 0。
     Squad 的胸部刚体本身是动态的，挑出来的还是它们。
   - `dance_video.render_one` 可以从模型记录里拿 PMX 路径（`model["pmx"]`），别的游戏的批量用它选 `_bustB.pmx`。
   - `dance_video.render_one` / `dance_batch.render` 可以给日志目录 `log_dir`：ROE 的批量把 Blender 日志放进 `_videos\_meta\logs`，
     不在 ROE 归档里建 `_work`。两处不给时都和原来一样。
4. **用法**：
   ```
   python scripts\mmd_dances\roe_backgrounds.py            # 第一次：取出背景图
   python scripts\mmd_dances\roe_dances.py --plan          # 只排谁跳哪支、站在哪张背景前，写 _列表.md
   python scripts\mmd_dances\roe_dances.py --count 5       # 渲染接下来 5 个
   python scripts\mmd_dances\pmx_rig_check.py <PMX 或目录>   # 只检查部件
   ```
   另有 `--drop / --undrop / --why`、`--prune`、`--kinds`、`--keep-loose`、`--bust-pmx`、`--no-backdrop`、`--full-speed`、`--force`。
5. **结果**：
   - 分配：162 套能跳的衣服，119 支舞（合集可用 244 支，Squad 用了 125 支，没有重叠），每个角色 9 到 12 支，衣服少的
     Amano 7、SFox 3、Sera 3；119 张背景各不相同。
   - 乳摇检查（173 套穿衣服的 PMX）：159 套有胸部刚体，原版都没有弹簧，bustB 都有弹簧（155 套是锚点下挂会摆的刚体，
     g09、g10、c01、c02 是左胸 / 右胸本身会摆，**g09 只有左胸有刚体**）；14 套根本没有胸部骨骼（a03–a06、b01–b06、c03–c06，
     没有 bustB），怎么都不会晃。
     用户的测试动作（适配瓦雷莎.vmd）下 Lynn 泳装胸部上下摆动：原版 0.3 cm、bustB 2.4 cm；对比视频
     `E:\game_export\RiseOfEros\_videos\_检查\乳摇对比_Lynn泳装_原版PMX_vs_bustB.mp4`。
   - 试做：Sera i02 跳「瓦纳哟哒哒哒电摇舞」、Lynn 泳装 j01_swim 跳「小虎队爱」，都用 bustB + 随机背景重做过；
     原来排在第二的 Miri e08 因为裙子上的花悬在半空被排除，它的视频还在目录里，等用户确认后用 `--prune` 删。
   - 渲染时间（正常优先级）：16 到 18 秒的舞 2.5 到 6.7 分钟，看机器忙不忙。别的窗口开着十几个 Blender 时，低优先级的渲染
     几乎分不到 CPU（25 分钟只算了 2 分钟）。119 支合计 25 分钟长，估计 5 到 10 小时。
6. **验证**：
   - 新测试 15 项（用手工拼的最小 PMX 测部件检查；背景的命名、排除和可用列表；跳哪个 PMX）+ Squad 59 项通过。
   - 159 对 `_bustB.pmx` 和原版逐个比：物理之前的部分逐字节相同。
   - 在 Miri e08 烘焙好的场景里逐帧量：有刚体的花和它挂的裙摆一直相距 2 cm，物理本身正常；浮起来的四朵花绑的骨骼没有父骨骼。
   - 新的胸部测量：Lynn 泳装跳「小虎队爱」，原版上下 2.3 cm，bustB 上下 3.9 到 4.3 cm。
   - 部件检查扫全部 173 套和临时脚本结果一致（11 套）；9 张背景缩略图逐张看过；两个试做视频逐帧抽查。

## 2026-10-04 — Rise of Eros：E 盘已归档的 PMX 表情全部改成顶点表情（`pmx_vertex_morphs.py`，不重出，在文件里直接改）

1. **起因**：用户要 PMX 表情默认是顶点表情。导出默认下午已经改了（下面一条），但已经归档的 PMX 还是骨骼表情。
2. **新脚本** `scripts/riseoferos/pmx_vertex_morphs.py`：
   - 在 PMX 自己的数据上按 MMD 的算法算每个骨骼表情：
     - 表情里的平移和旋转就是骨头的局部姿势（PMX 骨头的坐标轴和世界一致，绕骨头的位置转）；
     - 子骨头跟着父骨头，付与骨按比例跟；
     - 每个顶点按自己的权重蒙皮（BDEF1 / BDEF2 / BDEF4；SDEF 按它的 BDEF2 部分）。
     顶点离静止位置的位移就是顶点表情。
   - 原位替换：同名、同英文名、同面板、同序号，组表情和「表情」显示框照旧指向它；文件其余字节不变。
   - 一个顶点都不动的、动到 IK 或物理骨头的表情保留为骨骼表情（MMD 会在表情之后重算这些骨头）。
   - 参数：`--backup <目录> --base <目录>` 先把原文件按相对路径备份；`--from <清单>`；`--dry-run`；`--out`。
3. **结果**：
   - E 盘 `<角色>\pmx\` 下 875 个 PMX：842 个转成了顶点表情（每个 58 或 56 个表情，一个都没保留成骨骼表情）。
   - 没动的 33 个：今天重出时已经是顶点表情的 12 个，没有脸部表情的 21 个（a03–a06 的男性脸、a00_nk）。
   - 转换前先把原文件备份到 E 盘，842 个逐个和 D 盘 `roe_exports` 里的工作副本核对 md5，全部一样，备份就删了
     （用户：「没用的都清掉」）。骨骼表情的原版就是 D 盘那一份。
   - D 盘的工作副本没转（ROE_pmx 窗口在用）。归档账本按 D 盘源文件判断要不要重拷，D 盘文件不变就不会盖回来；
     以后重出的 PMX 本来就是顶点表情。
4. **验证**：
   - k07 裸体版用同一份 `.blend` 各导一份骨骼表情 PMX 和顶点表情 PMX，前者用脚本转换，和后者（导出时在 Blender 里
     烘的）逐个表情比：58 个表情最大差 0.08 mm（表情本身最多动 38 mm），张嘴「あ」差 0.0003 mm。
   - 842 个转过的文件逐个和备份比：表情表以外逐字节一样，表情名、面板、顺序不变，骨骼表情都变成了顶点表情；
     抽 25 个用 mmd_tools 读通。
   - a08 裸体版转换前后各渲染 8 个表情的脸部特写（`_hq_trial\补全样本\顶点表情_转换前后对比_pc_a08_hd_nude.jpg`），
     两排看不出差别。
   - 用时：每个文件约 1 秒。
5. **用户如何操作**：不用操作，MMD 里表情名和以前一样。别的 PMX 也能转：
   `python scripts\riseoferos\pmx_vertex_morphs.py <pmx 或文件夹> --backup <备份目录> --base <路径的起点>`。

## 2026-10-04 — Rise of Eros：补全身体：脖子上的色差线消掉了（身体按模型的肤色调色），b08_outfit1、k03、k07 重出

1. **起因**：补全的身体用家族裸模的皮肤，头是模型自己的。脸画得和家族不一样的模型脖子下面一圈有色差线：
   b08_outfit1 的脸晒黑，k03、k07 的脸偏白偏粉。第三轮的报告里列为没修的问题，用户说「继续」以后接着做。
2. **改了什么**：`complete_nude_body_blender.py` 新增 `tone_match`。
   - 在 PMX 漫反射贴图（颜色 × `_BaseColor` × AO）上量：模型接缝两边的颜色之比，除以裸模自己接缝两边的颜色之比，
     得到身体每个通道（线性 RGB）要乘的倍数。
   - 倍数乘到 `.blend` 身体材质的 `_BaseColor`（节点 `hq_tint`）上；XPS 和 PMX 的漫反射贴图各调一份，放在
     `D:\roe_exports\_hq_materials\tone\<模型>\`，文件名不变，导出时替换掉原来的，E 盘不多出文件。
   - 差 ≥ 1.5（ΔE）才调；前后半圈算出的倍数相差超过 10% 不调。报告里是 `tone`。
3. **结果**：
   - 123 个全部量过。调了 b08_outfit1（倍数 0.80、0.55、0.39）、k03（0.69、0.68、0.76）、k07（0.63、0.74、0.84）。
   - b14、b14_outfit1 没调：她们的脸只有下巴底下那一圈 AO 比家族的亮，后颈一样。整体提亮试过，后颈反而出了一条线。
   - 其余用自己脸贴图的模型差都 ≤ 0.5，用家族脸贴图的直接跳过。
   - 三个模型的两个版本重出并归档（自检 18/18，画廊 2,028 个链接一个不缺）。
4. **验证**：
   - 调色前后对比图：`E:\game_export\RiseOfEros\_hq_trial\补全样本\肤色_<模型>_调色前后.jpg`，前面的线都没了。
   - 后颈还剩一点很淡的明暗变化。k03 调完后 PMX 接缝两边颜色之比是 1.016、1.003、1.014，裸模自己是 1.022、
     0.992、1.024，颜色已经一样，剩下的是头和身体的法线贴图在接缝处接得不完全。
   - 调色时底模网格还在场景里，被当成也在用身体材质，材质复制成了 `.001`（PMX 材质名跟着变）。改成不算底模，三个模型
     重跑后材质名正常。
5. **用户如何操作**：不用操作，`complete_nude.py <编号>` 重出时自动判断。原理和数字见 `docs/roe-complete-nude.md` 17.11。

## 2026-10-04 — Taimanin Collection：新游戏的 3D 模型列表与导出（`scripts/taimanincollection`），阿莎姬、摩托车、运输机、赛道共 41 个模型导出

1. **这个游戏有什么**：`E:\SteamLibrary\steamapps\common\Taimanin Collection`（eTOYLab，Unity 2018.4.36f1 + IL2CPP，Gamma 空间）
   是 2D 卡牌游戏，843 张卡是 `Data\Res` 下加密的图片。3D 内容只有摩托小游戏那一块，全在玩家数据 `data.unity3d`
   （360 MB，没加密）里：**阿莎姬**一个角色（和 Action Taimanin 的 `asagi_costume_1` 同一套做法）、带骨架的**摩托车**和**运输机**、
   **桥面赛道**和道具、22 个赛道段；另有 Action Taimanin 的残留 —— 两套材质被剥掉的城市布景、221 个原始模型（218 个只有默认材质）。
2. **新脚本**（`scripts/taimanincollection/`，Blender 端和格式转换用 `taimaninsquad/` 的，读角色和卡通材质用 `actiontaimanin/` 的）：
   - `list_models.py`：按 `Resources` 路径表列出 276 个带网格的对象，分 11 类；`--details`、`--html`。
   - `export_model.py <id> [--xps] [--pmx] [--turntable]`，`--category …`，`--game`（游戏实际显示的五类）。
   - `tcollection_common.py` / `tcollection_scene.py` / `tco_materials.py`、`dynamic_bone_types.json`、画廊 `html/`、测试 18 项、README。
3. **做法里新的东西**：
   - **玩家构建没有类型树**。引擎自己的类 UnityPy 能读，脚本组件不行。认脚本：任何 MonoBehaviour 的数据都以
     `m_GameObject`、`m_Enabled`、`m_Script` 开头，从第 16 字节读出 `m_Script` 去查 `MonoScript` 的类名。读字段：
     Dynamic Bone 的字段表取自 Action Taimanin 的包（那边带类型树），存成 `dynamic_bone_types.json`；
     用它读这个游戏的 8 个 `DynamicBone` 和 4 个 `DynamicBoneCollider`，全部正好读完（UnityPy 会核对字节数）。
   - **材质的三种补救**：只有默认材质的原始模型，借用游戏在别处给**同一个网格**挂的材质（运输机带贴图的那份在过场演出里）；
     着色器和参数被剥掉的材质，按名字找贴图（`mat_x` → `tex_x` / `tex_x_lm` / `tex_x_e`）；连同名贴图也没有的，纯色。
     三种都在终端和画廊卡片上写明。
   - **场景着色器**（`Curved/Curved_BG`、`eTOYLab/bg_default` 等）当成「底色 × 染色 × 光照图 + 发光」的不受光材质；
     只用着色器**声明了的**属性（材质里留着别的着色器的旧参数：`_glow_velue` 才是真名，另有一个没人用的 `_glow_value`）。
   - **场景**（构建里的 `race_bridge`）有多个根：在一个虚拟根下一起走；每个有网格的根也单独成一个模型
     （装好轮子的整辆摩托 = `scene_race_bridge_bikeobj`，在 `Resources` 下它是三个分开的 rig）。
4. **改了别的目录的三处**（都是通用的入口，原有游戏的结果不变）：
   - `taimaninsquad/build_blend.py`：新增 `--preview-view x,y,z` —— 道具和场景的预览从指定方向看、按实际范围取景
     （原来只有正面平视，桥从桥头看过去是一条线）；预览相机的远裁剪面至少 100 m。
   - `taimaninsquad/export_pmx_blender.py`：骨架里完全没有 Biped 时不再报错，走「保持原骨」的路（原来只有蛇身单位走）。
   - `actiontaimanin/ataimanin_scene.py`：按名字找眼球骨 / 嘴唇骨时，同名的取**带蒙皮的那个**（`by_side`）。
5. **两个不报错的坑**（都是「按名字建字典，后者盖前者」）：
   - 表情片段同名各有两个（一套旧的、一套完整的），混着用时说话口型 `mouth_talk_a` 只动 0.1 mm；取后一个对象后是 7.3 mm。
   - 脸的骨架里有 `Point_Eyeball_L/R` 两个辅助点，和眼球骨 `Bone_Eyeball_L/R` 同样以 `Eyeball_L/R` 结尾：
     转的是辅助点，四个视线形状一个顶点都没动。修后各动 146 个顶点。
6. **导出结果**（`E:\game_export\TaimaninCollection\`，349 MB，41 个模型，没有失败的，一次只跑一个 Blender）：
   - 阿莎姬 `prf_asagi_costume_1`：blend + XPS + PMX + 转台视频。9,323 顶点 / 13,773 三角面、102 根骨、29 个形状键；
     PMX 196 根骨、24 个刚体、37 个表情，撕裂 0、付与顺序违规 0，胸部最多晃 ±3.8 cm。全套 3 分 19 秒。
   - 载具 4、道具 8、场景 3：blend + XPS + PMX（非人形：游戏原骨，没有 IK 和物理），15 个共 5 分 33 秒。
   - 赛道段 22、残留布景 3：blend，25 个共 1 分 07 秒。
7. **验证**：
   - 测试：`taimanincollection` 18 项、`taimaninsquad` 59 项、`actiontaimanin` 32 项（新增 1 项）全部通过；
   - 看过的图：阿莎姬的正面预览、形状键总览（30 格）、XPS 读回摆姿势图、PMX 舞蹈 4 帧、PMX 表情表 38 格；
     其余 40 个模型的预览拼成总览图全部看过；
   - 导出记录 41 条：blend 41、XPS 16、PMX 16，警告 0；画廊页 137 个不同的本地链接全部有效，用无界面 Edge 渲成图看过。
   - 回归：改了共用的代码之后，把 Taimanin Squad 的 `24_kirara` 和 Action Taimanin 的 `asagi_costume_1_f` 重导到临时目录，
     两个模型的 PMX 和 XPS 都和 `E:\game_export` 里归档的**逐字节相同**。
8. **已知限制**：场景着色器的公式是按槽位和属性名定的，没有对着编译后的程序核过，也没有游戏截图对照；海面只是一块纯蓝色；
   残留布景的贴图是按名字猜的；夜空穹顶没有贴图（纯白）；动作没有导（数据里有 114 段阿莎姬的动作和 27 段摩托车动作），
   所以没有「骑在摩托上」的姿势；221 个原始模型没有导；没有在 MMD / XPS 本体里打开过。
9. **用户如何操作**：画廊页 `scripts\taimanincollection\html\index.html`（页首是「怎么导出模型」）；
   文件在 `E:\game_export\TaimaninCollection\<Asagi|Vehicles|Props|Scenes|Levels|Sets>\<blend|xps|pmx>\<id>\`。
   再导别的：`python export_model.py <id> --xps --pmx`。

## 2026-10-04 — Taimanin Squad：画廊页把「怎么导出模型」写清楚（最短三条命令 + 分步说明 + 实测输出 + 报错对照）；双人单位的视频去掉（`dance_batch.py --drop`）

1. **画廊页的操作说明重写**（`html/make_gallery.py` 的 `render_howto`，页面 `scripts\taimaninsquad\html\index.html` 顶部，
   工具栏的「怎么导出」跳过去）。原来是 A-1 到 A-4 四栏、十几条命令平铺，要自己拼出「导一个模型到底敲什么」；现在的顺序：
   - **最短的路：三条命令**（带复制按钮）—— 进脚本目录、`python export_model.py 24_kirara --xps --pmx --turntable`、
     `python list_models.py --html` 刷新本页；并说明每张卡片的「命令」一行就是它自己的这条命令。
   - **第 0 步 准备**：一张「想要什么 → 命令里加什么 → 另外需要什么」的表（`.blend` 不需要任何插件；XPS 要 Blender2XPS；
     PMX 要 mmd_tools、Convert_to_MMD5、mmd_cloth_physics；舞蹈视频要 PMX 和 ffmpeg）。Blender、游戏、Blender2XPS、四个插件、
     ffmpeg 后面各有一个「本机已有 / 本机没找到」的标记，是生成页面时在这台机器上看的。
   - **第 1 步 找模型**、**第 2 步 导出**（一个 / 一批 / 重做 / 武器 / 胸部物理，各几条命令）。第 2 步里新写了
     **「这条命令做了什么」**：读游戏资源 → 建 `.blend` → 转台视频 → XPS → PMX → 记录，每步用什么工具、写到哪；
     下面贴着终端里实际打印的内容和该看的三个数（`0 failed`、`torn 0`、`grant violations 0`）。
   - **第 3 步 看结果、打开**：输出的目录结构（补上了 `_videos`、`_meta\exports.json`、`_work\logs`）；五张检查图各看什么；
     `.blend` / XPS / PMX 各用什么打开。
   - **第 4 步（可选）舞蹈视频和背景图**：`dance_video.py`、`dance_batch.py`、`export_backgrounds.py` 的命令。
   - **出问题时**：终端里 11 种提示（找不到游戏 / Blender、id 写错、已经导出过、建 `.blend` / XPS / PMX / 转台某一步失败、
     不是人形、还没有 PMX ……）各是什么意思、看哪个日志。提示的原文取自脚本里的字符串。
   - B「不用脚本的手工路线」原样保留。
2. **说明里的命令是实测过的**：把「最短的路」那条命令对着一个**全新的空导出目录**跑了一遍
   （`--export-root <临时目录>`，不碰 `E:\game_export`）：从头到尾 2 分 02 秒，`.blend` 14 秒，
   `done: 1 built, 0 skipped, 0 failed`；`blend\`（.blend、三张图、转台视频）、`xps\`（.xps、5 张贴图、读回检查图）、
   `pmx\`（.pmx、textures、三张检查图）、`_meta\exports.json`、`_work\logs` 都和说明里写的一致。页面上贴的终端输出就是这次的。
3. **双人单位 `58_yuphiesophie` 的视频去掉**（用户看过后定的）。它符合「女性、有 PMX、标准 MMD 骨架」的规则，但一个单位里是两个人：
   画面里两个并排的小人，MMD 动作只带得动其中一个。这是看了才知道的事，写不成规则，所以加了一个按单位记的开关：
   - `python dance_batch.py --drop <单位> --why "原因"`：记进 `_videos\_meta\dropped.json`，它的视频、缩略图、渲染记录当场删掉，
     以后的批量跳过它，它那支舞回到「未分配」；`--undrop <单位>` 放回来。
   - 列表（`_列表.md`）和画廊页的「舞蹈视频」一栏多了「不做视频的角色」和原因。模型本身不动，还在模型列表里；
     它的两个单人版 `58_yuphiesophie_yuphie` / `_sophie` 的视频照常在。
   - 现在是 **125 个视频**（26.8 分钟、1.46 GB），244 支可用的舞用了 125 支。
4. **验证**：
   - 离线测试 59 项通过（新增 3 项：`--drop` / `--undrop` 的登记和列表、操作说明的各段和标记都在且模板填满、
     视频栏里「不做视频的角色」的显示和转义）；
   - `--drop` 之后：`videos.json` 125 条 = 125 个 `.mp4`，`58_yuphiesophie` 的视频 / 缩略图 / 记录三个文件都没了，
     两个单人版的还在；`plan.json` 里没有它，它原来那支舞的状态是「未分配」；
   - 画廊页重新生成：2262 个不同的本地链接全部有效，125 个视频格；用无界面的 Edge 把页面渲成图逐段看过
     （含默认折叠的第 4 步和「出问题时」），排版正常。
5. **用户如何操作**：打开 `scripts\taimaninsquad\html\index.html`，顶部就是「怎么导出模型」；照「最短的路」三条命令做，
   或者复制任意一张卡片上的命令。以后看哪个视频不想要：`python dance_batch.py --drop <单位> --why "原因"`。

## 2026-10-04 — DOA6 / DOA5LR：胸、头发、衣服的物理细读（霞），新脚本 g1m_physics.py、tmc_physics.py；DOA 布料调研更正几处

1. **起因**：用户 10-04 要把 DOA6 的霞加进 ROE 格斗游戏（`roe_fighter_unity`）：
   - "看看乳摇，头发，衣服物理是怎么做的，是否比目前的物理做得更好"；
   - "doa5lr 也调研一下……最好做成可插拔的设计"。

   10-03 的布料调研（`docs/doa-clothing-and-cloth.md`）只看了布料网格，这次把两个游戏的物理数据完整读出来，给格斗游戏重新实现。
2. **新增**：
   - `scripts/doa6/g1m_physics.py`：DOA6 的一个部件（衣服、头发）输出一个 JSON，所有原始数值都保留，猜的字段名带可信度。内容：
     - 骨架；
     - 碰撞体分组（`COLL`）；
     - 粗网格布（`NUNO1/3`、`NUNV1`）；
     - 骨链（`NUNO4`）；
     - 格子软体（`SOFT`：节点、蒙皮、标志、闭合壳、参数）；
     - 骑在软体上的骨；
     - 摆动骨（`.swg`）；
     - 每个网格由什么驱动，每个顶点的绑定（4×4 控制点 / 软体格子 8 点 + 混合值）。
   - `scripts/doa5lr/tmc_physics.py`：DOA5LR 的 TMC `ACSCLS`（绳、网格布、头发、刘海的姿势混合、碰撞体），节点的自定义参数（FNV-1 哈希键，`BUST_SWING_PRESET` 等），`.PHYD`。
     `--exe` 只读地拷出 exe 数据段里胸部预设表旁边的那块，代码段是 SteamStub 加密的，没有动。
3. **读出来的结论**（`docs/doa-clothing-and-cloth.md` 新增"10-04"一节）：
   - DOA6 的胸是格子软体：霞每边 188 个节点，约 3 厘米一格。每个节点按骨骼蒙皮给出动画目标，胸壁那层钉住，闭合壳 3.2 升。
     看得见的胸按格子三线性插值，再渐变回普通蒙皮。只碰手臂、手、大腿。
   - 马尾、飘带是骨链；小缕头发是摆动骨；粗网格布霞的默认衣服没有（`KAS_COS_011` 有）；扭转、修形辅助骨由骨架脚本驱动。
   - DOA5LR 的胸不模拟：每边 7 根骨，按每套衣服选的摆动 / 变形预设驱动，表在 exe 里。
     衣服头发是"一个质点就是一根骨头"的弹簧网，穗香的裙子 152 根骨、997 根弹簧（竖、横环、隔一根、两种斜拉）。刘海是 7 个烘好的姿势混合。
4. **更正**（10-03 写错的）：
   - 布料顶点按 4×4 = 16 个控制点双三次插值，不是 4 个点；
   - `NUNO1`、`NUNV1` 是没用的副本；
   - 霞的马尾是骨链（不知火舞的才是网格）；
   - DOA5LR 的胸不是"软"物理而是预设驱动；
   - DOA5LR 的布料碰撞体在 `ACSCLS` 里，`.PHYD` 是刚体。
5. **用户操作**：
   - `python scripts\doa6\g1m_physics.py <部件.g1m> [...] -o <输出目录>`；
   - `python scripts\doa5lr\tmc_physics.py <tmc_src 目录> [--exe game.exe]`。

   霞的 JSON 在 `E:\game_export\DOA6\Kasumi\physics`、`E:\game_export\DOA5LR\Kasumi\physics`。
   格斗游戏里的实现、对比视频和调参记录在 `roe_fighter_unity` 的 `docs/doa-physics.md`。
6. **验证**：
   - DOA6：
     - 骨链点和骨架静止位置误差 5e-6 厘米；软体格子拟合误差 2e-6 厘米；
     - 软体网格的三线性插值最大误差 0.11 厘米；
     - 格斗游戏里 124 根链骨和摆动骨、2410 个软体网格顶点和导入的模型全部对上（0.00 毫米）。
   - DOA5LR：595 个 `ACSCLS` 块全部解析无误；FNV-1 由 Noesis 插件里的四个常数核实。

## 2026-10-04 — Rise of Eros：PMX 表情默认改成顶点表情，骨骼表情要指定才出

1. **起因**：用户要求以后所有导出的 PMX 表情默认做成顶点表情，骨骼表情只在指定时才出（vindictus 窗口转来，ROE 由这个窗口改）。
   其他导出线（Vindictus、Stellar Blade、Taimanin、FF7）已经是顶点表情。
2. **改了什么**：
   - `scripts/riseoferos/export_character_model_blender.py`：新函数 `bake_bone_morphs`，导出 PMX 前把 `mmd_face_morphs` 建的
     骨骼表情逐个在转换好的骨架上摆一遍，被带动的网格存成同名形态键（mmd_tools 写成顶点表情，分类、英文名、
     「表情」栏里的位置照旧），删掉骨骼表情；组表情里引用的也一起改。烘之前按 PMX 的规矩把骨骼权重截到每个顶点 4 个
     （mmd_tools 写出时也这样截）。不动任何顶点的表情保留为骨骼表情。
   - 开关：环境变量 `ROE_PMX_MORPHS=vertex|bone`（默认 vertex），批量 `export_character_models.ps1` 也认；
     `export_hq.py`、`complete_nude.py` 加 `--pmx-morphs`，`export_suit_pmx_blender.py` 在 PMX 路径后加 `--pmx-morphs`；
     侧边栏插件 ROE PMX Tools 加了「表情：顶点表情 / 骨骼表情」选项（默认顶点）。报告多了 `face_morph_kind`、`vertex_morph_bake`。
3. **验证**：
   - d08 带衣服版用同一份代码各出一份顶点表情版和骨骼表情版，用 mmd_tools 导回 Blender 逐个表情比顶点位移：
     58 个表情最大差 0.08 mm（张嘴最大位移 42 mm）；不截权重时是 1.4 mm（转换后头上 194 个顶点超过 4 个权重）。
   - 两份的「表情」栏都是 60 项、顺序和分类一样，「衣服非表示」组合表情完好；胸部 B 版、加武器补丁
     （l01 补全端到端跑过）都能处理顶点表情。PMX 大约大 1 MB（d08 带衣服版 6.1 → 7.1 MB）。
4. **没做**：已经导出的 ROE PMX 没有重出，还是骨骼表情（当晚在文件里直接转成了顶点表情，见最上面那条）。
5. **用户如何操作**：照常导出就是顶点表情；要骨骼表情加 `--pmx-morphs bone`（或设 `ROE_PMX_MORPHS=bone`），
   手动导出在侧边栏 PMX 面板选「骨骼表情」。说明见 `scripts/riseoferos/README.md`（PMX 转换第 5 步）。

## 2026-10-04 — Rise of Eros：补全身体第三轮：121 个穿衣主模型全部补全（裸体版 + 带衣服版，blend / XPS / PMX，已归档），补全规则改成各家族通用

1. **起因**：
   - 用户：「很多模型都没有补全整个 nude 身体，这个是能补全的吧，有什么通用办法，目前补全了哪些，哪些还没补全呢」。
   - 统计：61 套换装和 16 个裸模本来就完整；124 个主模型里补过 a08、g04，a00 本身是裸模，剩 121 个。
   - 用户选了「先每个家族做一个样本」：b01 c02 d01 e05 f01 f06 h01 i01 j02 k01 l01 m01 m02。
   - 看过样本后用户选了：全部出三种格式并归档、裸体版保留尾巴、加战斗武器。
2. **样本阶段改了什么**（`scripts/riseoferos/complete_nude_body_blender.py`，原理和试错见
   [roe-complete-nude.md §17](roe-complete-nude.md)）：
   - **认头**：眼球骨叫 `eye_L` 的也认（b01 原来认不出头，没接脖子）；还找不到就用挂 `eye` 材质的网格。
   - **脸槽哪些面归头**：
     - 原来要求顶点都在头顶点 1 mm 以内；c02 的脸和 c01 裸模差 1–5 mm，整张裸模的脸叠在她脸上（眼睛发白）。
     - 现在顶点沿法线 8 mm 内碰到头的皮肤也算；和身体不连着的碎片（从眼睛、鼻孔透出来的）也删。
   - **脖子接缝 `stitch`**：头开口和裸模脖子不是同一套顶点时（c02 44 / 48、d01 34 / 54、j02、k01）：
     - 脖子上沿按周长比例挪到头开口上，已经重合的顶点当锚点；
     - 落在两个头顶点之间的，位置、权重、法线按两边插值；
     - 每个头顶点补一个细三角，2 cm 内的顶点跟着挪一点。
   - **贴在皮肤上的衣服 `painted_skin`**：皮肤槽再按颜色（高清材质的颜色贴图）和裸模比一遍：
     - l01 的连体衣 + 丝袜是单独的材质、贴在身体表面，整个槽归衣服；
     - m02 画在皮肤贴图里的藤蔓纹，在带衣服版里留在身体上面。
     - 原来这两个的带衣服版把它们当皮肤删了。
   - **f06**：皮肤和衣服共用一个材质，没有皮肤槽，原来报错退出，现在整个槽归衣服。
   - `scripts/riseoferos/complete_nude.py`：只重跑部分格式时，上一次的失败记录不再留在结果里。
3. **批量中查出、改掉的**（§17.6 后半、§17.8、§17.9）：
   - 有的模型和裸模没站在同一个地方（d03 横着偏 13 cm，c01、c03–c10 穿高跟高 33 mm，h02 低 38 mm）：先对齐
     （`align_nude`），d03 原来旁边站着第二个身体；
   - 尾巴和衣服共用材质（b08、b08_outfit1、f02、f08）：按面认出来单独成槽（`tail_patch`）；
   - 同一根骨头换了拼法（d08 的 `LThigh` / `LCalf` / `LUpArm`，d09 的小腿 `LCalfTwist`）：按拼法和父子结构认
     （`bone_resolver`）。原来多出一套腿和手臂，PMX 选了裸模那套，衣服不跟动作走，手肘拉长 4 cm；
   - c10（和服）的骨架手臂垂下 44°：先把裸模的手臂转到同样的姿势再补（`repose_nude`）。原来带衣服版的手臂从袖子里
     横穿出来；
   - `scripts/riseoferos/export_character_model_blender.py`：名字带 twist 的辅助骨按皮肤判不出属于哪段肢体时，改按骨头的
     位置判（f10、c10 带衣服版的袖子被拉长 2–4 cm）。对所有 PMX 导出生效，只影响原来判不出的扭转骨；
     已做的 118 个全部扫过，受影响的 c10、d01、f10、g09 重出；
   - `scripts/riseoferos/export_suit_xps_blender.py`：材质记录里缺法线贴图时，用颜色贴图旁边同名的 `__xps_bump.png`
     （i 家族眼睛材质 10-02 记录时没有 bump，i01–i04 的 XPS 报 `missing.png`）；顺手重新生成了这张贴图。
4. **结果**：
   - 121 个全部做完并归档：`E:\game_export\RiseOfEros\<角色>\{blend,xps,pmx}\pc_<编号>_hd_{nude,full}\`，
     画廊 2,028 个链接全部能打开。
   - 123 个（含 a08、g04）：零权重顶点 0，XPS 缺贴图 0，带衣服版收身后露出来的顶点 0。
   - PMX 拉伸边只有 a05、e03、g11、i04 的带衣服版（1 / 2 / 7 / 12），和原版 PMX 一模一样，是游戏模型自带的。
   - 保留尾巴 6 个；从战斗包加了武器 9 个；模型自己的武器网格 28 个照样保留。
   - a08、g04 用新代码重跑，数字和已交付的一样（只多了第三轮新加的报告项）。
   - 每个模型一张核对图，每个家族三张总览图（39 张），在 `E:\game_export\RiseOfEros\_hq_trial\补全样本\`。
   - 旧版本在 E 盘多出来的 24 张 XPS 贴图，用户同意后删了。
5. **已知情况**：
   - 头和身体肤色不同的，脖子上有一条色差线：b08_outfit1（头是晒黑的）、k03（皮肤偏白）、k07（头的肤色偏灰）。
     要消掉得给身体做一张调过色的贴图，没有做。
   - 穿高跟的 c01、c03–c10：裸模身体的平脚悬在鞋跟的高度（约 33 mm）。
   - j02 的火箭筒、k01 的剪刀读不出来，没有武器；a05 的刀刃靴、i03 的红色护臂是模型自己的武器网格，裸体版也留着。
6. **用户如何查看 / 操作**：
   - 文件在 `E:\game_export\RiseOfEros\<角色>\` 下的 `blend` / `xps` / `pmx` 三个文件夹，`pc_<编号>_hd_nude` 是裸体版，
     `pc_<编号>_hd_full` 是带衣服版；画廊 `scripts\riseoferos\html\index.html`「裸模」分类。
   - 重做某个模型：`python scripts\riseoferos\complete_nude.py <编号> --archive`；日志和报告在
     `D:\roe_exports\_hq_runs\<stem>_nude\`。

## 2026-10-04 — Taimanin Squad：126 个女性角色的舞蹈视频全部转完

1. **结果**：`E:\game_export\TaimaninSquad\_videos\` 里 **126 个视频**（每个女性角色一支不重复的舞、一张随机背景），
   共 27 分钟、1.46 GB；每个 8.0–25.5 秒（中位数 12.1 秒），竖屏 1080×1920，H.264 + AAC。
   列表在 `_videos\_列表.md`，画廊页的「舞蹈视频」一栏里能直接点开看。合集里可用的 244 支舞用了 126 支，还有 118 支没分配。
2. **过程**：10-03 傍晚到 10-04 中午分几段转完 —— 前 10 个 3 个并行，之后 2 个并行；用户一边用机器一边跑觉得卡，
   改成一次一个（最后 40 个）。Blender 的渲染时间合计约 292 分钟，中位数 111 秒一个：机器上一直有别的窗口的渲染 / 导出任务，
   空闲时是 33–60 秒一个。全程没有渲染失败的。
3. **收尾做的**：
   - 按「视频到舞跳完为止」的规则（10-03 那条）核对全部 126 个：不符合的只有改规则之前渲的 `63_major`、`70_spica`，
     已重渲（12.6 → 8.4 秒、12.6 → 9.6 秒，结尾不再有人站着不动的尾巴）；`271_asagi`（`长夜月摇`，动作 34.7 秒、音乐 17.2 秒）
     按规则只渲到音乐结束；
   - `videos.json` 里登记的时长统一成视频的实际时长（之前登记的是动作文件的长度：22 条有出入，大多只差 0.1 秒，`50_lina` 差 3.7 秒）。
4. **验证**：
   - 126 条登记 = 126 个文件，`_videos` 里没有多余的或半截的 `.mp4`；
   - 逐个 `ffprobe`：H.264 1080×1920 + AAC，时长和登记一致，没有短于 8 秒的；每个都有缩略图和渲染记录；
   - 126 张缩略图拼成总览图全部看过：人物都在画面里、背景各不相同、没有黑屏或破损的；
   - 画廊页重新生成：2264 个不同的本地链接全部有效。
5. **已知的样子**（数据本身如此，不是渲染出错）：
   - `58_yuphiesophie` 是双人单位，画面里是两个并排的小人（相机拉到 10.4 m）；它的两个单人版
     `58_yuphiesophie_yuphie`、`58_yuphiesophie_sophie` 正常；
   - 身上东西很宽的角色，人会小一些：`13_shiranui`、`237_shiranui`（大件武器）、`107_tatsumi`（两侧的飘带各伸出 1 m）；
   - `16_asuka_black` 是游戏里技能演出用的纯黑剪影（问过用户，保留）；
   - 背景和人物的透视对不上、胸大的角色手会穿进胸 —— 见 10-03「每个角色一支舞」那条的限制。
6. **用户如何操作**：
   - 看：`_videos\` 文件夹，或画廊页 `scripts\taimaninsquad\html\index.html` 的「舞蹈视频」；
   - 给某个角色换一支舞：改 `_videos\_meta\plan.json` 里那一条（或删掉让它重新抽），再 `python dance_batch.py <单位> --force`；
   - 以后新导出了角色：`python dance_batch.py --count 10 --jobs 1 --full-speed`，它只渲还没有视频的。

## 2026-10-04 — Rise of Eros：挂错材质的模型修好重出（以游戏记录的材质为准、按游戏的包清单读别的角色的贴图、玻璃做成透明 + 反光），共 30 个

1. **起因**：
   - 10-03 普查：124 个主模型里有 32 个，部分槽用的不是游戏记录的材质。
   - 用户：「之后再处理其他的挂错材质的模型」。10-04 先出了 10 个样本的改前改后，用户看过后让 30 个一起重出。
2. **查出三个原因，改法**（`scripts/riseoferos/hq_material_data.py`、`hq_materials_blender.py`、`roe_xps_addon.py`）：
   - **按颜色贴图名配材质会配错。** 插件按名字给槽挂贴图，涉及：
     - b04 的毛线：材质叫 `pc_b04_hd_yam`，贴图叫 `…_yarn_…`；
     - e05 的尾巴错开了一格；
     - f08 的羽毛用的是 f04 的贴图；
     - j07、b14 的头发挂成了 outfit1 的头发贴图；
     - 头发网格上的服装件。

     新的 `source_material()`（取代 `hair_piece_source()`）：FBX 记下的游戏材质名在三种情况下优先：
     它是有光照的材质，颜色贴图又和按贴图找到的不同；它是玻璃；颜色贴图一个都没对上（e08 的头发、j06 的武器、e10 的透明层）。
     插件的头部槽（脸 / 眼 / 睫毛 / 眉毛）和家族脸部材质不按这条换，它们存的名字不可靠。
     只有颜色贴图、但用有光照着色器的材质（`DIRECT_SPECULAR`：毛线、a01 的玻璃鞋）现在也按 pbr 建。
   - **游戏里有 32 个材质包引用别的角色的贴图包，以前读不到。** 例子：
     - k06 的头发用 k04 的贴图，游戏里是银白发，我们导出的是粉色；
     - e06、e08 的头发；
     - i、j 家族的眼睛和眉毛。

     新的 `manifest_deps()` 读游戏的包清单 `Manifest.ab`（每个包列出依赖，0.2 秒），把材质包依赖的贴图包一起加载。
     缓存升到 schema 5，114 个 `<id>.json` 已全部刷新。
   - **玻璃和发光件在游戏里没有颜色贴图，以前被画成了不透明的身体贴图。** 例子：
     - h06 的透明雨衣成了黑夹克加皮肤色外套；
     - c05 的眼镜成了金色墨镜；
     - d04 的发光球贴着条纹。

     新的 `flat_kind()` 认出这类材质；预乘透明（`_ALPHAPREMULTIPLY_ON`）由 `keep_reflections()` 画成游戏的样子：
     漫反射按 alpha 淡出，反射和自发光保留。底色透明度为 0 的镜片只看得到反光。
   - **XPS / PMX**：
     - 透明度乘上底色 alpha；
     - 预乘玻璃至少留 0.25，因为这两种格式没有反光。用环境变量 `ROE_GLASS_ALPHA` 调；
     - 没有颜色贴图的材质导出 8×8 纯色图；
     - 没有法线的材质给一张平的 bump。原来 render group 24 / 25 缺的那张写成 `missing.png`；
     - 透明槽在 XPS 里进 alpha 组（材质记号 `roe_hq_alpha`，插件给 7 → 25）。
   - 导出贴图记下用了哪些输入（`export_signatures`），输入变了自动重算。
3. **用户如何操作**：
   - 对比图（改前 / 改后 / 游戏抽卡视频截图）：`E:\game_export\RiseOfEros\_hq_trial\挂错材质修正\`。
   - 重出单个模型照旧用 `python export_hq.py <名字> --archive`。
   - 新脚本 `python hq_slot_survey.py [名字…]`：只读，列出在现在的规则下，哪些模型的哪些槽重出后会换材质。
4. **实现原理与兼容性**：
   - 只有贴图对不上的槽和玻璃槽会换材质，其余槽和以前一样。
   - 缓存 schema 5：其他窗口下次导出 ROE 模型时，会自动重读一次数据。
   - 这次重出的模型同时带上了 10-02 改的眉毛、睫毛、虹膜画法（a08、g04 已经是这样）；其余模型还是旧的。
   - h、i 的套装和裸模不在普查范围（用户的规定），h 家族的主模型本来就是游戏材质版，照常处理。
   - 普查后保持原样的两处：f01 身体上 312 个面用了眼睛材质（看不出是什么）；b14_outfit1 的头发用的是另一种着色器。
   - 详见 `docs/roe-hq-materials.md`「槽挂错材质的修正」。
5. **已执行的验证**：
   - 新规则普查了 199 个文件（124 个主模型、61 套、14 个裸模）：
     - 26 个主模型加 a01 婚纱要换材质；
     - b08_outfit1、j05、j01 defeatgod 只有 XPS / PMX 的透明度要改；
     - 只是名字不同（`@套装`、`__UVMap`）的、脸部误报的都排除了。
   - 10 个样本先在临时目录重建，和游戏抽卡视频的截图逐个对照，全部对上：h06、c05、d04、b04、e05、k06、j07、e04、b14、f08。
   - c05、h06 的测试 XPS：玻璃在 render group 25，四张图齐全。测试 PMX：玻璃贴图 alpha 0.25，雨衣 0.12。
   - 批量重出（`export_hq.py`，一次跑一个，约 25 分钟）：30 个点名的模型，加上顺带重出的 b14_outfit1、j07_outfit1，
     共 32 个，全部成功。每个主模型 22–95 秒。乳摇 B 版有 bust 物理的都出了，b04、c05 本来就没有。
     - a01 婚纱：玻璃鞋在 XPS 里是 25 组，PMX 贴图 alpha 0.25；
     - j01 defeatgod：面纱在 XPS 里是 25 组，PMX alpha 0.612（等于游戏的底色 alpha）。
   - 重出后的预览逐个看过，总览图是 `_hq_trial\挂错材质修正\批量重出_预览总览.jpg`。e06（金发）、e08（银灰发）另外和游戏视频对照过，
     对比图在同一个文件夹。
   - 归档到 E 盘：自检 96/96 通过，缩略图 32 张，画廊 1060 个链接，缺 0。
   - 重出后用 `hq_slot_survey.py` 复查：
     - 这 32 个文件按现在的规则没有要改的槽，头部槽也都换成了新画法；
     - 全部 199 个文件也没有要改的槽；
     - 还有 163 个文件的头部是 10-02 之前的画法，这是另一项批量，等用户决定。

---

## 2026-10-04 — Vindictus：9 套服装的鞋落在脚后 13 cm（合并骨架时腿跟着脸骨架的骨盆转了），修好重出；Shiningwill_legacy 的白披风补了布料骨

1. **起因**：
   - 10-03「Fiona 15 套服装重建」那条的舞蹈视频渲到 PCF_006，屈膝时白袜筒竖着不动、和小腿分开。查下去，9 套服装的鞋和袜子在 blend 里就落在脚后 12.6–13.0 cm。
   - 用户回了那条留的问题：「1. 要」（Shiningwill_legacy 的白披风重新绑定），「3. 不用到的就删掉吧，D也看看哪些不用了就删掉」。
2. **鞋**（`scripts/vindictus/build_blend.py`）：
   - 底骨架是 Fiona 的脸（MetaHuman），没有腿，腿骨由第一个带腿的部件（鞋 `Foot`）补进来。PCF_002、003、004、006、007、008、009、010、012 是给旧版身体骨架做的：旧版骨盆和脸骨架的骨盆位置相同、朝向差 7.6°。
   - 以前补骨是相对底骨架里的父骨摆的，整条腿就跟着骨盆的朝向向前甩了 7.6°（脚尖 13 cm）。鞋部件只和底骨架共享 root / pelvis，偏差（矩阵元素差 0.13）不到重摆的门槛 0.5，网格留在原处；后面的身体部件又重摆到甩出去的腿上。静止时正面看不出来，膝盖一弯鞋袜就和小腿分开。
   - 现在补进来的骨放在该部件网格所在的位置（没重摆的取它自己的 rest，重摆过的取重摆后的姿势）：腿保持原样竖直，脚踝骨在骨盆后 4 cm（以前在骨盆前 8 cm；新版骨架的服装是后 3 cm），后面重摆的身体部件找到的腿也在它们自己的位置上，只有臀部跟着转过的骨盆走。
   - 先试过「让鞋部件也重摆」：鞋跟上了甩出去的腿，但鞋底也跟着斜了 7.6°（脚尖翘起），没有采用。
   - 兼容：所有模型都按这条规则补骨；补进来的骨本来就和部件自己的 rest 一致的（父骨在底骨架里位置、朝向都相同），结果不变。
   - 默认装、PCF_001、001_Temp、005、067（新版骨架，各部件偏差 0.001 cm）和 Biped 的 Shiningwill_legacy 不受影响，没重出。
   - 新检查 `scripts/vindictus/checks/part_alignment.py`：每个部件里主要蒙皮在脚 / 手 / 头骨上的顶点，在骨的局部坐标里和它自己的 PSK 比，差 1 cm 以上标出来。
   - 那条记成资源问题的 PCF_007「白长袜藏在皮肤里、腿一动就从小腿外侧露出来」就是这个：修好以后长袜套在小腿上，侧面看静止和屈膝 40° 都贴合。
3. **披风**（`build_blend.py` 的 `CAPE_RIGS` / `rig_cape()`）：
   - 白披风是左右两条长布条（各宽 18 cm，从肩胛垂到膝盖，84 cm），资源里只蒙皮在 `Bip001_Spine2` 一根骨上。
   - 每条补 2 列 × 6 节骨（`LegacyCape_<L|R>_coat_<a|b>_<nn>_<l|r>`，挂在 `Bip001_Spine2` 下，关节沿披风表面）；肩胛（138 cm）以下的蒙皮按位置分给左右相邻的两列、上下相邻的两节，往上 8 cm 渐变回原来的权重，肩上那段照旧跟着肩走。布条按网格连通块找：从肩胛以上垂到 70 cm 以下、整块在身体后面（靴子背面的护甲也在腿后，但不够高）。
   - 这套旧装的 Upper 和 Onepiece 两个部件各带一份披风（几乎重合，0.4 cm，两套都显示），两份按同样的规则绑，一起动。
   - PMX：每条的两列连成一片布（`GARMENT_MERGE`，名字带 cape → coat 预设），每片 12 个刚体、12 个关节、6 对横向连接；全套刚体 264 → 289、关节 246 → 282。
4. **删除**（用户同意的）：
   - E 盘：`E:\game_export\Vindictus\Fiona\xps\<id>\` 里 09-13 那版 XPS 直接引用的原图 128 个，加 `blend\PCF_001_Temp\textures\TangentColorMap.png`，新版的 .xps / .blend / .pmx 都不再引用（按文件名逐个查过），共 1.00 GB；归档账本里这 129 条一并去掉（旧账本备份在旁边）。`blend\Fiona` 里另一个窗口 09-26 放的 `Fiona_xps.*` 没动（后记：当天晚上删了，全量复查 63/63，见上面 10-04「PMX 胸部物理按 MMD 的重力重定」一条）。
   - D 盘：`D:\ff7remake_exports`、`D:\ff7rebirth_exports` 里已经归档的 41 个子目录（mods 下的解包和产物、pmx、xps、player、materialized），共 21.9 GB；`scripts/archive/delete_archived.py --delete` 现在也接受来源目录下面的子目录（同样的核对：每个文件要么已拷到 E 盘且 md5 对得上，要么是登记过的可重新生成的中间文件，30 分钟内没有写入）。`D:\vindictus_exports`（15.3 GB：UE Viewer 原始导出和 blend / XPS / PMX 的中转）在最后一次归档、全量复查之后也用它核对着删掉。两次合计 D 盘可用 206.5 → 243.3 GB。
   - 留着的：`D:\ff7_mods`（FF7 的工作目录，还有待下载的 mod；能腾出的只有 2.7 GB，其余和游戏目录是硬链接）、`D:\roe_exports`（ROE 窗口正在用）、`D:\export`（别的窗口的 3 个演示视频，16 MB）、FF7 Remake 的 8 个小日志、FF7 Rebirth 的 mod 1352（没做完的 blend，缺底模）。
5. **用户操作**：同 10-03 那条，`E:\game_export\Vindictus\Fiona\{blend,xps,pmx}\<id>\`。
6. **验证**（Blender 3.6.15 后台）：
   - `checks\part_alignment.py` 15 套：75 组「部件 × 脚 / 手 / 头骨」偏差都是 0.0 cm（修之前 9 套的鞋 12.6–13.0 cm）。
   - 侧面渲染（PCF_006、PCF_007，静止和屈膝 40°）：鞋袜套在脚上。
   - 其他 15 个 Vindictus 模型查了构建日志，没有受影响的：Lethita 和男装的底骨架是它们自己的身体（偏差 0.1–0.25 cm），Fiona_BaseBody 和怪物 0（豺狼人首领报的 136 cm 是锤子的挂点骨，挂点部件不参与这一步）。
   - 9 套 + Shiningwill_legacy 重出：每套 PMX、预览、站立 150 帧、整段舞蹈视频都看过；刚体数和 10-03 那条一样（legacy 264 → 289）；站立：头发最多 5.2–5.8 cm，丝带、绒球绳、西装下摆和 10-03 那条一样，披风末端 11.2 cm，没有甩飞的骨。
   - 披风：每节骨转 25° 的摆姿势测试，弧线平滑、肩上的过渡连贯；舞蹈场景从背后渲 8 帧，布条随转身、扭胯摆动，停下垂回背后；XPS 里 24 根披风骨都可见（没有被 Blender2XPS 当成辅助骨加 `unused_`）。
   - 归档：`archive_exports.py vindictus` 复制 444 个文件（2.87 GB，逐个核对 md5），自检 45 项过 44 项（没过的还是 `blend\Fiona` 里另一个窗口的 `Fiona_xps.blend`，它引用旁边 `xps\Fiona_BaseBody` 的贴图）；E 盘上 10 段舞蹈视频和 D 盘的新版逐字节相同；E 盘上重出的 10 个 blend 对齐检查 0 处偏离；图库 111 个链接都能打开，没有指向 D 盘的；删掉旧文件以后再归档一次没有要复制的，全量复查（`--recheck`，E 盘上登记过的 63 项、48 个 blend）62/63 通过（没过的是同一个）。
7. **没动 / 要用户定的**：
   - Shiningwill_legacy 同时显示 Onepiece 和 Upper + Lower 两套几乎一样的衣服（相距 0.4 cm，网格重复一份），可以藏掉一套。
   - 这 9 套的臀部跟着脸骨架转过的骨盆走（比腿多转 7.6°，像骨盆稍微后倾），渲染里看不出问题。

## 2026-10-03 — Taimanin Squad：舞蹈视频到舞跳完为止（不再等剩下的表情键）；批量渲染看内存、可以一次一个

1. **起因**：
   - 检查已渲的视频时发现 `50_lina` 登记的时长（14.5 秒）和视频（10.8 秒）对不上。查下去是另一个问题：有的 `.vmd`
     在舞跳完之后还留着几秒表情键、眼球键（长动作截出来的剩余）。模型有这些表情时，mmd_tools 导入后给的帧范围被拉长，
     视频结尾多出一截「音乐停了、人站着不动、只有脸在动」。已渲的 86 个里有两个：`63_major`（视频 12.6 秒，舞 8.3 秒）、
     `70_spica`（12.6 / 9.5）。
   - 用户一边用机器一边跑批量，觉得卡：「并行转，但是也看下本机内存」→「电脑太卡了，暂停一下吧」→「一个一个转吧」。
2. **修复 / 新增**：
   - `dance_video.py`：
     - `dance_frames(vmd)`：**身体骨骼**（`BODY`：センター、上半身、頭、腕、足ＩＫ…… 22 根）的最后一个关键帧 = 舞的长度；
     - `video_frames(...)`：渲到这一帧为止；动作比音乐长出 2 秒以上（`--music-tail`）时只渲到音乐结束；算好后用 `--frames`
       交给 Blender（`render_dance_blender.py` 没改）。自己给了 `--frames N` 就按给的；
   - `dance_batch.py`：
     - 舞的长度同样按身体关键帧量（`dances.json` 缓存带上量法标记 `MEASURE`，旧缓存自动重读）；
     - `videos.json` 里登记的是**视频实际的**时长（渲染记录里的帧数），不再是动作文件的长度；
     - `--min-free-gb`（默认 6）：每个视频开渲前看可用内存（空闲物理内存和空闲提交量里小的那个），不够就等，每 30 秒再看；
     - `--music-tail` 透传。
3. **数字**：
   - 合集里可用的舞从 246 支变成 **244 支**：有 2 支按身体关键帧只有 7.4 和 7.9 秒（都还没分给谁）。126 个角色的分配一个没变。
   - 两种量法差出半秒以上的有 11 支，最多差 14 秒。
   - 246 支舞里，音乐长度减去身体关键帧结尾：中位数 0.0 秒，90 % 在 −0.1 到 +0.2 秒之间 —— 所以身体关键帧就是舞的长度。
     例外：`长夜月摇` 动作 34.7 秒、音乐 17.2 秒（后一半没有音乐，现在只渲到音乐结束）；音乐比动作长的最多差 3 秒
     （不延长视频，舞跳完就结束）。
4. **用户如何操作**：
   - 默认就是新的行为，不用加参数。`--music-tail 30` 这样可以放宽「动作比音乐长」的截断；
   - 人还在用机器时：`python dance_batch.py --count 50 --jobs 1 --full-speed`（一次一个、正常优先级）；
   - 内存：`--min-free-gb 10` 更保守，`--min-free-gb 0` 不看；
   - 中途要停：结束 `python.exe`（`dance_batch.py`）和它的 `blender.exe`，把 `_videos` 里只有几十字节的半截 `.mp4` 删掉
     （不删的话下次会被当成「已经有了」），然后同一条命令接着跑。
5. **机器为什么卡**（量出来的，i9-14900HX、64 GB）：
   - 低优先级不是万能的：别的窗口有 4 个正常优先级的 Blender 导出（各占 3–4 个核、6–9 GB）时，低优先级的渲染进程只拿到
     0–0.5 个核，一个视频从 1 分钟变成 8–15 分钟；改回正常优先级马上回到约 1 个核。所以第二批起用 `--full-speed`；
   - 卡的主要来源是那几个导出（内存只剩 8.6 GB 空闲），不是这条批量（两个渲染进程各 1 GB 左右）。批量停了又改成一次一个，
     是为了不再往上加。
6. **验证**：
   - 离线测试 56 项（新增：舞到身体骨骼最后一个关键帧为止、渲多少帧、旧缓存重读、等内存）；
   - 用新规则对整个合集空跑：244 支可用、126 个角色的分配不变；已渲的 86 个视频里时长不符合新规则的正好是上面那两个；
   - 改完之后的批量（一次一个）正常出片，约 100 秒一个，登记的时长和视频一致。
7. **还没做完**：推送时 126 个里转了 90 个，剩下的在一个一个转；`63_major`、`70_spica` 等全部转完后重渲。

## 2026-10-03 — Rise of Eros：补全身体第二轮：带衣服版也出 XPS / PMX（一个文件两种用法），g04 补全，a08 带大剑，原版 a08 的发圈修好重出

1. **起因**：用户："带衣服、下面是完整身体 的pmx是哪个 ? 原版 a08 的灰发圈要修好后重出, 带衣服版要也出 XPS？在 XNALara
   里可以单独隐藏衣服，一个文件两种用法,pmx也要， g04 补全，a08带大剑，做成一个脚本，能手动用脚本把指定其他模型也补全完整身体"。
   第一轮的带衣服版只有 `.blend`。
2. **新增 / 修改**：
   - `complete_nude.py <编号>`：一条命令出 `_nude`、`_full` 两份，各 .blend + XPS + PMX + 胸部 B 版；缺战斗武器的模型自动加上
     （`--weapon`），原模型的 PMX 补丁照做（`PMX_PATCHES`：g04 的扇子缩小）；
   - 带衣服版：
     - XPS 里衣服、武器是可选部件（`+outfit` / `+weapon`）；
     - PMX 有组表情「衣服非表示」= 衣服材质透明 + 身体复原；
   - 带衣服版的身体重新做了「收进衣服」（`complete_nude_body_blender.py` 的 `fit_under_outfit`）：
     - 原皮肤处贴回原皮肤；
     - 新补的部分往骨架点收、相邻平滑，最后按可见性补收；
     - 原样的形状存成形态键 `裸体形状`；
     - XPS 把动过的那块写两份（`+outfit` / `-nude`）；
   - g04：胸骨别名（`Breast_L` → `chest_L`）；脖子用裸模自己的（原来的脖子片在锁骨处重叠 2.5 cm）；和头的接缝贴到头上、抄头的法线；
   - 新脚本：
     - `weapon_dump.py` / `add_weapon_blender.py`：战斗包里的武器装进 .blend / XPS；
     - `pmx_hide_morph.py`：材质表情 / 组表情；
   - `export_suit_pmx_blender.py`：
     - 转换前拿掉加进来的武器、导出时把它算进索引宽度（`reserve_indices`）；
     - Convert_to_MMD5 放下手臂（A 字姿势）那一步原来跳过带形态键的网格，包了一层（`keep_shape_keys_in_rest_bakes`）；
   - `hq_materials_blender.py`：头发网格上的零件，按贴图选到头发材质、而游戏记录的是别的材质时，用游戏记录的（`hair_piece_source`）。
     a08 的发圈原来是灰的；
   - `export_hq.py`：
     - 主模型也做胸部 B 版（原来找不到报告就跳过）；
     - `-Only a08` 带出来的 a08_outfit1 也做；
     - a08 的提示写上 .blend / XPS 的大剑；
   - 画廊：补全卡片的「带衣服」有 blend / XPS / PMX 三行。
3. **用户如何操作**：
   - `python scripts\riseoferos\complete_nude.py a08 g04 --archive`（别的模型写编号）；
   - XNALara：取消 outfit、勾上 nude = 裸的；
   - MMD：「衣服非表示」拉到 1；
   - Blender 爆衣：炸开那一帧把身体的 `裸体形状` 打成 1。
4. **原理**：见 [roe-complete-nude.md](roe-complete-nude.md) 第 6、10–14 节，弯路也记在那里：
   - 沿法线推出鳍和折痕；
   - 指甲是单独的薄片；
   - 挤扁的指尖面会翻过来；
   - 手套指尖的面朝向不可信。
5. **验证**：
   - g04：脖子改前改后、摆姿势拉伸和裸模本身相当，带衣服版穿着时和原版一样（鞋、手套指尖、胯下、背后）；
   - 四个 PMX：拉坏 0、付与顺序错误 0、表情 58 + 新表情、胸部物理两侧，手腕附近顶点离骨头和原版一样（A 字姿势对）；
     mmd_tools 里拉表情渲染过；
   - XPS：读回贴图全在、零权重 0，两种用法都渲染过、接缝没裂口；
   - 原版 a08：发圈金色、带大剑（a08_outfit1 发圈铜色）；
   - 归档：自检 6/6 + 12/12，画廊 1,060 个链接都在；检查图在 `E:\game_export\RiseOfEros\_hq_trial\pc_{a08,g04}_hd_nude\`。

## 2026-10-03 — Taimanin Squad：每个角色一支舞的批量视频（`dance_batch.py`），先转了 10 个；画廊加「舞蹈视频」栏

1. **起因**：样片之后用户定了批量的做法 —— 每套服装算一个角色、不要怪物和 Boss；只用 8 秒以上的单人舞，重发过的用最新版；
   视频放到 `E:\game_export\TaimaninSquad\_videos\`，名字「vmd名_角色名」；不留 `.blend`；每个视频随机配一张背景；
   做好的补到画廊里；维护一个列表（哪些角色转了 / 没转，哪些 vmd 用了 / 没用）；先转 10 个。
2. **新增**：
   - `scripts/taimaninsquad/dance_batch.py`：
     - 角色：有 PMX、骨架是标准 MMD 骨架、不是怪物 / Boss 的单位，共 **127 个**（角色 106、其他造型 19、特殊单位 2）；
     - 动作：合集 325 个文件夹里可用的 **246 支**（单人、有配乐、8 秒以上、同一支舞取日期最新的；`适配…` 的 `.vmd` 不算）。
       不用的 79 个都带原因：不到 8 秒 35、文件夹里有几段动作 17、旧版 10、没有配乐 7、有几个配乐 5、只有适配版 3、多人舞 2；
     - 分配：固定随机种子，一人一支不重复；背景从游戏的「剧情」「过场」场景图里随机（去掉鸟瞰和只有天空的，剩 90 张，
       都用过一遍才重复）。结果存在 `_videos\_meta\plan.json`，下次运行接着用；
     - 渲染：调 `dance_video.py` 的同一套流程（跟随相机、MMD 方式的物理），`--count N` 接着渲 N 个，`--jobs` 并行，
       每渲完一个存一次进度；
     - 列表：`_videos\_列表.md`（角色表 + 动作表）和 `_meta\list.json`，每次运行重写；
   - `dance_video.py`：`--plain-name`（文件名只用 `--title`，不加 `_bg-…` 之类的尾巴）；
   - 画廊（`html/make_gallery.py`）：新增「舞蹈视频」一栏 —— 视频缩略图（点开播放）、还没导出的角色表、
     325 个动作的状态表；每个角色的卡片「视频」一行里也有它的批量视频。
3. **先转的 10 个**（`_videos\`，3 个并行共 5 分 34 秒）：`叹云兮_Asagi`、`特朗普搓澡舞_Sakuya`、`爆了_Shirayuki`、
   `Bling-Bang-Bang-Born_Kuro`、`魔性舞蹈emergency_Sakura`、`格局打开美女动作文件_Amane`、`没去学校학교를 안갔어_Yukikaze`、
   `摇_Yukiha`、`欧派oppein手势舞_Rinka`、`赐我_Rinko`。每个 8–16 秒，1080×1920，带配乐和背景。
4. **用户如何操作**：
   - `cd scripts\taimaninsquad`；
   - `python dance_batch.py --count 10 --jobs 3` 接着渲 10 个；`python dance_batch.py 13_shiranui` 渲指定的；
   - `python dance_batch.py --plan` 只看分配；想给谁换一支舞就改（或删）`plan.json` 里那一条；
   - 看结果：`_videos\` 文件夹、`_videos\_列表.md`，或画廊页的「舞蹈视频」一栏。
5. **踩过的坑**：第一遍渲出来的 10 个里有 5 个人很小（Yukikaze 只占画面高度的 12 %）。跟随相机量「身体宽度」时用了所有形变骨的
   头和尾 —— IK 目标、辅助骨、武器挂点的尾端有的在几米外。改成只用**有蒙皮权重**的骨头的头端，并且不超过网格实际到过的范围，
   10 个全部重渲，现在人占画面高度约 60–85 %。样片（Kirara）不受影响（她的宽度本来就是手臂决定的）。
6. **验证**：
   - 离线测试 52 项（新增：哪些文件夹算可用的舞、分配会保留、谁能跳、列表、背景池、`--prune` 只删登记过的文件）；
   - 10 个视频逐个 `ffprobe`：H.264 1080×1920 + AAC，时长和动作一致；10 张缩略图拼在一起看过，人物大小一致、都在画面中间、背景各不相同；
   - 画廊页重新生成：「舞蹈视频」栏 10 个视频、117 个待导出、325 行动作表；整页 2032 个本地链接全部有效。
7. **限制**：
   - 背景是随机的，和人物的透视对不上是常态（比如人站在赌桌上）；
   - 动作是按原神体型做的，胸大的角色手会穿进胸；
   - `16_asuka_black` 在游戏里就是一个纯黑的剪影（模型预览也是黑的），它的视频也是黑剪影在跳；
   - 手里或身上带大件武器的角色（`13_shiranui`）画面会为武器让位，人显得小一些。
8. **同日后续**（用户看过前 10 个后：「只转女角色，男的去掉，再跑 20 个」，然后「继续把其他的也导出吧，合理并行，不要让电脑太卡」）：
   - 只转女性：`can_dance` 加上 `tsquad_common.is_female`（`--men` 可以把男的带上）。127 个里唯一的男角色 `4_kuro` 出局，
     名单变成 **126 个**；他已经渲好的视频用新加的 `--prune` 删掉了（规则变了以后不再符合的单位，视频不会自己消失，
     运行时会提示，`--prune` 才删，只删 `videos.json` 里登记的、在 `_videos` 里的文件）；
   - 又转了 20 个（`13_shiranui` … `32_rin`），到这里共 29 个；
   - 剩下的 97 个分两批在后台跑：2 个并行，进程优先级调到「低于正常」（`dance_batch.py` 现在默认这样，Blender 子进程跟着继承；
     `--full-speed` 用正常优先级）。同时机器上还有别的窗口的 5 个 Blender 在跑，所以比前 10 个慢；
   - `16_asuka_black`（纯黑剪影）问过用户：留在名单里。

## 2026-10-03 — Rise of Eros：a08 衣服下的身体用裸模补全（裸模 blend / XPS / PMX + 衣服下是完整身体的版本），爆衣插件测过

1. **起因**：用户："a08这个模型的的nude不完全，找相应的身体比如a01_nk_bs，把这个模型的nude补全，blender，xps，pmx格式都要，
   然后再测一下这个爆衣效果"。穿衣模型里衣服盖住的皮肤游戏是删掉的（a08 只剩裸模身体 36,142 个面里的 16,325 个：
   小腿、脚背、前臂、脖子、乳头都是洞），衣服一藏或一炸身体就是残的。
2. **新增**：
   - `scripts/riseoferos/complete_nude_body_blender.py`（Blender）：把家族裸模的身体装到穿衣模型的骨架上——
     按形状找皮肤槽，补上身体用到的 69 根裸模骨头，权重用裸模自己的（头的接缝抄头的），删掉残皮；
     `--variant nude` 连衣服一起删，`--variant full` 留着衣服、身体在新补的部分往衣服里收 1.5 mm；
   - `scripts/riseoferos/complete_nude.py`：一条命令出 `<stem>_nude`（.blend + 预览 + XPS + PMX + 胸部 B 版）和
     `<stem>_full`（.blend + 预览），`--archive` / `--archive-only` 归档到 E 盘、刷新画廊；
   - 画廊（`html/make_gallery.py`）：「裸模」里多一种「补全裸模」卡片，带「带衣服」一行，附录加了用法；
   - a08 做好并归档：`E:\game_export\RiseOfEros\Inase\{blend,xps,pmx}\pc_a08_hd_nude\`、`blend\pc_a08_hd_full\`；
     检查图在 `E:\game_export\RiseOfEros\_hq_trial\pc_a08_hd_nude\`；
   - 布料撕裂 1.3.1（爆衣插件用它）：地面碰撞的高度把衣服本身也算进去。原版 a08 皮肤和衣服在同一个网格里，
     只看衣服以外的网格时地面放到了头的下沿（1.4 米），碎片落在半空。
3. **用户如何操作**：`python scripts\riseoferos\complete_nude.py a08`（别的穿衣模型写它的编号；魔化身体用
   `--nude pc_<字母>01_fm_nk_bs`），加 `--archive` 复制到 E 盘。爆衣：Blender 3.6 打开 `pc_a08_hd_full.blend`，
   选中 `pc_a08_hd_body1`、`pc_a08_hd_body2` →「一键爆衣」→「烘焙」→ 播放。说明见
   [roe-complete-nude.md](roe-complete-nude.md)、riseoferos README §8.6。
4. **原理**：
   - a08 的皮肤就是这张裸模身体删掉一部分（顶点到裸模表面中位 0.1 mm，只有胸部差 2–5 mm），脸和头发主体是同一个网格；
   - 两套骨架关节位置差 1–2 cm（a08 的脚踝高 19 mm），骨头也不一样多，所以补骨头而不是换骨架；
   - 原皮肤的权重没有沿用：a08 的小腿扭转骨挂在大腿下、靠游戏动画驱动，混进去以后踢腿姿势里拉坏的顶点从 518 涨到 939；
   - 带衣服版第一次全身都往衣服里收，胸部被压进去 13 mm（罩杯边缘本来就伸进保留的皮肤下面），改成只收新补的部分（最多 4.8 mm）；
   - 辫子上的发圈改回衣服的游戏材质（高清材质那步挂成了头发材质，是灰的；原版 a08 的文件还是灰的）；
   - append 进来的数据块记着来源文件路径（Blender 3.2 起的 `library_weak_reference`），归档自检会当成目录外的文件，
     存盘前换成副本。
5. **验证**：
   - 静止四面 + 特写（胸、胯下、脚、脖子接缝、臀部）、三个姿势（踢腿、深蹲、举手）没有拉坏的面；
   - PMX 拉坏 0、付与顺序错误 0、表情 58、胸部 + 头发 + 辫子物理，a08 的战斗动作 `skill_01` 跑起来正常；
   - XPS 8 个网格、贴图全在、没有零权重顶点；
   - 归档自检 4/4，画廊 1050 个链接都在；
   - 爆衣对比视频 `D:\cloth_tear_demo\clothes_burst_a08_full_body.mp4`（左原版、右补全后，默认设置）。

## 2026-10-03 — DOA6 动作写成 BVH（`g2a_bvh.py`），不知火舞的打击技用进 ROE 格斗游戏

1. **起因**：用户："luffee的普通攻击改成刚才调研的不知火舞的普通攻击，扇子缩小一点"。
2. **新增**：`scripts/doa6/g2a_bvh.py`，把 DOA6 的动作（`.g1a` = G2A）写成 BVH：
   - 只要人形的 21 节骨：胯、脊椎两节、脖子、头、锁骨、上臂、前臂、手、大腿、小腿、脚、脚尖；
   - 关节名用 Mixamo 那一套（Hips、Spine、LeftArm……），一般的导入器按名字就能认；
   - 零姿势 = G1M 骨架的静止姿势（A 字形，厘米，面朝 +Z）；根运动（骨 1）并进 Hips 的位移；
   - 旋转按 BVH 的规矩拆成 Z、X、Y 欧拉角（父关节坐标系），逐通道去缠绕。
3. **用法**：`python scripts\doa6\g2a_bvh.py --check --g1m <角色>.g1m --out <输出目录> <动作>.g1a ...`。
4. **原理**：
   - 正向运动学和 `g2a.py` 的预览一致：静止姿势的局部旋转 / 位移被动作轨道替换，列向量约定；
   - 每节骨相对静止姿势的世界旋转 Q = G(t)·G_rest⁻¹，局部 = Q_父⁻¹·Q；
   - OFFSET 是静止姿势里相对父骨的世界位移，所以零姿势就是静止姿势。
   - 骨号对应按不知火舞的骨架量过（DOA6 角色共用身体骨架）；别的角色先用 `g2a.py skeleton` 核对。
5. **验证**：
   - `--check` 把写出的 BVH 再按 BVH 规矩算一遍，和原动作的关节位置比：不知火舞 17 个动作最大差 0.0003 厘米；
   - ROE Fighter 的通用 BVH 导入器认出了全部人形骨；16 个打击技套到 Luffee 身上拍了联系表，挑出 4 个做她的普通攻击（`roe_fighter_unity`：`tools/motionpacks/doa6_mai.json`、`out/g04_mai_strikes.mp4`）。

## 2026-10-03 — Taimanin Squad：舞蹈视频按「动作名字-人物名字」命名，相机改成跟着人走（样片 1 个）

1. **起因**：用户要用 `E:\4090\小王动画2026年2月11日以前MMD动作合集` 里的 `.vmd` 给这些 PMX 做视频，先做一个看效果，
   文件名用「动作名字-人物名字」，没问题再考虑批量。
2. **动作合集里有什么**（只读，没往里写任何东西）：325 个文件夹、411 个 `.vmd`、326 个 `.wav`；275 个文件夹只有一个动作，
   265 个是「一个动作 + 一个配乐」。动作都很短：中位数 11.5 秒，九成在 18 秒以内，最长的一个 126 秒。408 个带表情键（`まばたき`、`あいうえお`、
   `ウィンク`、`笑い` 等 MMD 标准名）。文件夹里有几个 `.vmd` 的，多出来的是给别的体型的适配版（`适配瓦雷莎.vmd`）或左右 / 长短变体。
3. **新增**（`scripts/taimaninsquad/dance_video.py`）：
   - `--title 模板`：视频文件名，可用 `{id}`、`{name}`、`{motion}`、`{dance}`；默认仍是 `{id}_{motion}`。
     `--title "{dance}-{name}"` = 「动作名字-人物名字」；
   - `{dance}`（`dance_title`）：动作所在文件夹的名字去掉发布日期、作者署名、方括号说明 ——
     `PUBG胜利之舞爱的主打歌(2025.6.9)by小王动画` → `PUBG胜利之舞爱的主打歌`；文件夹里的变体带上文件名（`pubg胜利之舞146 左`）。
     在整个合集上跑过：411 个动作得到 397 个不同的名字，没有残留的日期或署名；重名的 12 组是同一支舞不同日期的重发版；
   - `{name}`（`person_names`）：角色名；同名的几个单位（另一套服装）里编号最小的用原名，其余带编号（`Asagi 253`）；
   - **相机默认跟着人走**（`--camera follow`，设置在 `tsquad_common.FOLLOW`，`--follow key=value,...` 可改）：
     相机看胯部路线的平滑值（0.4 秒宽的高斯：走位跟得上，扭胯被滤掉），画面宽度按没有挂物理的身体骨骼在 95 % 的帧里
     完整入画来定，两侧留 10 cm。`--camera fixed` 是原来的固定相机。
4. **为什么改相机**：第一次按原来的固定相机渲出来，人只占画面高度的 28 %。这支舞人左右走 0.7 m、前后走 1.2 m，
   Kirara 的长袖飘带又甩到 1 m 开外，固定相机要把这些都装进竖屏，只能退到 9.3 m。跟随相机退到 5.6 m，人占 62 %。
5. **样片**：`E:\game_export\TaimaninSquad\Kirara\video\24_kirara\PUBG胜利之舞爱的主打歌-Kirara.mp4`
   （1080×1920，30 fps，663 帧 = 22.1 秒，带配乐，19 MB；旁边同名的 `.blend` 可以打开播放、`.json` 是渲染记录、`_stills` 是 8 张检查帧）。
   渲染用时 234 秒。
6. **用户如何操作**：
   - `cd scripts\taimaninsquad`；
   - `python dance_video.py 24_kirara --vmd "E:\4090\小王动画2026年2月11日以前MMD动作合集\<动作文件夹>" --title "{dance}-{name}"`；
   - 先只看检查帧：加 `--stills 8 --no-video`；人想更大：`--follow cover=85` 或横屏 `--size 1920x1080`；
     要原来的固定相机：`--camera fixed`。
7. **验证**：
   - 离线测试 46 项通过（新增：动作名清洗、文件名模板、同名单位、跟随相机的平滑和取景距离）；
   - 从成品 mp4 里抽了 6 帧看：人在画面中间、大小合适，头发、袖子、胸部物理在动，第 13 秒那帧嘴是噘起的（动作里的表情键生效）；
   - `ffprobe`：H.264 1080×1920、663 帧、AAC 音轨、22.1 秒。
8. **限制 / 没做的**：
   - 这些动作是按原神角色的体型做的：胸很大的角色（Kirara）手放到胸前时会穿进去；
   - 飘带、长袖甩出画面时会被裁掉（跟随相机不为它们让位）；
   - 批量没做：411 个动作全长约 1.5 小时（16 万帧），按样片的速度（约 2.8 帧 / 秒）一个角色全渲一遍要 16 小时左右，151 个角色全做不现实，
     要先定「哪些角色 × 哪些动作」；批量时重名的动作要带日期区分、每个视频旁边 15 MB 的 `.blend` 建议不留（`--no-blend`）。

## 2026-10-03 — Vindictus：Fiona 15 套服装重建 blend、重出 XPS 和高清 PMX；转换时辅助骨的权重不再跑到带物理的骨上

1. **起因**：PCF_005 出完以后用户定了四件事：「1.换，2.要，3. 推， 4，删」——E 盘旧的 blend / XPS 换成新版；其他服装都出高清 PMX；推送；归档以后删掉 D 盘中转和临时目录。
2. **做了什么**：
   - 15 套（默认装、PCF_001…PCF_067、Shiningwill_legacy）从游戏包重新导出，用现在的 `build_blend.py` 重建 blend：15 份 build.log 里睫毛都按睫毛处理（09-13 的版本是白的）。
   - XPS 换成 `export_pmx.py --blend --keep-xps` 的中间 XPS：原尺寸、乘 AO、每个材质都烘、共用材质拆开、Masked 烘成 0 / 1、颜色不再被 alpha 压暗（10-02 PCF_005 那条记录里的烘焙问题，旧 XPS 都有）。
   - 15 套都出了高清 PMX 和预览图，舞蹈视频见「验证」；PCF_005 也重出了（10-02 归档的那版有下面第 1 个问题）。
3. **查到并修好的**（`scripts/vindictus/export_pmx.py`）：
   1. **辅助骨的权重跑到带物理的骨上**：UE5 身体约 260 根扭转 / 矫正 / 肌肉骨（Blender2XPS 加了 `unused_` 前缀），Convert to MMD 5 把它们的权重并进离得最近的骨，不管那根骨有没有物理：
      - PCF_067 的钢胸甲并进了胸部的软组织骨，跟着胸部物理晃；头盔并进五根头发骨（一根多出 1190 的权重）；外套第一节也多了；
      - PCF_005 的手腕皮肤并进手臂上的羽毛（每侧 263），跟着羽毛摆；背后的羽毛、一根头发骨也多了。
      - 现在转换前把手臂扭转骨以外的辅助骨并进各自的父骨（`merge_into_parent`，原来只并小腿扭转骨）。转换前记下每个顶点的权重，转换后非 MMD 骨多出来的部分逐个顶点挪到最近的 MMD 变形骨（`return_conversion_gains`）：插件处理手臂扭转骨时还会把权重并进羽毛、盾牌挂点、手腕辅助骨，每套挪回 400–5100。
   2. **Blender2XPS 把服装骨当成辅助骨**：PCF_005 背后中间那条羽毛 `Outfit005_spine05_feather_g_bck_01` 的 `_bck` 像手臂矫正骨，被改成 `unused_`，再被上一步并进羽毛根骨，14 条羽毛被绑成一块甩。转换前把 `unused_Outfit*` / `unused_Armor*` / `unused_Fiona_*` 改回原名（`unhide_outfit_bones`，15 套里只有 PCF_005 有）。
   3. **只剩一节的布料骨没有物理**：默认装的盔甲裙片只蒙皮在每条链的 `_02` 上，PCF_005 的手臂羽毛只在 `_01` 上，链上其余几节的权重不到 mmd_cloth_physics 要求的 2，单独一节算「板子」不建物理。现在把父骨加回来当链的第一节（`link_lone_garment_bones`；父骨是身体骨、扭转骨、辅助骨时不加，头发不加）：盔甲裙每条腿 9 条链、PCF_005 的两圈手臂羽毛、PCF_008 的手腕和胸前丝带、PCF_003 的手套翻边有了物理。
   4. **下摆合并**：外套 `*_coat_*`、衬衫 / 帽衫 `*_shirt_*`、肩布 `*_fabric_*`、PCF_009 的西装下摆 `Outfit009_upper_<字母>_*` 也像裙子一样按挂点合成一片（`GARMENT_MERGE`）。游戏按腿拆开的裙子（左右根骨分别挂在两条大腿上：默认装的盔甲裙、PCF_001_Temp 的风衣下摆、PCF_067）挂点不同，每条腿各成一片，中间不连，根骨也不改挂。
   5. Biped 身体（Shiningwill_legacy）转换后保留的 `unused_Bip001_*ThighTwist` 不算多出来的权重（快照包含所有骨）。
4. **用户操作**：`E:\game_export\Vindictus\Fiona\{blend,xps,pmx}\<id>\`。PMX 目录里有 `preview.png`、舞蹈预览 `<id>_dance.mp4`、转换后的 `<id>_converted.blend`；XPS 的总表是 `E:\game_export\Vindictus\_meta\xps_README.md`。重出一套的命令见 `scripts/vindictus/README.md`「导出 PMX」。
5. **原理**：UE 的矫正骨只在游戏的姿态驱动下才动，静止时就跟着父骨，所以把权重交给父骨是等价的；MMD 里没有这些驱动，交给插件按距离合并，就会落到离得最近的物理骨上。
6. **验证**（Blender 3.6.15 后台；每套：PMX、正面预览、带物理的舞蹈 4 帧、站立 150 帧〔MMD 单位〕，再渲整段舞蹈视频）：
   - 15 套付与顺序都没有违规；站立 150 帧没有一套有炸开（> 50 cm）的骨，头发最多 5.2–6.1 cm；
   - 转换前后逐骨对比权重总量：PCF_005、PCF_067 修好后没有一根非 MMD 骨多出权重；
   - 各套物理：

     | 服装 | 刚体 | 关节 | 布料（不含头发） | 头发 | 站立最大偏移 |
     |---|---|---|---|---|---|
     | 默认装 Fiona | 335 | 344 | 6（盔甲裙 2 片、围巾 2 条、肩布 2 圈） | 46 | 围巾末端 9.0 cm，盔甲裙 2.9 cm |
     | PCF_001 | 264 | 246 | 0 | 46 | 头发 6.1 cm |
     | PCF_001_Temp | 58 | 68 | 2（风衣下摆每条腿一片） | 0（发型和贝雷帽一体，挂在头骨上） | 5.2 cm |
     | PCF_002 / 004 / 006 / 007 / 012 | 264 | 246 | 0 | 46 | 头发 5.2–5.8 cm |
     | PCF_003 | 358 | 350 | 25（项链、丝带、手套翻边） | 46 | 裙侧丝带 9.3 cm |
     | PCF_005 | 381 | 414 | 18（裙摆一圈、背后羽毛 15 条、手臂羽毛 2 圈） | 46 | 裙摆 11.5 cm |
     | PCF_008 | 142 | 169 | 8（帽衫下摆、胸前衣片、丝带、绒球绳） | 7（自带发型） | 绒球绳 14.8 cm |
     | PCF_009 | 290 | 292 | 3（西装下摆一圈、领口两片） | 46 | 6.1 cm |
     | PCF_010 | 20 | 2 | 0（帽檐、耳环跟着头） | 0（发型和帽子一体） | 0 |
     | PCF_067 | 97 | 133 | 7（外套一圈、下摆每条腿一片、腰带、肩甲），没有胸部物理（胸甲没蒙皮在胸部骨上） | 0（全罩头盔） | 前襟布条从张开落到下垂 24 cm |
     | Shiningwill_legacy | 264 | 246 | 0 | 46 | 5.2 cm |
   - 舞蹈视频：推送时已渲完并逐套看过 7 套（默认装、PCF_003、PCF_008、PCF_009、PCF_010、PCF_067、Shiningwill_legacy），其余 8 套还在渲染，渲完再归档一次；
   - 归档：`scripts/archive/archive_exports.py vindictus` 把 D 盘中转的 1299 个文件（11.1 GB）复制到 E 盘，逐个核对 md5。自检 45 项通过 44 项，没过的一项是 `blend\Fiona` 目录里另一个窗口 09-26 放的 `Fiona_xps.blend`：它引用旁边 `xps\Fiona_BaseBody` 的贴图（文件都在），不是这次的文件。图库页 111 个链接（30 个 blend、30 张缩略图、51 张预览图）都能打开，没有指向 D 盘的。
7. **没动 / 要用户定的**：
   - Shiningwill_legacy 的白披风从肩垂到膝盖，整片只蒙皮在 `Bip001_Spine2` 一根骨上，资源里没有布料骨，跳舞时像木板一样从身侧甩出去。要改得重新绑定。
   - PCF_007 的鞋子部件里有一双白色竖纹及膝长袜，袜筒比小腿皮肤小一圈、藏在皮肤里，腿一动就从小腿外侧露出来（blend 里也一样）。游戏大概会把被衣服盖住的身体皮肤藏起来，这里没有这一步。
   - E 盘旧 XPS 目录里 09-13 那版直接引用的原图（`T_*_D.png` 等 128 个，1.07 GB）新版已不再引用，删不删等用户定。
   - Lethita、男装、怪物的 XPS 还是 09-13 的烘焙；Fiona_BaseBody 的 XPS / PMX 没重出；Blender2XPS 本身的烘焙问题只在 Vindictus 这边绕开；图库页不链 XPS / PMX。

## 2026-10-03 — Action Taimanin：表情（剧情表情片段 → 形状键 → MMD 表情）；修了压缩网格第 4 个骨骼权重的错

1. **起因**：用户说「先做个表情试试」。这个游戏的脸是骨骼驱动的（约 28 根脸部骨），没有 blend shape，上一条里 PMX 没有表情。
2. **数据在哪**：`animation_char` 包里每个角色有 7 个剧情表情片段 `ani_face_<角色>_story_<名>_01.anim`
   （idle、smile、angry、panic、serious、shy、surprise；idle 第 1.00 秒眨一次眼）和配套的说话口型
   `ani_mouth_<角色>_story_<名>_01.anim`（一个姿势）。没有元音口型、视线片段，也没有「闭着嘴笑」的嘴。
3. **新增 / 修改**（`scripts/actiontaimanin`）：
   - `ataimanin_anim.py`：AnimationClip 解码（streamed / dense / constant 三种曲线，绑定路径是骨骼路径的 CRC32）；
   - `ataimanin_scene.Scene.add_expressions`：把姿势按蒙皮权重换成顶点位移，存成普通形状键 ——
     `closed_eyes`、`<名>_face`、`mouth_talk_a`、`<名>_talk`（游戏数据）；`smile_eyes`、`angry_brows` 等 6 个是整脸表情里
     只取眼睑骨或眉毛骨的部分；`mouth_smile / frown / wide / narrow` 是 8 根嘴唇骨按配方平移、`up / down / left / right_eyes`
     是眼球骨转 5° / 9°（**这两组不是游戏数据**，参数在 `MOUTH_POSES`、`GAZE`）；
   - `morph_recipes`：告诉 PMX 转换脚本每个 MMD 表情用哪个形状（`まばたき`、`笑い`、4 个 `ウィンク`、`びっくり`、`あいうえお`、
     `にっこり`、`口角下げ`、`困る`、`怒り`、`真面目`、`にこり`、`目上 / 下 / 左 / 右`）；「笑的时候眼睛闭不闭」直接量眼睑的开口
     （`eye_closure`，闭合 ≥ 70 % 才用笑眼做 `笑い`）；
   - `export_model.py --no-expressions`；`.blend` 旁边多一张形状键总览 `<id>_expressions.png`；画廊卡片加了「形状键表」链接和表情数。
4. **改了 Taimanin Squad 的文件**（加法，Squad 的 `1_asagi` 重导后 PMX / XPS 仍与归档逐字节相同）：
   - `export_pmx_blender.py`：骨架属性 `tsq_morph_sources` 可以带 `recipes`（和 `RECIPES` 同格式，同名替换、新名追加）和
     `drop`（不以原名进 PMX 的辅助形状）；材质属性 `tsq_overlay = 0` 表示这个 unlit 材质是脸本身、不是藏在头里的贴片；
   - `build_blend.py`：把场景的 `morph_sources` 存到骨架上；
   - `tsquad_scene.py`：**修 bug** —— 见第 6 点。
5. **结果**（`asagi_costume_1_f`，已重导到 `E:\game_export\ActionTaimanin\Asagi\`）：`.blend` 28 个形状键；
   PMX 36 个顶点表情（22 个 MMD 标准名 + 7 个整脸表情 + 7 个说话口型），其余不变（190 根骨、24 个刚体、撕裂 0）。
6. **踩过的坑**：
   - **UnityPy 1.25.3 把压缩网格的第 4 个骨骼权重算错**：权重按 1/31 存，每个顶点最多存 3 个，第 4 个是「差多少到 1」，
     UnityPy 算成「1 − 前三个整数之和」（25 + 2 + 2 → −28）。脸是压缩网格，嘴角一圈顶点有 4 根骨：算表情位移时这些顶点
     没有位移，嘴角被撕开露出牙齿。发现方法：同一个嘴唇配方用「摆骨头」和「形状键」各渲一张，逐顶点对比出 64 个顶点不动。
     现在在 `tsquad_scene.packed_weights` 里重算（Squad 的压缩网格也走这里）；
   - **这个 bug 对已导出的 Squad 模型的影响**：Blender 丢掉负权重，等于少了第 4 根骨的份额。扫了已导出的 151 个单位，
     只有 4 个用压缩的蒙皮网格：`189_gsoldier1`（468 个顶点 = 2.4 %）、`158_paladin`（274）、`159_paladin2`（92）、
     `130_orc1`（4），丢的份额最多 0.26、平均 0.07 – 0.1。这 4 个已用修正后的权重重导（blend + XPS + PMX + 转台视频；
     XPS 每顶点最多权重数 3 → 4，PMX 撕裂 0，`158_paladin` 的拉伸最大值 2.6 mm → 1.8 mm）；
   - 眉毛表情一开始是空的：Squad 的转换脚本把 unlit 材质当隐藏贴片，而这里的眼睛材质里画着眉毛、睫毛、牙齿；
   - 眉毛和上睫毛在同一高度，按高度切不开 → 改成按骨骼组切；
   - 眼睑骨既平移又转，「^ ^」是下眼睑往上顶：用骨头位移或和眨眼比方向都判断不出「眼睛闭没闭」→ 直接量眼睑顶点。
7. **验证**：
   - 离线测试 31 项（新增：视线旋转、嘴唇配方的镜像和缩放、眼睑开口、PMX 配方）；Squad 42 项（新增：第 4 个权重）；
   - 看过的图：`.blend` 的嘴部正面 / 侧面特写 12 组、去掉头发的眼部特写 18 格、28 格形状键总览、PMX 读回的 36 格表情表（归档的那一份）；
   - Squad 回归：`1_asagi` 用现在的代码重导到临时目录，PMX 和 XPS 与归档逐字节相同；
   - 把提交解到空目录（不带工作区的任何文件）：两套测试通过，`asagi_costume_1_f` 和 Squad 的 `1_asagi` 各导一遍 blend + XPS + PMX，
     PMX 和 XPS 都与归档逐字节相同。
8. **ROE worker 的胸部物理进仓库了**（用户确认「要进」）：`scripts/riseoferos/export_character_model_blender.py` 的
   `convert_rig_to_mmd(bust=, collider_fixes=)` 两个开关和它们用的函数（`add_bust_physics`、`follow_breast_skin`、
   `release_rest_overlaps`）。开关默认关，Rise of Eros 自己的 `export_pmx` 在仓库里仍然不开（把它打开的那一处改动留在
   工作区，属于 ROE 胸部物理那条线，等那边定参数）。此前 Squad / Action 的 `--pmx` 从干净检出会停在
   「worker 没有胸部物理」，现在可以直接跑。
9. **没做的 / 限制**：嘴唇配方和视线角度只在 Asagi 上调过；没有「眉毛上 / 下」；脸红贴片 `emotion_shy` 没做成表情；
   没有在 MMD 本体里打开过；只导了这一个模型。

## 2026-10-03 — DOA5LR / DOA6 的衣服和布料是怎么做的（调研 + `g1m_cloth.py`）

1. **起因**：用户："也调研一下这两个游戏的衣服和布料是怎么处理的"。ROE 格斗游戏的裙子还有一点穿模，后面还要做爆衣，所以拿同类格斗游戏的数据对照。
2. **结果**（`docs/doa-clothing-and-cloth.md`）：
   - DOA6 的布料是粗控制点网格：不知火舞每块 5 列 × 6–11 行，霞 `KAS_COS_011` 的裙子是一整圈 20 × 10。
     看得见的布料网格每帧从网格插值，再沿法线加厚度；不知火舞 195 个点带 2459 个顶点。
   - 胸、臀是软体（每块 200–570 个节点）；流苏这类辅助骨由每件衣服的编译脚本 `.mud` 驱动；碰撞体按布分组（7 组 6–16 条）。
   - DOA6 的破衣：预先做好 `<衣服>a.g1m` 整件替换，428 件衣服里有 44 件，有的撕破、有的去掉外层；湿、脏在材质遮罩里。
   - DOA5LR：裙子是密集骨骼网格（穗香校服 152 根），碰撞体每个角色一个 `.PHYD`。
     湿身是干、湿两套贴图加斑块遮罩；每件衣服 4 个换贴图包 = 4 款内衣。
   - 对 ROE 的启发：裙子按"粗网格 + 厚度"做；爆衣先用"预做的破衣模型整件替换"；湿、脏用两套贴图加遮罩。
3. **用法**：`python scripts\doa6\g1m_cloth.py <衣服>.g1m [--params] [--json out.json]`，列出网格类型、每块布的网格（列 × 行）、挂的骨、参数块、软体、碰撞体分组。
4. **原理**：格式照 Project G1M 源码（`NUNO.h`、`NUNV.h`、`SOFT.h`、`G1MG*.h`、`Source.cpp`）；`COLL` 块和 DOA5LR 的 `texch` / `.PHYD` 是这次按数据看出来的。
   只读数据，不改任何导出。
5. **验证**：
   - 不知火舞 `MAI_COS_004` / `MAI_HAIR_001` 逐块核对：网格类型 1 / 2 / 4 的数量和控制点、软体条目一一对上；
   - 5 个角色的 117 件衣服批量解析无报错；8 件衣服和 a 版逐一对比了网格；
   - DOA5LR 穗香 `HONOKA_COS_001` 的贴图和 4 个换贴图包转成图片看过。

## 2026-10-03 — DOA6：格斗动作能解了（不知火舞 269 个动作），DOA5LR 的动作查过、先不做

1. **起因**：ROE 格斗游戏想要不知火舞的招式，用户问本机的 DOA5LR、DOA6 能不能提取格斗动作。
2. **结果**：
   - DOA6：所有角色的动作都在 `RRPreview.rdb`（14053 个 `.g1a`，带名字）；不知火舞 `MAI` 269 个、全角色通用 `CMN` 876 个，已取到
     `E:\game_export\DOA6\MaiShiranui\g1a`、`E:\game_export\DOA6\_common\g1a`。269 个全部解码成功，挑 14 个（站架、跑、拳、高踢、突进、
     空中招、连段、投技、出场、挑衅、胜利）套在她自己的 DOA6 模型上渲成视频 `E:\game_export\DOA6\MaiShiranui\video\mai_doa6_moves_test.mp4`；
   - DOA5LR：招式按流派打包（`M_<流派>.MOT`），但社区名表里的名字在现在的 Steam 版封包里对不上，内容疑似在 12 个没名字的 `char_dat` 包里，
     格式没有公开的解码器。同一个角色 DOA6 已经能用，DOA5LR 先不做。
3. **用法**（`scripts/doa6`）：
   - `python extract_rdb.py "<游戏>\RRPreview.rdb" -o <目录> --flat --types g1a --filter "MAI*"` 取动作；
   - `python g2a.py info <动作>` 看帧率、帧数、动了哪些骨，`python g2a.py dump <动作> --out x.json` 逐帧导出；
   - `blender -b <角色>.blend --python g2a_blender.py -- --g1m <同一件衣服的 g1m> --clips ... --render-dir <目录>` 套到导出的角色上并渲染。
4. **原理**：
   - 文件扩展名是 `.g1a`，内容是 G2A v0300（`_A2G`，60 fps）。`g2a.py` 照 Project G1M（Noesis 插件）源码移植：每个关键帧 4 个 u64 =
     三次多项式的 4 个系数（4 位指数 + 3 个 20 位有符号数），旋转是轴角；骨架读 G1M 的 `G1MS` 段，动作里的骨骼编号是全局编号，
     和 Noesis 导出的 `bone_<编号>` 对得上。也支持老的 G1A。
   - `g2a_blender.py`：每帧按 G1MS 正向算世界变换，`pose = W_anim · W_rest⁻¹ · rest` 换成 pose bone 关键帧（和 FBX 导入的骨头轴向无关），
     身体 / 脸 / 头发三个骨架一起套。动作里没有布料、头发饰物（游戏里实时物理），预览时让它们往下垂（`--droop`）；
     背后的流苏是 13 根并列挂在腰上的骨，按位置串起来一起垂。
   - 不影响已有的模型导出。
5. **验证**：G1MS 静止姿势和 Blender 骨头头部最大差 0.0001（厘米）；269 个动作全部解码；预览视频逐段看过（动作完整、脚落在地上）。
   详细见 `docs/doa6-fighting-motions.md`。

## 2026-10-03 — Action Taimanin：模型清单 + 卡通材质 .blend / XPS / PMX 导出（新游戏），和 Taimanin Squad 的对比

1. **起因**：用户让把 `E:\SteamLibrary\steamapps\common\Action Taimanin` 也做成查看模型和导出的脚本，导出一个试试，
   并比较它和 taimaninsquad 有什么不同。
2. **结果**：
   - 新目录 `scripts/actiontaimanin/`：`list_models.py` 列出游戏的 1384 个模型（按服装拼好的展示模型 918、角色 90、
     怪物 317、NPC 11、武器 48），`export_model.py <id> [--xps] [--pmx] [--turntable]` 导出；画廊页 `html/index.html`
     （页首写着脚本用法和不用脚本的手工操作）；
   - 试导 `asagi_costume_1_f`（Asagi 默认战斗服）到 `E:\game_export\ActionTaimanin\Asagi\`：`.blend`（约 9200 顶点 /
     13714 三角面 / 96 根骨 / 7 个材质，贴图打包）+ 预览图 + 转台视频，XPS + 读回检查图，PMX（190 根骨、24 个刚体、
     撕裂 0、付与顺序违规 0、胸部和头发有物理）+ 检查图；
   - 另外在临时目录里建了 `asagi_costume_2_f`（浴巾，老着色器）和 `rinko_costume_1_f` 的 `.blend` 核对材质，看过预览图。
3. **游戏数据**（和 Squad 很不一样，细节在 `scripts/actiontaimanin/README.md`）：
   - Unity 2022.3.62f2 / IL2CPP / 内置渲染管线 / **Gamma 色彩空间**；39 个老式大包（`model_char` 1 GB，解开 2 GB），
     三个数据表包加密（模型用不到）；
   - 模型 = `unit` 包里的 prefab；身体、头发、脸的网格分开放在 `model_char/<角色>/` 下，prefab 把它们拼起来；
   - 着色器是 Toony Colors Pro 2（84 % 的材质）和 Unity-Chan Toon Shader 2（11 %），都带工作室加的换色遮罩；
   - 脸是骨骼驱动（约 28 根），没有 blend shape；物理是 Dynamic Bone。
4. **做法**：
   - `ataimanin_common.Bundle` 按 128 KB 的 LZ4 块读大包：只读块表，要哪段解哪段；序列化文件整个交给 UnityPy，
     `.resS`（网格、贴图）由 UnityPy 通过同一个读取器按需取；
   - `ataimanin_scene.py` 继承 Squad 的 `Scene`，加上：部件角色、材质提示（阴影色比例 / 球面贴图 / 描边）、
     Dynamic Bone 链和碰撞体、胸部骨识别（常常没有名字：挂在脊柱前方、左右对称的一对单骨链）；
   - `atm_materials.py`：两套着色器的 Blender 节点组，按 Gamma 空间计算。TCP2 的公式是从编译后的程序反汇编读出来的
     （亮部是常数 1、边缘光混进底色、换色 = 底色的平均亮度 × 白平衡 × 换色色）；UTS2 用公开源码并和反汇编对过
     （换色在这里作用于最终颜色）；
   - Blender 端、XPS、PMX、预览全部用 Squad 的脚本，在那边加了几处通用入口（见下一条）。
5. **改了 Taimanin Squad 的文件**（都是加法，Squad 自己的导出不变）：`build_blend.py` 的 `--materials` 插件入口和
   骨架属性 `tsq_game` / `tsq_body_bones`；`export_pmx_blender.py` 的材质 `hints`、脸部骨算身体、
   Dynamic Bone 的头发链、眼球骨 → `左目` / `右目`；`export_model.py` 的 `convert(game=, bust_reader=)`、
   `run_workers(jobs, script)`；Squad 的 README 加了一节「给别的游戏复用」。
6. **和 Taimanin Squad 的不同**（完整的表在新 README 里）：
   - 渲染：Squad 是 URP + 线性空间 + 自研着色器（阴影色贴图、脸部 SDF 阴影）；Action 是内置管线 + Gamma 空间 +
     两种通用着色器（阴影是颜色乘数）；
   - 打包：Squad 是 Addressables 的 999 个小包；Action 是 39 个大包，要按块读；
   - 模型：Squad 252 个单位，一个 prefab 一个角色；Action 1384 个 prefab，服装多得多（每个角色十几到三十套，还能换色）；
   - 精度：同一个 Asagi，Squad 23,397 顶点 / 33,415 面 / 135 根骨 / 24 个 blend shape，Action 约 9,200 顶点 /
     13,714 面 / 96 根骨 / 没有 blend shape；
   - 脸：Squad 用 blend shape，Action 用骨骼；物理：Squad 是 Magica Cloth 2，Action 是 Dynamic Bone。
7. **用户如何操作**：
   - `cd scripts\actiontaimanin`；`python list_models.py --find asagi` 看某个角色有哪些模型；
   - `python export_model.py asagi_costume_1_f --xps --pmx` 导出一个；`python export_model.py asagi --xps --pmx --jobs 4` 导一个角色的全部；
   - `python list_models.py --html` 重新生成画廊页；结果在 `E:\game_export\ActionTaimanin\<角色>\<blend|xps|pmx>\<id>\`。
8. **验证**：
   - 离线测试 27 项通过（按块读取用合成的 UnityFS 文件测；其中 7 项是下午加的片段解码和姿势换算）；Squad 的 41 项测试也通过；
   - 试导的三种格式都看过检查图：`.blend` 正面 / 侧面 / 背面 / 脸，XPS 读回摆姿势，PMX 读回 + 舞蹈 4 帧（身体姿势正常、
     长发和胸部在动）；PMX 静止下落测试最大漂移 1.2 cm；
   - 改过 Squad 的共用脚本后重导 Squad 的 `1_asagi` 到临时目录：PMX 和 XPS 与归档逐字节相同，报告 162 项里 161 项相同
     （差的一项是这次没要转台视频）；
   - 画廊页的 10 个文件链接全部有效。
9. **踩过的坑**：
   - Asagi 两侧的细发在 prefab 里比绑定姿势转了 26°：先当成过期姿势「修」回绑定姿势，渲侧面图对比后发现 prefab 的
     才是对的（Squad 里的她也是这个造型），那一步删掉了；
   - 布料插件不给头下面的无名骨链加物理（怕碰到脸部骨），第一次导出的 PMX 长发是硬的；现在按游戏的 Dynamic Bone 组件认头发链。
10. **没做的 / 限制**：
    - **归档的 PMX 没有表情**（脸是骨骼驱动的，表情是动画片段）；脸部骨都在 PMX 里，可以手工摆。当天下午补了片段解码器
      （`ataimanin_anim.py`）和「姿势 → 形状键」，眨眼和口型已经能出，眉毛类表情还是空的，没有正式重导 —— 见 README「表情」一节；
    - 只导了这一个模型，918 个展示模型的批量没跑，怪物 / NPC / 武器类别没试；
    - 武器没有挂上，服装换色没有做成选项，UTS2 的头发天使环没做；
    - 没有在 MMD 本体和 XPS 本体里打开过；检查图里眼睛上下看时虹膜会转出眼眶；
    - `--pmx` 和 Squad 一样依赖 ROE worker 里还没进仓库的胸部刚体代码。

## 2026-10-03 — 爆衣 1.1：外观，撕口毛边、碎片淡出或溶解（边缘发光），只影响渲染、不用重烘

1. **起因**：用户说「继续」。按爆衣调研第 9 节的顺序，爆衣插件之后是第 2 条「撕口和碎片的外观」。
2. **新增**（`scripts/blender_addons/clothes_burst`，1.1.0，新文件 `look.py`）：
   - **面板「外观」一栏**：
     - 撕口毛边（默认开）：撕开以后撕口参差不齐，边上稍微变暗。宽度按身高的百分比，默认 0.5；
     - 碎片消失（默认不消失）：「淡出」渐渐变透明；「溶解」一块块烧掉，边缘发光、里面一圈焦黑。
       时间默认松开后第 3 帧开始、12 帧消失完（碎片在空中烧完；想落地再消失改成 25 / 25），光边颜色和亮度可调；
     - 只影响渲染，改了马上生效，不用重新烘焙，也不用再点「一键爆衣」；
   - **「一键爆衣」时每件衣服写四个顶点属性**：哪一帧松开（`cb_t`）、会不会飞出去（`cb_free`）、离最近的裂缝多远（`cb_edge`，沿网格的边算）、
     静止时的位置（`cb_rest`，给噪波用）；
   - **材质里插一个节点组 `CB_爆衣外观`**（在「材质输出」前面）：读这几个属性和当前帧（驱动器 `frame`），算毛边、淡出、溶解。
     原来不透明的材质改成 Alpha Hashed，原值记在材质上；
   - 外观都关掉、「撤掉选中衣服的爆衣」、「全部清理」都会拿掉节点组，混合模式改回去。1.0 爆的衣服打开外观时自动补属性。
3. **用户如何操作**：重开 Blender 3.6（加载 1.1）。爆完、烘完以后，3D 视图按 Z 切到「材质预览」，面板「外观」→「碎片消失」选「溶解」，
   拖时间轴看。Eevee 在渲染属性里勾「辉光」，光边会发光晕。教程第 4 例：`docs/clothes-burst-tutorial.md`。
   演示视频：`D:\cloth_tear_demo\clothes_burst_look.mp4`，四格分别是撕口毛边（默认）、溶解、淡出、Tifa 12 件溶解。
4. **原理**：
   - 属性跟着修改器走：拆缝把裂缝两边拆成两份时属性也复制，布料只改位置，Eevee 和 Cycles 的「属性」节点都读得到；
   - 毛边 = 撕开后，离裂缝近于「宽度 × 噪波」的地方透明。裂缝就是网格的边，所以每个顶点存一个距离、在三角形里插值就是到裂缝的距离；
   - 溶解 = 噪波低于一个随时间升高的阈值的地方透明，阈值边上发光。噪波用静止位置算，碎片飞走时花纹贴在布上；
   - 没有这些属性的物体（和衣服共用材质的身体）读出来是 0，不受影响。
   - 详见 `docs/clothes-burst-guide.md` 第 7 节。
5. **验证**（Blender 3.6.15 后台，用户的 `Fiona 18 1002.blend` 只读打开，Tifa 用副本）：
   - 毛边宽度 0 / 0.4% / 0.4% + 变暗 / 1% 近景对比，选 0.5% 当默认；
   - 溶解（默认 3 / 12）：碎片第 37 帧开始烧，第 41 帧是一圈在空中烧的碎片，第 49 帧烧完；淡出也是第 49 帧看不见。
     最初的默认 10 / 25 是落地以后再烧（第 69 帧烧完），对比之后改成在空中烧完；
   - 只爆裙摆 + 溶解：上身一点不受影响；Tifa 12 件 + 溶解：碎片带橙色光边烧掉；
   - 按钮测试 `test_look_ui.py` 68 项全部通过：属性、材质插拔、设置马上生效、不透明 → Alpha Hashed → 改回、1.0 衣服补属性、
     撤掉一件、全部清理后材质和开始时完全一样；
   - 第一版用 `mesh.attributes` 读裂缝，3.6 的边折痕不在里面（4.0 起才是属性），毛边没出来，已改用 bmesh 读。

---

## 2026-10-02 — Taimanin Squad：胸部物理按角色缩放（大小 + 游戏的行程上限），148 个女性单位的 PMX 全部重导

1. **起因**：上一条「胸部物理改成平移弹簧」只重导了 `1_asagi`，其余 PMX 还是旧的转动模板；游戏里每个角色的胸部设置又各不相同。
   用户确认了 Asagi 的效果（「可以」）并让继续。
2. **结果**：
   - 148 个女性单位的 PMX 全部重导（20:19–20:41，6 个并行，22 分钟，0 失败）：135 个有胸部刚体的都是平移弹簧；其余 13 个
     没有胸部物理（8 个没有胸部骨，4 个不是人形，`23_oboro` 的胸部骨上没有蒙皮）；撕裂 0、付与顺序违规 0；
   - 每个角色的参数不同，系数 0.25–1.2（Asagi = 1.0）：1.0 的 23 个，0.8–0.99 的 46 个，0.5–0.79 的 28 个，不到 0.5 的 36 个，
     1.2 的 2 个。87 个的系数是被游戏的行程上限定的（44 个角色的上限不到 4 cm，如 `11_rinko` 1.5 cm、`16_asuka` 1 cm），
     48 个是按胸部大小定的（平胸的 `7_yukikaze` 0.66、`2_sakuya` 0.4）；
   - PMX 的检查图（`preview.png` / `preview_dance.png`）现在都是按 MMD 的方式跑物理渲的；画廊卡片的 pmx 一行写着每个角色的数值。
3. **做法**（`tsquad_common.bust_fitted`）：
   - 胸部大小 = 胸部蒙皮的加权中心到胸部骨的距离（Asagi 10.9 cm，平胸 4–7 cm，最大约 15 cm），系数 = 大小 ÷ 10.9，限制在 0.4–1.2；
   - 游戏上限 = Bone Spring 的 `limitDistance × blendWeight`（Asagi 5 cm）；系数不超过 上限 ÷ 5 cm；最终限制在 0.25–1.6；
   - 行程 × 系数，左右 / 前后的弹簧频率 × 1/√系数（摆幅随系数走，不会一直撞限位），上下只调硬不调软（否则静止时垂得更低），阻尼比不变。
4. **没有照搬的游戏参数**（试过，量出来不行）：
   - 按游戏的 `springPower` 调软硬、按 `damping` 调阻尼：软弹簧 + 小行程的角色（22 个单位是 0.03 / 4 cm / 0.65）在舞蹈里一直撞限位
     （量到行程 7.9 / 6.4 cm = 限位 ±4 / ±3.2 的两倍）；
   - MMD 的阻尼只有刚体的移動減衰，减的是相对世界的速度，阻尼大了胸部会被「拖」在身体后面；
   - 硬弹簧 + 重阻尼（`13_shiranui`）算出来的移動減衰在 32 位浮点里变成 1.0，刚体每步被刹死、整段挂在限位上 —— 现在衰减率有上限；
   - Magica Cloth 2 内部怎么用这两个数没有公开的公式，换算是推的，没有对照游戏画面。
5. **顺带修复：双人单位 `58_yuphiesophie`**（核对批量结果时查出来的，不是这次引入的）：
   - 这个单位里有两副 Biped 骨架（`Bip001` Yuphie、`Bip002` Sophie）。转换时只把 `Bip001` 当身体，Sophie 的整副骨架被布料插件
     当成了衣物：静止测试漂移 5 米，舞蹈里飞出去 93 米，检查图里没有她；Yuphie 的左胸还被认成了「右胸」、另一边没有物理；
   - 修法（`export_pmx_blender.py`）：所有 `Bip\d+` 都算身体；胸部的左右按主骨架的脊柱量，优先取挂在主骨架上的胸部骨；
   - 修后：刚体 92 → 27，静止漂移 505 cm → 2.1 cm，左右胸都有物理；Sophie 以静止姿势站在旁边（MMD 标准骨架只能套一副）。
     另外两个有第二副 Biped 的单位（`42_shisui`、`b_13_thursday`）重导后检查图和修前一样。
6. **新增 / 修改**（`scripts/taimaninsquad/`）：
   - `tsquad_common.py`：`BUST`（全部设置的默认值，从 `tsquad_blender.py` 搬过来，可以离线测试）新增 `amount`（整体幅度）、
     `size_cm`（参考大小）、`game`（是否遵守游戏上限）、`cap_cm`（上限）；`bust_for_unit`、`bust_fitted`、`bust_text`；
   - `tsquad_scene.py`：`breast_spring(model)` 读单位的 Bone Spring 设置（`read_cloth` 多记 `springPower` / `limitDistance`）；
   - `tsquad_blender.spring_bust`：量胸部大小，按 `bust_fitted` 的结果设关节；
   - `export_model.py` / `dance_video.py`：从游戏读上限传给 Blender；日志和 `exports.json` 里记下每个角色的大小、上限、系数、行程、频率；
   - `html/make_gallery.py`：卡片的 pmx 一行多了「胸部最多晃 ±x cm（系数…）」，手动操作说明多了 `--bust`、`--view chest`、换背景、导背景图几条。
7. **用户如何操作**：
   - 某个角色想多晃 / 少晃：`python export_model.py <id> --pmx --reconvert --bust amount=1.3`（或 `0.5`）；
   - 不要游戏的上限：`--bust game=0`（全部重做：`python export_model.py --female --pmx --reconvert --jobs 6 --bust game=0`，约 22 分钟）；
     所有人用 Asagi 那一套：`--bust size_cm=0,game=0`；
   - 先在视频里试：`python dance_video.py <id> --vmd <动作> --view chest --bust amount=1.3`。
8. **验证**：
   - 8 个有代表性的单位各量了一遍舞蹈里胸部的行程（README 里有表）：都在各自限位以内；Asagi 的数值和上一条完全一样；
   - `14_azusa` 的 PMX 读回：关节在刚体中心，移動制限 ±0.5 / ±0.4 / ±0.4，ばね 239 / 638 / 334；`1_asagi` 重导后读回，
     移動制限 ±0.625 / ±0.5 / ±0.5、ばね 191 / 512 / 267，和用户看过的那份一样；
   - 批量后逐个核对：148 个 PMX 和三张检查图都是批量之后生成的，撕裂 0、付与顺序违规 0；把「静止下落漂移」和「刚体离胯部最远距离」
     排序看了最大的几个（就是这样查出 `58_yuphiesophie` 的），修后最大的是两个巨型 Boss 的触手（19.5 / 13.2 cm）；
   - 147 张舞蹈检查图按 7 张总览逐张看过，没有散架的；`257_shizuru` 的细链坠子甩得比较开（已写进已知限制）；
   - 离线测试 41 项通过；画廊页 2009 个链接 0 个失效；没有在 MMD 本体里验证过。

## 2026-10-02 — Taimanin Squad：游戏里的背景图 128 张导到一个文件夹，舞蹈视频可以换背景

1. **起因**：用户看完 `1_asagi` 的舞蹈视频后：「游戏里有没有什么背景，找一些好看的背景放到一个文件夹下」。
2. **结果**：`E:\game_export\TaimaninSquad\_backgrounds\`，128 张 PNG + 8 张带名字的缩略图总览（`_总览_<类别>_<n>.jpg`），141 MB。
   - 剧情背景 55 张（`Story/BG/`，全部）、过场画 50 张（`Prologue_Epilogue/` 的 335 个图层里整幅、不透明、没有人物的）、
     界面底图 2 张、抽卡底图 5 张、手绘天空 6 张、天空盒全景 10 张（9 个立方体贴图各拼成 4096×2048 的全景图）；
   - 文件名是 `<类别>_<游戏里的名字>_<画的是什么>.png`，例如 `剧情_S018_B_夜店舞台.png`；
   - 游戏的 3D 战斗关卡（25 个 Unity 场景）不是图片，**没有导**；README 里写了它们是什么。
3. **新增**（`scripts/taimaninsquad/`）：
   - `export_backgrounds.py`：`python export_backgrounds.py`；`--list` 只列出每张图来自 catalog 的哪个地址，
     `--all` 另把背景相关文件夹里的全部 523 张导到 `_backgrounds\全部\<类别>\`，`--force` 重写；
   - `dance_video.py --backdrop <图片路径 或 背景图名字里的一段>`：给舞蹈视频换背景（`--backdrop-fov / -turn / -tilt`
     是全景图的取景，`--shadow` 是地面影子的深浅）；
   - 示例：`E:\game_export\TaimaninSquad\Asagi\video\1_asagi\1_asagi_爆了2026.1.18_bg-剧情_S018_B_夜店舞台.mp4`。
4. **用户如何操作**：
   - 看图：打开 `_backgrounds` 文件夹，先看 `_总览_*.jpg`；
   - 换背景：`python dance_video.py 1_asagi --vmd <动作文件夹> --backdrop 夜店舞台`（名字匹配到不止一张会列出来）；
   - 在 Blender 里自己用：平面的图当相机背景或贴在角色身后的平面上；`全景_*.png` 接到「世界」的「环境纹理」节点。
5. **实现原理与兼容性**：
   - 图片按 Addressables 目录的地址找（地址 → GUID → bundle 容器），只用 UnityPy；
   - 界面底图在游戏里是 2048×2048 的正方形拉成 16:9 显示的，导出时缩回 2048×1152；
   - 立方体贴图 → 全景：六个面依次排在图像数据里（+X −X +Y −Y +Z −Z），每个面从上往下存（和普通贴图相反，不能翻转），
     按立方体贴图的标准规则逐像素取样，经度照 Unity 的全景天空盒；
   - 换背景：图片贴在一块挂在相机上、正好铺满画面的平面上（保持比例，多出来的裁掉）；全景图先取一个 70° 的视角再贴
     （相机是 70 mm 长焦，直接当世界背景只看得到 330 px 高的一条，放大后是马赛克）；地面改成透明、只在影子处压暗背景；
     模型的打光不变；
   - 只加了选项和新脚本，已有的输出不变；图片是游戏素材，只放在导出目录，不进仓库。
6. **验证**：
   - 128 张都在缩略图总览上逐张看过，名字和内容对得上（先是 1013 张候选的缩略图，再是入选的 8 张总览）；
   - 全景：两种面朝向各拼了一遍对比，错的那种在面的交界处有一圈扇贝形接缝，对的连续；
   - `--all` 在一个空的导出根目录里跑通（128 + 523 张）；
   - 换背景：海滩、DSO 总部大厅（平面图）和霓虹都市、云海（全景）各渲了检查帧，夜店舞台渲了整段视频；
   - 离线测试 41 项通过（全景拼接：六个面各一个颜色时方向正确；每个面涂成方向的函数时拼出来没有接缝）。

## 2026-10-02 — 新插件「爆衣 Clothes Burst」：选中衣服或衣服的一部分，一键在指定的帧炸开；推力按重力的倍数，先标定了 Blender 的力场

1. **起因**：用户看完爆衣调研：「做成一个blender3.6能使用的插件吧，选中指定的部分衣服，可以爆开的，有默认设置，设置也可调」，又补了一句「blender插件」。
2. **新增**：`scripts/blender_addons/clothes_burst/`（侧栏「爆衣」）。用法见它的 README，原理和测试见 `docs/clothes-burst-guide.md`。
   - **两种选法**：
     - 物体模式：选中的衣服整件爆开；
     - 编辑模式：只爆开选中的面，其余留在身上，范围存成面属性 `cb_region`；
   - **默认**：第 30 帧炸开、3 帧内全部松开、推力 1 倍重力推 10 帧（水平往外）、裂缝贯穿 10 + 不贯穿 10；
     设置都在面板上，有恢复默认；
   - **复用布料撕裂插件的底层**（`cloth_tear.core`）：两个布料、拆缝 / 松开 / 合缝、裂缝、切开套圈、跟随身体、碰撞、地面、清理；
   - **爆衣自己加的**：
     - 只在范围里生成随机裂缝（临时物体上生成再按原顶点号抄回）；
     - 范围边界设成裂缝，范围外的顶点放进保留组 `CB_Keep`；
     - 推力按「重力的倍数」给，每件衣服按自己的面积和顶点数换算，用布料的力场权重补齐；
     - 每次「一键爆衣」一组推力场，不同的衣服可以在不同的帧爆开；
     - 推力场用 Child Of 约束跟着身体的骨骼走（裙摆跟「下半身」，整件跟「腰」）；
   - **其他按钮**：显示范围 / 改成整件、撤掉选中衣服的爆衣、全部清理（连布料撕裂加的一起清）。
3. **力场标定**（`calib.py`，用单独一块布、六种网格 / 质量 / 帧率 / 形状，误差 < 0.1%）：
   > 力场的加速度 ÷ 重力 = 强度 × 0.02 × 面积 ÷（顶点质量 × 顶点数 × 帧率 × |重力| × 0.001）
   - 布料里的重力乘 0.001（`cloth_calc_force`），力场还要除以帧率；
   - 第一版只按「面积 × 0.02」换算，推力大了 33 倍；
   - 前一条（爆衣调研）里的数字已按这个改过：默认推力 25 对 Fiona 的裙子是重力的 8.7% / 3.7%，不是 0.26% / 0.11%。
     结论没变：25 太小，和不加推力一样。
4. **用户如何操作**：重开 Blender 3.6 →（3D 视图按 N）侧栏「爆衣」→ 选中衣服（或 Tab 选面）→「一键爆衣」→「烘焙」。
   一步步的教程（用户问「如何使用教我一下」）：`docs/clothes-burst-tutorial.md`。
   演示视频：`D:\cloth_tear_demo\clothes_burst_demo.mp4`，四格分别是整件、只爆裙摆、只爆上身、Tifa 整套。
5. **验证**（Blender 3.6.15 后台，用户的场景只读打开）：
   - **定默认值**：Fiona 整件，扫了 1 / 2 / 3 倍重力、推 6 / 10 帧、两种方向。1 倍重力推 10 帧时碎片飞出约一个身高（22.4），第 60 帧全部落地；
   - **只爆一部分**：只爆裙摆，上身留着；只爆上身和肩带，裙摆留着；
   - **Tifa 12 件**：推力权重自动从 0.003 分到 1，细线条也飞出去，第 60 帧全部落地；
   - **按钮测试** `test_burst_ui.py` 49 项全部通过，全部清理后场景和开始时完全一样；
   - **安装**：目录联接 + 启用后，重开检查是启用的。

---

## 2026-10-02 — Vindictus：PCF_005 出高清 PMX（原尺寸贴图 × AO、睫毛修好），`export_pmx.py` 能转服装的 UE 骨架

1. **起因**：用户：「E:\game_export\Vindictus\Fiona\blend\PCF_005 这个导出高清版的pmx」。
2. **查到的**：
   - E 盘的 `PCF_005.blend` 是 09-13 建的，睫毛是白的（09-26 修的规则之后没重建过）。用现在的 `build_blend.py` 重建后睫毛是黑的；
     09-19 加的 `Basecolor Saturation / Brightness` 规则这次也用上了：PCF_005 的材质实例写着饱和度 0.6，头冠从金色变成浅金。
   - 现有 XPS 的颜色贴图烘成 2048，原图是 4096。PMX 只能带一张颜色贴图。
   - `export_pmx.py` 只按 Fiona_BaseBody 的 Biped 身体写过。服装是 UE5 的身体骨架：
     - 自动识别把 pelvis 当成 センター，转换时把胯部的蒙皮权重清掉了（3235 个顶点，权重和 1207），胯部不跟 下半身 动；
     - 胸部是 `breast_physics_*` 一串，不是 `Bip001_*_bust_*`；
     - 裙子的 14 条链被当成 14 件互不相连的布，脚趾被当成飘带；
     - 小腿的扭转骨 `calf_twist_01` 在小腿下三分之一处，Convert to MMD 5 把它的权重并进离它最近的 足首D，
       跳舞时脚一踮，小腿就从中间折断（舞蹈预览里看出来的）。
   - 第一版 PMX 还有三个毛病，都出在 Blender2XPS / Cycles 烘焙这一步，E 盘现有的 XPS 也有：
     - **腿看不见**：`MI_PCF_Lower01` 同时用在脚和连衣裙两个网格上，按网格分别烘、按材质名存，后烘的盖掉先烘的。
       腿的贴图只剩 4.7% 的像素，E 盘那个 XPS 是 5.1%。
     - **裙子发灰透底**：服装是 Masked 材质，布料的遮罩值是 0.4–0.6，进了 PMX 就成了半透明。
       另外 Cycles 的图像节点在 Alpha 输出没接进着色器时给出的是乘过 alpha 的颜色，烘焙只取颜色，裙子布料从 0.87 烘成了 0.49。
     - **脸和手没烘**：色相 / 饱和度节点和接近白色的色调被当成轻微调整，直接用了原图，脸、手、身体三处肤色对不上。
3. **修改**：
   - `scripts/vindictus/export_pmx.py`：
     - 新增 `--blend`：直接从 `.blend` 出。
       - 所有材质按自己贴图的尺寸烘（服装 4096，上限 `--max-texture`），乘 ARM 贴图的 AO（`--ao`，默认 1）；
       - 共用的材质按网格拆成几份再烘；Masked 的 alpha 按材质阈值烘成 0 / 1，不透明材质 alpha 全 1；
       - 带 alpha 的贴图按 Channel Packed 读（RGB 和 alpha 互不影响）；
       - 中间 XPS 用完删掉（`--keep-xps` 保留），转换后的 `.blend` 改指向 PMX 旁边的贴图。
     - 两套骨架规则（`RIGS`，按有没有 `Bip001_Pelvis` 自动选）。UE 身体：下半身 = pelvis；胸部的动态球放在 `breast_physics_02`，
       它下面的软组织骨一起摆（按顶点合计，中心就是 1.0，权重不用放大）；`breast_*` 和脚趾不当布料；
       转换前把小腿扭转骨的权重并进小腿（`merge_into_parent`，每侧 540），转换后归 ひざD。
     - 裙子根骨改挂 下半身（游戏挂在 上半身2，弯腰时整条裙子会跟着翻）；同一锚点的裙子链合成一圈
       （PCF_005：14 条链，54 个刚体，54 个横向关节）。
     - Fiona_BaseBody 走 `--xps`，规则和以前一样。
   - `scripts/vindictus/checks/physics_standing.py`：也统计 `breast_*` 和裙子骨。
   - `scripts/archive/games.py`：Vindictus 归档认 `D:\vindictus_exports\pmx\<id>\`。
   - 文档：`scripts/vindictus/README.md`「导出 PMX」，`docs/vindictus-fiona-pmx-approaches.md` 的 10-02 进展。
4. **用户操作**：
   - 模型：`E:\game_export\Vindictus\Fiona\pmx\PCF_005\PCF_005.pmx`，贴图在旁边的 `textures\`。
     同目录还有 `preview.png`、表情总览 `PCF_005_expressions.jpg`、舞蹈预览 `PCF_005_dance.mp4` 和转换后的 `PCF_005_converted.blend`。
   - 别的服装：先 `export_model.ps1 <id> -Force` 重建 `.blend`，再 `export_pmx.py --blend ...`，命令见 README。
5. **原理**：PMX 材质只有一张颜色贴图，法线、粗糙度、AO 都没有入口，所以颜色 = 漫反射 × 色调 × AO，和 ROE 的高清 PMX 一样。
   材质参数沿用 Convert to MMD 5 的默认值，也和 ROE 的 PMX 相同。
6. **验证**：
   - 导出 880 秒（同时有别的窗口在批量渲染）。PMX 8.6 MB，1600 根骨，26 个表情（DNA 拟合 620 根骨，平均误差 0.38 mm），386 个刚体、419 个关节，付与顺序 0 处违规；
   - 烘出的颜色按 漫反射 × 饱和度 × 色调 × AO 逐像素核对：头冠误差 0.003，裙子 0.001。预乘的问题单独做了对照：
     同一张图只接颜色烘，普通模式 0.527，Channel Packed 0.870，和原图一致；
   - MMD 观感渲染：裙子白、腿完整（第一版无腿、第二版裙子灰，对比图在临时目录）；
   - 站立 150 帧（MMD 单位）：头发发梢最多 5.2 cm，胸部偏 0.7–0.8°，裙摆下垂中位 4.7 cm、最多 11.5 cm，没有炸开的骨；
   - 26 个表情逐个渲染核对；
   - 转换前后按骨骼对比权重合计：除了小腿扭转骨，没有别的权重被并到别处；
   - 舞蹈预览（芙宁娜版「来杯好茶摇一摇」，600 帧，MMD 物理）：修改前第 250、455 帧小腿从下三分之一处折断，修改后两帧都是直的，
     第 455 帧正面、侧面特写也没有折痕；
   - 归档：`archive_exports.py vindictus --only PCF_005`，21 个文件 0.15 GB，E 盘的 PMX 和 D 盘的 md5 一致，`.blend` 自检 1/1 通过（只引用自己目录里的贴图）；
   - 还没在 MMD 本体里打开过。
7. **没动的**：E 盘 PCF_005 的 blend / XPS 这一步还没换，还是 09-13 的版本：白睫毛，XPS 的腿贴图缺失、裙子颜色被 alpha 压暗。
   用户定了换成新版，和其他服装的高清 PMX 一起重出。

## 2026-10-02 — 爆衣效果调研（开源 / 免费的做法）；布料撕裂：推力场在默认强度下几乎不起作用（文档更正）

1. **起因**：用户要「调研下开源的爆衣效果都有哪些」。
2. **调研**：中文汇总在 `docs/clothes-burst-survey.md`；逐条带链接和可信度标记的英文笔记在 `research_notes/爆衣效果调研/`，共 A–D 四份。
   - **分类**：撕裂的拓扑处理只有两种（预切 + 约束断开 / 运行时分裂顶点），触发也只有两种（受力阈值 / 时间）。
     我们是「预切 + 按时间」，和 Maya、Houdini、3ds Max、Marvelous Designer、VaM 的 ClothingRipper 插件同一路；
   - **Blender 5.2 LTS**（2026-07-14）：几何节点布料 Cloth Dynamics 自带撕裂，按拉伸阈值断开，有 All / Custom 边组 / Voronoi 三种模式；
     还是实验功能，3.6 没有；
   - **游戏 / MMD**：「爆衣」几乎都不是物理撕裂，靠的是换阶段模型、贴图破损层、着色器阈值（HS2 的 `breakRate` → `_AlphaEx`）、
     PMX 材质 / 顶点表情、わたり 的分解 MME；
   - **实时引擎**：基本都放弃了撕裂（PhysX 3 / 5、Unity 5、Magica Cloth）。Obi 作者给角色衣服的建议，就是我们的做法；
   - **值得借鉴的**：按性价比排了 6 条，见第 9 节。
3. **顺带查出插件的问题：推力场在默认强度下几乎不起作用。**
   - **原因**：Blender 3.6 的 `SIM_mass_spring_force_face_extern` 把力场对布料的力按「面积 × 0.02」分给顶点，还要除以帧率；布料里的重力是 9.81 × 0.001（`calib.py` 标定，误差 < 0.1%）。
     Fiona 两件裙子在强度 25 下只有重力的 8.7% 和 3.7%；Tifa 12 件最多 12.6%，细线条几乎为 0；
   - **实测**：不加推力和默认 25 几乎一样，第 90 帧都是 52% 还在身上；推力 2500 时碎片飞出 43.5；
   - **文档更正**：1.1 / 1.2 文档里归功于推力的说法都已更正。`cloth-tear-guide.md` 新增第 9 节，第 3、6、7 节、插件 README、
     Fiona 示例文档的对应位置也加了更正。1.2 的切开套圈、饰品不加碰撞两条结论不变；
   - **代码还没改**：打算把推力改成重力的倍数、按每件衣服自动补偿，再加爆衣预设，等用户决定。
4. **用户如何操作**：现有的 1.3 就能爆衣，写在插件 README 的「爆衣」一节：
   - 裂缝 10 + 10，开始帧 30、结束帧 33；
   - 推力强度直接输入 500 →「加推力场」→ 烘焙；
   - 对比视频：`D:\cloth_tear_demo\fiona_push_and_burst.mp4`。
5. **验证**：
   - 后台 Blender 3.6.15，用户的 `Fiona 18 1002.blend` 只读打开，跑了 11 组参数，逐帧统计离地比例和碎片最远距离：
     - 不加推力 / 25 / 2500；
     - 快速松开 + 60 / 150 / 点力场 150；
     - 爆衣 500 / 1000 / 1000 只推 5 帧 / 3000 / 10000；
   - `area_check.py` 算了 Fiona 2 件、Tifa 12 件衣服的推力加速度；
   - 已核对 Blender 源码、5.2 发布页和手册。

---

## 2026-10-02 — Taimanin Squad：胸部物理改成平移弹簧（乳摇），预览按 MMD 的方式跑物理

1. **起因**：用户看了 `1_asagi` 的舞蹈视频：「没有乳摇啊，是骨骼哪里不对么」。
2. **结论**：骨骼没有问题（`左胸` / `右胸` 有骨头、刚体、关节，每侧 377 个顶点蒙在上面，145 个权重 ≥ 0.9）。
   问题在物理的做法，量出来是三件事：
   - PMX 里的胸部关节用的是 Rise of Eros worker 的模板：绕骨头根部转动 ±10°、没有弹簧。重力把它压在下限位上
     （合成约 16°），整段舞蹈里胸部刚体相对上半身的中位速度只有 0.06 cm/帧。而游戏里胸部是 Magica Cloth 2 的
     **Bone Spring**（`clothType 10`）：骨头在原位附近**平移**、弹簧拉回、最远 5 cm、不受重力。
   - Blender 预览：mmd_tools 把每个关节建成带 0.5 阻尼的 SPRING2 约束，软弹簧被按得几乎不动（MMD 没有这一项）。
   - Blender 预览：所有刚体都在碰撞层 0，mmd_tools 只给静止时靠得近的刚体对建「互不碰撞」约束，PMX 里写着
     「和谁都不碰」的胸部刚体仍被经过胸前的手臂碰撞体撞到（右胸被撞出 5 cm）。
3. **结果**：
   - `1_asagi` 的 PMX 用新的胸部物理重导：`E:\game_export\TaimaninSquad\Asagi\pmx\1_asagi\1_asagi.pmx`；
   - 舞蹈视频重渲：`...\Asagi\video\1_asagi\1_asagi_爆了2026.1.18.mp4`，另有胸部特写 `..._chest.mp4` 和
     改前 / 改后并排的 `..._胸部物理对比.mp4`；用户看过对比后说「可以」；
   - 同一段舞蹈里胸部的行程：左右 7.4 cm、前后 4.4 cm、上下 1.9 cm，中位速度 0.37 cm/帧（改前 0.06）。
   - **其余已导出的 PMX 还没重导**（另外 139 个有胸部骨的单位仍是旧模板），见第 7 条。
4. **新增 / 修改**（`scripts/taimaninsquad/`）：
   - `tsquad_blender.py`：`BUST`（全部设置的默认值）、`parse_bust`、`spring_bust`（把胸部关节改成平移弹簧）、
     `mmd_like_joints`、`isolate_loners`；
   - `export_pmx_blender.py`：导出时自动把 worker 建的胸部关节改成平移弹簧；`--bust 名=值,...`，`--bust style=swing`
     保留原来的转动模板；`export_model.py --bust ...` 透传；
   - `render_dance_blender.py` / `dance_video.py`：`--physics mmd|blender`（默认 mmd）、`--view chest[:角度]`
     （跟着上半身走的胸部特写）、`--bust ...`（只在这段视频里试别的参数，PMX 不变）、`--out-dir`；报告里多了
     `bust_motion`（胸部行程和每帧速度）；
   - `scripts/stellarblade/preview_pmx_blender.py`（共用文件，只加不改）：`--physics mmd`，默认仍是 `blender`；
     Taimanin 的 PMX 检查图改用它。
5. **用户如何操作**：
   - 试参数（约 2 分钟，不动 PMX）：`python dance_video.py 1_asagi --vmd <动作文件夹> --view chest --bust bounce_hz=3,ratio=0.15`；
   - 写进 PMX：`python export_model.py 1_asagi --pmx --reconvert --bust bounce_hz=3,ratio=0.15`；
   - 设置一览（`sway_hz` / `depth_hz` / `bounce_hz` 频率越小越软，`*_cm` 行程，`ratio` 阻尼比）在
     `scripts/taimaninsquad/README.md` 的「胸部物理（乳摇）是怎么做的」。
6. **实现原理与兼容性**：
   - 关节移到刚体中心（没有力臂，重力只拉不拧），转动锁死，三个平移轴各带弹簧 `k = m(2πf)²`：左右 2.2 Hz、
     前后 2.6 Hz、上下 3.6 Hz。MMD 关不掉重力，弹簧对弹跳让多少、对重力就让多少，静止下垂 = g / (2πf)²
     （3.6 Hz 垂 1.5 cm，2.2 Hz 会垂 4.1 cm），所以上下方向只能硬；
   - 阻尼用刚体的移動減衰：Bullet 是每秒 `v ×= (1 − d)`，要阻尼比 0.25 就得 d = 1 − e^(−2ζω) = 0.999
     （常见的 0.5 只相当于 ζ = 0.025）；
   - 「按 MMD 的方式跑」= SPRING1 + 阻尼 0（Blender 把 SPRING1 的阻尼取反后交给 Bullet）、回転ばね乘缩放平方、
     重力 98 × 0.08（`scripts/mmd_physics` 的标定结果），再加上 mask 全屏蔽的刚体各占一个碰撞层；
   - Rise of Eros 的 worker 和 `scripts/mmd_physics` 的文件都没有改；别的游戏的 PMX 导出和预览不受影响。
7. **待办**（用户说先记录、compact 之后再做）：
   - 其余单位的 PMX 重导：`python export_model.py --female --pmx --reconvert --jobs 6`（约半小时）。先要定一件事：
     游戏里每个角色的胸部设置不同（138 个单位普查：`springPower` 0.01–0.2，`limitDistance` 0.2–15 cm、多数
     5 / 4 / 10 / 1 cm，`damping` 0.06–0.9，`blendWeight` 11 个是 0.3），现在的默认值是照 Asagi 调的 ——
     是全部用同一套，还是按各自的游戏参数缩放；
   - 用户要的「游戏里的好看背景，放到一个文件夹」还没开始。
8. **验证**：
   - 改前 / 改后各渲了一段胸部特写（同一个相机、同样按 MMD 的方式跑物理），做了时间切片图：改前胸部边缘是直线，
     改后是约 2 Hz 的波浪；
   - 导出的 PMX 用 mmd_tools 的读取器读回核对：关节在刚体中心，移動制限 ±0.625 / ±0.5 / ±0.5，ばね（移動）
     191 / 512 / 267，回転制限 0，刚体 移動減衰 0.999；重新导入后量到的运动和调参时一致；
   - 全身视频抽 10 帧看过：头发等其它物理在新的模拟方式下正常，动态刚体离胯部最远 0.56 米；
   - PMX 静止下落测试：最大漂移 1.5 cm（就是胸部的重力下垂），没有超过 3 cm 的链；撕裂 0、付与顺序违规 0；
   - 离线单元测试 28 项通过；画廊页 2008 个链接 0 个失效；
   - 没有在 MMD 本体里验证过。

## 2026-10-02 — Rise of Eros：睫毛 / 眉毛按游戏的画法，虹膜补上游戏的染色（m01 裸模已重出）

1. **起因**：用户：「pc_m01_nk 的睫毛似乎不对」。
2. **查到的**：
   - 数据没错：m01 的睫毛贴图和游戏包里的逐像素相同；睫毛片就是游戏头部网格的眉毛子网格，UV 对得上。
     除 a 以外 10 个家族的睫毛是同一种画法，m01 和 g01、d01 长得一样。
   - 差在着色：插件把睫毛颜色压到 0.55、alpha 乘 1.5。m 家族的睫毛贴图本来就是深棕，结果是一排黑刺。
     游戏的眉毛着色器不加深，颜色乘两次 alpha（预乘 + `SrcAlpha` 混合），笔触边缘发暗，眉毛更浓、睫毛是棕色。
   - 顺带查到眼睛颜色不对：游戏把虹膜乘材质的 `_IrisColor`，55 个眼睛材质里 31 个有染色，我们一直没乘。
     m01 的虹膜贴图是浅蓝，游戏里是深紫（抽卡视频里 Miyahi 就是紫红色的眼睛）；c 偏红，j 偏粉，g 偏暖黄，
     e05、h04、m03、a07、k07 也都有明显色调。
3. **修改**（`scripts/riseoferos/hq_materials_blender.py`，导出流程里的游戏材质一步）：
   - 插件的 `lash` / `brow` 槽：按游戏材质把贴图算成 颜色 × `_BaseColor` × 0.96 × alpha，
     存成 `<缓存>\export\<游戏材质>__stroke.png`。普通 alpha 混合画这张图，正好是游戏的 颜色 × alpha² + 脸 × (1 − alpha)。
     材质去掉加深和 alpha 增益，高光 0。c 家族的混合方式不同（`SrcBlend = One`），只乘一次 alpha。
   - 插件的 `eye` 槽：找到对应的游戏眼睛材质，虹膜乘 `_IrisColor`，存成 `<游戏材质>__iris.png`。
   - .blend、PMX、XPS 用的都是这两张图。PMX / XPS 的眼睛是从染过色的虹膜烘出来的。
   - 原贴图留在 .blend 里，再跑一次还是从原图算，不会叠乘。
4. **用户操作**：已经重出并归档了 `pc_m01_nk_bs`（blend / PMX + 胸部 B 版 / XPS），在 `E:\game_export\RiseOfEros\Amano\`。
   其他模型要换新，得用 `python scripts\riseoferos\export_hq.py <模型>` 重出；整批重导还没做，等用户决定。
5. **原理**：游戏着色器的写法取自格斗游戏工程里从编译后代码读出来的 `RoeEyebrow.shader` / `RoeEye.shader`。
   详见 `docs/roe-hq-materials.md` §3「眉毛 / 睫毛和虹膜照游戏的着色器」。
6. **验证**：
   - m01 裸模重出：撕裂 0，表情 58，胸部 B 版正常；
   - PMX 两版的睫毛 / 眉毛都引用 `pc_m_nk_eyebrow__stroke.png`，烘出的虹膜取样 (71, 42, 87)；
   - XPS 读回，睫毛 / 眉毛用的也是新贴图；
   - 归档自检 3/3，画廊 1044 个链接都在；
   - 和游戏抽卡视频按同样像素大小对比：睫毛不再发黑，眉毛有发丝，眼睛是紫色。还差角膜缘颜色和瞳孔大小，没做。

## 2026-10-02 — 布料撕裂 1.3：布料 1 只当模板（缓存减半），「快速预览」步数减半，地面按身高放大

1. **起因**：用户：「把省一半烘焙时间那个也做了吧」。指的是我在 Tifa 之后提的：撕衣服时布料 1 每个点都固定，
   输出就等于输入，可以关掉不算。做完实测，缓存确实减半，时间却只省 10%（原来说省一半是估错了），
   于是又量了时间到底花在哪，并顺带查出地面太小的问题。
2. **新增 / 修改**（`scripts/blender_addons/cloth_tear`，1.3.0）：
   - 「生成 / 更新撕裂」：布料 1 的固定组是 `CT_Follow` 且每个点都是 1 时，关掉它的视图 / 渲染开关，只当布料 2 的模板，
     面板上写明；固定组改过就重新打开，「移除撕裂设置」「全部清理」也打开；平面工作流照常计算；
   - 「5. 烘焙」新开关「快速预览」：布料 2 的质量步数从速度 × 5 降到 × 2.5，烘焙快将近一倍，定稿前关掉；
   - 「衣服跟随身体」加的地面：边长 = 4 倍身高（原来固定 20），放在角色正下方，单面碰撞，碰撞厚度按尺寸放大。
3. **用户操作**：重开 Blender（加载 1.3）。已经撕过的场景：再点一次「衣服跟随身体」和「生成 / 更新撕裂」
   （裂缝不用重做），再清除烘焙、烘焙。想先快速看效果：按下「快速预览」再烘，定稿前关掉重烘。
4. **原理**：
   - 固定的顶点每一步都被放回输入的位置，全部固定的布料 1 就是一个原样输出，关掉它，布料 2 的输入也还是骨架动画；
   - 时间八成在布料 2：质量步数和身体碰撞；
   - 步数少了碎片滑过手指时容易被钩住，所以默认不降，只做成开关。
   - 详见 `docs/cloth-tear-guide.md` 第 8 节。
5. **验证**（Blender 3.6.15，后台；用户的文件只读打开，或用存在临时目录的副本）：
   - 布料 1 关 / 开，150 帧逐帧逐顶点比对：
     - Fiona、Tifa 结果完全一样（最大差 0）；
     - 布料 1 的缓存变成 0；
     - 时间 Fiona 81 → 73 秒，Tifa 281 → 254 秒。
   - 时间分解（Fiona，69 秒）：
     - 去掉布料 2 只剩 14.5 秒；
     - 布料 2 不碰撞是 44 秒；
     - 步数 5 是 35 秒；
     - 头发刚体几乎不占时间。
   - 步数 18 / 9 / 6（第 150 帧）：
     - Fiona：98 / 52 / 42 秒，都全部落地；
     - Tifa：265 / 169 / 119 秒，步数 9 有一条手套挂在左手上，步数 6 两只手都挂着。
   - 地面：
     - 1.2 的 20 × 20 地面上，Tifa 有碎片从边上掉下去，用户存下的那份第 150 帧有 1378 个顶点（约 2%）在地面以下；
     - 新地面在两个模型、三种步数下都没有。
   - 按钮测试 49 项全部通过（布料 1 开关的各种情况、快速预览开 / 关、全部清理还原）；
     窗帘和一键示例不受影响；1.1 场景全部清理后仍和没用过插件的场景一致。

## 2026-10-02 — Taimanin Squad：给导出的 PMX 套 MMD 动作渲视频（`dance_video.py`）

1. **起因**：用户：「1_asagi 导入 blender，用这个动作做个视频我看看」，动作是
   `E:\Downloads\mmd\爆了2026.1.18by小王动画`（一个 `.vmd`，400 帧，加一个同名 WAV）。
2. **结果**：
   - `E:\game_export\TaimaninSquad\Asagi\video\1_asagi\1_asagi_爆了2026.1.18.mp4`：竖屏 1080×1920、30 fps、
     400 帧（13.3 秒）、H.264 + AAC，配乐从动作第 0 帧开始；
   - 同一文件夹的 `1_asagi_爆了2026.1.18.blend`：模型、动作、烘好的物理、贴图和配乐都打包在里面，用 Blender 3.6
     打开按空格就能播，换角度、重渲都在这里改；
   - 画廊卡片多了「视频」一行。
3. **新增**（`scripts/taimaninsquad/`）：
   - `dance_video.py`：`python dance_video.py <id> --vmd <.vmd 或装着它的文件夹>`。给文件夹时自动取里面的动作和配乐
     （相机 / 表情用的 `.vmd` 会跳过）；`--bgm` / `--no-bgm` / `--name` / `--size` / `--frames` / `--stills N`（只渲检查帧）/
     `--jobs N`（几个单位同时渲）/ `--force`；
   - `render_dance_blender.py`：Blender 一侧的 worker；
   - `html/make_gallery.py`：卡片列出 `<角色>\video\<id>\*.mp4`，操作说明里加了这条命令；
   - 离线测试 25 → 28 项（动作 / 配乐的挑选、文件名、输出位置）。
4. **用户如何操作**：
   - `python dance_video.py 1_asagi --vmd "E:\Downloads\mmd\<动作文件夹>"`，这个单位要先有 PMX
     （`python export_model.py <id> --pmx`）；
   - 先看几帧再决定：加 `--stills 6 --no-video`（不到 1 分钟）；
   - 视频在 `E:\game_export\TaimaninSquad\<角色>\video\<id>\`；想自己在 Blender 里看，打开同名 `.blend`。
5. **实现原理与兼容性**：
   - PMX 用 mmd_tools 带物理读回 → `Model.build()`（否则骨头不读刚体）→ 绑定表情滑块 → mmd_tools 的「边缘预览」
     做描边 → 导入 VMD 时留 30 帧引子（不渲进视频，只让物理从静止姿势平稳进入第一帧）→ **先烘焙刚体模拟再渲**；
   - 灯光沿用 PMX 检查图的「MMD 观感」（白色环境光 + 一盏弱主光 + Standard），所以颜色和 `preview.png` 一致；
     地面是一块只显示影子的平面（漫反射 → Shader to RGB，受光处输出背景色）；
   - 相机固定，取景范围是烘完物理后在整段动作上量出来的包围盒，手举到最高也不出画；
   - 动作文件夹只读，不往 `E:\Downloads` 写任何东西；Rise of Eros 的 `render_pmx_dance.py` 没有改
     （它的灯光是给写实材质配的，会把卡通贴图冲淡，所以这里另写）；
   - 限制：不读相机 VMD；动作是给别的模型做的，体型差得多时手会穿模；Blender 里的物理比 MMD 本体硬一些；
     4 个非人形单位的 PMX 没有标准 MMD 骨架，套不了。
6. **验证**：
   - 先渲 6 张检查帧看过（描边、表情、手指、头发物理、地面影子），再渲全片：400 帧用时 102 秒；
   - `ffprobe`：视频流 h264 1080×1920 yuv420p 30 fps 400 帧，音频流 aac 48 kHz 双声道 13.35 秒，平均音量 −9.6 dB；
   - 从成片每 40 帧抽一帧共 10 帧、另放大 6 帧逐张看过：没有物理爆炸，没有肢体撕裂；动态刚体离胯部最远 0.52 米；
   - 存下的 `.blend` 用无界面 Blender 重新打开核对：帧范围 31–430，物理缓存已烘焙（1–430），15 张贴图和配乐全部
     打包，渲染输出指向同一个 mp4；
   - 画廊页 2006 个 `file://` 链接 0 个失效；离线单元测试 28 项通过；
   - 没有在 MMD 本体里跑过这段动作。

## 2026-10-02 — Taimanin Squad：补上放在「武器栏」里的手臂和腿（Natsume 少一只胳膊），12 个单位重导

1. **起因**：用户：「20_natsume 少了一只胳膊」。核对后三种格式都少左臂（肩头一个断口）。上一条记录里写的
   「逐张看过全部检查图」没有发现它。
2. **原因**：单位 prefab 不一定是完整的角色。游戏把「武器」做成另一个包（动作包）里的独立 prefab
   `<n>_<Name>/Weapon/Prefab/prf_weapon_<n>_<档>_<槽>.prefab`，运行时由根节点的 `AttachObject` 组件挂到骨架上
   （`kBoneName` = 挂到哪个节点，`kInitTrans` = 挂上后清零自己的变换）。而武器栏里放的不只是刀枪 —— Natsume 的整条
   左臂就是一件「武器」。此前脚本只读单位 prefab。
3. **结果**：
   - 普查了全部 142 个带武器 prefab 的单位（不算低模 572 个 prefab）。其中 **13 个单位的 21 个 prefab 是身体的
     一部分**（蒙皮网格，每根蒙皮骨都叫 `Ref_<角色骨名>`，是角色骨头的替身）：`20_natsume` 整条左臂、`82_tsuru`
     右前臂（一支枪）、`71_snakelady` 双臂、`47_saika` / `282_saika` 双腿、`6_amane` / `110_denji` 一只手、
     `17_yuzuriha` / `87_torajiro` / `129_crackle` 双手、`102_yeager` 双前臂和爪、`51_mari` 臂甲、`44_koro` 背带和刀鞘。
   - 这些现在**默认就带上**，皮直接蒙到角色自己的骨头上，在 `.blend` / XPS / PMX 里和身体别的部分一样跟着骨架动。
   - 13 个里已导出的 12 个（都在女性名单里）三种格式全部重导；`110_denji` 没导出过，刷新了预览图。画廊已重新生成。
   - **更正**：README 之前把 `71_snakelady`「没有手臂」、`282_saika`「只有大腿以上的半身」写成「游戏数据本身如此」，
     是错的 —— 它们的肢体同样在武器 prefab 里。
4. **新增**（`scripts/taimaninsquad/`）：
   - `tsquad_common.py`：`weapon_prefabs()` / `pick_weapons()`，每个模型多一项 `weapons`（它的武器 prefab，按槽和档）；
   - `tsquad_scene.py`：`Scene.add_weapons()` / `attach_prefab()` 按 `AttachObject` 把武器 prefab 挂到骨架上；
     `Ref_<骨名>` 节点不另建骨头，直接当作角色的那根骨头；`load_unit()` 供导出和检查共用；
   - `export_model.py`：`--weapons`（连真正的武器一起带）、`--weapon-grade 0|1|2`（武器的升级外观）、
     `--no-weapon-prefabs`（只要单位 prefab）；
   - `rig_lint.py`：新增「肢体上没有皮」的检查（`NO SKIN on: L Forearm, L Hand`）和 `--weapons none|limbs|all`；
   - 画廊：卡片多了「武器」一行（带上了哪个 prefab、还有几个默认不带），操作说明里加了武器的命令和解释；
   - 离线测试 20 → 25 项。
5. **用户如何操作**：
   - 平时不用做什么：`python export_model.py <id> --xps --pmx` 导出来就是完整的身体；
   - 想连武器一起：加 `--weapons`（例 `python export_model.py 212_dullahan --xps --pmx --weapons --force`，肩甲和膝甲就有了）；
     武器的升级外观加 `--weapon-grade 1` 或 `2`；
   - 想自己确认没有缺胳膊少腿的：`python rig_lint.py`（约 5 分钟）。
6. **实现原理与兼容性**：
   - `Ref_` 是替身的依据在动画里：Animator 的绑定存的是节点路径的 CRC32，把候选路径算出来去对，Natsume 的片段里
     `…/Bip001 L Clavicle/Bip001 L UpperArm` 和 `…/Bip001 L Clavicle/prf_weapon_20_0_L/Ref_Bip001 L UpperArm`
     两条路径都有曲线；prefab 里这两套骨头也重合（13 个单位里 10 个完全重合，另 3 个差 3 mm – 20 cm，因为皮是蒙到
     角色骨头上的，不影响结果）。
   - **真正的武器默认仍然不带**（没带的单位产物不变）：`--weapons` 用的是 prefab 里的位置，握在手里的刀、腰间的
     刀鞘、头饰、肩甲大多是对的，但靠动画摆位的不对（`59_sayaneo` 的爪链横着伸向一侧、`84_anje` 的触手左右伸出
     4 米），挂点停在原点的（第 0 档 68 个 prefab）照旧进 `.blend` 的隐藏集合、不进 XPS / PMX。要全部摆对得解码
     待机动画的曲线，没做。
   - 没带武器 prefab 的单位，重新导出的结果和之前相同；`exports.json` 多了 `weapon_prefabs` 一项。
7. **验证**：
   - 13 个单位逐个做了「修复前 / 修复后 / 游戏头像」对照图；重导的 12 个单位逐个看了 `.blend` 预览、XPS 读回
     （摆姿势）、PMX 静止、PMX 舞蹈四张图，并放大看了 4 个单位舞蹈里新肢体和身体的接缝，没有裂开；
   - PMX 报告：12 个单位撕裂 0、付与顺序违规 0；
   - `rig_lint.py --weapons none`（只看单位 prefab）在 252 个单位里报出 18 个有肢体没有皮：上面 13 个里的 11 个
     （Mari、Koro 缺的不是肢体）加 7 个怪物；默认再跑，那 11 个全部消失，剩 8 个 —— 7 个本来就没有那一段的怪物
     （没有腿的法师、双头犬、岩石巨人 ……）和 Tsuru（右前臂是枪，没有手指），都看过预览图；
   - `--weapons`：35 个单位渲了预览逐个看过，`212_dullahan`、`1_asagi` 和 `20_natsume --weapon-grade 1` 在临时目录里
     三种格式全套跑通；
   - 画廊页 2005 个 `file://` 链接 0 个失效；离线单元测试 25 项通过；
   - 仍未在 MMD / XPS 程序本体里打开过。

## 2026-10-02 — 布料撕裂 1.2：撕完整件掉下来（套圈切开、饰品不挡、水平推力），加「全部清理」

1. **起因**：用户照 Fiona 的分步演示自己练了一遍（`E:\Downloads\Fiona 18\Fiona 18 1001-1.blend`），然后说「继续 cloth_tear」。
   只读打开逐帧看：每一步都对，但撕完腰上剩一圈、胸前两片吊在脖子上、脖子一圈十几小块，第 250 帧 Dress.1 还有 35%、
   Dress.2 还有 65% 的顶点在腰以上。按块查清了原因：
   - 腰带那块是环，裂缝没把它切断；
   - 「衣服跟随身体」给项链也加了碰撞，裙带从项链底下穿过，碎片被兜住；
   - 推力从衣服中心往四面推，肩上的碎片是往上推的。
   10-01 文档里「挂脖那部分套在脖子上」的解释是错的，已改正。
2. **新增 / 修改**（`scripts/blender_addons/cloth_tear`，1.2.0）：
   - 「2. 裂缝」新开关「切开套圈」（默认开）和按钮「只切开套圈」：套成圈的布（腰带、袖子、筒裙）补最少的裂缝把圈切开；
   - 「衣服跟随身体」不给项链、耳环、臂甲这类饰品加碰撞，状态栏列出跳过了哪些；加的碰撞修改器改名 `CT 碰撞`；
   - 「加推力场」改成竖直轴的线力场：从身体中轴水平往外推，管状范围只覆盖衣服那一段高度；
   - 新的「6. 清理」→「全部清理」：删掉插件在场景里加的所有东西（撕裂修改器、布料 1、CT_ 顶点组、裂缝、碰撞、地面、推力场、
     节点组），衣服原来就有的布料还原设置；1.1 做的场景也认得。先弹窗确认，可以撤销。
3. **用户操作**：
   - 重开 Blender（或偏好设置里把「布料撕裂」关掉再打开），侧栏最下面多了「6. 清理」就是 1.2；
   - 撕衣服的步骤和数值不变；1.1 撕过的场景先点「全部清理」再重做（项链上旧的碰撞 1.2 不会自己删）。
4. **原理**：
   - 切开套圈：一块布有 k 圈边界（身体从洞里穿过去），就要 k−1 条把各圈连起来的裂缝才变成一片。复制网格，按已有裂缝拆开，
     找每块的边界圈（周长不到最大一圈 25% 的小圈不算），从一圈做多源 Dijkstra 走到最近的另一圈，路径设为裂缝，依次连完；
   - 线力场：Blender 力场「形状 = 线」的力从局部 Z 轴水平指向外，「管状」衰减让上下和径向各有最大距离；
   - 全部清理：1.2 在物体属性里记下布料 1 是加的（`ct_cloth_added`）还是原来就有（`ct_cloth_backup`，存原设置）；
     1.1 场景按「固定组是 CT_Follow 的布料」和「重叠的同骨架网格上叫 Collision 的碰撞」认。
   - 详见 `docs/cloth-tear-guide.md` 第 6 节。
5. **验证**（Blender 3.6.15，后台，用户的场景都是只读打开、没有保存）：
   - 用户的 `Fiona 18 1002.blend`（同一个场景、没用过插件）上同样的步骤和数值烘 150 帧，比较第 150 帧还不在地上的顶点：
     1.1 是 Dress.1 37%、Dress.2 65%（和用户那次一样）；1.2 是 0% / 0%，第 130 帧起全部落地。
     每项改动单独关掉各试了一遍：项链有碰撞时 30% / 74%，点力场时 15% / 13%，臂甲有碰撞时 0% / 18%；
     试过的「只往前后推」没有更好，没采用。
   - 左右对比视频 `D:\cloth_tear_demo\fiona_tear_1.1_vs_1.2.mp4`。
   - 按钮测试全部通过：
     - 饰品没加碰撞；
     - 裂缝 305 / 74 条边（用户的 300 + 腰带补的 5）；
     - 「只切开套圈」不重复加；
     - 多选身体时生成撕裂拒绝执行；
     - 线力场范围是 z 10.0–18.6（裙子 10.2–18.4）；
     - 面板和清理弹窗都能正常画出来。
   - 全部清理：
     - 1.2 场景做完全部按钮后清理，所有网格的修改器、顶点组、属性、折痕和物体、集合、节点组都回到开始时的样子；
     - 用户自己的布料能还原设置；
     - 用户 1.1 的练习文件清理后和 `1002.blend` 一致（只差练习文件里材质在用的 mmd_tools 节点组）。
   - 第二个模型：用户打开的 Tifa Gantz 18（GANTZ 战斗服，好几层）。在用户 Blender 里整套 12 件一起撕、烘焙 150 帧（约 4 分钟），
     第 150 帧整套落地、只剩靴子；只撕连体衣时，伸进手套、绑腿的那截会被兜住，所以多层衣服要一起选（guide 第 7 节）。

## 2026-10-02 — Taimanin Squad：女性体型 148 个全部导出（blend / XPS / PMX），画廊补全并写上手动操作说明

1. **起因**：用户：「把女性角色都导出来，并补全画廊，画廊里也写清楚如果手动看有哪些模型和导出的话如何操作」。
2. **结果**：
   - 148 个女性体型全部导出到 `E:\game_export\TaimaninSquad\<角色>\<blend|xps|pmx>\<id>\`，每个都有卡通着色的
     `.blend`、XPS、MMD PMX、转台视频和各格式的检查图；连同之前测试的 3 个非女性单位共 151 个，合计 4.8 GB
     （`.blend` 1.8、XPS 1.1、PMX 1.9）。
   - **女性名单是 148，不是之前写的 146**：游戏的配置表解不开，没有性别字段。按胸部骨（Magica Cloth 的 Breast 组）
     认出 140 个；又把其余 112 个单位的预览图逐个看过，补了 8 个没有胸部骨的（三个女孩 `87_torajiro`、`95_shizuku`、
     `113_nao`，女性外形的机甲 `81_library` / `b_33_library`，戴面具的女剑士 `158_paladin` / `159_paladin2`，以及设定上是
     男孩、模型是女孩外形的 `80_shikanosuke`），列在 `tsquad_common.FEMALE_BY_LOOK`。
   - 画廊页 `scripts/taimaninsquad/html/index.html`：252 个单位都有图（导出过的用预览图，没导出的用预览渲染）；
     页首新增**手动操作说明**：A 用脚本（准备、看有哪些模型、导出、产物在哪和怎么打开），B 不用脚本的手工路线
     （AssetStudio 取 FBX → Blender，实测过）。命令带复制按钮。
3. **新增**（`scripts/taimaninsquad/`）：
   - `export_model.py`：`--female`（女性体型）、`--jobs N`（N 个进程并行）、`--shard K/N`、`--reconvert`（只从现有
     `.blend` 重做 XPS / PMX）、`--repreview`（只重渲检查图）；`exports.json` 改成每导完一个就写，批量中断后把同一条
     命令再跑一遍即可续上；
   - `list_models.py --female` 用新名单，清单里 `F` = 有胸部骨、`f` = 看图补的；
   - **不是人形的单位也能出 PMX**：蛇身的 Kaliya（2 个）、人鱼 Wednesday、翅膀代替手臂的 Harbinger 对不上标准
     MMD 骨架，改走 mmd_tools 自带的转换 —— 骨头保持游戏原名，没有 IK 和物理，表情和材质照常；
   - `scripts/stellarblade/preview_pmx_blender.py` 加了可选的 `--look mmd`（默认行为不变，别的游戏不受影响）。
4. **修复**（都是批量跑起来后逐张看检查图、对照游戏头像发现的，受影响的单位已全部重做）：
   - **游戏里不画的东西被导出来了**（11 个单位）：Unity 的子网格比渲染器的材质槽多时，多出来的不画，美术用它关掉
     部件。之前这些面没有材质、在 Blender 里是白的 —— `257_shizuru` 的眼镜片成了不透明的白色（游戏里是透明的）。
     现在提取时去掉。
   - **prefab 的默认表情没读**：`125_sokushitsuki` 的角在游戏里默认是「缩小」形态（戴着斗笠），之前导出的是大角，
     穿出斗笠。现在 `.blend` 里该形态键默认值为 1，XPS / PMX 烘进静止形状。
   - **XPS 脸上一块黑**（Jinglei、Aki 等 8 个单位）：`_BaseColor` 带染色的材质之前接了「正片叠底」节点，Blender2XPS
     按网格烘贴图、却按材质名只存一份，脸和 `face_out` 共用材质时后一个网格拿到的是前一个的烘焙结果。改成直接生成
     乘好颜色的贴图副本（`tex_d_face_18_ffeded.png`）。PMX 之前没乘这个颜色（Emily 的绿色光纹、Reiko 的蓝纱），一并补上；
     纯黑剪影 `16_asuka_black` 之前出成浅灰 / 白色，现在是黑的。
   - **PMX 整体发白**：做 sphere（MatCap）图时把 8 位贴图的显示值当成线性值又编码了一次，中间调亮了 2–3 倍，黑色
     紧身衣被加成银灰色；toon 阴影色同理偏浅。按显示值重算，并把 sphere 按遮罩（`tex_m` 的 B 通道）的覆盖率调暗。
     PMX 的检查图改用接近 MMD 的打光（之前「三盏强光 + Filmic」本身就把颜色提亮近一倍）。
   - **切出来的表情露出藏着的贴片**：游戏在张嘴的表情里会把藏在嘴唇后面的嘴形贴片再往头里收（Hebiko 喊叫时收
     30 mm），按区域切「あ」时没带上这个动作，张开的嘴里露出一个小卷。现在被表情移动、移动后仍藏在皮肤后面的贴片
     跟着所在区域走。
   - **裙子被当成丝带**：三个单位的裙子骨名拼成了 `Skrit`，物理插件按名字选预设时认不出，当成了软的「丝带」。
     转换时把这个拼写也算作裙子，裙片硬了一些；但 `248_mari` 的贴身短裙扭胯时仍会穿进大腿（已知限制，见 README）。
   - 两个巨型 Boss（`b_10_monday`、`b_13_thursday`）被复用的 worker 的「骨架是否竖直」检查误判（穿着 6 米的触手裙，
     进深比身高大），之前出不了 PMX。
   - `exports.json` 里某一步后来成功了，之前记的「失败」警告不再留着。
5. **用户如何操作**：
   - 看：打开 `scripts\taimaninsquad\html\index.html`（`python list_models.py --html` 重新生成）；
   - 列：`python list_models.py --female`；
   - 导：`python export_model.py <id> --xps --pmx --turntable`，批量 `python export_model.py --female --xps --pmx --turntable --jobs 6`；
   - 完整说明在画廊页首和 `scripts/taimaninsquad/README.md`。
6. **实现原理与兼容性**：
   - 并行是「同一条命令起 N 个进程，各拿名单里每隔 N 个的那一份」，已存在的产物跳过，所以可停可续；
   - 修复都在 `scripts/taimaninsquad/` 自己的脚本里；Blender2XPS 那个「多网格共用需烘焙的材质」的问题本身没有改
     （在本游戏里绕开了），Rise of Eros 的 PMX worker 和 `mmd_cloth_physics` 插件的文件也没有改；
   - 默认表情在 PMX 里留了一个反向表情（`face_125_hornsmall_off`，拉满 = 角恢复原来的大小）；
   - 预览脚本的 `--look mmd`：环境光用强度 0.8 的白光、一盏弱主光、Standard 色彩管理，材质渲出来就是贴图本色
     （MMD 里受光的材质正是这样）。
7. **验证**：
   - 批量：6 路并行 1 小时 3 分跑完 142 个新单位，`.blend`、转台视频、XPS 0 失败；PMX 首轮 6 个失败（上面的非人形和
     两个巨型 Boss），修后全部成功；按文件时间核对，151 个单位的 XPS / PMX 都是最后一处修复之后转换的；
   - PMX 报告汇总：151 个，撕裂 0，付与顺序违规 0；标准 MMD 表情 19 个的 96 个单位，16–18 个的 40 个，没有的 13 个
     （8 个单位没有任何表情形态，5 个没有闭眼形态）；
   - 逐张看过：全部 151 个的 XPS 读回图（摆抬腿屈膝的姿势）、PMX 舞蹈图、表情总览图；拿不准的造型对照了游戏自带头像；
   - 画廊页 2005 个 `file://` 链接逐个检查，0 个失效；
   - 手工路线：AssetStudioMod v0.19.0 命令行版导出 Kirara 的 FBX，Blender 3.6 导入后 1.88 m、104 根骨、表情形态键
     齐全（材质需手接贴图）；
   - 离线单元测试 20 项通过；
   - 仍未在 MMD / XPS 程序本体里打开过。

## 2026-10-02 — Rise of Eros：服装和裸模全部出高清版 blend / PMX / XPS（h、i 除外），一条命令 `export_hq.py`；魔化部件按各自身材放

1. **起因**：用户「h和i不转，其他都转出高清,blender,pmx,xps,非高清的都删除吧，并且归档，把画廊也修好」，
   接着「agj也补xps，h i 非高清的先留着，E盘和D盘的相关的都删了，画廊里也补上，高清的转出的脚本是什么，后续可以人工转出指定的」。
2. **新增**：
   - `scripts/riseoferos/export_suit_xps_blender.py`：套装 / 裸模 `.blend` 出带游戏材质的 XPS，走主模型同一个导出
     （插件「3. 导出 XPS」）：游戏材质的槽 render group 24 / 25（颜色 × 发色、AO、凹凸、高光）；挂骨部件先 100% 蒙皮；
     材质不是不透明、贴图在自己 UV 上真有 ≥2% 面积透明的部件（头纱、透明丝袜、渔网、蕾丝）用 25，保留透明；
     导完用 XNALaraMesh 读回自检，写 `<stem>.report.json`；
   - `scripts/riseoferos/export_hq.py`：一条命令出高清版。名字写服装 `pc_b01_jeans` / `b01:jeans`、裸模 `pc_b01_nk_bs`、
     主模型 `a08`；`--formats blend,pmx,xps`（默认全出）；`--list` 看 E 盘缺什么，`--todo --skip h,i` 全部补齐；
     `--lanes N` 并行（同一角色一路）、`--budget` + `--skip-done` 分段跑；`--archive` / `--archive-only` 归档 + 画廊 + 缩略图 + 链接检查；
     日志 `D:\roe_exports\_hq_runs\<stem>\`；
   - 画廊（`html/make_gallery.py`）：套装卡片加 XPS 行；新增裸模卡片（工具栏「裸模」，有预览图的才上）；附录加 `export_hq.py` 用法。
3. **修复**（`fix_suit_slots_blender.py`，在游戏材质那一步之前跑，存进 `.blend`）：
   - **魔化部件**（耳朵、两对角、光环、臂毛、臂环、腿环、腿毛）是按 f01 的身材建的，拼装不论哪个角色都放在 f01 身上的位置：
     c01 的羊角挂在脖子两侧、光环套在脸上、臂环离手臂 6 cm。现在每件按挂它的骨头（头、上臂、前臂、大腿、小腿）
     相对 f01 的差平移，并改挂到这根骨头上（角原来挂在脸颊 / 嘴唇骨上）；10-01 只挪了耳朵；
   - **魔化身体**（e01、f01、g01 的魔化套和魔化裸模的底模）的脸、头发、魔化耳朵还挂着家族共用贴图的，换成
     `pc_<id>_fm_nk_face/_hair`：f01 魔化身体自带的角在普通脸部贴图里是灰米色，叠上游戏 AO 是黑的；魔化脸肤色更红、头发更浅；
   - **裸模六槽标记** `roe_nude_slots`：c01 d01 f01 f01_fm g01_fm k01 l01 m01 存档时没带，插件导 XPS 会把身体当成脸、
     漏掉眉毛（`export_suit_xps_blender.py` 也会补）；
   - `export_suits.py`：清单改成写入前重读合并、原子替换，几个 `export_suits.py` 同时跑不会互相覆盖；加 `--no-sheet`；
   - `export_suit_pmx_blender.py` / `fix_suit_slots_blender.py` 的入口加 `__main__` 判断，函数可以被别的脚本引用。
4. **用户如何操作**：
   ```powershell
   cd E:\code\othercode\ripper_tpose\scripts\riseoferos
   python export_hq.py --list                      # 每个模型在 E 盘的状态
   python export_hq.py pc_b01_jeans --archive      # 指定的模型出高清版并归档到 E 盘
   python export_hq.py --todo --skip h,i --lanes 4 # 以后想补 h、i：去掉 --skip
   ```
   详见 `scripts/riseoferos/README.md` §8.5。
5. **实现原理与兼容性**：
   - 套装的 blend = `export_suits.py --force` 重拼 + 修槽 + 游戏材质 + 预览；裸模的 blend = 修槽 + 游戏材质重建（`--rebuild`）。
     `--keep-blend` 不重拼、裸模不重建，只补修槽；
   - XPS / PMX 都从游戏材质版 `.blend` 出：PMX 用烘好的 `roe_hq_pmx` 颜色贴图，XPS 用 `roe_hq_xps` 的四张图；
   - 并行时同一角色的模型在同一路：它们共用 `_hq_materials\<id>.json`；
   - 魔化部件只平移不旋转，各角色骨头朝向差别很小；f01 自己的平移量是 0；
   - 重出 PMX 会丢掉别的脚本后加的东西（g04 扇子缩小、a08 大剑、a01 / g01 裸模的 H 场景表情），脚本会提醒；
     这次没有重出 a01 / g01 / g01_fm 裸模的 PMX。
6. **结果与验证**：
   - 75 个模型全部通过：36 套服装 + 10 个裸模整套（blend + PMX + 胸部 B 版 + XPS）；f01 2024 圣诞、f01 新年、k01 战斗补 PMX + XPS；
     a / g / j 的 22 套服装 + 4 个裸模补 XPS，其中 3 套魔化装因为部件位置重出了 blend / PMX，g01 魔化裸模重出 blend（头发）+ XPS；
   - 每套从重拼到 XPS 37–164 秒（平均 77 秒），4 路并行整批约 18 分钟；
   - PMX：撕裂 0、付与顺序 0、两侧都有胸部物理，表情 58 个（c01 的 56 个）；XPS：缺贴图 0、零权重顶点 0；游戏材质错误 0；
   - 每套新旧预览并排看过；XPS 读回渲染（a01 婚纱、b01 牛仔）和 `.blend` 一致；魔化部件和身体的距离量过，修完和 f01 一样
     （臂环 2 mm，修之前 6 cm）；f01 魔化的角、e01 魔化的脸纹、g01 魔化的头发和红眼都对；
   - 发现但没改：f01 2024 圣诞装每条腿有两条一模一样的渔网袜（obj001 / obj002 两个变体都穿上了），哪条是游戏里显示的还不知道。
7. **归档与清理**：
   - `export_hq.py --archive-only <75 个>`：拷贝 3957 个文件 / 13.6 GB 到 `E:\game_export\RiseOfEros`，自检 229/229，
     画廊 3213 个链接全部指向 E 盘、1044 个不同的链接都在，缩略图 75 张；之后 `--list`：除 h、i 外主模型 110、服装 61、裸模 14
     在 E 盘上都有高清 `.blend` + PMX + XPS；
   - 按用户批准删了非高清的旧东西，共 20 项 412 MB（删前备份了归档台账 `ledger.json` / `models.json`，删后注销了 34 条文件、6 个产物）：
     - E 盘：b01 裸模早期 PMX / XPS（`_nudebase`）、b01 / a01 裸模 FBX、b01 裸模 GLB、j01 职业装 GLB、
       `_meta\pmx_old\b14`、`_meta\pmx_old\g05`、`_meta\nude_textures`；
     - D 盘：`nude_materials\pmx`、`xps`、`fbx`、`glb`、`textures`，`j01\blend\glb`，`_hq_materials\_old`，`pmx_manual`、`xps_export`，
       `b14\blend\pmx_old`、`g05\blend\pmx_old`；
     - h、i 的一样没删；别的窗口的高清时期备份（`_meta\pmx_old\longnames_20261001` 等）和 `_hq_trial` 没动；
   - **误操作**：随后为刷新清单跑了 `archive_exports.py roe --report`，带了游戏名就成了完整归档，把 h、i 的 7 个文件
     （h01 魔化 / 泳装 / 裸模，i01 魔化 / 水手 / 泳装 / 裸模）在 D 盘上 10-01 没检查过的游戏材质版拷到了 E 盘，盖掉了用户说先留着的旧版；
     旧版没有别的副本。同一次还把主模型 PMX 在 D 盘上 10-01 改过的版本（骨名缩短、a00 液体表情、a08 大剑）再同步了一遍，内容一致或更新。
     `scripts/archive/README.md` 已加提醒：`--report` 不要带游戏名；
   - **已恢复**（用户选「恢复成非高清版」）：用原来的流程重新生成只有颜色贴图的版本，D 盘不动——5 套服装直接调拼装器
     `assemble_suit_blender.py`（用 09-19 的部件数据）输出到临时目录，2 个裸模 `export_nude_models.ps1 -Only h01,i01 -OutputDir <临时>`；
     和 E 盘保留的旧缩略图逐个对比一致，自检贴图都已打包（裸模里 2 张没打包的是没人用的孤立法线图）。拷回 E 盘时修改时间设回旧版的
     （台账备份里查到：服装 09-19、裸模 09-05），`export_hq.py --list` 仍判为非高清；台账里 D 盘源文件的大小 / 时间不改，
     md5 换成 E 盘现在这份并加了说明，完整归档空跑要拷的是 0 个文件，不会再被盖掉。和旧文件不是逐字节相同（代码有更新），内容一致。

## 2026-10-02 — Taimanin Squad：复查修正（武器位置、腿部骨架、PMX 表情、Cycles 眼睛）

1. **起因**：用户：「继续」。按前一天留下的清单重新导出、逐项看结果，查出一批「静止看着对、一用就错」的问题。
2. **修复与新增**（`scripts/taimaninsquad/`）：
   - **武器、表情贴片的位置**：刚体网格（MeshRenderer）没乘自己节点的世界矩阵，全躺在原点 —— 死亡骑士的剑其实
     在手里。修正后武器分两种：在身上的（手里的剑、腰间的刀鞘）正常导出并跟着挂点骨；停在原点 / 地面以下、
     等动画才放到手里的（13 个单位，如兽人的棍子）放进默认隐藏的「Weapons (parked)」集合，XPS / PMX 默认不带，
     `--keep-weapon` 才带。头上的 `em_*` 表情贴片放进「Emotes (hidden)」。
   - **早期角色的腿**：阿莎姬、不知火、飞鸟、胧等 5 个单位的大腿 / 小腿不蒙在 Biped 上，而在另一条链
     `Bone_L_Thigh > … > Bone_L_Calf` 上（游戏里靠动画关键帧让它跟着 Biped）。导出后一屈膝小腿就留在原地、
     脚和腿分家。现在提取时把这条链的权重交给重合的 Biped 骨；不知火大腿用的 Biped 扭转骨（是大腿的兄弟骨）
     改挂到大腿下面。`.blend`、XPS、PMX 三种一起修好。
   - **特效叠加网格**：7 个单位有名字带 `EffectRender` 的渲染器（把身体用发光着色器再画一遍），之前会盖住本体，
     现在放进默认隐藏的「Effects (hidden)」集合。
   - **PMX 表情**：切区域时「从头里飞出来的贴片」改按深度判断（起点藏在皮肤后面、终点落在皮肤上），不再把
     下排牙、舌头、嘴缝线误当贴片（之前「あ」张嘴后牙留在原地）；眼睛的位置不再被闭眼形态里飞进来的贴片带偏
     （英格丽德）；`目上 / 目下 / 目左 / 目右` 按每个角色的眼睛高度缩放，不再翻白眼；没有 sad / dissatisfied
     形态的单位，`困る` / `怒り` / `口角下げ` 改用 debuff / shouted 的眉和 dissatisfied 的嘴；兽人的
     `closed_face`（连嘴一起闭）不再当眨眼；分片形态（`closed_eyes_L` + `_R`）会加起来用。
   - **Cycles 里眼睛花掉**：描边外壳在没有描边的材质上厚度为 0，和原来的面完全重合，Cycles 会把重合的那层跳过。
     给这些材质留 0.1 mm 的不可见外壳。
   - 新增 `preview_pmx_morphs.py`：PMX 文件夹里的 `preview_morphs.png` 现在是**每个 MMD 表情一格、带名字**的总览图；
     新增 `rig_lint.py`：不开 Blender，逐个单位量「肢体中部的皮有多少跟着该段 Biped 骨」，腿的问题就是它量出来的。
3. **用户如何操作**：命令不变（`python export_model.py <id> --xps --pmx`）。之前导出过的模型加 `--force` 重导。
   想把停在原点的武器带进 XPS / PMX 加 `--keep-weapon`；检查骨架用 `python rig_lint.py`。
4. **实现原理与兼容性**：
   - 武器「在不在身上」按几何判断：武器包围盒到手骨、或到它挂的那根 Biped 骨的距离不超过身高的 0.15；
   - 腿的权重移交发生在提取阶段（`tsquad_scene.Scene.limb_aliases`），顶点仍按原骨烘焙到 prefab 姿势，只是
     顶点组改记到 Biped 骨上，静止形状不变；移交了哪些骨记在骨架的自定义属性 `tsq_limb_aliases`；
   - 只改 `scripts/taimaninsquad/` 自己的文件；PMX 仍复用 Rise of Eros 的 worker，没有改它。
5. **验证**：
   - 全部 252 个单位用最终代码重建预览，0 失败，总览图逐页看过；`rig_lint.py` 全量跑过，剩下比例偏低的 17 个
     单位都是裙子、披风、肩甲、机甲盖住肢体（逐条看过归属的骨名）；
   - 9 个单位重新导出全格式（Kirara、阿莎姬、英格丽德、沙耶、不知火、飞鸟、Kuro、死亡骑士、兽人）：
     `.blend` 的 EEVEE / Cycles 对比（Kirara：逐像素平均差 0.8 / 255）；XPS 读回摆抬腿屈膝的测试姿势；
     PMX 读回套舞蹈跑物理（撕裂 0、付与顺序无违规）并逐格看表情总览；死亡骑士的剑在 XPS 姿势和 MMD 舞蹈里都
     跟着手；
   - 离线单元测试 16 项通过；
   - 仍未在 MMD / XPS 程序本体里打开过。

## 2026-10-02 — Rise of Eros 套装：自带物理骨的配件放对了（耳环、头纱、圣诞帽、流苏）；k01 眼罩贴图串了

1. **起因**：10-01 留下的两个套装问题：j01 新年装的两只耳环藏在头的正中间，a01 婚纱的头纱向后平伸。
   查下来是同一个原因。全游戏只挂在自己物理骨上的配件共 18 个，把 E 盘旧版和重拼的逐个渲出来对比，6 套有错：
   - j01 新年装、k01 战斗装的耳环在头里，a01 婚纱头纱向后平伸，f01 2024 圣诞帽挂在后脑勺下；
   - f01 新年装的右流苏、h01 护士装的左耳环叠在另一只上（一对只看得到一只）。
   - d01 魅魔翅膀、f01 牛头箍和牛尾、h01 护士头箍和翅膀本来就对。
     上午这条初稿说它们转了 90°、流苏离乳头 14 cm，是按旧公式推算的，拼装当时没给它们选那个读法，渲染对比后改正。
2. **修复**：
   - `suit_bundle.read_suit`：存根里的中间节点等于挂点骨世界变换的逆，运行时根节点直接挂在那根骨下。
     所以放置 = 挂点骨的静止矩阵（身体 BindPose 的逆）× 存根的绑定位置。
     以前把网格放进它自己根骨的空间、再把根骨对齐身体骨，丢了中间节点里的位移和转角；
   - 镜像件规则（名字带 `_R` 就跳过 X 翻转）只认静态的配件池道具。自带骨的右耳环左右已经写在节点里，
     再翻一次会和左耳环叠在一起；
   - `assemble_suit_blender.py`：
     - 这类配件的骨身体骨架里没有，以前权重全丢、网格不跟头动，现在直接 100% 绑到挂点骨。
       `fix_suit_slots_blender.py` 的 `fix_unweighted_pieces` 只给以前拼的文件用；
     - 标了左右的配件（`REarrings`、`NYearring_R`…）即使建在原位也提供挂点读法，把它放到身体另一侧的读法罚 1 m；
   - `hq_material_data.py`：同名贴图改成不分大小写判断。k01 战斗装的 `Clara_Eyemask_…` 和圣诞装的 `Clara_EyeMask_…`
     在 Windows 缓存里是同一个文件，战斗装的眼罩成了圣诞装的黑眼罩（袖子同理，战斗装 / 婚纱装）。全游戏只有 k01 这两组。
3. **重做的文件**：受影响的 6 套。
   - a01 婚纱、j01 新年装：重拼 → 插槽修复 + 游戏材质（a01 12 槽、j01 13 槽升级，0 错误）→ PMX + 胸部 B 版
     （撕裂 0，58 个表情）→ 画廊 → 归档；
   - f01 2024 圣诞、f01 新年、h01 护士、k01 战斗：重拼 → 插槽修复 + 游戏材质（13–26 槽，0 错误）→ 画廊 → 归档；
     这几套原来就没有 PMX。k01 的游戏材质数据也重做了；
   - 只归档这几套（`archive_exports.py roe --only <造型 id>`，自检 4/4 + 4/4），缩略图手动拷到 E 盘，画廊 874 个链接全部有效；
   - d01 魅魔、f01 牛重拼后和旧版一样，E 盘上的没换。
4. **用户怎么用**：直接用 E 盘的新文件，例如 `Inase\blend|pmx\pc_a01_marry`、`Lynn\blend|pmx\pc_j01_2025_newyear`、
   `Rana\blend\pc_f01_2024_xmas`、`Keleira\blend\pc_k01_combat`。以后重拼任何套装（`export_suits.py --force`）都会自动用新放法。
5. **验证**：
   - 18 个配件逐个算了新挂点公式的位置：耳环左右各在耳外约 6 cm 且对称，流苏竖直下垂，翅膀左右展开；
     其中 10 个的中间节点和挂点骨的逆完全一致（0 mm、0°）；
   - E 盘旧版和新版放在一起渲染特写，以画面为准：
     - 耳环左右各一只挂在耳垂下，头纱罩在头上垂到肩膀，圣诞帽在头顶，两边乳头各一个流苏；
     - a01、j01 的 PMX 导入后也一样；
     - 魅魔、牛装新旧一致；
     - k01 眼罩恢复成青金色。
   - 对比图：`E:\game_export\RiseOfEros\_hq_trial\suits_agj\ownbone_fix_*.png`；
     说明：`docs/roe-suit-assembly.md`「2026-10-02：自带物理骨的配件」「贴图名只差大小写」。

## 2026-10-01 — Taimanin Squad：模型清单 + 卡通着色 .blend / XPS / PMX 导出（新游戏）

1. **起因**：用户：「把 `E:\SteamLibrary\steamapps\common\Taimanin Squad` 这个也建个查看模型的脚本，和导出高清版
   blender，pmx，xps 的脚本」「并且导出一个模型测试一下」。
2. **新增**（`scripts/taimaninsquad/`，只用 UnityPy，不需要 key / AssetStudio）：
   - `list_models.py`：解析 Addressables 目录，列出 252 个 3D 单位（角色 117、其他造型 19、怪物 88、特殊 3、Boss 22、
     序章杂兵 3）；`--details` 读面数 / 骨骼 / 表情数 / 身高并按胸部骨标出女性体型（140 个）；`--html` 出画廊页
     `html/index.html`（游戏头像 + 预览图 + 导出命令）；
   - `export_model.py <id>`：读单位 prefab → Blender 里重建游戏的卡通着色器（阴影色图、遮罩图、MatCap、脸部 SDF
     阴影、边缘光、描边外壳）→ 贴图打包的 `.blend` + 全身 / 脸部预览 + 表情总览图；`--xps`、`--pmx`、`--turntable`；
   - `dump_shader.py`：把游戏编译后的着色器反汇编成文本（材质就是照着它还原的）；
   - `preview_xps_blender.py`、`render_turntable.py`：XPS 读回摆姿势检查、转台视频。
3. **用户如何操作**：`cd scripts\taimaninsquad`，`python list_models.py --html` 看画廊，
   `python export_model.py 24_kirara --xps --pmx` 导出；产物在 `E:\game_export\TaimaninSquad\<角色>\<blend|xps|pmx>\<id>\`。
   完整说明见 [`scripts/taimaninsquad/README.md`](../scripts/taimaninsquad/README.md)。
4. **实现原理与兼容性**：
   - 游戏是 Unity 2022.3 + Addressables，999 个不加密的 UnityFS bundle；容器表以 GUID 为键，可读地址在 `catalog.json`；
   - 材质公式来自着色器字节码（`d3dcompiler_47.dll` 的 `D3DDisassemble`），在 Blender 里是纯节点数学 + Emission 输出，
     EEVEE / Cycles 一致，光的方向跟着场景里的 `TSQ_Sun` 物体，脸部阴影跟着头骨（变换驱动器，无 Python 表达式）；
   - 骨架是 3ds Max Biped，PMX 复用 Rise of Eros 的 PMX worker；表情是顶点 morph，MMD 标准表情从游戏的整脸
     blend shape 按区域（眉 / 眼 / 嘴、左 / 右）切出来；
   - 不改动任何已有游戏的脚本；`scripts/README.md` 增加一行入口。
5. **验证**：
   - 全部 252 个单位做过一遍预览构建（`--preview-only`），全部成功（10 个最初因 float4 顶点失败，修复后通过），
     总览图逐页看过；
   - `24_kirara`（blend + XPS + PMX + 转台视频）、`1_asagi`（blend + PMX）：`.blend` 多角度 / 脸部光照扫描（静止与转头）/
     表情总览；XPS（Kirara）用 XNALaraMesh 读回并摆测试姿势；PMX 读回套舞蹈跑物理（撕裂 0、付与顺序无违规、
     胸部物理两侧、表情 30 / 35 个）；
   - 离线单元测试 13 项通过（`python -m unittest discover -s scripts/taimaninsquad/tests`）；
   - 尚未在 MMD / XPS 程序本体里打开过。

## 2026-10-01 — 布料撕裂 1.1：能撕角色的衣服了

1. **起因**：用户要「把我现在 blender 中的 Fiona 18 None 的衣服撕开，然后再给我讲下怎么操作的」。
   在用户开着的 Blender 里撕了连衣裙（两件 `00C_+Dress.1` / `00D_+Dress.2`），过程中发现视频那套只适合被钩子拉着的布，补了下面这些。
2. **新增**：
   - 「衣服跟随身体（撕衣服用）」：选中的衣服布料 1 全部固定（`CT_Follow`），撕开前完全跟着身体动画走；
     和衣服重叠的身体网格加碰撞，脚底加不渲染的地面 `CT_地面碰撞`；
   - 「撕开后仍固定」：同布料固定组 / 无（全部掉落）/ 自选顶点组。不同于布料 1 的固定组时，松开带写进 `CT_Pin`；
   - 「4. 推力」：
     - 「加推力场」：角色不动时把撕开的碎片往外推，只推衣服，MMD 头发不受影响；
     - 「按尺寸调快」：布料 2 速度 = √(身高 / 1.7)，质量步数跟着提高；配合它，推力强度（默认 25）和模型大小无关；
     - 面板上能直接改布料 2 的速度和质量步数，垃圾桶按钮删掉推力场；
   - 「随机生成裂缝」「生成 / 更新撕裂」可以多选，一次处理几件衣服。选中的物体里有没布料或没裂缝的就报错，一件都不改；
   - 「烘焙」「清除烘焙」改用 Blender 自带的烘焙（烘焙所有动力学解算结果 / 清除所有烘焙）：状态栏有进度条，Esc 可取消，
     不再整个窗口卡住几分钟。
3. **修复**：
   - 随机裂缝按块分配：衣服由很多块拼成时（Fiona 的两件裙子共 59 块），旧版生成 0 条裂缝；
   - 合缝节点组改成共用：旧版给第二件衣服生成时删掉了第一件的合缝组，第一件的缝从头到尾都开着。
4. **用户怎么用**：MMD 模型先「按材质分开」；选中衣服 → 衣服跟随身体 → 随机生成裂缝 → 方向「物体 Z」+ 开始 / 结束帧 → 生成 / 更新撕裂 → 加推力场 → 烘焙。
   详见 `scripts/blender_addons/cloth_tear/README.md`「用在角色衣服上」，原理见 `docs/cloth-tear-guide.md` 第 3 节，
   照着做的 Fiona 示例（每步点哪里、成功是什么样子、这次用的值）见 `docs/cloth-tear-fiona-demo.md`。
5. **验证**（3.6.15）：
   - 用户的 Blender：裙子第 30 帧开始从上往下撕，第 90 帧裂缝全部张开、碎片往下掉，第 120 帧落在脚边，读回网格和视口截图都确认了；
   - 后台复刻：自动值（强度 23、速度 3.29）和手调值（强度 40、速度 2.5）逐帧顶点数、块数、落地帧几乎一样；
   - 后台按钮测试：两件衣服一起选，跑通全部新按钮和报错保护；面板 `draw()` 用会检查属性、操作和图标的假布局跑了四种状态；
   - 新版已在用户的 Blender 里重新加载，烘焙结果没受影响。

## 2026-10-01 — 新插件「布料撕裂 Cloth Tear」（Blender 3.6）

1. **起因**：用户给了 B 站视频「blender-布料模拟撕裂效果」（峰峰居士，BV1Zk4y1x7Eo），要求读内容做成插件、装到 Blender 3.6。
   视频没有字幕和简介，页面接口拦了程序访问（412），所以下载 360p 原片逐帧看画面，画面上有烧录的中文字幕。
   做法是两个布料修改器叠加：
   - 布料 1 拉扯完整的布；
   - 几何节点按边折痕拆开裂缝，并把固定组改写成从上往下扫的权重；
   - 复制的布料 2 用这个固定组，权重降下来的地方沿裂缝散开；
   - 最后按距离合并没撕开的缝。
2. **新增 `scripts/blender_addons/cloth_tear/`**（`core.py` 是逻辑，`__init__.py` 是界面）：侧栏「布料撕裂」页签。
   - 一键示例：照视频搭好整个场景；
   - 细分网格、选中顶点钩挂 + 固定；
   - 裂缝：选中边设为裂缝 / 清除，或随机生成锯齿裂缝（贯穿或不贯穿）；
   - 生成 / 更新撕裂：加 `CT 拆缝` → `CT 布料撕裂` → `CT 合缝` 三个修改器，开始帧、结束帧、过渡宽度、合并距离可直接调；
   - 移除、烘焙 / 清除烘焙。
   和视频的不同：
   - 松开带按场景帧算，不用打关键帧；
   - 坐标先归一化，方向可选 UV 或物体 X / Y / Z，也可以反过来；
   - 固定组取 max，不是相加；
   - 没有固定组时写进新建的 `CT_Pin`。
3. **安装**：`%APPDATA%\Blender Foundation\Blender\3.6\scripts\addons\cloth_tear` 联接到仓库目录，已在偏好设置里启用。
4. **验证**（3.6.15 后台）：
   - 一键示例：1–120 帧 1 块；130–160 帧固定组从上往下降、撕开处顶点增多；170 帧起撕成 2 块，各挂在一个钩挂点上。
     渲染逐帧看过，示例视频和场景在 `D:\cloth_tear_demo\`；
   - 手动流程：竖挂窗帘用物体 Z 方向，全部按钮按顺序跑通，第 110 帧撕成 2 块；
   - 修过的错：布料 2 一度被排到拆缝节点前面，撕不开。
5. 使用说明和原理：`docs/cloth-tear-guide.md`。

## 2026-10-01 — Rise of Eros：游戏动作和 H 场景导出成 VMD；PMX 骨骼名改到 15 字节以内

1. **起因**：
   - 用户问「ROE的动作能导出来变成vmd么，让blender能导入mmd能使用的」，之后要了 g05、g04、a08 的全部动作，
     并要求「写成一个动作导出脚本和生成视频的脚本」；
   - 再之后：「要把 PMX 里超过 15 字节的骨骼名改短，H 场景的动作要做」。
2. **新增：服装动作 → VMD**（`scripts/riseoferos/`）：
   - `decode_roe_clip.py`：从资源包解码 Unity 动作片段。曲线按骨骼路径的 CRC32 绑定，有 Streamed / Dense / Constant
     三种存储；
   - `make_roe_vmd.py`（Blender）：套到我们的 PMX 上，写 VMD，再导回来逐帧对比游戏；
   - 两个入口：`export_roe_motions.py <id>` 导出，`render_roe_motion_videos.py <id>` 出「游戏原版 vs PMX」对照视频
     和物理预览；
   - 动作会缩放的道具（g04 的扇子缩到 15%）用顶点表情还原（`pmx_add_scale_morph.py`、`roe_motion_scale.py`）。
   - 已导出：g05、g04 各 11 段，a08 10 段（展示 + 战斗），在 `E:\game_export\RiseOfEros\<角色>\vmd\<stem>\`。
3. **新增：H 场景**：
   - 两个入口：`export_roe_eros.py <id>`、`render_roe_eros_videos.py <id>`；
   - 女方套裸体底模 `pc_g01_nk_bs` / `pc_a01_nk_bs`，男方套 `pc_a00_nk`，两人都放在原点（游戏里也是这样摆的）；
   - 场景运行时加上的私处形状做成女方的顶点表情（`roe_blendshapes.py`）。精液特效在游戏里缩到 0，给男方加了收起它的表情；
   - 已导出 g04 的 eros07（5 段）、a08 的 eros15（10 段），在 `vmd\pc_<id>_hd\<场景>\`。g05 没有 H 场景。
4. **修复：PMX 骨骼名**：
   - VMD 给每根骨骼只留 15 字节名字。导出程序（`export_pmx()`、roe_pmx_tools ④）现在先把超长和截断后会撞名的名字
     改短（`pmx_bone_names.py`：`Bip001 eyebrow_LC` → `eyebrow_LC`），原名存进英文名；
   - 已有的 PMX 用 `pmx_short_bone_names.py` 原地改：E 盘 234 个、D 盘 285 个。原文件在
     `_meta\pmx_old\longnames_20261001\`。
   - 主导出程序遇到裸体底模（`_nk` / `_nk_bs`）时，先做裸体流程的身体/脸部拆分。原来整个躯干会套上脸部贴图。
5. **用户如何操作**：见 `scripts/riseoferos/README_motion.md`。两个模型的 H 场景在 MMD 里都放在原点，各读各的 VMD。
6. **实现原理与兼容性**：
   - 原理见 `docs/roe-motion-to-vmd.md`；
   - 改 PMX 的操作都是在文件末尾追加或改写名字，其他字节不动，重复运行不会重复加；
   - 加表情时同时改 E 盘归档、`_bustB` 和 D 盘导出源，免得下次归档又被覆盖回去；
   - 改名后，`tune_bust_pmx.py` 和各插件按日文标准名或正则找骨骼，不受影响。
7. **验证**（每段都把 VMD 导回 PMX，和游戏逐帧比较）：
   - **服装动作**：身体关节一般 ≤ 1 mm，大动作时腿 ≤ 14 mm（游戏的大腿挂在脊椎上）；
   - **改名前后**：g04 react_01 能写关键帧的骨骼从 117 根增到 157 根；撞名从 40 根降到 0；头发旋转误差从 32.5° 降到 0.1° 以内；
   - **H 场景**：男方身体 ≤ 2.3 mm，生殖器 0.1 mm；女方身体一般 ≤ 12 mm，eros07_p4 两腿最大分开时 25 mm；
     胸部是物理骨，不在比较范围内；`下半身` 固定约 50 mm，是转换器挪了它的根；
   - **对照视频**：每段一个、拼成合集，逐段抽帧看过。
8. **修复：物理预览**（用户：「有个inase的视频 头在中间是掉下来了」「是一个a08战斗的视频」）：
   - 每段开头那 1 秒从静止姿势过渡的引入段，仍然参与模拟，但不再渲染进视频。原来 H 场景每段一开始，两人从站姿掉进画面；
   - 预览的地板加了碰撞体（`roe_preview_scene.py`，只在预览场景里，PMX 和 VMD 不变）。原来地板只是画面：
     倒下、破衣倒地时裙摆穿到地板下面；破衣倒地的镜头还被地板下的部件拉到贴地（g04、g05 在地板以下），人几乎看不见；
   - 取景按 99.5% 的顶点算范围；整段都躺在地上的动作（破衣倒地）改成从斜上方 35° 俯拍；
   - 三套服装 32 段、两个 H 场景 15 段的物理预览全部重出：每段开头 1 秒按 10 帧/秒、全片按 2 帧/秒看过。

## 2026-10-01 — Rise of Eros：a / g / j 的套装和裸模也有 PMX 了（含胸部 B 版）

1. **起因**：用户问「a g j 的高清版的 pmx 是否也导出了」。主模型的 PMX（a 14、g 15、j 11 个，带胸部物理的另有 B 版）
   全量重导时就有；22 套服装和裸模只有 .blend，服装从来没出过 PMX。
2. **新增 `scripts/riseoferos/export_suit_pmx_blender.py`**：对升级过的套装 / 裸模 .blend 跑主模型同一个 `export_pmx()`。
   转换包括 Convert_to_MMD5 骨架、胸 / 布料 / 头发物理、58 个表情、撕裂门禁、付与顺序回读。转换前补三步：
   - 高清材质换成烘好的 PMX 颜色贴图（`roe_hq_pmx`）；
   - 眼睛槽按材质名找、烘成贴图；
   - 挂在骨头上的部件改成蒙皮；
   - 另外，打包了但原文件已不在的贴图会先写到 PMX 旁边。
   之后用 `tune_bust_pmx.py` 出 `_bustB.pmx`，和主模型一样。
3. **顺带修的拼装问题**：
   - `fix_suit_slots_blender.py`：给一点权重都没有的蒙皮部件（a01 婚纱头纱、j01 新年装耳环、j01 降神装面纱）
     按部位骨整体绑定。原来摆姿势时它们不跟着头动；
   - `suit_bundle.load_skeleton`：a01 的骨架只在 `chara_bare_pc_a01_nk_tutorial.ab` 里，原来读到的是空骨架，
     婚纱头纱因此落在脚边。现在也读 `_tutorial` / `_prelude`。婚纱这套已重拼、重新升级材质，并重出 PMX。
4. **产物**：
   - 服装：`<id>\blend\pmx\pc_<id>_<套装>\`；
   - 裸模：放在对应角色的 `<id>\blend\pmx\<stem>\`；
   - 都已归档到 E 盘 `RiseOfEros\<角色>\pmx\`（复制 477 个文件 / 1.82 GB，自检 178/178）。
   - 画廊的服装卡片加了 PMX 一栏（`make_gallery.py`）。
5. **验证**：
   - 26 个 PMX 全部 PASS，撕裂 0、付与顺序错误 0、表情 58；
   - 胸部物理两侧都有，头发 / 布料物理正常；26 个胸部 B 版；
   - PMX 引用的贴图全部存在：第一轮 3 个裸模的睫毛贴图是 C 盘死路径，修后重导；
   - 衣服顶点被头发链拽住的扫描为 0；
   - 26 个都用 mmd_tools 读回渲染过，逐张看过；
   - 画廊 905 个链接全部存在。
6. **还没修好**：
   - j01 新年装的两只耳环在头的正中间（藏在头里）；
   - 婚纱头纱回到了头上，但是向后平伸的建模姿态，游戏里靠它自己的物理骨骼垂下；
   - 原因和后续见 `docs/roe-hq-materials.md` §6。

## 2026-10-01 — Rise of Eros：主模型全部高精度重导；a / g / j 的套装和裸模换上游戏材质（同名贴图串用、魔化部件、耳朵、双丸子、j01 睫毛）

1. **主模型**：用户要求「把 ROE 所有模型都导出高清版本」。124 个主模型全部用游戏材质重导：
   - 产物：.blend + XPS + PMX，109 个带胸部物理的另附 `_bustB.pmx`；124 PASS / 0 失败，另有 18 个 NOMESH（d10、e11、i06 只有骨架）；
   - 材质：700 个槽换成游戏材质，499 个保留，错误 0；
   - 其他：i/j 睫毛 15/15；脊柱饰骨预合并在 73 个模型上触发（237 根）；撕裂只剩以前就有的 5 个模型；
   - 归档：已归档到 `E:\game_export\RiseOfEros`（464/464 自检通过），画廊改指向 E 盘。
2. **套装 / 裸模**：用户中途改成「不用全导出了，把 a g j 的高清版都导出就行了」。
   - 84 个文件（67 套服装 + 17 个裸模）的批量升级在收到这句话之前就跑完了，都在 D 盘；
   - 只有 a / g / j 的 22 套服装 + 5 个裸模逐槽检查、修复、归档；其余角色没检查、没归档，待办见
     `docs/roe-hq-materials.md` §6。
3. **修正**（升级 a/g/j 时查出来的，代码都是通用的）：
   - **g01 身上一块块深色斑**：游戏里 g01 HD 服装的 MGAC 也叫 `pc_g01_nk_body_rgbx_MGAC`，和裸体身体自己的那张同名。
     `hq_material_data.py` 原来按名字只解码先遇到的那张，g01 的 8 套服装和 2 个裸模身上就套了服装的 MGAC。
     同类问题：g01 瑜伽服、毛衣的内衣和睡衣的是同名不同的两件，原来都用了睡衣那件黑蕾丝；秘书装胸罩的不透明版和透明版也是两张同名贴图。
     - 现在材质的每个贴图槽记下它真正引用的对象（CAB + path_id）；一个名字下有内容不同的几张图时，各用各的，
       存成 `<主干>__<md5 前 8 位>_rgbx_<类型>`，通过 `overrides` 生效。`hq_materials_blender.py` 的每个槽都认 overrides；
     - 每个套装自己的材质定义另存一份 `<材质>@<套装>`，在该套装的 .blend 里优先选；
     - 缓存升到 schema 4，旧缓存下次用到时自动重读。
     - 全游戏跨包同名、内容不同的贴图共 35 个。a/g/j 的主模型逐个核对过，用到的贴图内容一致，不受影响。
   - **魔化服装的腿环、臂毛、腿毛还是颜色贴图**：这些部件在 `accessory_<哈希>_common_<部件>.ab` 里，按颜色贴图名找。
     原来同一角色后面跑的服装会把查到的部件从缓存里挤掉；臂毛的贴图又放在腿毛那个包里，按名字对不上。
     现在缓存记住查过的部件（`pieces`），魔化服装整组读 8 个 fm 包。
   - 新脚本 **`fix_suit_slots_blender.py`**：补拼装留下的问题，放在升级前跑，没问题的文件不改。
     - j01 的 9 套服装和 j01 裸模没有睫毛：它们拼于插件 v1.1.16 之前，用插件自己的 `stroke_mat` 换上 d 族贴图；
     - 魔化耳朵：灰色的尖耳朵挂在锁骨上。存根里耳朵的材质指向 f01 的 fm 脸部材质（拼装没读那个包），顶点按 f01 的身材建（f01 头骨低约 15 cm）。
       现在换成本套装自己的脸部材质（各家族脸部贴图布局相同，尖耳朵那块也有），按头骨位置差平移，并绑到 `Bip001 Head`；
     - j01 偶像装的双丸子：第 2 个槽是灰色。游戏里那个槽用的是角色头发 `pc_j_nk_hair`，换成头发材质。
   - `hq_materials_blender.py` 再跑一次已升级的文件时，只补还是颜色贴图的槽，不再生成 `HQ_*.001`；
     数据修过以后用 `--rebuild` 全部重建（g01 的 10 个文件就是这样重建的）。
4. **用户操作**：E 盘 `RiseOfEros\Inase|Luf|Lynn\blend\pc_<id>_<套装>\` 里的 .blend 已是新版。修复前后对比图在
   `E:\game_export\RiseOfEros\_hq_trial\suits_agj\`：耳朵、偶像装双丸子和睫毛、g01 皮肤、22 套总图。单个文件重做：
   ```powershell
   & $blender -b --factory-startup <套装.blend> --python fix_suit_slots_blender.py --python hq_materials_blender.py -- <同一个路径> --preview [--rebuild]
   ```
5. **验证**：
   - a/g/j 27 个文件逐槽检查：每个槽要么是游戏材质，要么是该保留的（眼睛、带贴图的睫毛眉毛、泪膜、镜片、水晶鞋、液体），
     没有灰色占位、没有缺贴图的睫毛；
   - 22 套服装的预览逐张看过；
   - 归档：复制 51 个文件 / 3.24 GB，E 盘自检 150/150 通过；画廊 883 个 file:/// 链接全部存在。
   - 画廊里其余角色的服装缩略图特意保留旧图，和 E 盘上的旧版一致。
   - a/g/j 的 22 张新缩略图是手动拷到 `E:\game_export\RiseOfEros\_meta\gallery\thumbs\` 的。画廊页读的是这里，
     而 `archive_exports.py --only` 不拷 `_meta`（已写进 `scripts/archive/README.md`）。拷完 D、E 两边的缩略图逐个比对一致。

## 2026-10-01 — Rise of Eros：i / j 两族的睫毛回来了（睫毛贴图在别的族的包里）

1. **问题**：用户报告「j07 的睫毛好像有问题」。
   - j07 有一组 3530 个面的睫毛网格，导出后（.blend / XPS / PMX，新旧版本都一样）全透明，眼睛上只剩一条眼线。
   - 原因：i/j 的贴图包里没有 eyebrow 贴图，`roe_xps_addon.py` 以为这两族把睫毛和眉毛画进了脸部贴图，
     就把 lash/brow 设成透明。实际上 j 的脸部贴图（4096²）只画了眉毛、眼线和眼下亮片，没有睫毛。
   - 游戏包里 `pc_j_nk_eyebrow` 的 `_BaseMap` 是跨包引用，指向 d 族的 `pc_d_nk_eyebrow_rgbx_Albedo`；
     `pc_i_nk_eyebrow` 指向 h 族的 `pc_h_nk_eyebrow_rgbx_Albedo`。按外部 CAB 名 + path_id 解析核实，
     其余 11 族都用自己的。提取时只读本族的包，所以这张贴图没被带出来。
2. **修正**：`roe_xps_addon.py` v1.1.16。
   - 新增 `EYEBROW_TEXTURE_FAMILY = {'i': 'h', 'j': 'd'}` 和 `find_family_tex()`：本族的 eyebrow 贴图找不到时，
     先在本角色贴图目录找那个族的，再去同一导出根下那个族的兄弟角色（如 `D:\roe_exports\d01\_textures`）里找；
     都没有才保持透明（控制台会说明）。
   - 批量和手动都走这里；已装进本机 Blender 3.6 的 addons，v1.1.15 备份为
     `roe_xps_addon.py.bak-v1.1.15-20261001`，重启 Blender 生效。
3. **影响范围**：i 族 4 个角色（i01–i04，7 个 .blend）、j 族 10 个（j01–j10，19 个 .blend，含 j01 的 9 套服装）的
   现有导出全都没有睫毛，要重导才会修好。
   - 后续：当天主模型全部重导，15 个 i/j 主模型都有睫毛了；
   - j01 的 9 套服装和裸模由 `fix_suit_slots_blender.py` 补上（见上一条）；
   - i01 的套装和裸模还没补。
4. **验证**：
   - j07 两套（红 / 蓝彼岸花）重导到 `_hq_trial\pc_j07_hd\`、`_hq_trial\pc_j07_outfit1_hd\`：PASS、撕裂 0，
     lash / brow 两个槽都用上 `pc_d_nk_eyebrow_rgbx_Albedo.png`；
   - 眼睛特写对比（修复前 / .blend / PMX）：`E:\game_export\RiseOfEros\_hq_trial\pc_j07_hd\lash_fix_before_after.png`。
5. **顺带确认**：g08 PMX 的第 006 号材质 `eye_overlay` 是眼睛表面的泪膜层（游戏材质 `pc_g_nk_tears`：透明度 0、
   只反光）。导出成透明度 0、不投影不描边，在 MMD 里不显示，这和游戏一致，不用改。

---

## 2026-09-27 — Rise of Eros PMX：领口被辫子拽走（转换把饰骨权重交给了头发物理骨），20 个模型受影响

1. **问题**：用户报告「a08 导出的 pmx，脖子和头发粘连了」。
   - a08 的领口在游戏里挂在 `Collar` 骨上（`Bip001 Spine2` 下的叶子饰骨）。
   - Convert_to_MMD5 把这类居中的脊柱饰骨判为 merge 删掉，每个顶点的权重交给「骨头头部离它最近」的变形骨。
     辫子骨 `Braid02` / `Braid03` 的头部正好贴着领口右侧，于是 85 个顶点挂到了辫子上（最多 100%）。
     辫子一摆，领口就被拽出一条金片连到辫子上。
   - 游戏原始 FBX 里服装网格没有任何头发骨权重，是转换加的。原有的 `restore_stray_weight_transfers`
     看不到：辫子骨本来就带着皮肤，而这些顶点原来的骨已经被删了。
2. **修正**：`export_character_model_blender.py` 新增 `premerge_spine_helpers()`，烘完骨架朝向后、转换前，
   把插件要删的饰骨权重并进它的父骨（游戏里它本来就跟着父骨一起动）。
   - 做法和 Stellar Blade（Eve 的脖子根被交给侧发骨）一样；FF7、CCFF7R 早已在用，唯独 ROE 自己没接。
   - 比那份多处理一点：饰骨成串时（a11 `collar_B02` 挂在 `collar_B01` 下）一直往上找到不会被删的骨；
     和插件一样不并头发、布料、胸部骨。
   - 手动流程 `roe_pmx_tools` 的 ② 也加了这一步（面板多报一项「脊柱饰骨并入父骨 N 根」），手动和批量结果一样。
   - 结果 JSON 的 `mmd_convert` 里多一个 `premerged_helpers`。
3. **影响范围**：扫了 `D:\roe_exports` 的 123 个 PMX，20 个有同样的问题。
   - 问题形态：服装顶点一半挂在从头上垂下的头发链上，一半挂在躯干骨上。
   - 20 个：a08、a08_outfit1、a11、b09、c05、c09、d02、d06、d09、e05、e07、e10、f05、f05_outfit1、f06、f07、f09、h06、k04、k04_outfit1。
   - 游戏原始 FBX 里这 20 个全是 0，都是转换加的。
   - 要重导 PMX 才会修好；还没批量重导（胸部物理的默认值还在等用户选）。
4. **验证**：
   - a08 重导：`Collar -> Bip001 Spine2`；挂在头发骨上的服装顶点 85 → 0；撕裂 0、错转权重 0、付与顺序错误 0；
     骨、表情、刚体、关节数量不变；
   - 手动把辫子摆 35° 的对比图：`E:\game_export\RiseOfEros\_hq_trial\pc_a08_hd\neck_fix_before_after.png`；
   - 抽查 a11 / c09 / f05 / f07 用新代码重导到临时目录：全部降到 0，撕裂 0。
5. **用户操作**：a08 用 `_hq_trial\pc_a08_hd\export\pmx\pc_a08_hd\` 里的新 `pc_a08_hd.pmx` / `pc_a08_hd_bustB.pmx`
   （同一路径，已覆盖）；在 Blender 里要重新导入。其他模型等批量重导。

---

## 2026-09-27 — Rise of Eros：用游戏自己的完整材质（.blend 全套、XPS 带法线/AO/高光、PMX 烘发色和 AO、导入 PMX 后用的新插件）

1. **精度检查结论**：几何、权重、贴图分辨率本来就是游戏里最高的。
   - HD 模型，网格没有压缩，每顶点 4 根权重是游戏数据的上限，游戏本身没有形态键，顶点数和自定义法线完全一致。
   - 差的是材质：原来的 .blend 只接了颜色贴图，法线、MGAC、皮肤和头发的专用贴图都没用上。
2. **新增 / 变化**：
   - `scripts/riseoferos/hq_material_data.py`（系统 Python + UnityPy）：从游戏包读取真正的材质，
     即预制体上挂的只是占位材质 `default_material_armor` 背后那些。
     读出贴图槽、平铺、参数、颜色，解码用到的贴图（无损），把 Unity DXT5nm 法线转成标准 RGB 法线，
     缓存在 `D:\roe_exports\_hq_materials\`；各家族的包名不同，按规则找包。
   - `scripts/riseoferos/hq_materials_blender.py`：按槽的颜色贴图（加上插件存下来的材质名）找到对应的游戏材质。
     - 身体 / 服装：法线 + MGAC（R 金属度、G 光滑度、B AO），AO 也压高光；
     - 皮肤：次表面 + 脸上平铺 70 倍的毛孔细节法线；
     - 头发：发色 `_BaseColor`、发丝遮蔽、头发法线、alpha 裁切；
     - 颜色按 sRGB 转线性；眼睛、眉毛 / 睫毛、泪膜保留插件材质。
   - `export_character_model_blender.py`：挂完插件材质后接上这一步，预览图和 `.blend` 用新材质。
     写完 `.blend` 换回插件材质，再导其他格式：
     - **XPS**：插件导出时读材质上记的贴图，身体 / 皮肤 / 脸改用 XNALara render group 24，头发用 25，
       各带 颜色（已乘发色）+ lightmap（AO）+ bump（法线，绿通道翻转：XPS 默认反 Y）+ specular；
     - **PMX**：颜色贴图换成烘进发色和 AO 的那张（`use_pmx_textures()`）；
     - GLB 不变。

     出错不会让模型失败；`ROE_HQ_MATERIALS=0` 可以关掉。
     这些格式用的贴图由 `hq_material_data.py` 预先算好，放在 `<缓存>\export\`。
   - `roe_xps_addon.py`（v1.1.14）：
     - 新按钮「**2.5 游戏原始材质（高精度）**」，手动操作和批量结果一样；
     - 「3. 导出 XPS」读到游戏材质数据时，自动带上法线 / AO / 高光；
     - 已装进本机 Blender 3.6 的 addons。原来的 v1.1.13 备份为 `roe_xps_addon.py.bak-v1.1.13-20260927`，
       重启 Blender 生效。
   - `export_character_models.ps1`：manifest 多一个 `hqMaterials`，控制台打印一行
     `hq materials: N slots, kept K, errors E`。
   - **新插件 `scripts/blender_addons/roe_game_materials`**（ROE Game Materials，侧栏 MMD 标签页「ROE 游戏材质」）：
     给导入 Blender 的 PMX（或 XPS / FBX）换上同样的游戏完整材质，用来在 Blender 里做动画。
     - 参数实时可调：法线、毛孔、AO、光滑度、金属度、皮肤透光、头发粗糙度、凹处高光压暗；
     - 能在「游戏材质 / MMD 着色」之间切换；
     - mmd_tools 的节点一个不删：插件另加一个输出节点，只切换哪个输出激活。所以再导出 PMX 不受影响，
       在 mmd_tools 里改 MMD 材质也不会被它抢回输出；
     - 认得新 PMX 的 `__pmx_diffuse` 贴图名，也认得以前导出的 PMX 用的游戏原颜色贴图名；
     - 已用目录联接装进 Blender 3.6，需要在偏好设置里勾选。
     - 同时 `hq_materials_blender.py` 加了 in_place 模式、`hq_*` 节点命名、`apply_params()` / `set_mode()` / `remove_hq()`；
       批量导出用法不变。
   - **修正发色**：头发颜色是 `_BaseColor` 乘灰色贴图，原来没乘。Luf（g 家族）的头发一直是浅灰，游戏里是深棕。
   - a01 用它自己的脸部颜色贴图 `pc_a01_hd_face`：浅色头皮，配银发；公共的那张头皮是深灰。
3. **用户操作**：
   - `.\export_character_models.ps1 -Only <id> -Format blend,xps,pmx -Force` 重做全部格式
     （只写 `blend` 就只重做 `.blend` + 预览）；
   - 手动：ROE 插件按 1 导入 FBX → 2 准备材质 → **2.5 游戏原始材质** → 清理未使用数据 + 打包资源 → 另存为；
     要 XPS 再点 3；步骤写在 `docs/roe-hq-materials.md`「手动操作」；
   - 已有的 `.blend` 单独升级：`blender -b --factory-startup <旧.blend> --python hq_materials_blender.py -- <新.blend>`；
   - 详见 `docs/roe-hq-materials.md` 和 `scripts/riseoferos/README.md` §5「游戏原始材质」、§6。
4. **验证**：
   - a01 试验：`E:\game_export\RiseOfEros\_hq_trial\pc_a01_hd\`，顶点数不变，贴图全部打包。
   - g05 用批量脚本重导：PASS，42 秒，`6 slots, kept 4, errors 0`，.blend 31.9 → 77.6 MB。
     旧文件备份在 `D:\roe_exports\_hq_materials\_old\g05\`。
   - g05 XPS + PMX 带游戏材质（`_hq_trial\pc_g05_hd\export\`，原来的 XPS / PMX 没覆盖）：PASS，24 秒。
     - XPS Tools 读回：render group 24 / 25，每个部件四张图齐全，眼睛 / 睫毛 / 眉毛不变；
     - mmd_tools 读回：6 个槽用的都是烘好的颜色贴图；撕裂 0、付与顺序错误 0。
   - 手动流程用插件按钮无头跑了一遍：全部 FINISHED，XPS 带齐四张图。
   - 新插件：
     - g05 bustB PMX 导入后，换了 6 个材质，保留 4 个；
     - 切换、改 MMD 材质后，激活的仍是游戏材质输出；滑块实时生效；
     - 再导出 PMX 的 7 张贴图不变；
     - 老的 Inase a01 PMX 也能认，身体 / 皮肤分对，脸用了 a01 自己的贴图；
     - 对比图 `_hq_trial\pc_g05_hd\pmx_mmd_vs_game.png`。
   - 同一套灯光的对比图在 `_hq_trial\pc_a01_hd\` 和 `_hq_trial\pc_g05_hd\`（`formats_xps_pmx.png` 是 XPS / PMX 读回的渲染）。
   - a08 全格式（`_hq_trial\pc_a08_hd\export\`）：PASS，91 秒，换了 7 个槽，错误 0。
     - 比 09-06 的旧 PMX 多了 49 个表情（9 → 58）和裙子格子物理（关节 75 → 103）；
     - 另有胸部更软的 `pc_a08_hd_bustB.pmx`；
     - 对比图 `pmx_old_vs_hq.png`。
   - 其余模型还没重导。
5. **修正（同日）**：`roe_xps_addon.py` v1.1.15。
   - 问题：导入 PMX 后点「2.5 游戏原始材质」报「认不出角色代号」。mmd_tools 把模型叫成 `Pc A08 Hd`，
     而按钮只认 `pc_` 开头的 FBX 网格名。
   - 修正：现在从网格名、父物体、文件名、贴图名依次认；遇到 MMD 模型就原地加材质，刚体 / 关节跳过。
   - 已装进本机 addons，v1.1.14 备份为 `roe_xps_addon.py.bak-v1.1.14-20260927`。

---

## 2026-09-27 — 表情工具箱（Expression Kit）插件：MMD 骨骼表情 / 顶点表情 / ARKit 52（Faceit）三种输出、四种来源；业内做法调研

1. **新增**：
   - `scripts/blender_addons/expression_kit/`（Blender 插件，侧栏「**表情**」；`api.py` 是同一套函数的脚本入口）：
     - **来源**：
       - MetaHuman DNA；
       - 模型已有的 ARKit 形态键（写法不限）；
       - 姿势库：手动记录的姿势，或带姿势标记的动作；
       - 骨骼脸自动配方：没有表情数据、只有眼皮 / 眉 / 下巴 / 嘴唇骨骼的脸。
     - **输出**（各自独立的按钮）：
       - MMD 骨骼表情、MMD 顶点表情，或「自动」：逐个算 PMX 4 权重下的误差，小的用骨骼表情，大的用顶点表情；
       - 52 个 ARKit 形态键，并注册到 Faceit。
     - **工具**：
       - 分析模型、兼容性检查、骨骼表情误差预估；
       - 恢复 UE5 完整权重：转换后拆开的网格、改过名的骨骼都能对上；
       - 转换前暂存 / 转换后恢复，恢复时登记到 MMD 表情面板；
       - 导出 PMX：默认不带 ARKit 键；
       - 配方导出成 JSON，改完再载入；
       - `tools/` 下逐个表情渲染对照图。
   - `docs/expression-kit-guide.md`：使用教程和面板截图。
   - 调研报告 `reports/面部表情实现方式调研.md`，笔记在 `research_notes/面部表情实现方式调研/`：
     面捕标准、影视级面部绑定、MMD / VRM / VRChat、自动生成与 AI 驱动。
2. **用户如何操作**：偏好设置里启用 Expression Kit（已用目录联接装进 Blender 3.6），在侧栏「表情」里操作。
   教程里有：
   - 四个例子：Vindictus DNA、自带 ARKit 的模型、骨骼脸、自己摆姿势；
   - 配方格式；
   - 常见问题。
3. **原理与兼容性**：
   - **三层结构**：来源 → 配方 → 输出。每个表情名按来源各有一份配方：MMD 58 个名字、ARKit 52 个。
     - DNA、姿势库、骨骼脸给的是骨骼动作：可以直接写成骨骼表情，也可以用完整权重烘焙成形态键；
     - 已有形态键只能按加权求和混出新的形态键。
   - **MMD 和 Faceit 可以同时用**。会冲突的地方插件都处理了（见插件 README §2）：
     - 同一个名字只留骨骼或顶点一种；
     - ARKit 键默认不写进 PMX；
     - Convert to MMD 会跳过带形态键的网格，转换前先暂存；
     - PMX 只存 4 个权重，骨骼表情会鼓包；
     - UE Viewer 导出时把权重截成了 4 个。
   - **依赖**：Blender 3.6、mmd_tools（MMD 部分）、Faceit（注册部分）。DNA 只认 v2.1。
   - **DNA 缩放**：这份求值会把 DNA 的缩放输出也算进去（瞳孔），另外两份 DNA 代码丢掉了。缩放的表情只能做成顶点表情。
   - **表情名校验**：「兼容性检查」会找出 VMD 驱动不到的表情名，也就是超过 15 字节或不是 Shift-JIS 的名字。
   - **代码来源**：DNA 求值、Faceit 注册、权重恢复、骨骼脸配方分别移植自 `metahuman_dna.py`、`faceit_arkit`、
     `mmd_face_morphs`。原来的插件都没有改动。
4. **验证**（Blender 3.6.15 后台 + 一次窗口模式）：
   - **Fiona + DNA**：
     - ARKit 52 个，和 `faceit_arkit` 逐点一致（≤ 0.005 mm）；
     - 顶点表情 56 个，包括用 DNA 瞳孔缩放做的 `瞳小`（报告指出 483 支动作里有 19.9% 用到它）和半角的 `ｷﾘｯ`；
     - 骨骼表情和 v7 的 26 个一致（≤ 0.01 mm），现在共 54 个；
     - 恢复完整权重后的 PMX 误差：あ２ 7.8 mm、あ 4.7 mm，「自动」因此全部选了顶点表情；
     - 姿势库做出的表情和 DNA 的只差 0.005 mm；
     - 暂存 → mmd_tools 转换并缩放成米 → 恢复：106 个键全部回来，54 个登记到表情面板；
     - PMX 读回：不带 ARKit 54 个表情，带 ARKit 106 个；
     - Faceit 注册 52/52，头骨认成 `頭`。
   - **星刃 Fiona mod**：49 个 ARKit 键混出 49 个 MMD 表情，混合结果准确到 0.003 mm。
   - **ROE b14**：
     - 58 个骨骼表情和 `mmd_face_morphs` 完全一致；
     - 骨骼脸做出 ARKit 48 个，Fiona 和 ROE 各 23 个带方向的形态键方向全部正确。
   - **ウィンク 的左右**：读了本机 409 个 PMX 核对。
     - 日本 / 东亚作者的模型（大人ミク、fubuki、碧蓝航线 圣路易斯）都是 `ウィンク` 闭模型左眼，和插件一致；
     - 下载的「18」系列转换模型（84 个角色）是镜像的。
   - **对照图**：4 张全部看过。
   - **界面**：窗口里面板正常显示，从面板运行按钮正常；插件启用、停用各两次正常。

## 2026-09-26 — Faceit ARKit 插件：52 个 ARKit 表情 + Faceit 实时捕捉（iPhone Face Cap）；补全 UE Viewer 截断的蒙皮权重

1. **新增**：
   - `scripts/blender_addons/faceit_arkit/`（Blender 插件，侧栏 **ARKit**；`cli.py` 命令行同一套函数）：
     - 用 MetaHuman DNA 算出 52 个 ARKit 表情，存成形态键（ARKit → MetaHuman 控制量按 Epic 的 Live Link 映射；
       mouthClose 以 jawOpen 为基准）；
     - 从 UE5 烘焙网格包补全蒙皮权重：UE Viewer 每顶点只留 4 个，MetaHuman 脸最多 12 个，截断后表情全是鼓包；
     - 注册到 Faceit：脸部网格、52 个目标（别的写法也认）、头部骨骼、实时源（Face Cap 端口 9001；眼睛走形态键）；
     - 已有 ARKit 形态键的模型（如剑星 Eve，49 个）只做注册。
   - `scripts/vindictus/extract_face_data.py`：从 Vindictus 容器取出脸的 DNA 和原始网格包（`--list` 查哪些脸带 DNA，目前只有 Fiona）。
   - `E:\game_export\Vindictus\Fiona\blend\Fiona_BaseBody\Fiona_BaseBody_faceit.blend`：第一个做好的模型（用户自己复制的一份）。
2. **用户如何操作**：[`docs/faceit-arkit-guide.md`](faceit-arkit-guide.md)（装插件、面板每个按钮、连 Face Cap、适配别的模型、批量命令）。
   `.dna` 文件是什么、原理：[`docs/metahuman-dna.md`](metahuman-dna.md)（三层名字、文件各段及 Fiona 的实际数字、
   RigLogic 每帧的计算、LOD、读取示例、相关工具）。
3. **原理与兼容性**：见插件 README。DNA 求值与 `scripts/vindictus/metahuman_dna.py` 相同（插件里拷了一份，独立可用）；
   权重恢复按特征读 UE 5.x zen 包（参考骨架、渲染分段、位置、可变权重 + 查找表），按顶点位置写回，只改被截断的顶点；
   Faceit 按 2.3.40 的数据结构直接写（它的界面操作符在后台会报错）。需要 Blender 3.6 + Faceit。
   **Fiona_BaseBody.blend、它的 XPS 和 `export_pmx.py` 做的 PMX 表情仍是截断的权重**，鼓包同样存在，未改。
4. **验证**：52 个表情正面 / 3/4 对照图；数值核对左右和方向；权重恢复前后对照；插件输出与手工流程逐点一致；
   Blender 窗口里用脚本冒充 Face Cap 发 OSC，Faceit 接收后形态键数值、转头轴向正确；Fiona 默认铠甲、剑星 Eve 各跑一遍。

## 2026-09-26 — FF7 Remake / Rebirth：Nexus 裸体 mod 批量导出（Rebirth 9 个 mod、37 个模型）；画廊在 D 盘导出删掉后可重建；GANTZ 跨游戏画廊

1. **新增 / 修复**：
   - **Rebirth mod 材质**：替换网格用的是标准服或别的角色目录里的材质，Dresscode 插件共用同一文件里另一个插件的材质。
     `ff7_mod_export.py` 让 worker 看整个导出的角色目录和所有插件目录；`ff7rb_cli_export.py` 补导材质表里缺的原版贴图，
     并且始终用硬链接暂存目录（游戏 `~mods` 里的替换 mod 不再混进官方模型的导出）；`ff7rebirth_tools.py` 不再给法线 /
     粗糙度 / 金属度 / 透明这类贴图按名字找替身（#1198 的皮肤曾因此变成镜面）。
   - `ff7_mod_export.py`：`--combine` 两作都支持（`rebirth --combine 10356+10357` = #1352 紧身衣 + 它单独的 TifaSkin 插件）；
     角色按 mod 名 + 文件名 + 目录一起识别。`ff7_mod_pmx_batch.py`：几路并行时写 manifest 不再互相覆盖。
   - **Remake**：`validate_ff7remake_model.py` 认出 mod 重画的遮罩（#1364 比基尼、#1358 蕾丝透视裙不再是不透明的紫裙）；
     透明材质的阴影用 HASHED（被遮罩隐藏的几何不再投黑影）；mod 材质缺的漫反射 / 法线从原版材质继承。
     `fix_ff7remake_tifa_gloves.py` 只比较骨骼头的位置（mod 身体经 glTF 导入，骨骼轴向不同，原来手套一律套不上）。
   - **画廊**：两个 `collect_manifest.py` 在 D 盘导出删掉后从 E 盘归档的 manifest 补回条目，`make_gallery.py` 沿用归档里的
     缩略图。Remake 53 张卡片（修好 35 张官方卡片的失效链接），Rebirth 135 张。
   - **新画廊** `scripts/gantz/html/`：GANTZ 主题 mod 导出的 23 个模型（FF7 Remake / Rebirth / 剑星），卡片上有 blend / XPS / PMX
     的完整路径和 PMX 检查结果（胸部 / 头发物理、表情）。
   - `html/nexus_nude_mods.html`：本机游戏在 Nexus 上的裸体 mod 清单，标注已装进游戏 / 已导出。
2. **用户如何操作**：[`docs/ff7-nexus-mods-export.md`](ff7-nexus-mods-export.md) 第 8–10 节（Rebirth 的 mod 种类和安装、
   导出命令、画廊与归档）；`scripts/final/README.md` 新增三条；GANTZ 画廊见 `scripts/gantz/README.md`。
3. **兼容性**：官方模型的导出行为不变（暂存目录只是不再读游戏的 `~mods`）；画廊脚本在 D 盘导出还在时和以前一样。
   Dresscode 框架（Reunion Mod Loader + Dresscode）和 #1352、#2335 的配套文件还没下载，这两个 mod 未导出。
4. **验证**：Rebirth 37 个模型 blend / XPS / PMX 全部读回检查；画廊里每个 `file:///` 链接逐个检查（Remake 213、Rebirth 555、
   GANTZ 197、清单页 143，0 失效）；归档自检（Remake 30/30、Rebirth 111/111）。

## 2026-09-26 — Vindictus：XPS → PMX 带表情（MetaHuman DNA）、胸部物理、头发物理

1. **新增**：
   - `scripts/vindictus/metahuman_dna.py`：
     - 从游戏 IoStore 容器里直接取出脸网格包里嵌的 MetaHuman DNA（UE Viewer 不导出）；
     - 解析 DNA v2.1；
     - 按 RigLogic 的方式求值：原始控制 → PSD → 关节增量 → 正向运动学。
   - `scripts/vindictus/export_pmx.py`：XPS → Convert to MMD 5（教程 6.10 的槽位修正）→ 両目 →
     26 个标准 MMD 骨骼表情（由 DNA 算出）→ 身体碰撞体 + 胸部 + 头发物理 → PMX（12.5 倍）+ 报告 JSON。
2. **用户如何操作**：
   1. `python scripts\vindictus\metahuman_dna.py extract --out <dna>`；
   2. `blender -b --python scripts\vindictus\export_pmx.py -- --xps <xps> --dna <dna> --out <目录>`。

   说明在 `scripts/vindictus/README.md`「导出 PMX」，教程 6.6、6.10 加了指引。

   同一天 Convert to MMD 5 插件窗口也做了一套通用做法（XPS 标准名识别、胸部 / 头发物理按钮）。
   - 两边对比和合并建议：`docs/vindictus-fiona-pmx-approaches.md`；
   - 重测脚本：`scripts/vindictus/checks/`；
   - 教程 6.10 补注：插件是新版时不用手改槽位。
3. **原理**：
   - **表情**：DNA 的中性骨架先拟合到模型骨架上（相似变换）。每个表情按配方（星刃那套 ARKit 配方，换成 MetaHuman 的控制名）求出每根 `FACIAL_*` 骨从静止到摆好的变化，换算成骨骼表情的位移和旋转。
   - **胸部**：刚体布局按用户的 MMD 模板（乳奶1/乳奶2）：`bust_1` 放静态体，`bust_2` 放动态球，关节 ±10°。
     - 另加角度弹簧 450（按 MMD 单位算，静止下坠约 3°）。不加弹簧时乳房一直压在限位上，看起来下坠还带凹痕。
     - 游戏里 `bust_2` 的权重最高只有 0.24，放大到 0.75。放大倍数随权重平方增长，边缘几乎不变。T 恤同样处理。
   - **头发**：用 mmd_cloth_physics 建 46 条发束，改用 `ornament` 预设。每条从根部起，骨尾还在眼睛下方 3 cm 以上的部分跟随头骨（139 个刚体），下面的参与物理（105 个）。
4. **兼容性**：
   - 依赖 Convert to MMD 5、mmd_tools、XNALaraMesh、mmd_cloth_physics，以及 ROE worker 的 `add_both_eyes_bone` / `release_rest_overlaps` / `verify_grant_order`（只调用，不改）。
   - 目前只在 Fiona 的脸上验证过。
5. **验证**（Fiona_BaseBody）：
   - **转换**：15/15 步，1107 根骨，付与计算顺序 0 处违规，PMX 6.4 MB。
   - **DNA 拟合**：620 根骨，平均误差 0.38 mm。
   - **表情**：26 个逐个渲染检查，眨眼、单眼、笑眼、眉毛、あいうえお 都正确；「にやり」在 1.0 时脸颊鼓包，改成 0.8。
   - **头发**：
     - 用原来的 `hair` 预设时，头顶斜扫到侧面的长发束站着不动就滑下来盖到脸上（发梢 24 cm）；
     - 关掉头发和身体的碰撞后照样滑，排除了碰撞的原因；
     - 改成跟随头皮之后，站立时发梢最多 5 cm，四个方向看发型不变。
   - **胸部**：
     - 不加弹簧（模板原样）时：站立下坠 13°，跳舞时右侧上缘折出凹痕；
     - 弹簧 120：按 MMD 单位仍下坠 10°；
     - 弹簧 450：静止下坠 3°。
     - 「来杯好茶摇一摇」这支舞里，弹簧 450～1500 胸部都常被甩到限位，这是舞本身的效果。
     - 权重改成中心放大后，第 80、360 帧的变形消失。
   - **注意**：mmd_tools 按 0.08 导回米制时不改重力，Blender 里的物理预览比 MMD 硬得多。物理的判断都以 MMD 单位（导入缩放 1.0）为准。

## 2026-09-26 — FF7 Remake：PMX 加上 MMD 表情（游戏自己的表情姿势 + 口型数据，先在一个模型上试验）

1. **新增**：`export_ff7_pmx_blender.py --face-data <json>` 让 Remake 模型的 PMX 带上 43 个顶点表情——
   目 10（まばたき、笑い、ウィンク…）、眉 6、口 13（あいうえお、ん、ワ、にっこり…）和游戏整脸表情 14 个。
   形状全部来自游戏数据：`Motion/Player/PC0002_Tifa/Facial00/F_*`（25 个单帧、非叠加的表情姿势）和
   `LipSync/LipMap/Player/PC0002_Tifa/Tifa_Default`（HSFLipMap：aa/ee/oo/sh/fv/ln/bmp 七个口型的嘴部骨骼通道）。
   新脚本 `scripts/final/ff7_face_data.py`（从游戏提取表情数据，内含 unversioned 属性的 HSFLipMap 解析器）、
   `ff7_face_poses_blender.py`（在官方 PSK 骨架上取样姿势）、`ff7_face_morph_sheet.py`（逐个渲染表情对照图）。
   **Blender 插件 `scripts/blender_addons/ff7_face_morphs`（FF7 Face Morphs）**：侧栏 MMD 标签页里查找表情数据、
   分析模型、按 目/眉/口/其他 生成表情（每类可调强度）、预览、清除、一键后台导出带表情的 PMX、手动转换用的
   "转换前暂存 / 恢复并登记"；批量脚本调的是插件里同一个 `core.py`。说明：`docs/ff7-face-morphs.md`（原理）、
   **`docs/ff7-face-morphs-usage.md`（使用说明：MMD 里读模型 / 打表情关键帧 / 套 VMD、43 个表情一览、面板每个按钮、
   三种流程、命令行、常见问题）**、插件 README。
2. **用户操作**：先 `python scripts/final/ff7_face_data.py --out E:\game_export\FF7Remake\_meta\face\PC0002_Tifa.json`，
   再给 `export_ff7_pmx_blender.py` 加 `--face-data <json>`（可选 `--face-strength EYEBROW=1.5`）；或者在 Blender
   里启用插件（已用目录联接装进 Blender 3.6 的 addons），打开模型 .blend 点按钮。表情数据是游戏数据，放在仓库外。
3. **原理**：姿势换成"相对 C_FaceBase_a 的刚体变化"并换算到脸部坐标系；表情 = 姿势 × F_Idle01⁻¹（游戏平静脸
   不是绑定姿势：舌头差 5 mm）；按眼 / 眉 / 嘴区域取骨骼；在脸部骨骼并进头骨之前摆姿势、取蒙皮网格差值存成形态键。
   Convert_to_MMD5 的 `_bake_pose_delta_to_rest()` 会跳过带形态键的网格（FF7 全身一个网格，手臂会烘不上），
   所以 A 字姿势前暂存形态键、转换后恢复。不加 `--face-data` 时行为和以前完全一样。
4. **验证**：试验模型 `mod1707_PC0002_00_Tifa_Gantz_Basic_Suit_Skimpy_Hair_and_Ma` →
   `E:\game_export\FF7Remake\_face_trial\`（原 PMX 未动）：43 个表情，转换中脸部 0 位移，mmd_tools 读回面板正确、
   越界索引 0、"表情"框 43 项；撕裂 0、付与顺序 0、刚体 80 / 关节 64、静止漂移 0.9 cm；17 MB → 34 MB；
   舞蹈 VMD（meeynara手势舞）驱动眨眼 / 单眨 / 笑眼 / 口型，按峰值帧渲染确认。仓库脚本重新从游戏提取的数据和
   试验用数据一致（矩阵差 8e-5）。插件：后台 Blender 逐个调用按钮全部通过（暂存/恢复逐位相同，模拟转向 + 缩放后
   恢复误差 6e-8，清除不碰别的形态键，面板导出带眉 1.5 倍：眉表情正好 1.50 倍、其余与试验版相同、撕裂 0），面板
   draw() 用模拟布局检查无错；实际界面没在窗口里看过，也没在 MMD 本体里打开过。
5. **修正（写使用说明时发现）**：`.blend` 里已经生成过表情时，面板上取消的类别在导出时仍会进 PMX（mmd_tools 导出
   网格上所有形态键）。现在 `export_ff7_pmx_blender.py` 在生成前先清掉插件生成过的形态键（报告字段
   `face_morphs_cleared`）。验证：全部 43 个生成后取消"口""其他"再导出 → PMX 读回正好 16 个（目 10 + 眉 6），撕裂 0。
   另外统计了本机 `E:\Downloads` 的 320 个 VMD：246 个带表情关键帧，其中 217 个（88%）用到的表情这个模型全有。

---

## 2026-09-26 — CRISIS CORE –FINAL FANTASY VII– REUNION：模型列表 + 导出 .blend / XPS / PMX（新游戏），女性角色全部导出

### 新增 / 变化

- 新目录 `scripts/ccff7r/`（Steam 版，build 10871899，`E:\SteamLibrary\steamapps\common\CCFF7R`）：
  - `list_models.py`：直接从游戏容器列出 **266** 个模型——主要角色 34、召唤兽（DMW）3、NPC 41、敌人 121、道具 / 武器 67，
    标出已导出的；`--details` 读出顶点、三角面、材质槽、身高；全量清单写到 `E:\game_export\CCFF7R\_meta\model_list.md`；
  - `export_model.py`：CUE4Parse CLI 导 PSK + PNG + 材质实例 JSON → `build_blend.py`（Blender 3.6）建材质、渲全身和脸部预览、
    贴图打包 → `E:\game_export\CCFF7R\<组>\blend\<id>\<id>.blend`（按归档约定，目录可单独拷走）；一个模型 6–10 秒；
  - `export_model.py --xps --pmx`：再从 `.blend` 转 XPS（`export_xps_blender.py`，Blender2XPS）和 MMD PMX
    （`export_pmx_blender.py`，FF7 / Stellar Blade 那条转换链 + CCFF7R 骨架适配），PMX 转完自动导回 Blender 套舞蹈跑物理渲预览；
    `--preview-only` 只渲预览图不存 `.blend`（用来快速看一整类）；
  - `ccff7r_common.py`（路径、CLI 调用、包清单缓存、模型发现、名字表）、`tests/test_ccff7r.py`（12 个离线测试）、`README.md`。
- 全部 266 个模型的预览逐个看过，确认**女性模型 21 个**：主要角色 6（蒂法、爱丽丝、西丝妮 ×2、尤菲、吉莉安）、NPC 成年女性 10、
  女孩 4、敌人 1（女神米涅瓦）。这 21 个都已导出 `.blend` + XPS + PMX（`E:\game_export\CCFF7R\<组>\{blend,xps,pmx}\<id>\`），
  总览图 `E:\game_export\CCFF7R\_meta\female_models.png`。另有试验用的扎克斯 s12、萨菲罗斯 ×2、贝希摩斯、破坏剑（只有 `.blend`）。

### 用户如何操作

```
cd scripts\ccff7r
python list_models.py [--category named] [--find tifa zack*] [--details]
python export_model.py tifa [aerith ...] [--category named] [--force] [--views] [--xps] [--pmx]
python export_model.py --category npc --preview-only
```

一次性准备：AES key（`scripts\firstdescendant\find_aes_key.py` 对游戏 exe 和 `pakchunk0`，41 秒，存
`E:\tools\ccff7r\_keys\`，不进仓库）+ usmap（TheNaeem/Unreal-Mappings-Archive 的 `CCFF7R/Mappings.usmap`，存
`E:\tools\ccff7r\mappings\`）。详见 `scripts/ccff7r/README.md`。

### 实现原理与坑

- UE 4.27.2 IoStore，pak 索引 AES 加密，属性未版本化：不带 key CLI 列出 0 个资源，不带 usmap 每个包都是
  `Could not load standard asset`。社区 usmap 是 2022-12-17（发售后第 4 天）的，比当前 build 旧，但网格 / 贴图 / 材质实例
  都是引擎类，实测全部能解析。
- 每个角色文件夹一个 `SK_CH_<id>` + 一个 `_SW` 版：几何完全相同，只换了 `*_Lite` 简化材质，默认导主模型。
- CLI 按网格导出时材质文件是空的 `{}`（同 Rebirth）：另用 `-f json` 导网格和整条材质实例链，子覆盖父合并参数；1,945 个
  角色材质实例全部来自 8 类公共父材质（`MI_ch_*`，小写 ch），据此分 7 个家族还原。通道是在贴图上量出来的：standard 的
  MultiMask R = 金属度（破坏剑刃口、护肩包边、铆钉）、G = 粗糙度、B = AO；skin 的 R = 次表面量（皮肤 ≈0.58）；`_MM2` 的
  R = 自发光遮罩、G = 毛孔遮罩；眼睛贴图是完整眼球。
- 头发：实例的 `Brightness`（Tifa 3.35）是给 UE 头发着色模型补亮的，原样乘到 Principled 上黑发变中灰；对比渲染后用
  `Brightness^0.15`，高光 × 0.6。
- 武器（破坏剑、正宗、手里剑）是身体网格的一部分，跟随的 `wpn` / `pivot` 骨在绑定姿势里在原点，T 姿势下平躺在脚边 →
  拆成单独的 `<id>_weapon` 物体，预览不渲染它。
- CLI 并行导出：同一个包出现两次（两个通配符都匹配）会并发写同一个文件，`IOException` 后整批中止 → 先去重再用 `-c` 列表。
- 单位保持 UE 厘米，和 Rebirth / TFD 的 `.blend` 一致。
- XPS：骨骼是 HumanIK 命名，blender2xps 的别名表本来就认，直接映射成 XPS 标准骨名（姿势能套），×0.01 成米。
- PMX：HumanIK 名字对 MMD 槽位；镇民 / 村民 / 职员 / 女孩这类 NPC 骨架**没有脖子**（头挂在 `Spine1` 上）、没有手指脚趾 →
  补一根不带权重的 `Neck`（MMD 必须有 首）；`hi_face` 下的脸部骨（除两眼）并进头；Tifa 的 `L_bustB → L_bustA` 合成一根挂
  胸部物理（只有她有胸部骨）；转换器不认的缩写先改名（`skt` → `skirt`、`ribon` → `ribbon`、`mant` → `mantle`、
  `Cloth` → `Cloak`），`Roll` / `Sub` 扭转辅助骨标成四肢辅助骨。
- 女性判断：只有 Tifa 的骨架有胸部骨，不能靠骨骼；NPC 名字里 `b` / `d` 结尾的镇民、村民是女性（身高 168–170 cm），
  `a` / `c` 是男性（184–187 cm），最后以预览图为准。

### 验证

- 9 个 `.blend` 用 `scripts/archive/blend_selfcheck.py` 自检：外部引用 0（贴图全打包）。
- Tifa：全身 6 个角度 + 脸部 4 张特写；头发亮度 / 高光做了 4+4 组对比；靴子的橄榄棕是贴图本色（UV 取样 65/56/36）。
- 6 个模型的衣服材质逐面取 MultiMask R：80–100% 的面 < 0.1，金属件（扣子、手里剑、刃口）> 0.65。
- 女性 21 个：`.blend` 21、XPS 21、PMX 20。20 个 PMX 的网格撕裂全部为 0、骨骼继承顺序冲突 0，导回 Blender 套舞蹈跑物理
  逐个看过（总览 `E:\game_export\CCFF7R\_meta\female_pmx_check.png`）；Tifa 两侧胸部物理，爱丽丝 66 / 西丝妮 48 / Tifa 42 个刚体
  （头发、裙摆、项链），尤菲的短发是单节骨、头上的丝带在头部下面，都没挂上物理。米涅瓦**没有 PMX**：翅膀、旗帜、弓的骨骼
  前后伸得比身高还远，ROE 转换器的方向检查（`bake_rig_transforms`：骨头 Z 跨度 < Y 跨度就拒绝）判她不是站立的——她是一整座
  全身甲 Boss，MMD 骨架套不上，只出 `.blend` 和 XPS。西丝妮的手里剑（`tian_weapon`）不进 XPS / PMX。21 个共 2.25 GB。
- `python -m unittest discover -s scripts/ccff7r/tests`：12 个测试通过。

---

## 2026-09-26 — FF7 Rebirth：眼睛「大黑瞳」修复（虹膜贴图放大 2 倍）+ 借用材质从游戏重建

### 新增 / 变化

- 修复：Rebirth 所有「眼白 + 虹膜」拼法的眼睛，瞳孔几乎占满虹膜、只剩一圈细边（Tifa、Aerith、Cloud、Sephiroth……
  全部如此，Remake 没有）。`ff7rebirth_tools.py` 给虹膜贴图加一套以中心放大 2 倍的 UV（`FF7RB_EyeIrisUV`），
  虹膜/眼白分界 0.18–0.22 → 0.225–0.25；导 FBX/GLB 时的眼睛烘焙（`export_ff7rb_model_blender.py`）同样处理。
- 修复：Vincent 的眼睛材质 `PC0011_00_EyeL / EyeR` 没被认成眼睛，虹膜铺满整颗眼球。
- 新脚本（`scripts/final/`）：
  - `fix_ff7rb_eyes.py`：修已经导出的 `.blend`（只补节点，原地保存，`--backup` 先备份原件）；
  - `ff7rb_rematerialize.py`：从游戏重建 `.blend` 里指定的材质（`--material` / `--no-base` / `--no-record`）——
    模型借用别的角色目录的材质实例时导出没有材质表、贴图是按文件名猜的；
  - `render_eye_closeup.py`：统一相机和灯光给眼睛拍特写 + 列出眼睛材质的节点和贴图。
- `export_ff7_pmx_blender.py`：`.blend` 里打包的贴图先写到临时目录再导 PMX，存 `_converted.blend` 前再打包回去
  （从 E 盘归档直接导 PMX 时整张脸是洋红色）。
- `ff7rb_cli_export.py`：`.usmap` 在 D 盘找不到就用 E 盘归档里那份。
- E 盘归档（`E:\game_export\FF7Rebirth`）已处理：98 个 `.blend` 里 70 个修了眼睛；Vincent、PC0010_10 Sephiroth 变身形态
  （8 个材质）、PC0000_17 Cloud Loveless 无面具（10 个材质，原来整个模型是灰的）从游戏重建；Tifa #817 的 8 个 mod
  重导 XPS / PMX；画廊预览图和缩略图重渲。原件备份在 `E:\_backup\ff7rebirth_eyes_20260926\`（73 个，约 7 GB）。

### 用户如何操作

```
python scripts\final\fix_ff7rb_eyes.py <blend 或目录> [--backup <目录>] [--dry-run]
python scripts\final\ff7rb_rematerialize.py <blend> --no-base --no-record [--backup <目录>] [--dry-run]
blender -b X.blend --factory-startup --python scripts\final\render_eye_closeup.py -- --out <目录>
```

新导出的 Rebirth 模型不用再修（`ff7rebirth_tools.py` 已经按新做法生成）。详见 `docs/ff7rebirth-eye-fix.md`。

### 实现原理与坑

- Rebirth 的眼睛材质（`RMI_Surface_Eye_Migration` → `RM_Surface`，静态开关 `Eye_` / `EyeMigration_`，没有标量参数）
  用两套贴图：眼白 `Common_Eye_Player_C` 贴在眼球 UV 上，`IrisColor` / `IrisNormal` / `IrisOcclusion` 是只有虹膜、
  铺满整张的图。眼球网格只有一套 UV，缩放写在着色器里。
- 倍数是量的：Remake 的同名 `PC0002_00_Eye_C` 是整只眼睛（瞳孔边缘 UV 半径 0.068、虹膜外缘 0.245），Rebirth 的虹膜图
  瞳孔边缘 0.135、虹膜铺到 0.5；两边眼球 UV 布局和几何一致 → 2 倍，0.5 / 2 = 0.25 正好落在 Remake 的虹膜外缘。
- 借用材质：FModel 只写模型自己目录下的材质表；`ff7rb_rematerialize.py` 用 CLI 列表按名字找到材质实例，
  沿用 `ff7rb_cli_export.fix_materials` 重建表、导出贴图，再调用批量导出同一个 `prepare_material`。
  全量检查后，其余缺底色的材质（SOLDIER 装的发光件、mod 借用的 Tifa 耳环）在游戏表里本来就没有底色贴图。
- 归档后的 `.blend` 贴图是打包的：mmd_tools 导 PMX 按文件路径拷贴图，拷不到就只剩现烘的几张（洋红脸）；XPS 不受影响。

### 验证

- 眼睛特写（同一相机、灯光）修前 / 修后，Remake 同角色对照：Tifa、Aerith、Cloud、Sephiroth（竖瞳）、Vincent、
  Sephiroth 变身、Cloud 17；修后瞳孔大小与 Remake 一致。
- `fix_ff7rb_eyes.py` 幂等（第二遍 already ok），文件只多约 3 KB，仍是不压缩的 `BLENDER-v306`，无 `.blend1`。
- Tifa #817 的 8 个 PMX：撕裂 0、付与顺序违规 0、静置漂移 0.9 cm、PMX 贴图表每项都在，`preview_gaze.png` 目检。
- 单元测试 21 个通过（新增：虹膜按倍数采样、贴图边缘落在遮罩外缘、EyeL/EyeR 是眼睛而 Eyebrow/Eyelash 不是）。

## 2026-09-26 — 文档：Vindictus Fiona 全手工导出教程（游戏文件 → Blender → XPS / PMX）

### 新增 / 变化

- `docs/vindictus-fiona-manual-export.md`：以 `Fiona_BaseBody` 为例，每一步都在图形界面里手工完成，覆盖：
  - UE Viewer 解包（UE 5.3、key 从文件读、三个包的路径）；
  - Blender 手工组装：导入 PSK、素体转正、合并骨架、切旧头保留 T 恤、照 `.props.txt` 建材质；
  - 修脖子：用修改器做到和 `fix_basebody_neck.py` 一样的效果；
  - 把 Biped 身体和 UE 脸并成一副骨架；
  - Blender2XPS 导出 XPS；
  - Convert to MMD 5 + mmd_tools 导出 PMX。

  每节都写了对应的自动脚本，最后是常见问题表。`scripts/vindictus/README.md` 加了链接。
- 教程新增 6.10「直接从 XPS 转 PMX」，从 XNALaraMesh 导入开始：
  - 先清掉骨架缩放；
  - 自动识别后要改 4 行槽位：センター、下半身、頭、目；
  - 一键转换后在左下角面板取消勾选「自动识别骨架」，状态栏应显示 15/15 步，16/16 说明槽位被盖掉了；
  - 材质不用改，贴图自动带上。
- `scripts/vindictus/fix_basebody_neck.py`：
  - 命令行加 `--face` / `--body`，可以对物体名不同的手工组装文件跑；
  - 旧身体的三角面改存普通元组，不再引用网格数据。输出不变。

### 验证

- 在 Blender 3.6.15 后台，用 GUI 按钮调用的同一批操作符，把第 2、4、5、6 节的关键步骤重放了一遍：
  - 骨数和自动构建一致（1027）；
  - 并成一副骨架后，XPS 标准骨名都落在 Biped 骨上；
  - Convert to MMD 5 15/15 步，PMX 回读 1088 根骨、高 21.9。
- 第 3 节在没做脖子修复的构建上重放，和脚本结果对比：各段偏移中位数相差 < 0.06 cm，外沿都压在旧皮下 0.05 cm，
  贴图、白模渲染看不出差别。
- 脚本改动前后，同一输入的输出逐位一致；在手工组装的文件上用 `--face/--body` 跑通。
- 6.10 用归档的 `Fiona_BaseBody.xps` 重放：
  - 转换：15/15 步，1099 根骨，0 个权重孔；
  - PMX 回读：1103 根骨，高 21.90，9 个材质都有贴图；
  - 缩放没清就转：PMX 有 214.8 单位高；
  - 摆姿势：抬臂、抬腿时被拉长的边，原始 XPS 和转换后一样多（如抬臂 60° 都是 9 条），来自源权重；
  - 撤销后改过的槽位能恢复：在有界面的 Blender 里验证过。
- 没实测的部分（UE Viewer 对话框、GUI 里手搭材质、両目、胸部物理、在 XPS / PMXEditor / MMD 里查看等）在文档里逐条标了「未实测」。

---

## 2026-09-26 — 导出归档：D 盘各游戏的导出按「游戏\角色\格式\造型」搬到 `E:\game_export`

### 新增 / 变化

- 新目录 `scripts/archive/`：`archive_exports.py`（归档、自检、目录清单、D 盘可删除清单、改画廊链接）、`games.py`
  （15 个游戏的规则：产物在哪、归到哪个角色 / 格式、哪些是能重新生成的中间产物）、`blend_selfcheck.py`、
  `blend_package.py`、`tests/test_archive.py`、`README.md`。
- `E:\game_export` 现在有 14 个游戏、1,589 个造型（按格式分共 1,914 个目录）、163 GB：Vindictus 31、The First Descendant 14、
  Throne of Desire 17、DOA6 64、DOA5LR 291、FF7 Remake 45、FF7 Rebirth 98、Stellar Blade 151、VaM 68、NARAKA 517、
  HoneySelect 2 66、Venus Vacation PRISM 9、Hotel VIP 8（2D）、Rise of Eros 210。每个造型目录都能单独打开。
- `E:\game_export\D盘可删除清单.md`：D 盘 22 个导出目录都可以整个删，能腾出约 257 GB（`D:\ff7_mods` 的 153 GB 是 FF7 Rebirth
  游戏 pak 的硬链接，删了只腾 2.8 GB；`D:\roe_exports` 标了“ROE_pmx 窗口还在用”）。`D:\vindictus_exports`、
  `D:\vam_imports\FionaDF` 已由用户删除。
- NARAKA：E 盘原来的 `outfits\<服装>` 同盘移动成 `NARAKA\<英雄>\blend\<服装>`（495 套），列表页链接一并改好。
- 12 个画廊页（doa5lr、doa6、final、final/html_rebirth、firstdescendant、honeyselect2、hotelvip、riseoferos、stellarblade、
  throneofdesire、vam、vindictus）里指向 D 盘的图片 / 模型链接改成 E 盘的归档位置。
- `scripts/vam/README.md`：`bring_to_vam` 的源 `Fiona.blend` 改成 E 盘路径。

### 用法

```powershell
cd scripts\archive
python archive_exports.py --list
python archive_exports.py <游戏> --dry-run      # 看分组
python archive_exports.py <游戏>                # 或 all；新导出了角色就再跑一次，只拷新的 / 改过的
python archive_exports.py --report              # 删 D 盘之前刷新可删除清单
python archive_exports.py --relink              # 画廊重新生成后把链接再指回 E 盘
```

### 实现与兼容性

- 只拷不删。边拷边算 md5，写 `.part` 再改名、读回再比；拷贝前后源文件大小 / 修改时间变了（别的窗口在写）就不记账。
  账本 `<游戏>\_meta\ledger.json`，重跑按大小 + 修改时间跳过。
- 自检在 E 盘这份上做：Blender 打开每个 `.blend`，`blend_paths(packed=False)` 的每个外部文件都得在造型目录里；
  `.xps` / `.mesh` / `.pmx` 解析贴图表；VaM 查 `Custom/` 引用。缺的文件换算回 D 盘看：D 盘也没有 = 源文件本来就缺（提醒）。
- 贴图外链的 `.blend`（FF7 Remake、各 PMX 目录的 `_converted.blend`、ROE 的跳舞场景）在 Blender 里把外部贴图 / 声音收进
  造型目录后另存；按字节拷的 `.blend` 自检发现还指向目录外时自动改走这条路（ROE f10 / g10）。
- 可删除清单扣掉硬链接（nlink > 1），两小时内有写入的目录加粗提醒。
- 坑：Blender 3.6 的 `bpy.utils.blend_paths(packed=...)` 文档写反了（`packed=False` 才跳过已打包数据）；VSE 声音轨自己
  还存着一份旧路径，只能按新路径重建声音轨；VaM 目录名里的 `[Looks]` 会被 `glob` 当成字符集；打包时存两次会留 `.blend1`。

### 验证

- `python scripts\archive\tests\test_archive.py` → `ARCHIVE_TEST=PASS`。
- 1,914 个造型目录自检全部通过；从 E 盘打开 FF7 Remake 的 Cloud（打包过贴图）和 ROE 的 f10（自动补救过）渲染，贴图完整。
- 重跑同一个游戏时所有文件都跳过；NARAKA 两个列表页 1,070 个相对链接改到新位置。
- 之后按用户要求删掉了除 `D:\roe_exports` 以外的 23 个 D 盘目录（删之前逐个再核对一遍：每个文件都已归档且没改过、
  或是登记过的中间产物，没有 junction / 符号链接，17 小时内没有写入），D 盘可用空间 97.7 GB → 311.9 GB。

### 同时修了：Vindictus `Fiona_BaseBody` 的脖子接缝

- 用户看了归档后的 `Fiona_BaseBody` 让再检查一下。归档本身没问题（E 盘 29 个文件和 D 盘原件 md5 一致），毛病在
  09-13 的构建：新脸自带的颈部 / 锁骨“围兜”和旧身体互相穿插（前面浮在外面，穿着 T 恤时胸口一块方形肤色；后背沉在
  里面），按权重切旧脖子时把 T 恤领口的 6 个顶点也切了，旧脖子皮和 100 个旧脸碎面露出来。
- 用户的要求：这个素体要能脱掉 T 恤当裸体用，身体本身必须完整。前两轮都被否掉——第一轮按领口高度切掉整片围兜
  （“脖子还是不对呀”，领口两侧各一条深色带）；第二轮按遮挡删（“把白衣服去掉，只看身体，脖子缺了一部分”）。
- `scripts/vindictus/build_blend.py`：`cut_legacy_head()` 不再切衣服层（材质 `inner`）；随后调用新脚本
  `scripts/vindictus/fix_basebody_neck.py`：`fit_face_to_body()` 把围兜按身体骨骼权重贴到旧身体表面（过渡带平滑、
  外沿压进旧皮下面由旧皮盖住），重写挪过的顶点的自定义法线，删掉被围兜盖住的旧身体面和旧脸残片（删面前后旧身体的
  法线原样写回）；材质建好后 `match_bib_tone()` 逐顶点匹配肤色（顶点颜色 `bib_tone` + Mix MULTIPLY）。原理和
  试错过程见 `scripts/vindictus/README.md` 和脚本开头。脚本也能单独修已经构建好的 .blend；环境变量
  `VINDICTUS_NO_NECK_FIT=1` 关掉这一步（调试用）。
- 第三版之后又修掉三处：按权重只贴一半留下的后背凹坑、没重写法线造成的后背围兜下沿弧线（挪完顶点后围兜和身体的
  法线差 18°）、围兜外沿浮在旧皮上从侧面贴着肩膀看的一道细黑线；最后把过渡带拉宽并平滑，脖子根的折痕变柔和。
- 验证：藏掉 T 恤和穿着两种状态，正 / 3/4 / 侧 / 后 / 俯视各看 70 cm 全身、45 cm 85 mm 近景和肩膀 7 cm 特写，材质效果、
  白模、按材质上色都干净；贴好的围兜和旧身体法线差 0°，旧身体其余部分的法线变化 < 0.05°。
- 重新解包（`export_model.ps1 Fiona_BaseBody -Force`）并构建，重新归档到
  `E:\game_export\Vindictus\Fiona\blend\Fiona_BaseBody`（09-13 的原版备份在 `Vindictus\_meta\backup\Fiona_BaseBody_2026-09-13`），
  画廊缩略图一并更新，临时的 `D:\vindictus_exports` 归档后删掉。
- 之后按用户要求导出 XPS（先按手工教程第 4 节把 Biped 身体和 UE 脸并成一副骨架），摆姿势时发现左肩领口有皮肤从
  T 恤里穿出来：围兜只贴了形状，权重还是脸的。`fix_basebody_neck.py` 加了两步——贴好的围兜改用旧身体在同一点的
  骨骼权重（过渡带按 t 混合，领口附近按离衣服的距离用身体权重），T 恤在盖住围兜的地方往外放到至少 4 mm（XPS 每顶点
  只存 4 个权重，围兜插值来的权重被截断后会多偏 2 mm 左右）；V 领下面过渡带里 8 个离衣服不到 2 mm 的顶点往里收。
  静止姿势的形状、法线、肤色都不变。重新构建、归档。
- 用户让检查眼睛：眼球、虹膜、瞳孔、眼皮贴合都正常，**睫毛发白**。原因在 `build_blend.py` 的材质分类顺序——睫毛
  实例（`M_EyeLash_HigherLODs_Inst`）有 `ODI Map`，先命中了头发规则，接了头发的发根→发梢渐变却没有 FR 贴图驱动，
  一直是中间的浅棕色。改成眉毛 / 睫毛的判断放在头发前面，Base Color 用实例里的 `Color`（0.0039，接近黑）。
  Fiona_BaseBody 已重建、重新导出 XPS 并归档（烘焙出的睫毛贴图 RGB ≈ 13/255）。归档里另外 15 个用 Fiona 脸的模型
  （Fiona、PCF_001～010、PCF_001_Temp、PCF_012、PCF_067、Shiningwill_legacy）和它们的 XPS 也是白睫毛，等用户决定是否批量重建；
  Lethita、PCM_BaseBody 本来就对。
- 新的 XPS：`E:\game_export\Vindictus\Fiona\xps\Fiona_BaseBody\`（1013 骨、9 个部件、高 1.75，警告 0，脸部皮肤烘焙时
  把肤色修正一起带进贴图）。验证：用 XNALara 导入插件读回 Blender，静止穿着 / 脱掉 T 恤、弯腰 + 转头 + 抬左臂的
  姿势都渲染检查；Blender 里 30 个姿势（每只手臂三个轴 ±45°、锁骨、头、脊柱）从 T 恤外往里打射线，脸 / 围兜穿出
  从 19 处降到 2 处（都在手臂绕自身轴拧 45° 的极端姿势），旧身体本身在这些姿势里穿 T 恤的地方远比这多。

---

## 2026-09-25 — FF7 Remake / Rebirth：GANTZ 主题 mod 导出到 Blender / XPS / PMX，Rebirth 画廊补齐 85 个

### 新增 / 变化

- 两作 Nexus 上 GANTZ 主题的 4 个 mod（Remake #967、#1707；Rebirth #817、#1613）共 11 个文件，导出成 21 个
  `.blend`（Remake 8、Rebirth 13），其中 19 个再出 XPS 和 PMX（附加包单独套在原版上的 2 个只进画廊）。
- 新脚本（`scripts/final/`）：`nexus_mod_batch.py`（公开 GraphQL 选文件 → 浏览器下载清单页 → 从下载目录复制解压）、
  `ff7_mod_export.py`（mod → .blend + 画廊条目；Remake 单独挂载 + glTF 兜底，Rebirth CLI 暂存目录，含 DRESSCODE 插件 mod，
  `--combine` 附加包组合）、`ff7rb_cli_export.py`（Rebirth 无界面导出 + 材质表重建）、`export_ff7_pmx_blender.py` +
  `ff7_mod_pmx_batch.py`（FF7 → PMX + MMD 预览）、`cue4parse_ff7_mod_tangents.patch`（CUE4Parse 读 mod 网格）。
- Rebirth 画廊 71 → 85：FModel 读不了的 13 个 Player 主模型 + 红十三全息版改走 CUE4Parse CLI，Player 主模型全齐。
- Remake 画廊加「mod」分类：GANTZ 这批 + 8 月手动导出的 zzTifaNudeNatural；两个画廊的 mod 卡片带 Nexus 链接和
  XPS / PMX / PMX 舞蹈预览链接。
- 现有工具的改动：`validate_ff7remake_model.py` 加 `--overlay-root`、能导入 glTF；`ff7rebirth_tools.py` 认
  `OxygenSaturation`（血迹贴花颜色）、薄玻璃壳和无光照全息材质、读材质表里的父链；`export_ff7rb_model_blender.py`
  认 `FF7RB_EXTRA_ROOTS`；两个 `collect_manifest.py` / `make_gallery.py` 读 mod 条目和 CLI 路线结果。

### 用户如何操作

见 `docs/ff7-nexus-mods-export.md` 第 8 节命令速查。产物在 `D:\ff7remake_exports\mods\`、`D:\ff7rebirth_exports\mods\`
（各自的 `xps\`、`pmx\` 子目录），画廊 `scripts/final/html/index.html`、`scripts/final/html_rebirth/index.html`。

### 实现原理与坑

- mod 网格：Remake 的专用 UE Viewer v8 对四个 GANTZ 网格都报 `LODModels.Num() == LODInfo.Num()`，自动走 FF7R-mesh-importer；
  Rebirth 的 mod 网格是原版 UE 4.26 烘的 8 字节切线，CUE4Parse 只认 SE 的 4 字节压缩切线（`RawArray item size mismatch:
  expected 8, serialized 4`），补丁按元素大小分流，重编的 CLI 在 `E:\tools\cue4parse_cli_ff7`（.NET 10 SDK 装在 `E:\tools\dotnet`）。
- CLI 写的材质 JSON 全是 `{}`：沿材质实例父链重建，**必须带上基础材质的贴图参数默认值**，否则 worker 把头发的透明遮罩
  猜给了头和上衣，脸是透的。
- DRESSCODE 插件挂在 `End/Mods/<插件>/Content`，CLI 却按对象路径写文件；网格在 MetaData 目录；condition 辅助网格跳过。
- PMX：SE 骨骼槽位、4 节脊椎并 3 节、104 根脸部骨并进頭（暂无表情 morph）、眼球骨直接用、胸部物理骨的支点从脊椎后
  12 cm 挪到各自胸部里 8 cm、`*_Spo` 不进布料物理、TheWolfster 两个战斗服的大腿护甲从裙摆骨转给大腿（`--skirt-to-legs`）。
- Remake 透明遮罩：.mat 不带参数名，#967 整套衣服所在材质引用的 `MarineCharm_A` 其实绑在 `DetailOpacity`（不透明着色器的自发光细节遮罩），当透明度后全身被挖空；改为 `umodel -dump` 读材质实例参数名（`material_params.json`），只认 Opacity / Coverage / Alpha 类参数。破洞要用绿色背景渲染才看得出来。
- 下载：Nexus 新存储的文件名是 `名 模组号 版本 时间 随机串.ext`（空格），和旧的连字符格式都认；E:\Downloads 只复制不动。
- blender2xps 骨骼别名表补了 SE 命名（blender2xps 仓库单独提交），XPS 姿势能套上。

### 验证

- Blender：21 个 mod 模型 + 14 个 CLI 补导模型逐张看预览（脸部特写两轮：透明脸、Reika 白眼、DRESSCODE 版眼睛都修过）。
- XPS：19 / 19 导出成功，身高 1.726。
- PMX：见 `docs/ff7-nexus-mods-export.md` 第 5 节的结果表（撕裂、付与顺序、静止漂移、刚体数），舞蹈帧与大腿护甲特写目检。
- CUE4Parse 补丁不影响官方网格：蛤蟆 psk 与 0.2.0 发布版逐字节同大小。

## 2026-09-25 — NARAKA: BLADEPOINT：全部女性外观批量导出 + 并行批导脚本

### 新增 / 变化

- 新增 `scripts/naraka/batch_export.py`：按家族切成每批不超过 12 套，每批一个 `export_model.py` 进程，默认 8 路并行；
  空闲内存低于 `--reserve` 时不开新批，已导出的跳过，失败的最后各重试一次；汇总写 `_logs\batch_summary.json`，
  列表页在全部结束后写一次。
- `export_model.py` 加 `--no-html`（并行的各批不同时写同一个列表页）。
- 17 位女性英雄的 495 套外观全部导出到 `E:\game_export\NARAKA`（`.blend` + 四视图预览 + 列表页）。
- 文档：`scripts/naraka/README.md` 新增「并行批量导出」、补验证结果和「稀有」变色皮肤的限制；
  `docs/naraka-bladepoint-extraction.md` §4 补批量导出的内存问题，§6 写稀有皮肤的规则文件结构。

### 用户如何操作

`python scripts\naraka\batch_export.py --sex f --out E:\game_export\NARAKA`（`--dry-run` 只看分批；`--jobs` / `--chunk` /
`--reserve` 调并行度和内存；中途断了原样再跑一次即可）。

### 实现原理与坑

- 一个进程会留着打开过的全部 bundle，内存随导出数量上涨，所以分批、多进程；12 套一批峰值 2.25 GB。单个进程是
  单线程 Python，8 路并行时 CPU 也只占 2 成左右。
- 「稀有」变色皮肤（`assets/design/rareskin/<外观>_rule.asset`，女性 11 套）的颜色在游戏里按每件物品的 8 位编号
  抽取，规则经各皮肤自己的 shadergraph 生效，没有还原，导出的是底色（偏灰白）。

### 验证

495 / 495 成功，26 分钟，共 41 GB。只有沈妙 `lv_s14` 的发型有 8 根骨按最近位置配上（偏 4.2–4.4 cm，预览看不出）。
按家族拼的 17 张缩略图总览（`_list\overview\`）逐张看过，没有坏的。

## 2026-09-25 — VaM：把游戏角色整套搬进 VaM（直接写物品，不经过创作器）——Vindictus Fiona

### 新增 / 变化

- `scripts/vam/` 新增一条「游戏角色 → VaM」的线：
  - `bring_to_vam.py`：流程（profile `fiona_df`）；
  - `vam_items.py`：`.vam / .vaj / .vab` 与 morph（`.vmi / .vmb`）的写出；
  - `face_fit.py`：脸（头部 morph、脸部贴图、眉毛、虹膜）；
  - `blender_dump_skinned.py`：从 `.blend` 导出蒙皮网格、骨骼、材质，`--bake` 把程序化材质的底色烘成图；
  - `blender_preview_items.py`：在 Blender 里按 VaM 的规则重建（物品从 `.vab` 的包裹记录重建，morph 可叠加，贴上预设的
    脸和眼睛），渲预览和缩略图。
- Vindictus: Defying Fate 的 Fiona 已装进 VaM（作者 `VindictusDF`）：
  - 四件盔甲 + 头发，直接出现在衣服 / 头发列表里；
  - 体型 morph `Fiona DF Body` 和头部 morph `Fiona DF Head`；
  - 脸部 / 眼睛贴图；
  - 外观预设 `Preset_Fiona DF`，底模 Evey。
- 9-06 那条 `.duf` 路（`import_to_vam.ps1`）保留，它产出的只是创作器的输入。

### 用户如何操作

VaM 里选一个女性 Person → Appearance → Presets → `VindictusDF` → `Preset_Fiona DF`。脱掉盔甲时把 morph
`Fiona DF Body` 调回 0（它是只为穿盔甲准备的收缩体型）。重新生成或换角色见 `scripts/vam/README.md` §9：
先跑 `blender_dump_skinned.py`（带 `--bake <眼球材质>`），再跑 `python bring_to_vam.py --profile fiona_df --install`。

### 实现原理与坑

- **物品格式**：`.vab` 的接缝映射表是三元组；包裹记录是「三角形 + 三个顶点 + 法线/切向框架里的 6 个系数」，三角形按
  Unity 子网格顺序编号。本机 224 件不带布料模拟的物品用 `write_vab` 重写，与原文件逐字节一致。
- **静止体 morph**：盔甲往外推会把硬甲片推瘪、裙甲外翻，所以反过来把 G2F 往里收到每件衣服的间隙以内，存成
  `Fiona DF Body`，物品对着它算包裹，预设开到 1，盔甲原样重建。
  - 收缩上限按皮肤材质分部位，并按到骨轴的距离封顶。
  - 衣服点固定在起始身体的三角形上，大三角形内部也加采样点。
  - 皮肤这一侧也要查：衣服点只推它锚定的三角形，乳头尖旁边的乳晕原本还在胸甲前面 17 mm。
  - 收缩方向用平滑过的法线场；耳朵最多收 3 mm。
- **包裹记录的朝向**（修了第一阶段的 bug）：记录的法线按皮肤顶点法线定朝向，VaM 是在当时的身体上定的。
  - 静止体收得深，部分三角形翻面或与顶点法线接近垂直，用基础身体法线算的记录在 VaM 里朝向反了。
  - 第一阶段装进去的五件共 952 个顶点被甩到皮肤另一侧（最远 20 cm），耳边头发炸开就是它。
  - 现在按静止体自己的法线算，并只锚在三种形状下朝向都明确的三角形上；流程最后用写出去的 `.vmb` 和 `.vab` 自检。
- **脸按地标来**（9-06 试过最近点投影，会把鼻子剪掉）。
  - 步骤：G2F 从材质岛找地标、Fiona 用 MetaHuman 的 `FACIAL_*` 骨 → 相似变换（保留 VaM 的头大小）→ 薄板样条
    → 由粗到细的表面贴合。
  - 贴合的三条护栏：
    - 朝向差超过 60° 的点对不拉（否则嘴唇翻折）；
    - 耳朵不拉，跟着周围走（投上去会皱成一团）；
    - 最后把翻面处的位移调和平均清零。
  - 睫毛、泪线、口腔跟着附近皮肤走。眼球整体平移，morph 里写 `lEye/rEye` 的 BoneCenter（已拿作者们的 morph 标定：
    米、VaM 轴）。
- **脸部贴图**：烘到 G2F 的 Face/Lips/Nostrils 上，每个像素取 Fiona 皮肤的最近点、按她的 UV 采色。
  - Fiona 在发际线上画的深棕「发底」换成底模皮肤并羽化，否则金发下露黑发根。
  - 外缘一圈把颜色过渡到底模的：脸在耳朵、脖子、头皮处接的是 Evey 的躯干贴图。
  - 眉毛发片在 G2F 的 UV 空间里重新光栅化，按 ODI 覆盖率叠上。
  - 虹膜：Fiona 的眼球材质是程序化的，先用 Cycles 烘出底色，再按「瞳孔边 → 虹膜外缘」的半径映射进底模的眼睛贴图。
- **最近三角形搜索**：2048 贴图一次查 290 万个点，现在分块，不分块要 3.5 GB。密网格的格子用 1.5 倍中位边长，与 64 候选
  暴力搜索逐点一致，快约 4 倍。
- **顺手修的旧文档**：本文件 TFD 与 ROE 两节有六行路径（`D:\tfd_exports\blend`、`scripts\firstdescendant`、`.\find_aes_key.py`、`\aes_key.txt`、
  `D:\roe_exports\j01\blend`）在早先写入时，反斜杠转义被吃成了制表 / 退格 / 换页 / 响铃 / 回车字符，已改回。

### 验证

- **写出与自检**
  - `write_vab` 对本机 224 件物品逐字节一致。
  - 流程末尾的自检：用写出去的两个 `.vmb` 叠出身体、从 `.vab` 重建五件，全部在 0.3 mm 表面偏移之外
    ≤ 0.002 mm。同一检查对第一阶段装进 VaM 的版本报出 952 个顶点偏出 5 mm 以上。
- **头部拟合**
  - 地标残差中位 3.3 mm，表面贴合后中位 0.04 mm。
  - 脸、嘴唇、鼻孔、耳朵、头皮、睫毛、脖子全部 0 翻面；耳朵边长比最大 2.4，改前 11.6。
  - 头部 morph 8836 个顶点。
- **脸部贴图**：290 万个像素到 Fiona 皮肤中位 0.15 mm；眉毛 3592 片全部贴皮。
- **胸甲遮挡**：从正面看，194 个乳头顶点全部被挡住；改前有 50 个露在外面，最远 17 mm。
- **Blender 预览目检**：全身正 / 侧 / 背、头、脸三个角度、手 / 胸 / 脚特写，按 VaM 规则重建、贴预设贴图。
  - 头发不再炸开，耳朵干净。
  - 胸甲不透肉。
  - 虹膜是 Fiona 的绿褐色，眉毛、疤、痣都在。
- **已知问题**：靴子为高跟设计，脚趾从护脚甲前端下露出。
- **尚未在 VaM 里亲眼看过。**

## 2026-09-25 — Stellar Blade：Gantz Reika（CNS mod）导出 + PMX 头发物理修复 + 画廊列出 XPS / PMX

### 新增 / 变化

- 装上 Nexus mod 3561「Gantz Reika (CNS)」（Hawkins）：`SB\Content\Paks\~mods\Hawkins_GantzReika\`。这是 CNS 类 mod，
  新增一套服装、不顶替原版；游戏里要看到还得装 UE4SS for Stellar Blade 与 CNS（mod 1496）。
- 两个版本（A 全套战斗服、B 露肤版）导出 Blender（`packages\Eve_Mod_GantzReika_A|B\`）、XPS（`xps\…`）、PMX（`pmx\…`）。
- `build_standalone.py`：`_ORM` 与 `_ARM` 同样处理（G 粗糙 / B 金属），皮肤 `_ORSS` 取 G 作粗糙度，`Emissive` 接自发光。
- `export_pmx_blender.py` 修两处头发物理（`anchor_hub_roots()`、`release_rest_overlaps()`），Vindictus Fiona 与 Gantz A / B 全部重导。
- 新增 `preview_pmx_blender.py`：带物理导回 PMX，出 `preview.png` / `_morphs` / `_gaze` / `_dance`，并报告静止 60 帧的链根漂移。
- 画廊卡片列出 XPS / PMX 路径和四张回读预览链接，附录新增「Nexus 服装 mod → Blender / XPS / MMD」一节。

### 用户如何操作

见 `scripts/stellarblade/README.md`「Nexus 服装 Mod」（含 CNS 小节）与「导出 MMD（PMX）」；PMX 导完再跑一次
`preview_pmx_blender.py` 看四张预览。

### 实现原理与坑

- CNS mod 的资源在 `/Game/OutfitMods/<名>/`，`*.dekcns.json` 的 `OutfitPaths` 列出各变体网格；UE Viewer 照常导，
  每个变体按普通服装组装（网格只到脖子，用 Eve 的 Face_003 + 发型 + 马尾）。
- 头皮头发的根骨 `Hair_Root`（「頭」下，带 4 条刘海 + 2 条侧发链）被 mmd_cloth_physics 建成纯物理刚体，不动站着 60 帧就沉
  12 cm、跳舞时像光头 → 「父骨固定、自己动态、下面 ≥2 条动态链」的分叉根改成跟随骨骼（马尾第一节 `Ab-TL-HairB01` 同理）。
- 马尾上段的 `HairTail_Root` 静止时就嵌在头部碰撞球里 9.1–9.4 cm，一开物理就被顶开 → 静止时嵌进会碰撞的跟随骨骼碰撞体
  超过 2 mm 的动态刚体，把那个碰撞组加进它的不碰撞列表。
- 预览的坑：`import_vmd(margin=0)` 让第一帧从静止姿势直接跳到舞蹈姿势，关节把每条头发链猛拽一下，之后整段都像头发坏了
  （刘海翻上头顶、马尾甩离头部），模型本身没问题；预览改用 30 帧 margin。Fiona 第一版的舞蹈预览其实已经拍到光头，当时没看出来。

### 验证

三个 PMX：撕裂 0、付与顺序违规 0、权重空洞 0、`stray_recipients` 空、26 个 MMD 表情；导回 Blender 静止 60 帧链根最大漂移
1.1 cm（修前 12 cm），跳舞 4 帧、12 个表情、5 个视线方向目检。Gantz 两版 XPS 用 `xpsdump.py` 回读 verify OK；
两版组装、重接材质都 0 缺图。

## 2026-09-25 — NARAKA: BLADEPOINT（永劫无间）：模型列表 + 导出脚本

### 新增 / 变化

- 新增 `scripts/naraka/`：`list_models.py` 按清单列出 3,578 个可导出模型（29 位英雄的 834 套外观、643 款发型、175 个怪物 /
  NPC、1,526 把武器……），可按组 / 家族 / 英雄 / 关键词筛选，出 CSV / JSON / HTML 画廊；`export_model.py` 把外观 + 配套发型 +
  默认脸拼成 `.blend`（+ FBX）并渲预览，怪物、NPC、武器、单件发型同样能导。
- 文档：`scripts/naraka/README.md`（用法、家族 ↔ 英雄表）、`docs/naraka-bladepoint-extraction.md`（原理与坑）。

### 用户如何操作

`python scripts\naraka\list_models.py`（摘要，`--hero 宁红夜`、`--html` …），
`python scripts\naraka\export_model.py --outfit ch_f_ming_haikou_lv_s0`（`--family` / `--all-outfits` / `--prefab` 批量）。

### 实现原理与坑

- bundle 是改了头的 UnityFS：签名 `15 1E 1C 0D 0D 23 21 00`、压缩编号 6 = LZ4、数据块 4 KB 对齐、头部尺寸带偏移，不加密。
  按需解压（一套外观要拉约 200 个 bundle，公共包最大 1.7 GB）；`AppRes.info` 清单给出哈希文件 ↔ 资源路径。
- UnityPy 的 Mesh 类读这个游戏会报错，顶点流从 typetree 自己解。
- 外观网格的骨骼按「变换路径的 CRC32」对到骨架 `ch_dummy_body`；散装骨（胸、裙、飘带）按哈希或绑定姿势找父骨
  （先比位置：飘带链存的是甩起来的姿势）；发型和脸是运行时网格（`AvatarFaceMeshData`），按绑定姿势自上而下认骨。
- 发色取 `hair_custom_data` 的 `BaseColorA`（与游戏物品图标核对过），`_MainSHMap` 不是颜色；虹膜、眉毛贴花按着色器参数
  烘进贴图；`_NormalBentMap` 当普通法线会满脸斑块；`*_cb` / `*_cf` 双层布料按游戏的剔除设置处理。
- 家族 ↔ 英雄：29 位英雄（`herocareerdata_img`），开服 6 位的家族按外观系列命名（mangjianke = 宁红夜 …），
  由英雄选择图标和同时带两个名字的资源路径确定；另 6 位只确认了拼音。

### 验证

32 个外观家族各一套 + 石狼、金色狂战士、宋兵 + 两把武器 + 一款默认发型，共 40 个导出，全部 0 根未解析骨，预览逐个目检；
清单解析出的 12,818 个 bundle 与磁盘一一对应、目录全部能解。

## 2026-09-25 — Stellar Blade PMX：眼睛（眼球骨 + 视线 + MMD 下的眼神光与阴影）

### 新增 / 变化

- `export_pmx_blender.py` 给 Eve 加上眼球骨：每个眼球的旋转中心建 `Bip001 L/R Eye`，眼球顶点改绑上去，
  转换后成为 `左目 / 右目`，ROE 流程自动补 `両目`——MMD 的视线动作和手动调视线从此生效（之前完全不起作用）。
- 眼球材质按 MMD 渲染器的习惯处理：不接收/不投射自阴影、单面、加一张加算 sphere 眼神光；完全透明的
  `EyeLight_Inst` 高光片改为不透明度 0，不再是一块挡在眼前、还会投影的隐形片。
- 成品目录多一张 `preview_gaze.png`（正视、左、右、上、下）。

### 用户如何操作

重跑 `export_pmx_blender.py`；`D:\stellarblade_exports\pmx\Eve_Mod_VindictusFiona\` 已更新。

### 实现原理与坑

- 眼球是头网格里两个独立的球，802 顶点、直径 3.6 cm，100% 绑在头骨上。旋转中心取「后缘往前一个半径」，
  包围盒中心会被角膜顶偏。骨名故意用 `Bip001 L/R Eye`：ROE 解析器本来就把这个写法映射到眼睛槽位，
  其余（改名、両目、付与、变形层级）全走现成代码。
- 对照原版渲染：烘焙出来的虹膜大小和原版一致（UV 半径 0.07），差在 MMD 没有法线贴图和镜面高光，瞳孔成了
  纯黑的洞、眼睛没神；MMD 给眼睛提亮的标准做法是 sphere 贴图。第一版光斑放在视线轴外约 30°、σ 0.045，
  那里眼球法线几乎不变，一颗光斑铺成一层白雾盖住虹膜；改成轴旁的小光斑（σ 0.018）后才像眼神光。
- 顺带确认：「来杯好茶」这段舞蹈的 両目/左目/右目 只有一帧静止关键帧，这段舞本身不动眼睛。

### 验证

文件级：`両目`（层级 0）→ `左目/右目`（付与 1.0、层级 1）、付与顺序违规 0；眼球材质自阴影关、单面、sphere 加算。
导回 Blender 转 `両目`：正视 / 左右 20° / 上下 15° 五张近景目检，两眼同步、虹膜不穿出眼眶；
改前改后近景对照。其余指标不变：两臂 37.3°、撕裂 0、乱接权重 0、胸部物理照旧。

## 2026-09-25 — Stellar Blade PMX：补上胸部物理，修掉脖子上的「肤色领子」

### 新增 / 变化

- `export_pmx_blender.py` 新增胸部物理：Eve 的胸部蒙皮骨 `Ab-L/R-Breast` 填进胸部槽位 → 改名 `左胸 / 右胸`，
  `add_breast_physics()` 每边一个球形刚体（蒙皮加权重心、半径按蒙皮实测约 5 cm、模式「物理+骨骼位置对齐」、
  第 15 组不碰撞）+ 一个带角度限制和回弹弹簧的关节（在骨头起点，胸廓内），拴到上半身刚体。参数在 `BUST`。
- 修掉转换时的权重乱分：脖子和领口 94 个顶点被分给了一个不跟头走的注视挂点骨，跳舞转头时拉成一圈肤色的扁「领子」。

### 用户如何操作

同上一条，重跑 `export_pmx_blender.py` 即可；`D:\stellarblade_exports\pmx\Eve_Mod_VindictusFiona\` 已更新。

### 实现原理与坑

- **为什么原来没有胸部物理**：Eve 的胸部骨挂在 UE AnimDynamics 的四节短链末端，名字 ROE 解析器不认；更根本的是
  整条工具链里没有建胸部物理的环节——Convert_to_MMD5 只把胸部槽位改名，原版的物理部分没搬过来。
- **「领子」的成因**：Convert_to_MMD5 退役辅助骨时，把权重交给「起点最近、且是变形骨」的骨，而 PSK 导进来的骨全是
  变形骨。`Ab-NeckSub` 的权重（23.6，一分不差）落到了挂在 Root 下的 `Sc_LookAtTarget` 上。ROE 那道
  「原来没权重的骨接了权重」检查没拦住，因为这些顶点原来的骨已被退役。
- 修法三层：① 不带自身蒙皮的非 Biped 骨一律标成非变形（111 根，只影响「能不能接权重」）；② 用 Convert_to_MMD5
  自己的分类器预判会被退役的脊柱辅助骨（`Ab-NeckSub`、`Ab-*-Shoulder0`、`Ab-*-Trape0`），转换前把权重并进父骨——
  没有 UE 驱动时它们本来就跟父骨僵硬地动，这是静止等价；否则还有一部分会落到受物理驱动的侧发骨上；
  ③ 转换后审计 `stray_recipients`（原来没权重、现在有了的骨），必须为空。
- 第一版只排除「整棵子树都没权重」的骨，胸部短链里零权重的 `Ab-L-Breast-Link`（子骨有蒙皮）就接走了胸大肌辅助骨的
  权重——它不受物理驱动，那片皮肤会在胸部甩动时停在原地。所以规则收紧到「自身没蒙皮」。

### 验证

导回 Blender（带物理并 build）套「来杯好茶」570 帧：`胸.L / 胸.R` 都由刚体驱动，相对上半身偏转平均 5.6° / 3.7°、
最大 19° / 12°（关节限制内）、约 80% 的帧在动；摆幅最大一帧的正面、侧面、四分之三侧面近景目检：胸部与上胸交界无折痕，
脖子与领口干净。审计：退役辅助骨 0、乱接权重的骨 0；两臂 37.3°、撕裂 0、付与顺序违规 0。

## 2026-09-25 — Stellar Blade：Eve（Vindictus Fiona）导出 MMD PMX

### 新增 / 变化

- 新增 `scripts/stellarblade/export_pmx_blender.py`：任何一个组装好的 Eve `.blend` → MMD 用的 PMX
  （`.pmx` + 相对路径的 `textures\` + 三张预览 + `_converted.blend`）。骨架转换**按函数复用** Rise of Eros
  的 PMX worker（槽位、辅助骨付与、37° A-pose、Convert_to_MMD5、碰撞体、`mmd_cloth_physics`、撕裂检查、
  12.5 倍导出、付与顺序检查），只加 Eve 专属的准备和材质、表情两步。
- 首个产物：`D:\stellarblade_exports\pmx\Eve_Mod_VindictusFiona\`（模型名 `Eve Vindictus Fiona`，说明里写明
  mod 作者 zdimwit 与出处）。

### 用户如何操作

见 `scripts/stellarblade/README.md`「导出 MMD（PMX）」一节，一条 Blender 命令。

### 实现原理与坑

- **骨名连字符**：Eve 的 Biped 骨叫 `Bip001-L-Clavicle`，ROE 解析器和 Convert_to_MMD5 只认空格写法 → 改名。
- **朝向**：PSK 导进来人面朝 ±X，A-pose 绕世界 Y 轴放手臂 → 绕错轴把手臂拧成 57°/49°，MMD 里人也是侧着的。
  按两只脚的脚尖方向转成面朝 -Y（只看一只脚有约 10° 外八偏差）。
- **整个人被缩小 10 倍**：UE 挂点骨离身体几米到几十米（无人机起点 6 m、`FX_GunFire_Rail_End` 在地下 22 m），
  Convert_to_MMD5「骨架高于 10 m 当厘米模型处理」的保护误触发。转换前删掉无权重、伸出身体包围盒的骨（22 根）。
- **材质**：mmd_tools 每个材质只留一张贴图，节点算颜色的材质全拿错了（头发拿到灰度遮罩成了灰白色、程序虹膜全黑、
  口腔灰色）；半透明辅助壳写成不透明，眼周一圈白、嘴里一片白。转换**前**用 blender2xps 烘焙节点颜色
  （转换后材质多了 MMD 着色器组，blender2xps 会跳过），辅助壳 alpha 0，漫反射 1 / 环境 0.5 / 低高光。
- **表情**：脸是 ARKit 52 形态键、没有脸骨，由 ARKit 形态按配方混出 26 个 MMD 标准顶点表情，ARKit 原形态一并导出，
  标准表情排在表情面板最前。

### 验证

文件级：高 21.7 单位、310 骨、22 材质、15 张贴图全部是相对路径且都在、79 表情、54 刚体 / 38 关节；两臂 37.3°、
权重空洞 0、撕裂 0、付与顺序违规 0。导回 Blender（mmd_tools，带物理并 build）套「来杯好茶」VMD：正面朝向、
五个舞蹈帧的四肢和胯部、后颈马尾根部、12 个表情（左右眼方向）逐张目检。

## 2026-09-24 — HoneySelect 2 (Libido DX)：模型列表 + 导出（单件 / 底模 / 角色卡，直接读 bundle）

### 新增

- `scripts/honeyselect2/list_models.py`：列出男女底模、31 类共 812 件带网格的物品（脸型 / 衣服 / 头发 /
  饰品）和 `UserData\chara` 的 15 张角色卡（每张穿戴了什么）；`--category/--group/--search/--sex` 筛选，
  `--json/--csv` 导出清单，`--html` 生成带 812 张游戏缩略图、可搜索的列表页，`--exported` 标出已导出的。
- `scripts/honeyselect2/export_model.py`：`--item fo_top:28`（单件，自带骨骼；`--with-body` 穿在底模上）、
  `--body female|male`、`--card <卡>`（`--nude` 去掉衣服和饰品）、`--all-cards`、`--all-items --group/--category`；
  产物 `D:\hs2_exports\{cards,bodies,items}\…\<名>.blend` + 正面 / 3/4 / 脸部预览（`--fbx` 另出 FBX）。
- `build_blend.py`（Blender 3.6 无头）、`hs2_data.py`（清单 / 依赖 / 角色卡）、`hs2_bundle.py`（prefab 拼装与
  蒙皮烘焙）、`hs2_msgpack.py`（免装 msgpack）。
- 画廊 `scripts/honeyselect2/html/make_gallery.py` → `html/index.html`：按角色卡·穿好 / 角色卡·裸 / 底模 / 单件
  分类、可搜索，每张卡片有正面 / 3/4 / 脸部预览、组成物品、规格、`.blend` 链接；缩略图写在
  `D:\hs2_exports\_gallery\thumbs`，页面只用 `file://`，游戏素材不进仓库。

### 用户操作

```bash
cd scripts\honeyselect2
python list_models.py                 # 看有什么
python list_models.py --html          # 缩略图列表 D:\hs2_exports\_list\index.html
python export_model.py --card HS2_ill_F_000 [--nude]
python export_model.py --item so_hair_b:9 --item ao_glasses:0
```

### 实现原理

物品清单是 `list\characustom` 里 MessagePack 编码的 `ChaListData`（`MainAB` + `MainData` = 包 + prefab）；
角色卡是 PNG 后的 `【AIS_Chara】` 块。按游戏的拼法：骨架 `p_cf_anim`（男女共用，身体挂点都在它上面），身体网格、
脸、衣服的骨骼拷贝按名字并上去，头骨挂 `cf_J_Head_s`、头发挂 `N_hair_Root`、饰品挂 `N_*`；每个蒙皮顶点按
`Σ w·(World×BindPose)·v` 烘到静止姿势。材质按贴图通道重建：衣服分色遮罩在清单 `ColorMaskTex` 里（黑 = 颜色 1、
R/G/B = 颜色 2/3/4），头发主贴图不带颜色（颜色全来自卡），眉毛 / 乳晕 / 阴毛走脸与身体的 UV1 / UV2，颜色一律
sRGB→线性。详见 [HoneySelect 2 提取](honey-select-2-extraction.md)。

### 验证

15 张角色卡穿好 + 裸、男女底模、31 类各第一件单独导出（外加 `--with-body` 抽测）全部 PASS、无警告，每份
约 3–7 秒；逐张看了预览。修过的问题：颜色没转线性（整体发白）、只读 R 的眉毛遮罩在脸上盖出暗色矩形、
眼睑影子壳被当成白色眼影、prefab 根存成 inactive 导致整件为空、内置 Sphere 网格、饰品挂点缺失（改用
`p_cf_anim`）、卡里饰品位移单位是 0.1（F_007 的鞭子原先飘在 60 cm 外）。体型滑块、衣服图案、脸部妆、衣服下的身体遮罩未做。

---

## 2026-09-24 — Stellar Blade：Nexus Mod「Vindictus Fiona」装进游戏并导出 Blender

### 新增 / 变化

- 新增 `scripts/stellarblade/build_standalone.py`：按 UE Viewer 的 `.mat` 精确重建一个网格的材质
  （Diffuse / Normal / ARM；镂空按 alpha 实际数值判断；纯黑代理槽拆成隐藏对象）。两种用法：
  `--psk` 单独出一个自带整颗头的 Mod 网格；`--blend ... --object Eve_Body_Mesh_01` 给
  `validate_eve.py` 组装好的场景只重做服装网格的材质。
- 装了 [mods/1145](https://www.nexusmods.com/stellarblade/mods/1145)（zdimwit）到 `~mods`：它顶替
  **CH_P_EVE_09（Planet Diving Suit 7th）**，外加 16 / 21 的几个材质实例。以后导原版 09 前要先挪开。

### 用户如何操作

见 `scripts/stellarblade/README.md`「Nexus 服装 Mod」一节（六步）。

### 实现原理与坑

- Mod 的 `face` 槽只是脖子过渡、`head` 槽是发冠——游戏里仍是 Eve 的脸和马尾，所以按普通服装组装；
  第一次把它当整人单独出，得到的是一个没头的人。
- `validate_eve.py` 按材质名猜贴图，碰到 `body` / `amt` 这种通用名会猜错（腿上黄粉花纹、裙子全黑）；
  改由 `.mat` 精确接图。
- Biped 骨名带连字符（`Bip001-L-Toe0`），按 `endswith("L Toe0")` 找不到脚趾，前方判错，渲出来是侧身。

### 验证

正身与脸部预览目检：Eve 的脸、马尾与 Mod 的发冠、耳坠、项链、白色仙女裙、蕾丝手套、臂环、粉色高跟
对位正确；`package_outfits.py` 打包 377 MB，30 张贴图全部在包内。

## 2026-09-19 — The First Descendant：睫毛和眉毛（一圈白睫毛的三个成因）

### 新增 / 变化

Nell 的脸上是一圈放射状的白睫毛。查下来是三件独立的事叠在一起，都修了，14 个模型重跑：

- `resolve_textures.py`：眉/睫的材质实例把 `texture` 参数显式置为 **None**，发丝图是从母材质继承的，
  所以它的 zen 名字表里**一张贴图都没有**。现在按材质名给这类槽补上母材质共享的
  `T_eyelash2_D` / `T_eyebrow_d`（`PARENT_ATLAS`）。
- `build_blend.py`：**`fresnel_col` 不是发丝颜色**，是掠射角的边缘染色。多数角色它恰好是深棕
  （看不出问题），但 Gley/Nell 的睫毛是 `(1.0, 0.783, 0.568)`、Bunny/Hailey 的眉毛是
  `(1.0, 0.672, 0.672)` —— 当底色用就是一圈亮桃色的毛。发丝底色写死在母材质里读不到，
  改成：**睫毛恒为近黑**，**眉毛取本角色的 `Hair_RootColor`**（一个模型有两套头发时取最暗的那套）。
- `build_blend.py`：这两张发丝图的**形状在 alpha 通道里**，RGB 是一张几乎均匀的灰卡
  （`T_eyebrow_d` 的 RGB 均值 180、alpha 均值 6）。原来接的是 Color → Alpha，
  整块面片就有了七成不透明度，眉毛变成一坨实心楔子。现在接 **Alpha → Alpha**。

### 用户如何操作

```
.\export_model.ps1 <模型> -Force
```

或者只重跑贴图和 Blender：删掉该模型目录下的 `materials.json` 和 `<id>.blend` 再跑一次。

### 实现原理与坑

三件事都只有**看渲染结果**才发现得了：材质实例的参数表是「对的」（`Lash Opacity`、`OpacityPower`
都在），贴图也「没缺」——但一个是继承来的贴图根本没进名字表，一个是参数名望文生义用错了，
一个是通道用错了。`missing_textures` 全空不代表材质就对。

### 验证

14 个模型重跑，逐张看脸部预览：Nell 的白睫毛没了，眉毛跟头发一样黑、是细发丝不是黑块；
Viessa / Serena 的浅色眉毛仍然是浅的（取自各自的发根色），Harris 是暗红眉，Ines 是铂金眉；
Bunny 和 Hailey 原来的亮粉色眉毛也一起修好了（Bunny 的被头盔挡着，之前没看出来）。

## 2026-09-19 — The First Descendant：12 个女性后裔批量导出 + 一页 HTML 画廊

### 新增 / 变化

- **批量导完 12 个女性后裔**（Viessa、Bunny、Freyna、Gley、Sharen、Valby、Luna、Hailey、Ines、
  Serena、Nell、Harris），加上之前的皮肤 Bunny_CMN_001 和怪 MOB_CMN_1001_A001，共 14 个模型
  落在 `D:\tfd_exports\blend\<id>\`。
- `scripts/firstdescendant/html/`（新）：`collect_manifest.py` 读每个模型的 `build.log`
  （`TFD_REPORT=` 那行）汇总成 manifest，`make_gallery.py` 出自包含的 `index.html` ——
  每个模型一张卡片（正身预览 + 圆形脸部小图、骨骼/顶点/材质/贴图统计、说明、blend 路径一键复制），
  顶部按 kind / 体型筛选 + 全文搜索 + 只看告警，末尾附完整的手工导出教程。和其它游戏的画廊同一套式样。
- 顺手修了几个让材质 / 预览出错的问题：预览分辨率、槽名识别、假的「贴图没解析到」、
  镜片的抖动噪点、日志编码（见下）。

### 用户如何操作

```
foreach ($id in 'Viessa','Bunny','Freyna','Gley','Sharen','Valby','Luna','Hailey','Ines','Serena','Nell','Harris') {
    .\export_model.ps1 $id
}
cd .\html
python .\collect_manifest.py
python .\make_gallery.py
```

只想重跑贴图和 Blender、不重导网格：删掉模型目录下的 `materials.json` 和 `<id>.blend` 再跑一次。

### 实现原理与坑

- **预览图分辨率一直没设过**：`build_blend.py` 的 `render()` 收了个 `size` 参数却只拿它算
  `clip_end`，结果每张预览都是场景默认的 1920×1080，竖着的人像被塞进宽幅中间一条，
  两侧全是空白。现在 `size` 真的写进 `resolution_x/y`（正身 900×1400、脸 900×900），
  `clip_end` 改用相机距离算。
- **游戏方的命名不统一，按名字判类型会漏**，三处都是实打实的错，不是洁癖：
  1. `_Ml`（小写 L）是 `_MI` 的笔误，Gley、Harris 整套都这么写；
  2. 贴图后缀可以多一位数字——Gley 的脸部颜色图叫 `PC_007_A0101_Face_C1`，
     `TEXTURE_RE` 和 `pick()` 都只认严格后缀，于是**她和 Nell 的脸整张没有颜色**（渲出来是白的）；
  3. 槽名里可以夹序号：`PC_018_A_EYE_000_MI`（Ines）、`PC_021_A0101_Eye_Ml`（Harris）
     按 `_eye_mi$` 判不出是眼球，被当成布料 → 现在另加「有 `Sclera` 贴图就是眼球」这条数据判据。
  顺带：`Fur` 也是眉毛（贴 `T_eyebrow_d`），`Eyeleash` 是睫毛的另一种拼法。
- **「没解析到的贴图」以前有一半是假警报**：材质名字表里那些看着像贴图名的参数
  （`Face_Dyed_Mask` 之类），容器里根本没有同名包。现在凡是找不到包的一律当参数名丢掉，
  只有「包在、PNG 没解出来」才算 missing——刷新后 14 个模型的 missing 全为空。
- 蕾丝类材质（Serena 的 `PC_019_A_Body_000_Lace_Ml`）没有颜色图，只有 `_Alpha` + `_N`，
  颜色来自参数 `Col_A`；单独走一条半透明分支，不再按「没有颜色图」当灰布处理。
- **面罩/镜片改用 `BLEND` 而不是 `HASHED`**：EEVEE 的 HASHED 是随机抖动，采样数再高，
  眼睛前面那层镜片也糊成一片磨砂噪点（Gley 的眼镜）。没有镂空遮罩的纯 alpha 材质就该用真混合。
- **`Tee-Object` 写出来的 `build.log` 是 UTF-16**：PowerShell 的 `Select-String` 能认，
  Python 按 UTF-8 读就是一堆乱码，`TFD_REPORT=` 那行永远匹配不上（画廊里一半模型统计全是 0）。
  `export_model.ps1` 改成自己用 UTF-8 写日志，`collect_manifest.py` 也按 BOM 兼容 UTF-16 旧日志。

### 验证

14 个模型全部重跑（贴图 + Blender），14 张正身预览逐张目检：Gley / Nell 的脸恢复肤色和妆容、
Gley 的镜片干净了，Ines / Harris 的眼球是眼球而不是灰片，Serena 的胸口蕾丝透了，Valby 隔着
透明头盔能看见脸，Bunny_CMN_001 的角盔仍在头上，预览构图正常（900×1400 / 脸 900×900）。
画廊页在浏览器里打开过；HTML 标签闭合、70 条 `file://` 链接全部指向存在的文件（脚本校验）。

## 2026-09-19 — The First Descendant：带贴图的导出线（CUE4Parse + 自读 zen 包头）

### 新增 / 变化

上一条只出白模（umodel 解不了 UE5 虚拟贴图）。现在 `scripts/firstdescendant/` 换成 CUE4Parse 路线，
后裔 / 皮肤 / 怪都出**带贴图、带 111 个表情 morph、材质槽名真实**的 `.blend`：

- `export_model.ps1`：网格改由 **CUE4Parse CLI**（`-g GAME_TheFirstDescendant` + 社区 usmap）导 ActorX
  pskx；新增第 3 步 `resolve_textures.py`；Blender 步接收 `materials.json`。
- `resolve_textures.py`（新）：pskx 槽名 → 材质实例包 → 用 **`iostore.py`（新，纯 Python 读容器 +
  zen 包头名字表，不需要 usmap）** 拿到它引用的贴图名 → CUE4Parse 一次解码全部虚拟贴图成 PNG →
  UE Viewer 读材质参数（根/梢发色、自发光色、虹膜参数）。
- `build_blend.py`：按槽名建材质（`_C/_N/_P/_FX`、皮肤、头发根梢渐变、眼睛程序化虹膜、眉睫、
  面罩玻璃、透明壳）；**socket 配件规则**（皮肤 HEAD 的头盔自带三根骨、画在原点 → 骨父级到
  `Bn_Socket_Head`，否则掉在脚边）；贴图拷进 `textures\` 用相对路径。
- `list_models.py`：`find_psk` 优先认 `cue4_exports\M1\Content\<包>.pskx`。

### 用户如何操作

```
.\export_model.ps1 Viessa            # 或 Bunny / Bunny_CMN_001 / MOB_CMN_1001_A001 ...
```

前提多两样：`E:\tools\cue4parse_cli\cue4parse.exe`（joric/CUE4Parse.CLI 0.2.0）和
`E:\tools\tfd\Mappings_2024-07-16_gildor.usmap`。

### 实现原理与坑

- **usmap 来源**：Nexus 的两个映射 mod 已下架（板块只剩壁纸）；现用 Gildor 论坛 TFD 帖第 7 页
  （2024-07-16）网友的 MediaFire `Mappings.usmap`。它能解 Texture2D / 虚拟贴图 / SkeletalMesh，
  **解不了 MaterialInstanceConstant**（`Invalid bool value`）——材质→贴图的链接因此改由自己读
  zen 名字表完成，参数由 UE Viewer 补。用通用 `GAME_UE5_2` 会把贴图解坏，必须用 TFD 专用枚举。
- CUE4Parse 首次运行会自动下载 `oodle-data-shared.dll`（这台机器之前找不到任何 oo2core），
  `iostore.py` 就用它做 Oodle 解压。
- 贴图约定：`_P` = R AO / G 粗糙 / B 金属（皮肤例外，B 恒 255 → 金属度置 0）；`_N` 是 DirectX
  法线要翻绿；打包图 alpha≈0，Blender 里必须 Channel Packed 否则预乘抹黑；`_ID` 是六色染色遮罩，
  默认外观不用；头发共享 `HairTex_*_P`：A 透明度、G 根→梢。
- PowerShell 5.1：CUE4Parse 往 stderr 写日志，`$ErrorActionPreference='Stop'` + `2>&1` 会把第一行
  当成终止错误，调用处临时切 `Continue`。
- Blender：跨 edit-mode 切换后不能再读骨引用（`UnicodeDecodeError`），先拉成普通值。

### 验证

Viessa（622 骨 / 13 槽 / 26 张贴图 / 111 morph）、Bunny、皮肤 Bunny_CMN_001（Body+Head 配件+Face →
504 骨，头盔在头上）、怪 MOB_CMN_1001_A001 全部一条命令跑通，渲图逐个目检：金属/布料/皮肤/头发/
眼睛/眉睫/面罩都对。已知限制：虹膜颜色近似、染色系统未接、usmap 为 2024 版。

## 2026-09-19 — The First Descendant（第一后裔）：查看列表 + 导出脚本

### 新增

`scripts/firstdescendant/`（新目录）：Nexon UE5 扫射游戏 The First Descendant（内部代号 M1）的
模型查看 + 导出。游戏是单个 IoStore 容器（utoc v5 / pak v11 / Oodle / 目录索引 AES 加密）。

- `list_models.py`：解密并读 `*.utoc` 目录索引（复用 scripts/vindictus 的解密器，同为 Nexon UE5），
  编目 **2067 个模型**：33 个后裔（含 Ultimate）、1075 套皮肤、201 怪、54 Boss、99 NPC、250 武器、
  248 配饰、宠物/载具。`--kind` / `--char` / `--resolve` / `--json` / `--raw` 筛选。
- `export_model.ps1` + `build_blend.py`：解析 → UE Viewer(`-game=first`) 导 PSK/PSKX → Blender 合骨架、
  渲预览、存 `.blend`，产物在 `D:\tfd_exports\blend\<id>\`。
- `find_aes_key.py`：从 shipping exe 重建 AES key（Nexon 用8 条 `mov imm32` 运行时拼出，非明文）。

### 用户如何操作

```
cd scripts\firstdescendant
python .\find_aes_key.py --out D:\tfd_exports\_keys\aes_key.txt   # 一次性，~60s
python .\list_models.py --kind descendant
.\export_model.ps1 Bunny
```

### 实现原理与坑

- **贴图是 UE5 虚拟贴图（Virtual Texture），UE Viewer 解不了**（报 `it's a virtual texture` 跳过），
  所以 umodel 这条线只出几何 + 骨架的白模。完整贴图需 FModel + usmap（同 FF7 Rebirth 那条线，未接）。
- 后裔代号 → 名字来自 `PC/MESH/PRESET/<名字>` 文件夹；默认装是一整块合并网格（身体+头+头发+脸），
  导出最干净；皮肤 = `SKIN/<类别>/<序号>/..._(BODY|HEAD)` + 该后裔的 Face。
- 怪/Boss/武器按主网格逐个编目（A001/B001 算不同模型），`Parts/` 归为 extras（`-IncludeExtras` 才带）。
- Blender 坑：跨 edit-mode 切换后不能再读骨引用（会 `UnicodeDecodeError`），合骨前先把骨名/坐标拉成普通值。
- 已知局限：白模；个别皮肤的头部配件（只挂 socket 的小件）会掉在脚边（身体+脸正确）。

### 验证

后裔 Bunny（270 骨 / 111438 顶点，单块合并网格）、皮肤 Bunny_CMN_001（Body+Head+Face → 348 骨）、
怪 MOB_CMN_1001_A001（101 骨）均一条命令跑通，渲图目检。key 已由 find_aes_key.py 重建（只存
`D:\tfd_exports\_keys\aes_key.txt`，不入仓）。

## 2026-09-19 — Rise of Eros：67 套「套装」(suit) 全部拼成独立 .blend（直接读 bundle）

### 新增

- `scripts/riseoferos/suit_bundle.py`：用 UnityPy 直接从存根 `accessory_components_pc_<id>_suit_<suit>.ab`
  + `chara_components_pc_<id>.ab`（+ `chara_components_common.ab`、该套的 `chara_tex_components_*`）读出每个
  部件的网格 / 蒙皮骨名权重 / 放置矩阵 / 渲染器材质真正引用的贴图（`_BaseMap`、`_BumpMap`），贴图从
  bundle 解码，算「穿好」状态；不再经过 AssetStudio 的逐对象 FBX（同名部件互相覆盖、09-12 新套装没提取、
  贴图靠猜名字三个坑）。
- `assemble_suit_blender.py --suit suit.json`：bundle 模式，npz 建网格 + 顶点组绑到底模骨架；静态件烘进世界
  坐标并骨骼父子到最近的 `Bip001` 骨；材质 = 基色 + 法线，无贴图槽用 `_BaseColor`，镜片做玻璃。
- `export_suits.py`：批量驱动（`--list/--only/--exclude/--force/--lanes/--sheet`），产物
  `D:\roe_exports\<id>\blend\pc_<id>_<suit>.blend` + 预览，清单 `_suits\manifest.json`。
- `suit_overrides.json`：「穿好」规则的人工覆盖（7 条，看预览定）。
- 画廊 `html/make_gallery.py` 读 `_suits/manifest.json`：67 张「套装」卡片插在各自角色的卡片后面（底模 + 存根、
  部件数/穿好数、去掉的部件和原因、blend 路径），工具栏加「角色模型 / 套装」筛选，附录加 `export_suits.py` 用法；
  `index.html` 重生成（124 模型 + 67 套装）。

### 实现原理与坑

部件在哪个坐标系里建，数据不说，看了 752 个部件归纳出五种：Z-up 模型空间的蒙皮件（`BoneWorld×BindPose`
转回模型系是单位阵）、Y-up 世界空间的蒙皮件（c01 泳装胸衣，同一公式再乘 `R_x(+90°)`）、带放置变换的静态件
（眼镜/猫耳/翅膀）、按**厘米**建模的配件池道具（魔化的角/光环，`_R` 根是镜像）、只有自带物理骨的配件
（圣诞帽/耳坠/牛尾：bundle 里没挂点，按 `Area` 挂到身体骨，骨的静止矩阵取身体网格 BindPose 的逆——bare 包
里的 Transform 是动作姿势）。每个部件把说得通的读法都算一遍，取质心离该部位骨骼最近的。Unity→Blender 只是
镜像 X（j01 底模逐顶点核对），绕序要反。详见 [ROE 套装拼装](roe-suit-assembly.md)。

### 验证

66 套批量 0 失败（4 路并行，每套 7–17 秒）+ 已有 ProUniform = 67 套；逐角色预览拼图看了五轮、每轮修一类放置
问题；18 条 WARN 全是无基色贴图的槽（fm 的 `FMRear` 1 mm 占位、镜片、乳胶第二层）。XPS/PMX 未接。

## 2026-09-19 — Vindictus: Defying Fate：剩下的 12 个模型（男装、怪物、NPC）全部导出，共 30 个

### 新增

- `scripts/vindictus/build_blend.py` 认得怪物和 NPC 的材质家族（之前只按 Fiona/Lethita 的 `M_PC_*` 写）：
  1. **分层材质 `M_Outfit`**（`Character/public/`，NPC 套装 Swordwind / RoyalArmy，`PCM_001/002/004_Temp`
     男装就是它们）没有基色贴图，颜色是纯色板：`Sub Mat Map` 的 R 选子材质 A（黑）/B（白）、G 选 C，各取
     实例的 `A/B/C L1 Color`；`GDO Map` R 是灰度细节（0.5 中性，×2）、B 是不透明度；有 `Layer Color Map`
     时直接当基色。`T_White_MK` 作 Sub Mat Map 表示整件是 B（手套、头盔）。
  2. **`M_Mob_Base` / `M_Mob_Outfit` / `M_NPC_Outfit`**：参数名 `BaseColor / Opacity`、`ARM / E`；基色乘
     `Basecolor Brightness`（怪物 D 图故意很暗，2–3.5 倍）、按 `Basecolor Saturation` 去饱和、乘 `Basecolor Tint`；
     粗糙度重映射到 `[Roughness Min, Roughness Max]`，金属度乘 `Metallic Intensity`。
  3. **`MA_HairStyle` 毛发卡片**：`Fur_A` R 作 alpha，`Fur_root` 反相驱动 `RootColor → TipColor`，乘
     `Brightness` 但最大通道压到 0.8 以内。
  4. **`M_EyeRefractive` 怪物眼球**直接走 `build_eye()`（同一套 MetaHuman 参数），`M_EyeOcclusion` 走遮蔽壳。
- 单骨部件的挂点规则：那根骨在底骨架里存在就挂那根、带完整 rest 变换（Carminegust 的锤子
  `Anim_Attachment_RH` → 右手，之前躺在脚下）；只有 `root` 的仍挂 `head`（Lethita 头发）。
- `list_models.py` 跳过套装里的整体副本网格（`PCM_001_Temp` 的 `SK_PCM_001_Temp` 把脸、发、五件都合在一起）。
- 画廊 `collect_manifest.py` 补了 12 个模型的说明；`html/index.html` 重生成，30 张卡。

### 验证

- 先 `-NoBlend` 顺序导 26 个包，再 3 路并行 Blender，12 个全部 rc=0，0 贴图未解析。逐张看过预览：
  三套男装（面甲 + 锁子甲、全罩盔板甲、羽饰盔 + 红披风）颜色对；四只豺狼人毛/皮/甲/眼都有色，
  狗头人首领重甲 + 钩爪正常。
- 已知：两只哥布林（同一个 25 万顶点网格）和 `Male_Knight` 在包里**没有材质**（`material_0/1`、顶点色全白），
  是白模；`NPCM_RoyalArmy_sword` 只有一把剑；`Gnoll_Type2_Named_Boss_03` 的弓有自己的 16 根骨，留在原点；
  毛发 `Brightness` 语义没有对照，Carminegust 红毛偏粉。狗头人另外 6 条只有武器，没导。

## 2026-09-19 — Rise of Eros：把「套装」(suit) 拼装成一个模型（林恩·冷艳主管）

### 新增

`suit_parts.py` + `assemble_suit_blender.py`：把一套服装变体（suit）拼成一个带材质、
绑到底模骨架的 `.blend`。ROE 的 suit 不是一个整体 FBX，而是裸体底模 + 头发 +
一堆分开的部件网格（外套/领饰/手套/长袜/高跟/桂冠…），全部蒙皮到同一副骨架。
第一个实例是林恩（`j01`）的 **ProUniform**（冷艳主管职业制服，2026-09-12 更新加入）。

### 用户如何操作

```
.\extract_character.ps1 j01 -ExportTextures
python suit_parts.py --game "<AssetBundles>" --id j01 --suit prouniform
blender --background --factory-startup --python assemble_suit_blender.py --     --root <提取目录> --tex <贴图目录>     --out D:\roe_exports\j01\blend\pc_j01_prouniform.blend     --base pc_j01_nk --parts <逗号分隔部件名> --glb 1
```

产物：`D:\roe_exports\j01\blend\pc_j01_prouniform.blend`（内嵌贴图）+ 三视图预览 + `glb\`。

### 实现原理与坑

- **部件组成**写在存根 `accessory_components_pc_<id>_suit_<suit>.ab`（根 GameObject 用 PPtr
  指向 `chara_components_pc_<id>.ab` 里的真网格）；`suit_parts.py` 解析它列出部件名。
- **部件 FBX 不带材质**，需按部件名去 suit 贴图目录找 `Lynn_<部件>_rgbx_Albedo`。
- **蒙皮部件的顶点在正确模型空间，但物体 `matrix_world` 是错的**（AssetStudio 把四肢
  部件的导出根设成一根肢骨，烘了个多余变换），导入后会飘到离骨头约 1.5 m（手套
  飘到身体正前方）。修法：蒙皮部件丢掉物体变换、重新绑到底模骨架（顶点组名与骨名
  一致）；静态部件（如桂冠，`MeshFilter` 无骨架）相反——保留自己的变换，只挂到骨架下。
- ProUniform 存根列 17 个部件，“穿好”用 13 个，去掉 `EggVibrator`（道具）、`OpenVest`
  （`CloseVest` 的敷开替代态）、`LLaceBra`/`RLaceBra`（乳贴）。完整说明见
  [ROE 套装拼装](roe-suit-assembly.md)。

### 验证

仓库脚本重跑一致复现，`missing=[]`，15 个网格 / 14 张贴图全部打包，三视图逐件目检：
外套/领饰/手套/长袜/高跟/桂冠/吊袜带位置与贴图均正确。目前只出 blend/preview/glb（XPS/PMX 未接），
且只在 j01 ProUniform 上验证过。

## 2026-09-13 — Vindictus: Defying Fate（2024-03 Pre-Alpha）：客户端、AES key、UE Viewer → Blender 流水线

### 客户端从哪来

- 游戏未发售（Steam 商店页写 2027）。2025-06 的 Alpha Demo（Steam `3576170`）测试结束两天后被
  换成 348 MB 空壳，商店页下架、没有 free-on-demand 授权，拿不到；2026-04 的 FGT 只对韩国线下
  和媒体开放。**唯一能下的是 archive.org 的 2024-03-14 Pre-Alpha 客户端**（项目
  `vindictus-defying-fate.-7z`，14.1 GB 7z，md5 `801374e1…`），先用 HTTP Range 只读 7z 头确认是
  完整客户端（478 项 15.8 GB，`Vindictus-Windows.ucas` 15.04 GB），再下。archive.org 直连被墙、
  配置的远程代理只有 33 KB/s，改走本机 Veee 系统代理（`127.0.0.1:15236`）8 连接 ≈ 14 MB/s，
  19.5 分钟下完；解压到 `E:\tools\vindictus`（`Vindictus.exe` 为根），按 7z 头逐项核对大小全部一致。
  下载/校验/安装脚本留在 `E:\tools\vindictus\_download\`，不入库。
- 引擎 UE **5.3**，IoStore（utoc v5）+ Oodle，pak v11，**索引 AES 加密**（key GUID 全 0）。
  没有反作弊，只有 Steamworks dll。

### AES key 怎么来的

- cs.rin.ru 的 key 帖要登录；`Vindictus.exe` 和 `libnative.dll` 里也**没有连续的 32 字节 key**
  （对齐/逐字节全扫 88M 候选都没有）——Nexon 用 8 条 `mov dword [..], imm32` 在运行时拼
  （`.text` 文件偏移 `0x47745EB`）。
- 新脚本 `scripts/vindictus/find_aes_key.py`：先扫连续窗口，再收集 `.text` 里成串的
  imm64×4 / imm32×8 / imm8×32 和成对的 rip 相对 xmm 常量，按顺序（含倒序）拼成候选，用
  `Vindictus-Windows.pak` 加密索引的前 16 字节 AES-256-ECB 试解密，解出挂载点 `../../../` 即命中。
  80 秒找到。key **只放** `E:\tools\vindictus\_download\aes_key.txt`，脚本通过 `VINDICTUS_AES_KEY`
  或 `-AesKeyFile` 读取、经临时文件交给 UE Viewer，仓库/CHANGELOG/画廊里不出现。

### UE Viewer

- spiritovod 的 UE5 specific build（Gildor topic 7906 的 Google Drive `umodel_materials.zip`，
  取其中 `umodel_materials_ue5.exe`，build 1579 based fix282，2026-09-05）放在
  `E:\tools\umodel_specific\materials\`；`-game=ue5.3`，Oodle 内置无需额外 dll，`-png` 直接出 PNG。
  包名用 Content 相对路径（`VindictusRoot/Character/.../SK_xxx`），避开容器里 178 个重名 stem。
- 已知限制（Gildor 8886/8190）：静态网格贴图是 virtual texture 导不出；Nanite 只有基础几何；
  不导 morph target（脸包里的 MetaHuman `DNAAsset` 同样不导）。

### 新增 `scripts/vindictus/`

- `list_models.py`：解密并解析 utoc 目录索引（16,703 条路径），把 SK 网格按游戏拼装方式分成
  36 个模型：player（Fiona、Lethita）、outfit（PCF_001…067 共 13 套女装 + `Player/Outfit/Shiningwill/Mesh`
  下的旧版 Shiningwill 一套（`Shiningwill_legacy`），都配 Fiona 脸/发；PCM_00x_Temp 3 套男装 +
  Lethita 脸/发；PCF→Fiona、PCM→Lethita 由 UE Viewer 加载的
  `SK_PCF/PCM_BaseBody01_Skeleton` 核实）、base（PCM 四件 / `SK_female_base`）、monster（Gnoll /
  Kobold / Goblin 13 个）、npc（2 个）；`--resolve <id> --json` 给出包路径和 PSK 状态。
- `export_model.ps1 <id>`：list → 逐包 umodel → `build_blend.py`，解析 `VINDICTUS_REPORT=`
  打印骨骼/顶点/材质/贴图/警告；`-List/-Force/-NoBlend/-NoPreview/-Smooth/-IncludeWeapons`。
- `build_blend.py`（Blender 3.6 无头，`io_scene_psk_psa` 5.0.6）：
  1. UE Viewer 给每个网格导的是自己的骨架子集（Fiona 脸 658、发 274、上身 531、脚 30……），
     取最多的一副为底按名字补缺、rest 变换照抄，所有网格重绑到一副骨架；共享骨骼 rest 偏差
     写进报告（Fiona 0，Lethita 脸骨架 0.25 cm）。只有一根 `root` 的部件（Lethita 头发）按游戏的
     做法挂到 `head` 骨（bone parent），否则会躺在脚下。
  2. 材质从 `.mat` + `.props.txt` 重建：服装 D/N/ORM|ARM（Opacity 用 alpha 按 UE Masked 1/3
     裁切）、皮肤 D×Basecolor Tint、头发 ODI.R 透明 + FR.B 驱动 Root/Mid/Tip 渐变、眉睫 ODI.R、
     眼球 = 巩膜 + 虹膜遮罩（`T_PC_Iris_A_M`：1-B 虹膜环、R 瞳孔，UV 以中心 ×2 采样）+ 在
     `T_PC_Iris_color_picker` 上按实例 `IrisColor1/2 U,V` 采样的虹膜色、眼部遮蔽壳/泪线/假反射片
     半透明。
  3. 贴图复制到 `textures\`、相对路径保存；预览相机不写死 +X——UE 骨骼网格资源朝 -Y，
     用 `foot→ball`（Biped 用 `Bip001_*_Foot→Toe0`）骨方向判断朝向。
  4. 部件绑在另一版骨架上的（8 套服装的 Head 脊柱链差 6.9 cm，Shiningwill 旧版差 6 cm）先把自己的
     骨架摆到底骨架的 rest 姿势再烘焙（等价于运行时蒙皮），再并入；只有一根 `root` 的部件（Lethita
     头发）挂到 `head` 骨。默认头发只在 Head 部件带头发材质或 `HEAD_REPLACES_HAIR`（PCF_067）时
     隐藏——项链/耳机/帽子/发带/发冠都不隐藏；几何启发式分不开耳机和发型，所以用表。
  5. `Shiningwill_legacy`（用户反馈「没有面部」）：旧装的 Biped 骨架（`Root → Bip001_*`）合并进
     Fiona 脸骨架后是第二棵根子树，而且它的朝向和 UE 骨架差 90°——身体侧着、脸朝前。加
     `align_secondary_hierarchies()`：第二棵根子树连同绑在上面的网格按脚趾方向转到 UE 朝向、按
     `Bip001_Head`→`head` 平移对齐；旧装自带的旧发型盖住新脸的眼睛，改成隐藏旧发型、保留默认头发。
     ——第一版用 `Vector.angle_signed`（顺时针为正）配 `Matrix.Rotation`（逆时针为正），转反了，
     Shiningwill 旧版看着「正面」其实是背面；改用 `atan2` 差值，并在日志里打印转正后的朝向核对。
  6. 基础身体（用户要求导出 `Fiona_BaseBody` / `PCM_BaseBody`）：Fiona 的素体是名字带 `SM_` 的
     SkeletalMesh `SM_pc_fiona_basebody`（`SK_female_base` 是 Skeleton），旧版 Biped 骨架、自带旧头，
     转正后把 `Bip001_Head/Neck` 权重的旧头切掉换成现在的脸；Lethita 的 `MI_EyeShell01`（无贴图的
     眼影壳）原来落到默认白色 PBR 变成白眼球，归入遮蔽壳。顺带发现 `"rma"` 子串匹配到 `Normal Map`
     把法线当 ORM 接进去（金属度 1）：PCF_012「银裙」、素体的古铜皮肤都是这个 bug，改整词匹配后重建。
  7. 眼睛重做（用户反馈「眼睛暗淡」）：原来把 `T_Iris_A_M` 的 B 通道当虹膜遮罩，其实 B 是径向渐变、
     G 是纤维、alpha 才是瞳孔，而且从色板采到的 `IrisColor` 是 sRGB 值直接塞进了线性颜色口——虹膜
     成了一团发白的雾。现在 `build_eye()`：UV 中心半径 0.2 的程序化虹膜盘，两色沿半径渐变
     （色板采样转线性 × `IrisBrightness` × 1.35）× 纤维 × limbus 变暗，瞳孔半径 0.32×`PupilScale`，
     巩膜 × 血丝，粗糙度 0.12；`M_PC_Skin_Eye`（Lethita，`Iris Color Inner/Outer` + `T_EyeMap01`）
     走同一套。遮蔽壳 0.25→0.12。半径 0.17/0.2/0.22、亮度 3/4/5 用 `eye_lab.py` 渲染对比后定的。
- `README.md`：环境、key 规矩、三个脚本、材质映射表、限制、验证。
- `html/collect_manifest.py` + `html/make_gallery.py` → `html/index.html`：和其它游戏同一套画廊
  （`file://` 缩略图落在导出根的 `_gallery\thumbs`，manifest 只有路径和统计）。卡片带类型/身体/
  隐藏头发/重定位/告警徽章，可按类型、身体筛选和搜索；底部是完整手工导出教程（客户端来源、
  key 计算、脚本、批量、参数、坑）。16 张卡片，用无头 Edge 截图核过版式。

### 验证

- `Fiona`：6 部件 103,180 顶点 → 1415 根骨架（合并 757），19 材质 41 贴图，0 未解析贴图；
  `Lethita`：7 部件 476 根，19 材质。preview.png / preview_face.png 逐张看过：正面取景、Shiningwill
  银甲、头发/眉毛/皮肤/眼睛都对。
- **15 套女装全部导出**（Fiona 默认装 + `Shiningwill_legacy` + 13 套 `PCF_*`）：先顺序 `-NoBlend`
  导 61 个包（UE Viewer 并发会互相覆盖共享贴图，不能并行），再 3 路并行 Blender（每套 2–3 分钟）。
  15 张预览拼图逐一核对：8 套旧骨架服装重定位后帽子/耳机/颈圈位置正确，头发按表显示/隐藏，
  PCF_012 的 `.hdr` 基色生效；`PCF_001_Temp` 裤子的彩虹格是资源自带的占位贴图。

## 2026-09-12 — Rise of Eros：9-12 更新的新角色导出（b14 / k07 / m03）

### 怎么发现的

这次更新是 Steam 增量更新，运行时缓存（`LocalLow\Pinkcore\Rise of Eros\AssetBundles`）已被清到 29 个
文件，8-30 记的「缓存 vs 安装目录」差分法查不出东西。改用两条线索：安装目录里 `chara_(armor|bare)_pc_<id>`
的 ID 减去 `D:\roe_exports\<id>` 已有目录；以及安装目录的 mtime 直方图——增量更新只给改动的文件盖新
日期（2082 个文件是 2026-09-12，7841 个还是 2025-12-13），所以新日期这次是可信的，和 8-01 全量重下
那次不同。

### 结果

- **新角色**：`b14`（Kart 14，主装 + `outfit1` 两套网格、92 张贴图）、`k07`（Keleira 7）、`m03`（Amano 3，
  以前没有独立网格，这次补了 armor 包）。`extract_character.ps1 <id> -ExportTextures` →
  `export_character_models.ps1 -Only b14,k07,m03`，4 个模型全部 PASS，渲染逐张目视（脸 / 眼 / 发 / 服装齐全）。
- **占位**：`f13`、`h11` 只有 36–45 KB 的 `chara_bare` 包，提取出来只有武器，记为 NOMESH。
- **老角色被重写的 armor 包**（a11 c02 c09 c10 j10 k02 m02 m03 h09）：用 `-OutputRoot D:\roe_exports_probe`
  提到临时目录再和现有导出比对，**不直接重提**（重提会把 `blend\`、XPS、PMX 整个删掉）。FBX 只能按大小比
  （导出器写时间戳，哈希每次不同），PNG 按 SHA。只有 **c10** 真变了（身体 albedo / mgac 高低模各一套 +
  新增脸部法线）；a11 只是法线图的 pathID 后缀变了、c09 只是玩具 fbx 改名、h09 的 `_update_1` 贴图包解出来
  和原来一样。c10 把临时目录里的贴图 / FBX 拷回原目录（保留 `blend\`），`-Only c10 -Force -Format blend,xps,pmx`
  重做三种格式。
- 画廊重生成（142 条：PASS 124、NOMESH 18），`prune_exports.py --apply` 清掉 0.57 GB 重复贴图，临时目录已删。

### 坑

Git Bash 里调 robocopy 的 `/E` 会被 MSYS 当成 `E:\` 路径，什么都不拷且不报错——同步用 python 或 PowerShell。

---

## 2026-09-06 — VaM 导入线：把别的人物身上的网格搬到 VaM 的身体上

### 新增

`import_to_vam.ps1` / `blender_to_duf.py` 多了三个参数，处理“外面扒来的角色”这类输入：

- **`-Materials a,b`**：只导这些材质槽的面，并丢掉没用到的顶点。MMD / 游戏拆包出来的角色
  往往整只就是**一个网格**，身体和每件衣服只靠材质区分。
- **`-Align` + `-AlignUsing`**：把网格缩放平移到 VaM 基础人体上。只解**等比缩放 + 平移**（两具
  身体都站着、朝向相同，多给一个旋转自由度只会让错误对应把人放倒），先按身高和脚底对齐，
  再做几轮锁死旋转的 scaled ICP。拟合用**源角色自己的皮肤**解，不是用衣服解。
- **`-Lift <米>`**：把扎进身体的布料顶点沿法线推回表面外。VaM 穿衣服时身体照样画，而别人的体型
  到处差一两厘米，不推就会被顶穿。

`vam_duf.py` 相应多了 `blender_to_vam` / `vam_to_blender` / `nearest_points` / `fit_to_reference`。

### 实测（Fiona 18，Genesis 8 Female 转 MMD，227079 顶点 / 19 个材质的单一网格）

- 等比 **0.0866**（MMD 单位→米），躯干/腿/头对 G2F 残差中位 **17.3 mm**——G8F 与 G2F 的体型差，衣服吃得下。
- 裙子有 **15.1% 的顶点原本扎在身体里**（最深 40 mm），`-Lift 0.004` 后为 0。
- 手臂残差中位 **326 mm**：A-pose 对 T-pose。把手臂摆正后手套 232.6 → **9.4 mm**、臂环 33.4 → 14.1 mm；
  而裙子顶点只动了 0.3 mm（它没绑手臂骨）。姿势差异只影响**长在那根骨头上的件**。
- 顺带测出 **G2F 的默认姿势不是纯 T**：手臂水平但肘部前扫约 22–26°，照实测方向摆比摆成纯水平好三倍
  （9.1 mm vs 26.4 mm）。

### 搚不过来的（实测结论，别再试）

皮肤贴图搚不了（VaM 的 Person 是 Genesis 2，UV 完全不同）；**脸也搚不了**。把 G2F 顶点最近点投影到
外来角色表面做体型 morph，位移看着无害（中位 22.9 mm）但那是**纯剪切**：鼻子边长比 p99 到 24.8 倍、
嘴唇 16.2 倍，头部 4.68% 的面法线翻转，侧面渲出来鼻子没了。原因是**对应关系**不对而不是目标面不全
（把口腔、眼球补进目标只会更糟）。能救的只有躯干+腿：头（z 1.50–1.60）、手臂（|x| 0.145–0.21）、
脚（z 0.09–0.17）用 smoothstep 衰减冻住，剩 6570 个顶点、边长比 p99 1.465、只有 37 个面翻转，渲出来是个
正常身体。要真做脸得上带地标的 wrap 变形。

### 验证

`python tests\test_vam_duf.py` → `VAM_DUF_TEST=PASS`（新增 `fit_to_reference` 的已知解回收测试），
`test_vam_lib.py` 仍 PASS。Fiona 的 10 件穿戴件全部导出并逐件渲图目检：裙子/领/头发/头饰/项链/耳环/
内裤/手套/臂环位置均正确；**只有高跟鞋不行**（源模型的脚为高跟踮起，VaM 基础人体是平脚，光脚从鞋里穿出）。

## 2026-09-06 — VaM：反方向的导入线（Blender → DAZ `.duf` / Genesis 2 morph `.dsf`）

### 新增

- **`scripts/vam/import_to_vam.ps1`**（+ `vam_duf.py`、`blender_to_duf.py`、
  `tests/test_vam_duf.py`）：把 Blender 里的网格写成 VaM 1.22 游戏内创作器
  `DAZRuntimeCreator`（Clothing Creator / Hair Creator）能导入的 DAZ `.duf` 场景，
  以及 `Custom\Atom\Person\Morphs\` 下的 Genesis 2 morph `.dsf`。**不需要 DAZ Studio，
  也不需要 Unity**——贴身（`CreateDAZSkinWrap`）和布料模拟由 VaM 自己算。
- `-Reference` 生成建模参照：VaM 自己的基础 Genesis 2 人体（女 23008 顶点 / 男 22970，带 UV）
  存成 Blender 坐标、米制的 `.blend`。衣服必须照这具身体建模，因为创作器是对着**基础**身体
  算包裹的，不是对着某个角色的 morph 结果。

### 用户如何操作

```powershell
cd E:\code\othercode\ripper_tpose\scripts\vam
.\import_to_vam.ps1 -Reference                                   # 参照人体 -> D:\vam_imports\_reference\
.\import_to_vam.ps1 -Source D:\work\jacket.blend -Install clothing -Author me
.\import_to_vam.ps1 -Source D:\work\belly.blend -Morph "Belly Out" -Install morph
```

游戏内：Person 加 Clothing Creator → `dufFile` 选这个 `.duf` → Import →（可选
`CreateClothSim`）→ 填 `storeName` → Store。morph 则重启 VaM，它会把 `.dsf` 编译成
`.vmi/.vmb`。顶点数上限是创作器自己提示的：包裹 < 50000，布料模拟 < 25000，`check_duf` 会提前警告。

### 实现原理与兼容性

坐标换算不是猜的，是拿 VaM 吃过的文件标定的：`VL_13.Lashes_2.1` 这个包里创作者把源文件
`Lashes_Skin_subd.duf` 和它产出的 `.vab` 一起打包了，正好是一对输入输出（392 顶点 / 282 四边形）。
逐顶点比对得到 `VaM 顶点 = (-x, y, z) * 0.01`（DAZ 用厘米），最大误差 1.5e-07，即 float32 精度；
**顶点顺序、面顺序、绕序、四边形、UV 全部 1:1 保留**。换算到 Blender 就是干净的右手 Z-up → Y-up
旋转 `DAZ = (100·bx, 100·bz, -100·by)`，两次镜像相消，**面朝向直接沿用**（DAZ 与 Blender 同为
从外看逆时针；实测一个封闭 DAZ 网格 88.7% 的面右手法线朝外）。

写出的 DSON 是自包含的（全部 `#id` 本地引用），因为 VaM 的 `DAZImport` 会拿 `url` 去注册表
`HKCU\Software\DAZ\Studio` 的内容目录里找外部文件，找不到就报 "could not found libraries"。
`vam_duf.check_duf()` 在写文件前把所有引用、索引范围、UV 计数查一遍，把这类问题挡在游戏之外。
UV 接缝按 DSON 的办法编码：`uvs` 前 `vertex_count` 个是每顶点默认值，接缝复制追加在后面，
`polygon_vertex_indices` 只给偏离默认的角点写 `[面号, 顶点号, uv号]`。
morph 的 `.dsf` 与装好的包里那些逐字段同构（比对了 `MacGruber.Life.13` 的 `Breathing_Chest.dsf`）：
`vertex_count` 21556、`parent` 指向 `Genesis2Female.dsf#GenesisFemale-1`（男性
`Genesis2Male.dsf#Genesis2Male`）。21556 是身体顶点数，生殖器嫁接网格排在其后、morph 管不到，
落在那里的改动会被数出来警告。

道具 / 场景物件那条路（CustomUnityAsset `.assetbundle`）需要 Unity **2018.1.9f1**
（版本从 `VaM_Data\globalgamemanagers` 读出），本机没装，暂未实现。

### 已执行的验证

- `python tests\test_vam_duf.py` → `VAM_DUF_TEST=PASS`；除合成 fixture 外，还用上面那对真实
  DUF / VAB 复核坐标换算，并要求 `check_duf` 接受 VaM 自己接受过的文件。`test_vam_lib.py` 仍 PASS。
- 闭环：缓存里的基础人体 → Blender → `.duf` → 换算回 VaM 空间，23008 个顶点最大误差 5e-07 米，
  绕序在 DAZ 空间为外向，22448/22506 个面保持四边形。
- Blender 默认立方体、单四边形 OBJ、23008 顶点整具人体、577 顶点的测试 morph（3 cm 位移，
  DAZ 空间读数正好 3.0 cm 且落在 +Z）四种输入跑通，PowerShell 入口的 `.blend` / `.obj` /
  `-Morph` 三条分支均验证。

## 2026-09-06 — 六个画廊页面补「手工导出教程」附录

### 新增

原来每个 `html/index.html` 底部的附录只有几条命令，别人看了自己导不出来。现在 DOA6、DOA5LR、
FF7 Remake、FF7 Rebirth、Throne of Desire、Stellar Blade 六页的附录都换成完整教程（每页 1.8–2.3 万字符，
写在各自 `make_gallery.py` 的 `APPENDIX_HTML` 常量里，`PAGE_TEMPLATE` 用 `{appendix}` 占位）：

- **前提**：工具版本与本机默认路径（Blender 3.6.15、Noesis 32/64 位、UE Viewer 专用构建、FModel、
  Python 包），要在装了游戏的机器上跑，需要自己设的环境变量只写名字（AES key 一律不进页面）。
- **步骤**：从游戏文件到带贴图 `.blend`，每步写清作用、完整命令、产物落在哪；单个模型与批量两条路径；
  怎么列出模型 ID / 包名。
- **参数表、产物目录、坑、并行与耗时、重新生成本页、例外与已知限制**。破坏性命令（会删掉整个部件目录、
  覆盖已有产物、覆盖 FModel 全局设置的那些）都在命令旁边标了出来。

### 验证

每页起草后过两轮多代理对抗校验（命令 / 参数 / 默认路径逐条对照脚本的 `param()`、`argparse`，
外加安全与过期检查），共 72 条问题、68 条已改。抓到的实质错误例如：DOA6 的 `_objdb` 提取
`--filter "*.kidssingletondb"` 会写出 347 个文件（应为 `*Editor.kidssingletondb` 三个）、
DOA5LR 的自检命令查错了封包（霞的部件在 `chara_initial` 不在 `chara_common`）、
FF7 Remake 手套那节 `-save` 只存了 Model 包导致后面必然缺贴图、
Rebirth「24 个没有主模型包」的成分写错、Stellar Blade 打包体积与耗时是旧数字。

---

## 2026-09-05 — Stellar Blade：每个 Eve 模型打成可单独分发的文件夹（`package_outfits.py`）

### 新增

- **`scripts/stellarblade/package_outfits.py`**（Blender 3.6 headless）：`blender\Eve_*.blend` 的贴图是
  `//..\umodel_*_exports\` 相对外链，单拷 .blend 会整身丢图。脚本把每个模型打成自足的文件夹
  `D:\stellarblade_exports\packages\Eve_<包名>\`：`.blend`（贴图改成 `//textures/` 相对路径）+
  `textures\`（材质接着的 12–17 张）+ `textures\extra\`（服装自己目录里没接节点的 _N/_ORM/_Mask/换色图）+
  `preview.png` / `preview_face.png` + 中英 `README.txt` + `package.json`。参数
  `--only/--force/--lane/--lanes/--no-extra/--zip/--include-probe`，`--index`（纯 python）写 `packages\README.md`。
  实现：open → 拷贴图 → 图片路径指到新绝对位置 → `save_as_mainfile` → `make_paths_relative` → 再存 →
  重新打开校验每张图都在包内；对象/材质自定义属性里的源 PSK 绝对路径改成相对；`save_version=0`。
- 画廊 `scripts/stellarblade/html/`：manifest 记 `packageDir`，卡片多一行「独立包」指向该文件夹。

### 本批结果

148 个包（146 套服装 + 标准 Eve + 裸模；UEFormat 探针不打）29.8 GB（平均 201 MB，其中附带贴图 16.5 GB），
三路并行约 10 分钟。
校验：14 个样本包拷到 C 盘另一路径，用 `--factory-startup`（无插件）Blender 3.6.15 打开，
贴图 14/14 全部从包内加载、从副本渲染与预览一致；审查代理另外在 4.5.10 / 5.1.2 打开无误。

### 2026-09-06 按审查结果修正（全部 148 个包重打）

- `textures\extra\` 改成从已接贴图往上找 `CH_P_EVE_<服装>` 目录后整棵树递归收（01 系的 `Tex\Body`、
  `Tex\Boost` 和 49_TypeB 的 `Textures\TypeB` 原来漏掉）；同名贴图冲突时两边都加前缀，不再依赖枚举顺序。
- 相对路径统一成 `//textures/x.png` 正斜杠；打包命令加 `--factory-startup`（否则存进去的是本机启动文件
  的中文工作区名和文件浏览器路径），最终保存后再按字节把用户目录 / 导出根的残留填成 NUL；Scene 上的
  `faceit_*` 残留属性删掉。校验：148 个 .blend 二进制里 0 个含用户目录或 `stellarblade_exports`。
- `package.json` 做完才写（`.part` + `os.replace`），重做先删旧的；`--zip` 在 marker 之后打包（原来 fresh
  构建的 zip 里没有 package.json）；SKIP 判定要求 .blend 和清单里的贴图都在；统计直接从打开的文件数，
  验证 JSON 缺失或不一致记为 problem；`--lane/--lanes` 校验、目录参数取绝对路径。
- README.txt：头部对象是 `Eve_Head_Mesh_01`（表情 Shape Keys 在它上面），列出全部物体名；单位厘米说明；
  导出时先选骨架和网格（场景里还有验证相机和三盏灯）；头发只接了 alpha、颜色固定；版本"3.6 及更新
  （4.5、5.1 已实测）"；来源改成"UE Viewer + FModel 导出、Blender 3.6 组装"，注明非官方、勿再分发；
  带头套的服装提示隐藏身体看表情；extras 为 0 时不写那两行。
- `validate_eve._export_index` 同名文件只记第一个，`CH_P_EVE_60` 的 `CH_P_EVE_BB_A.png` 被 CH_P_EVE_55 的
  同名文件顶掉（全部 146 套里只有 60 / 60NH 中招）→ 索引保留全部路径，`.mat` 与贴图都优先取服装自己
  目录下的；60 / 60NH 已重导、重渲预览。
- `collect_manifest.NAMES`：加 `01 = Default Body`，`11_1` / `15_V02` 名字加区分，NH 名字去掉多余空格。

---

## 2026-09-05 — Virt-A-Mate：Look / 衣服导出脚本（`scripts/vam/`）

### 新增

- **`scripts/vam/export_vam_models.ps1`** + `export_vam_models.py` + `vam_lib.py` +
  `export_vam_model_blender.py`：与 ROE `export_character_models.ps1` 同款接口——`-List` 列出
  全部 Look（场景里的 Person 原子 + 外观预设 .vap）、衣服、头发；`-Only <key|唯一子串>` /
  `-Index <#>` / `-All` 导出为带材质 `.blend`（可选 `.glb`）+ 三视图预览。本机 119 个 `.var`：
  66 个 Look、328 件衣服、219 个头发条目。
- 一个 Look 由**游戏包 `a_per` 里的 Genesis 2 合并网格**（女 21556+1452、男 21556+1325+89 顶点，
  AssetStudioModCLI 带 `--assembly-folder` dump 后解析）+ `.vmb` morph 增量 + 内置 morph 库
  （`f_mb`/`m_mb`）+ 场景 `textures` 四区皮肤贴图（缺的回退默认皮肤包）+ 衣服 `.vab` 网格拼成；
  衣服用最近 4 顶点距离平方反比把 morph 位移搬到衣服上。贴皮肤的壳（口红层/眼影/眼膜/指甲）
  自动识别为 skin layer：BLEND 材质 + 法线外推 0.4 mm，否则 EEVEE 的 HASHED 深度预通道会在脸上
  渲出黑色蕾丝状 z-fight（实测 alpha 恒 0 也出现）。
- 逆向的格式：`.vab` DAZMesh DynamicStore（字符串头 → 顶点 → 材质名 → 基础面 → UV 面 → UV →
  UV 映射）、`.vmb`（`count + {int idx, float3}`）、创作者 Body morph 的越界索引（21556..26469，
  皆为 ~1e-5 噪声，丢弃）、内置 morph 用 displayName 引用且 `isPoseControl` 对 CTRL 系不可靠
  （改按分组名 `Pose Controls`）。全部写在 `scripts/vam/README.md` §5。
- `tests/test_vam_lib.py`：合成 `.var`/`.vab`/`.vmb`/AssetStudio dump fixture 的纯 Python 回归。
- **头发**（同日追加）：`RuntimeHairGeometryCreator` `.vab` 逆向——每个头皮顶点一条造型后的引导线
  （`int segments, float segLen, byte, int N, byte[N] 掩码, int N, {int idx, int count, Vector3[count]}[N]`，
  后接索引表与点的重复副本）。导成 Blender 曲线（引导线 + ≤7 条随机偏移子发丝，bevel 0.5–1.2 mm，
  颜色 = rootColor/tipColor 均值），加 `a_per` 里同名头皮帽（Soleil/Udane/Krayon/Leyton/Omri），
  随 morph 位移；从未造型的直线引导线（横伸出头的"铁丝"）按「≥15 cm、笔直、不向下垂」丢弃。
  Look 缺省带头发（`-NoHair` 关），头发也能单独导（`-Type hair`）。预览取景只按网格算包围盒
  （后台模式曲线包围盒不可靠）。
- **CustomUnityAsset 附件**（同日追加）：挂在人物骨骼上的 Unity 资源包原子（网格头发、耳环、王冠、
  腰链、手镯、大剑）用 AssetStudioModCLI `splitObjects` 拆成 FBX + 贴图，Blender `global_scale=100`
  导入并挂到按静止姿势重算的空物体上。姿势→静止的换算用场景里每个关节控制点的
  `localPosition/localRotation`（相对人物容器；46 个场景全有），静止关节位置来自 `a_per` 的 `DAZBone`；
  无控制点的骨骼退回正向运动学（存的骨骼旋转是相对静止朝向的增量）。`-NoAttachments` 关闭。
  xnpvv Tifa 的头发就是这种 CUA——之前"没有头发"的原因。
- **CUA 附件摆放修正**（同日）：之前把关节控制点当成骨骼位置，而控制点只是用户放的目标，只有 Off
  状态的控制点才跟着骨骼（xnpvv 头部控制点离头骨 10 cm / 5.6°，头发因此歪）。现在从链上最深的 Off
  控制点锚定（JSON 只写非默认状态；默认 On 的是 hip / chest / head / 手 / 脚），往下每段：控制点离上一帧
  正好一段骨长（±3 cm）就当物理追到了、采用控制点，否则用场景里存的骨骼旋转（Unity 欧拉表示的完整局部
  旋转，179 对 Off 父子控制点验证 0.2°）推一步——maiden_queen 全 On 的链存的骨骼角度是陈旧的预设值，
  只能信控制点。`linkTo` 指向控制点时仍跟控制点。之前"存的骨骼旋转是相对静止朝向的增量"的结论是错的，
  已改回。
- **衣服贴合改用 DAZSkinWrapStore**（同日）：Cloud 的上衣缩进胸里、裤子鼓成灯笼——`.vab` 里的顶点是
  创作者 morph 过的身体上的位置，不能按"基础体→morph 体位移"搬。解出了 DAZMesh 后面的
  `DAZSkinWrapStore`（每顶点：最近皮肤三角形 + 局部坐标 `v1 + N·(f0+surfaceOffset) + (质心−v1)·f1 +
  (N×(质心−v1))·f2`，328 件衣服验证，标准体上做的误差 0.2–0.3 mm），照 VaM 运行时那样在当前身体上
  重建，离皮肤 1–4 cm 以外的松散部位（裙摆、灯笼裤）保留制作时的形状、按贴身顶点的位移平移（逐三角形
  重建会碎成锯齿）；没有包裹数据、或切向系数中位数超过 3 个三角形宽且文件里存的位置本身合理（悬空配件：
  牛仔帽、飘带、戒指，那里包裹坐标系无意义、按存的位置摆更稳）才退回位移搬运——存的位置离身体 0.15 m 以上的
  （圈耳环 0.94 m、脐环 0.32 m、高跟鞋部件 0.28 m）仍必须靠包裹重建。顺带：DAZ 多边形从外看顺时针，之前皮肤层 / 头皮帽的"外推"其实
  是往里推，改为 `outward_normals`；衣服 `disableAnatomy` 时隐藏生殖器 graft、露出 `Hidden` 材质上的
  原生裆部面；陷进皮肤 1 mm 以内的衣服顶点沿皮肤法线推出（穿模保护）。
- **CUA 只导 `assetName` 指定的 prefab**（2026-09-06）：一个资源包常装着创作者的整套配件，之前把包里
  所有对象都导进来叠在一处（maiden_queen 的王冠、两只手镯各重复 4 份）。现在按 `assetName` 的 prefab 名筛选；
  场景没指定且包里不止一个对象就跳过该原子并在清单里注明。
- **画廊**（同日）：`vam\html\make_gallery.py`（`-Gallery` 开关）从清单生成 `vam\html\index.html`，
  缩略图写在 `D:\vam_exports\_gallery\thumbs\`，卡片列出衣服 / 头发 / morph / 附件、告警与备注，
  可按种类过滤与搜索。

### 用户如何操作

```powershell
cd E:\code\othercode\ripper_tpose\scripts\vam
.\export_vam_models.ps1 -List
.\export_vam_models.ps1 -Only VAMSOY.Angela.1~Angela~Person
.\export_vam_models.ps1 -Index 125,550 -Format blend,glb
```

产物在 `D:\vam_exports\looks\<key>\blend\` 与 `D:\vam_exports\clothings\<key>\blend\`，
清单 `D:\vam_exports\vam_models_manifest.json`，缓存 `D:\vam_exports\_cache`（首次自动建，~40 s，
默认贴图按需导出后 ~1.4 GB）。

### 实现原理与兼容性

- 坐标 `(x, y, z) → (-x, -z, y)`（镜像，面序反转）；+X 为角色右侧用脚尖朝向与脸部 UV 验证。
- 姿势 morph 缺省跳过（`-IncludePoseMorphs` 保留）；头发是引导线近似（无密度/物理）；无骨架；Decal 按 alpha 叠在漫反射上（有创作者把整套皮肤放 Decal 槽）；
  依赖包缺失的衣服/morph 记进 manifest 后继续。
- `.ps1` 字符串全 ASCII（PS 5.1 OEM 码页规则），中文包名通过参数传递没问题，`-List` 里正常显示。

### 已执行的验证

- `tests\test_vam_lib.py` PASS。
- 集成：Angela（Female Custom，4 件皮肤层）、Cloud（Male 4，6 件衣服）、Preset_Alivia（Kayla
  默认皮肤，148 morph）、瑶瑶（Lexi，女仆装 5 件 + 3 皮肤层，中文子串选择）、单件 Cheongsam set，
  全部 PASS，预览逐张看过；`-List`、`-ValidateOnly` 经 `.ps1` 走通。
- 21 个 Tifa Look（含头发重导）+ 上述 4 个 Look 带头发重导，全部 PASS，预览拼图核对。
- CUA 附件：xnpvv Tifa（网格头发落在头上）、JackyCracky Tifa/7thHeaven（耳环）、maiden_queen
  （头发/王冠/项链/腰链/手镯）、Cloud（大剑在右手）重导核对；摆放修正后这 5 个 Look 再次重导核对，
  xnpvv 头发正 / 侧 / 顶视贴合头皮，maiden_queen 原本偏 10 cm 的右手镯落回手腕。
- 目录里剩余的 40 个 Look 全部导出（同日晚），至此 66 个 Look + 1 件衣服全部 PASS，画廊 67 条；
  新导的 40 个只看了清单没有逐一目检。

---

---

## 2026-09-05 — Stellar Blade：Eve 全部 146 套服装批量导出 + 画廊

### 新增与修复

- **`scripts/stellarblade/export_outfit.ps1`**：找网格时 `.psk` 与 `.pskx` 都认（顶点多的服装
  UE Viewer 写 `.pskx`，原来 79 套直接失败）；排除 `\Temp\` 同名子包（20/26 的 Temp 版没有
  马尾锚点骨）；按名导不出网格时用 `list_models.py` 解析出完整包路径再按路径导（52 系）。
- **`scripts/stellarblade/validate_eve.py`**：`find_material_albedo` 先读材质的 UE Viewer `.mat`——
  `Diffuse=` 是真颜色图就用，是 `T_*`/引擎图标/`del` 占位就在其它槽位找 `_D/_A/_BaseColor/_ADIR`，
  在整个导出根（DLC 从 `DLC_N` 上一级算）找贴图；猜 `*_A.png` 只作兜底，并惩罚材质名里没有的
  TypeB/TypeC 换色标记。01–06 系用共享的 `ScanCloth_*_D` 且导在别的服装目录下，原来整身灰白；
  01_Body 原来拿到 TypeB 的换色贴图；11_1（Raven 变体）的自带头发原来贴成引擎图标。
- **新增 `scripts/stellarblade/html/{collect_manifest.py, make_gallery.py}`**：Stellar Blade 画廊，
  manifest 直接读 `validation\*.json`；卡片显示服装名（对照表烘进脚本）、包名徽标、表情数；
  按编号下拉，本体 / DLC / 裸模筛选。

### 本批结果

146 套（本体 136 + DLC 10）全部出 `.blend`（`39_TYPE-A/A1` 是 `MI_CH_Delete` 占位的废弃网格，
剔除），加标准 Eve、裸模、Face 探针共 149 个，
6.9 GB，在 `D:\stellarblade_exports\blender\`。三路并行每套 7–16 s。
预览逐一目视 + 两轮多代理对抗复核（第一轮抓出 01–06 灰白与 Nikke_01 未匹配，第二轮抓出 01_Body
换色错拿、11_1 头发贴成引擎图标、39_TYPE-A 占位网格）。已知局限：11_1 自带头发，管线又装了默认发型。

 + 71 个 Player 变体材质化 + 画廊

### 新增与修复

- **新增 `scripts/final/fmodel_export_player.py`**：pywinauto 驱动 FModel（备份/改写 AppSettings
  指向 Rebirth、经典浏览器、ActorX；启动、Load、展开树、`Shift+F10` 触发
  「Save Folder's Packages Models」、轮询到 3 分钟无新文件、还原设置）。以前 Rebirth 只能
  在 FModel 里逐个手点 Save Model，所以只导过 9 个 Tifa。
- **新增 `scripts/final/html/render_blend_preview.py`**：给不带预览的 .blend 补渲正面预览
  （UE/ActorX 人物正面朝 +X）。
- **新增 `scripts/final/html_rebirth/{collect_manifest.py, make_gallery.py}`**：Rebirth 画廊，
  manifest 由 `export_ff7rb_models.ps1` 的 manifest 转换，按角色下拉 + 主服装/过场/蛤蟆筛选。

### 本批结果

85 个 Player 主模型包 → FModel 写出 72 个 PSKX → 材质化 PASS 71 / FAIL 1；
13 个包 FModel 读 SkeletalMesh 失败且不可恢复（Cloud 血迹版 ×4、Aerith/Sonon 血迹版、
Toad_Standard、6 个 PC7xxx 过场版），清单见 `docs/ff7rebirth-player-export-inventory.md` §0。
产物 `D:\ff7rebirth_exports\materialized\`（7.3 GB）。

### 踩坑

FModel 全局 Mesh Format 被切成 UEFormat（另一款游戏的配置）时整目录导出写的是 `.uemodel`；
新浏览器模式没有目录右键菜单；高 DPI 下 pywinauto 鼠标坐标偏移——脚本已全部规避。



### 新增与修复

- **新增 `scripts/final/export_ff7remake_models.ps1`**：按 `docs/ff7remake-player-model-files.txt`
  的 36 个包循环「`ff7remake_export.ps1` umodel 提取 → `validate_ff7remake_model.py` 材质化」，
  支持 `-Only`、`-SkipExtract`、`-Force`、`-Lane/-Lanes`、`-List`；所有包共用
  `D:\ff7remake_exports\player\` 一个根。`enable_psk_addon.py` 负责在无头 Blender 里启用 PSK 导入器。
- **`validate_ff7remake_model.py` 两处修复**：同名 `_A` 遮罩只在材质 `.mat` 引用它时才接 Alpha
  （否则 Tifa 的衬衫/袖套/丝袜被 99% 全黑的 `BodyA_A` 透掉）；`.mat` 本包找不到时到整个导出根找
  （Yuffie 莫古利装引用 `PC0005_00` 基础包的材质，原来缺 24/34 张贴图）。预览灯光由面光改太阳光。
- **新增 `scripts/final/html/{collect_manifest.py, make_gallery.py}`**：FF7 Remake 画廊，
  manifest 直接从各包报告 JSON 汇总（不开 Blender），按角色下拉 + 主服装/贴片/蛤蟆筛选。

### 用户如何操作

见 `docs/final-fantasy-vii-remake-extraction.md`「批量导出全部 Player 主模型」。

### 本批结果

36/36 成功、缺贴图 0，每包材质化 2–8 s。完整人物 22 个；`_90/_91` 的 7 个是泪痕/血迹叠加贴片
（约 1000 顶点，不是完整人物）；Toad 7 个。产物在 `D:\ff7remake_exports\player\_blends\`。

### 验证

- Tifa 标准装修复前后对比：衬衫/丝袜回来，报告 `alpha` 只剩 Earring/Hair/Eyebrow 三个材质。
- Yuffie Moogle 修复后 `missing_preview_textures=[]`。
- 36 张预览拼图逐一目视。

（19 人 270 套 COS/DLC/DLCU）

### 新增与修复

- **`scripts/doa5lr/export_full.ps1`**：`-Archive` 缺省改为 `auto`——首次扫游戏目录全部
  36 个 `.bin` 建 `<OutRoot>\_archive_index.txt`（条目名 → 封包），之后每个部件各自查
  封包；以前一个 `-Archive` 管三个部件，服装在 `chara_common` 而脸/发型在 `chara_initial`
  的角色（霞、绫音）换装时会解不出脸。已提取过的部件目录（`<OutRoot>\<条目>\<条目>\*.fbx`）
  直接复用，不再每次 `-Force` 重解包——这也是三路并行不互相踩脸/发型目录的前提。
- **`scripts/doa5lr/build_blend.py` 就位判据放宽**：脸/头发「顶端够到身体顶端」的余量
  由身体高度 5% 放宽到 25%。兔女郎类 DLC（`AYANE_DLC_006/007` 等 11 套）的兔耳把身体
  包围盒顶端撑高约 15%，脸和头发被误判为未就位而整体上移 ~25 cm。真正未就位的头发
  （用自己原点、悬在腰腹，顶端只到 0.6）仍能判出。
- **`scripts/doa5lr/html/collect_manifest.py` / `make_gallery.py`**：从文件名解析服装条目
  （`<角色>_<名>_<COS|DLC|DLCU>_<NNN>`，无后缀即 `COS_001`），封包徽标按整个服装条目名查
  （原来只认 `_COS_001`），卡片加服装号徽标，工具栏加**按角色下拉筛选**，搜索框也搜服装号。

### 用户如何操作

```powershell
cd E:\code\othercode\ripper_tpose\scripts\doa5lr
.\export_full.ps1 KASUMI_COS_002 -Face auto -Hair 001 -Label KASUMI_Kasumi_COS_002   # 单套
# 批量：python extract_lnk.py <bin> --list 抓 <角色>_(COS|DLC)_NNN.TMC 做清单后循环上面这条
blender --background --factory-startup --python html\collect_manifest.py
python html\make_gallery.py --force
```

### 本批结果

19 名女性角色在 `chara_common` / `chara_initial` 里共 245 个 `COS/DLC` 条目：19 个 COS_001
早已导出，3 个是 10 KB 占位（`MILA_COS_008`、`SARAH_DLC_002`、`PAI_DLC_002`），其余
**223 套全部出 .blend**（三路并行，每套 5–16 s）；随后 `DLCU_NNN`（「Ultimate」系 DLC 位，
14 人 47 套，与同号 DLC 不是同一套衣服）也全部出 .blend。共 270 套 / 4.6 GB，在
`D:\doa5lr_exports\_blends\`，对照表见该目录 README §1。头发统一 `HAIR_001`
（官方每套服装的默认发型无法从条目名得知）。画廊 291 个模型。

### 验证

- `KASUMI_COS_002`：84 材质重建、135 贴图打包、脸/发型复用无重解包。
- 270 套预览拼图逐一目视：Alpha-152 通体白色仍是素材本身；兔耳装修复前后对比
  脸/头发回到颈部；无其它对齐或材质异常。

---

---

## 2026-09-05 — FF7 Rebirth：FModel 整目录自动导出 + 71 个 Player 变体材质化 + 画廊

### 新增与修复

- **新增 `scripts/final/fmodel_export_player.py`**：pywinauto 驱动 FModel（备份/改写 AppSettings
  指向 Rebirth、经典浏览器、ActorX；启动、Load、展开树、`Shift+F10` 触发
  「Save Folder's Packages Models」、轮询到 3 分钟无新文件、还原设置）。以前 Rebirth 只能
  在 FModel 里逐个手点 Save Model，所以只导过 9 个 Tifa。
- **新增 `scripts/final/html/render_blend_preview.py`**：给不带预览的 .blend 补渲正面预览
  （UE/ActorX 人物正面朝 +X）。
- **新增 `scripts/final/html_rebirth/{collect_manifest.py, make_gallery.py}`**：Rebirth 画廊，
  manifest 由 `export_ff7rb_models.ps1` 的 manifest 转换，按角色下拉 + 主服装/过场/蛤蟆筛选。

### 本批结果

85 个 Player 主模型包 → FModel 写出 72 个 PSKX → 材质化 PASS 71 / FAIL 1；
13 个包 FModel 读 SkeletalMesh 失败且不可恢复（Cloud 血迹版 ×4、Aerith/Sonon 血迹版、
Toad_Standard、6 个 PC7xxx 过场版），清单见 `docs/ff7rebirth-player-export-inventory.md` §0。
产物 `D:\ff7rebirth_exports\materialized\`（7.3 GB）。

### 踩坑

FModel 全局 Mesh Format 被切成 UEFormat（另一款游戏的配置）时整目录导出写的是 `.uemodel`；
新浏览器模式没有目录右键菜单；高 DPI 下 pywinauto 鼠标坐标偏移——脚本已全部规避。



### 新增与修复

- **新增 `scripts/final/export_ff7remake_models.ps1`**：按 `docs/ff7remake-player-model-files.txt`
  的 36 个包循环「`ff7remake_export.ps1` umodel 提取 → `validate_ff7remake_model.py` 材质化」，
  支持 `-Only`、`-SkipExtract`、`-Force`、`-Lane/-Lanes`、`-List`；所有包共用
  `D:\ff7remake_exports\player\` 一个根。`enable_psk_addon.py` 负责在无头 Blender 里启用 PSK 导入器。
- **`validate_ff7remake_model.py` 两处修复**：同名 `_A` 遮罩只在材质 `.mat` 引用它时才接 Alpha
  （否则 Tifa 的衬衫/袖套/丝袜被 99% 全黑的 `BodyA_A` 透掉）；`.mat` 本包找不到时到整个导出根找
  （Yuffie 莫古利装引用 `PC0005_00` 基础包的材质，原来缺 24/34 张贴图）。预览灯光由面光改太阳光。
- **新增 `scripts/final/html/{collect_manifest.py, make_gallery.py}`**：FF7 Remake 画廊，
  manifest 直接从各包报告 JSON 汇总（不开 Blender），按角色下拉 + 主服装/贴片/蛤蟆筛选。

### 用户如何操作

见 `docs/final-fantasy-vii-remake-extraction.md`「批量导出全部 Player 主模型」。

### 本批结果

36/36 成功、缺贴图 0，每包材质化 2–8 s。完整人物 22 个；`_90/_91` 的 7 个是泪痕/血迹叠加贴片
（约 1000 顶点，不是完整人物）；Toad 7 个。产物在 `D:\ff7remake_exports\player\_blends\`。

### 验证

- Tifa 标准装修复前后对比：衬衫/丝袜回来，报告 `alpha` 只剩 Earring/Hair/Eyebrow 三个材质。
- Yuffie Moogle 修复后 `missing_preview_textures=[]`。
- 36 张预览拼图逐一目视。

（19 人 270 套 COS/DLC/DLCU）

### 新增与修复

- **`scripts/doa5lr/export_full.ps1`**：`-Archive` 缺省改为 `auto`——首次扫游戏目录全部
  36 个 `.bin` 建 `<OutRoot>\_archive_index.txt`（条目名 → 封包），之后每个部件各自查
  封包；以前一个 `-Archive` 管三个部件，服装在 `chara_common` 而脸/发型在 `chara_initial`
  的角色（霞、绫音）换装时会解不出脸。已提取过的部件目录（`<OutRoot>\<条目>\<条目>\*.fbx`）
  直接复用，不再每次 `-Force` 重解包——这也是三路并行不互相踩脸/发型目录的前提。
- **`scripts/doa5lr/build_blend.py` 就位判据放宽**：脸/头发「顶端够到身体顶端」的余量
  由身体高度 5% 放宽到 25%。兔女郎类 DLC（`AYANE_DLC_006/007` 等 11 套）的兔耳把身体
  包围盒顶端撑高约 15%，脸和头发被误判为未就位而整体上移 ~25 cm。真正未就位的头发
  （用自己原点、悬在腰腹，顶端只到 0.6）仍能判出。
- **`scripts/doa5lr/html/collect_manifest.py` / `make_gallery.py`**：从文件名解析服装条目
  （`<角色>_<名>_<COS|DLC|DLCU>_<NNN>`，无后缀即 `COS_001`），封包徽标按整个服装条目名查
  （原来只认 `_COS_001`），卡片加服装号徽标，工具栏加**按角色下拉筛选**，搜索框也搜服装号。

### 用户如何操作

```powershell
cd E:\code\othercode\ripper_tpose\scripts\doa5lr
.\export_full.ps1 KASUMI_COS_002 -Face auto -Hair 001 -Label KASUMI_Kasumi_COS_002   # 单套
# 批量：python extract_lnk.py <bin> --list 抓 <角色>_(COS|DLC)_NNN.TMC 做清单后循环上面这条
blender --background --factory-startup --python html\collect_manifest.py
python html\make_gallery.py --force
```

### 本批结果

19 名女性角色在 `chara_common` / `chara_initial` 里共 245 个 `COS/DLC` 条目：19 个 COS_001
早已导出，3 个是 10 KB 占位（`MILA_COS_008`、`SARAH_DLC_002`、`PAI_DLC_002`），其余
**223 套全部出 .blend**（三路并行，每套 5–16 s）；随后 `DLCU_NNN`（「Ultimate」系 DLC 位，
14 人 47 套，与同号 DLC 不是同一套衣服）也全部出 .blend。共 270 套 / 4.6 GB，在
`D:\doa5lr_exports\_blends\`，对照表见该目录 README §1。头发统一 `HAIR_001`
（官方每套服装的默认发型无法从条目名得知）。画廊 291 个模型。

### 验证

- `KASUMI_COS_002`：84 材质重建、135 贴图打包、脸/发型复用无重解包。
- 270 套预览拼图逐一目视：Alpha-152 通体白色仍是素材本身；兔耳装修复前后对比
  脸/头发回到颈部；无其它对齐或材质异常。

---

---

## 2026-09-05 — FF7 Remake：36 个 Player 主模型批量导出 + 画廊

### 新增与修复

- **新增 `scripts/final/export_ff7remake_models.ps1`**：按 `docs/ff7remake-player-model-files.txt`
  的 36 个包循环「`ff7remake_export.ps1` umodel 提取 → `validate_ff7remake_model.py` 材质化」，
  支持 `-Only`、`-SkipExtract`、`-Force`、`-Lane/-Lanes`、`-List`；所有包共用
  `D:\ff7remake_exports\player\` 一个根。`enable_psk_addon.py` 负责在无头 Blender 里启用 PSK 导入器。
- **`validate_ff7remake_model.py` 两处修复**：同名 `_A` 遮罩只在材质 `.mat` 引用它时才接 Alpha
  （否则 Tifa 的衬衫/袖套/丝袜被 99% 全黑的 `BodyA_A` 透掉）；`.mat` 本包找不到时到整个导出根找
  （Yuffie 莫古利装引用 `PC0005_00` 基础包的材质，原来缺 24/34 张贴图）。预览灯光由面光改太阳光。
- **新增 `scripts/final/html/{collect_manifest.py, make_gallery.py}`**：FF7 Remake 画廊，
  manifest 直接从各包报告 JSON 汇总（不开 Blender），按角色下拉 + 主服装/贴片/蛤蟆筛选。

### 用户如何操作

见 `docs/final-fantasy-vii-remake-extraction.md`「批量导出全部 Player 主模型」。

### 本批结果

36/36 成功、缺贴图 0，每包材质化 2–8 s。完整人物 22 个；`_90/_91` 的 7 个是泪痕/血迹叠加贴片
（约 1000 顶点，不是完整人物）；Toad 7 个。产物在 `D:\ff7remake_exports\player\_blends\`。

### 验证

- Tifa 标准装修复前后对比：衬衫/丝袜回来，报告 `alpha` 只剩 Earring/Hair/Eyebrow 三个材质。
- Yuffie Moogle 修复后 `missing_preview_textures=[]`。
- 36 张预览拼图逐一目视。

（19 人 270 套 COS/DLC/DLCU）

### 新增与修复

- **`scripts/doa5lr/export_full.ps1`**：`-Archive` 缺省改为 `auto`——首次扫游戏目录全部
  36 个 `.bin` 建 `<OutRoot>\_archive_index.txt`（条目名 → 封包），之后每个部件各自查
  封包；以前一个 `-Archive` 管三个部件，服装在 `chara_common` 而脸/发型在 `chara_initial`
  的角色（霞、绫音）换装时会解不出脸。已提取过的部件目录（`<OutRoot>\<条目>\<条目>\*.fbx`）
  直接复用，不再每次 `-Force` 重解包——这也是三路并行不互相踩脸/发型目录的前提。
- **`scripts/doa5lr/build_blend.py` 就位判据放宽**：脸/头发「顶端够到身体顶端」的余量
  由身体高度 5% 放宽到 25%。兔女郎类 DLC（`AYANE_DLC_006/007` 等 11 套）的兔耳把身体
  包围盒顶端撑高约 15%，脸和头发被误判为未就位而整体上移 ~25 cm。真正未就位的头发
  （用自己原点、悬在腰腹，顶端只到 0.6）仍能判出。
- **`scripts/doa5lr/html/collect_manifest.py` / `make_gallery.py`**：从文件名解析服装条目
  （`<角色>_<名>_<COS|DLC|DLCU>_<NNN>`，无后缀即 `COS_001`），封包徽标按整个服装条目名查
  （原来只认 `_COS_001`），卡片加服装号徽标，工具栏加**按角色下拉筛选**，搜索框也搜服装号。

### 用户如何操作

```powershell
cd E:\code\othercode\ripper_tpose\scripts\doa5lr
.\export_full.ps1 KASUMI_COS_002 -Face auto -Hair 001 -Label KASUMI_Kasumi_COS_002   # 单套
# 批量：python extract_lnk.py <bin> --list 抓 <角色>_(COS|DLC)_NNN.TMC 做清单后循环上面这条
blender --background --factory-startup --python html\collect_manifest.py
python html\make_gallery.py --force
```

### 本批结果

19 名女性角色在 `chara_common` / `chara_initial` 里共 245 个 `COS/DLC` 条目：19 个 COS_001
早已导出，3 个是 10 KB 占位（`MILA_COS_008`、`SARAH_DLC_002`、`PAI_DLC_002`），其余
**223 套全部出 .blend**（三路并行，每套 5–16 s）；随后 `DLCU_NNN`（「Ultimate」系 DLC 位，
14 人 47 套，与同号 DLC 不是同一套衣服）也全部出 .blend。共 270 套 / 4.6 GB，在
`D:\doa5lr_exports\_blends\`，对照表见该目录 README §1。头发统一 `HAIR_001`
（官方每套服装的默认发型无法从条目名得知）。画廊 291 个模型。

### 验证

- `KASUMI_COS_002`：84 材质重建、135 贴图打包、脸/发型复用无重解包。
- 270 套预览拼图逐一目视：Alpha-152 通体白色仍是素材本身；兔耳装修复前后对比
  脸/头发回到颈部；无其它对齐或材质异常。

---

---

## 2026-09-05 — DOA5LR：换服装批量导出（19 人 270 套 COS/DLC/DLCU）

### 新增与修复

- **`scripts/doa5lr/export_full.ps1`**：`-Archive` 缺省改为 `auto`——首次扫游戏目录全部
  36 个 `.bin` 建 `<OutRoot>\_archive_index.txt`（条目名 → 封包），之后每个部件各自查
  封包；以前一个 `-Archive` 管三个部件，服装在 `chara_common` 而脸/发型在 `chara_initial`
  的角色（霞、绫音）换装时会解不出脸。已提取过的部件目录（`<OutRoot>\<条目>\<条目>\*.fbx`）
  直接复用，不再每次 `-Force` 重解包——这也是三路并行不互相踩脸/发型目录的前提。
- **`scripts/doa5lr/build_blend.py` 就位判据放宽**：脸/头发「顶端够到身体顶端」的余量
  由身体高度 5% 放宽到 25%。兔女郎类 DLC（`AYANE_DLC_006/007` 等 11 套）的兔耳把身体
  包围盒顶端撑高约 15%，脸和头发被误判为未就位而整体上移 ~25 cm。真正未就位的头发
  （用自己原点、悬在腰腹，顶端只到 0.6）仍能判出。
- **`scripts/doa5lr/html/collect_manifest.py` / `make_gallery.py`**：从文件名解析服装条目
  （`<角色>_<名>_<COS|DLC|DLCU>_<NNN>`，无后缀即 `COS_001`），封包徽标按整个服装条目名查
  （原来只认 `_COS_001`），卡片加服装号徽标，工具栏加**按角色下拉筛选**，搜索框也搜服装号。

### 用户如何操作

```powershell
cd E:\code\othercode\ripper_tpose\scripts\doa5lr
.\export_full.ps1 KASUMI_COS_002 -Face auto -Hair 001 -Label KASUMI_Kasumi_COS_002   # 单套
# 批量：python extract_lnk.py <bin> --list 抓 <角色>_(COS|DLC)_NNN.TMC 做清单后循环上面这条
blender --background --factory-startup --python html\collect_manifest.py
python html\make_gallery.py --force
```

### 本批结果

19 名女性角色在 `chara_common` / `chara_initial` 里共 245 个 `COS/DLC` 条目：19 个 COS_001
早已导出，3 个是 10 KB 占位（`MILA_COS_008`、`SARAH_DLC_002`、`PAI_DLC_002`），其余
**223 套全部出 .blend**（三路并行，每套 5–16 s）；随后 `DLCU_NNN`（「Ultimate」系 DLC 位，
14 人 47 套，与同号 DLC 不是同一套衣服）也全部出 .blend。共 270 套 / 4.6 GB，在
`D:\doa5lr_exports\_blends\`，对照表见该目录 README §1。头发统一 `HAIR_001`
（官方每套服装的默认发型无法从条目名得知）。画廊 291 个模型。

### 验证

- `KASUMI_COS_002`：84 材质重建、135 贴图打包、脸/发型复用无重解包。
- 270 套预览拼图逐一目视：Alpha-152 通体白色仍是素材本身；兔耳装修复前后对比
  脸/头发回到颈部；无其它对齐或材质异常。

---

---

## 2026-09-05 — DOA6：mod 导出支持发型/脸部件，批量转出 45 个社区 mod 变体

### 新增与修复

- **`scripts/doa6/export_nude_mod.ps1` 重写为按部件驱动**：以前只认 mod 里的服装 g1m，
  现在按 `<CHR>_<COS|HAIR|FACE>_<NNN>` 把 mod 的 g1m 分类，mod 给什么就换什么，
  缺的部件用官方 `COS_001 / FACE_001 / HAIR_001` 补齐（`-Cos/-Face/-Hair` 改编号）。
  `-Chr` 可省略（按 g1m 名推断），`-Label` 缺省由 zip 名生成，新增 `-NoPreview`。
  `-Cos/-Face/-Hair` 除编号外也接受完整部件名（`-Face AYA_FACE_001`，body-swap 类 mod
  用别的角色的脸），官方件本机没导出过时自动调 `export_character.ps1` 现场导。
- **mod 自带 `<id>.ktid` 优先于原版**：Yor Forger 的发型 mod 把贴图槽位从 6 个扩成
  13 个，用原版 ktid 解析时 44 个 submesh 全部无贴图（渲成白发）。现在先找 g1m 旁边
  的 ktid；另加兜底——路线 A 若留下有顶点却无 albedo 的 submesh，自动改走启发式。
- **mod 若带官方部件的贴图（如 `PHFFACE001_face_kidsalb`）**，把官方部件复制一份叠上
  mod 贴图再组装，不再丢弃这些贴图。
- **`mod_matmap.py --key <部件键>`**：多部件 mod 的 Material 目录混着几套贴图，
  启发式只看本部件的 g1t（无匹配时退回全部）。
- **`html/collect_manifest.py`**：mod 变体的判定从「服装目录是 `<Label>_cos`」放宽到
  `_cos/_face/_hair` 任一，贴图计数同样覆盖三个目录；否则发型 mod 会被标成官方。
- 两处老坑再次踩到并修掉：PowerShell 函数里 python 的 stdout 会混进返回值
  （`$partDirs` 变脏 → "blend 未生成"），全部改成 `| ForEach-Object { Write-Host }`；
  Blender 输出改写到 `_blends\<Label>.log`，失败时打印尾部而不是静默。

### 用户如何操作

```powershell
cd E:\code\othercode\ripper_tpose\scripts\doa6
.\export_nude_mod.ps1 D:\doa_mods\doa6\_zips\<mod>.zip -Label MOM_Momiji_LooseHair   # 发型 mod
.\export_nude_mod.ps1 <zip> -Label PHF_YorForger_Bikini                              # 服装+发型 mod
.\export_nude_mod.ps1 <已解压目录> -Chr AYA -Label AYA_Ayane_Fachan2 -Assign "5=body"  # 纠正启发式
```

产物 `D:\doa6_exports\_blends\<Label>.blend` + `_preview.png`，部件暂存目录
`<Label>_cos / _face / _hair`。全部 mod 的对照表与已知缺陷见 `D:\doa6_exports\README.md` §1.5。

### 本批结果

`D:\doa_mods\doa6\_zips\` 里 39 个 zip：2 个是重复文件；Rosario+Vampire Moka（108 MB）
首次下载被 GameBanana 截断到 18 MB，`curl -sL --retry 3` 重下后是 10 个子 mod 的合集包，
出了 7 个可用的（白发 Moka × Kokoro 服装 5 个、粉发 Honoka 校服 2 个）。其余 36 个 +
早先 5 个，共 **45 个 .blend 全部成功**（三路并行，每个 11–32 s）。人工看预览后处理了：

- `SKD_Tamaki_*`（5 个）：Tamaki 是未装 DLC，本机没有脸/发型，只出身体（脚本警告而非报错）。
- `SKD_Tamaki_NudeMicroBikini`、`AYA_Ayane_Fachan2` 原 mod 不带皮肤 albedo，
  从同角色其它 mod 借了 `*_body_kidsalb/nmh` 放进 `D:\doa_mods\doa6\_patched\` 副本重跑。
- `AYA_Ayane_TropicalTune2`：g1m 里身体的三角面被删光（顶点还在），是 mod 本身如此。

### 验证

- Yor Forger：修复前预览白发，修复后黑发+金饰，`matmap.json` 里 43 个有顶点 submesh 全部有 alb。
- 45 个预览拼图逐一目视：无皮肤/衣物互换；黑色「Buckle Up」紧身衣与 NSFW1 湿衬衫经
  贴图均值/alpha 统计确认是 mod 设计。
- `mod_matmap.py --key` 对 Yor（27 个 g1t 混三部件）只取 `PHFCOS037` 的 3 个部位。

---

---

## 2026-08-30 — Rise of Eros：只打包用到的贴图，清理导出目录冗余

### 新增与修复

- **`export_character_model_blender.py` 与 `export_nude_model_blender.py`**：
  `pack_images()` 由"遍历 `bpy.data.images` 全打包"改为只打包**模型材质实际引用**
  的图片（沿材质节点树收集 `TEX_IMAGE`）。

### 根因

FBX 导入时 Blender 会**按 FBX 同级目录**为文件里提到的每张贴图创建图片数据块，
而插件随后是用 `_textures`（或暂存目录）里的副本重建材质的——两套数据块并存，
后者才被材质引用。旧的 `pack_images()` 不加区分地全打包，于是：

1. **.blend 里嵌入了大量没有任何材质使用的重复贴图**。修复后 g11 的 blend
   从 66.8 MB 降到 31.8 MB（−52%），b01 裸模从 15.8 MB 降到 13.4 MB。
2. 一旦把 `FBX_GameObjects` 子目录里的冗余贴图副本清掉，打包就会硬失败
   （`无法打包文件,找不到资源路径`）——**两条管线都会失败**，不只是穿衣那条。

### 清理脚本入库

- 新增 `scripts/riseoferos/prune_exports.py`（缺省空跑，`--apply` 才删）与纯 Python
  回归 `tests/test_prune_exports.py`。重复副本每次重新提取都会再长出来，所以这是
  常备维护脚本而不是一次性操作。
- 三道安全机制：贴图副本必须与本角色 `_textures` 的同名文件**哈希一致**才删；
  `.blend1` 必须对应 `.blend` 仍在才删（孤儿备份是唯一副本）；`_textures\` 与
  `blend\` 不进入遍历。测试用合成目录覆盖同名不同内容、无 `_textures` 的角色、
  受保护目录里的同名文件、孤儿 `.blend1`，并验证幂等；逐条破坏上述机制均能让
  测试失败（其中去掉受保护目录过滤会导致连 `_textures` 原件一起删）。

### 导出目录清理

`D:\roe_exports` 从 **46.6 GB 降到 28.1 GB**，删除的两类都逐文件校验过：

- **5378 个 PNG / 18.00 GB**：`extract_character.ps1` 每次运行都会把每张贴图
  在 `_textures\` 存一份、又在**每个对象子目录**各复制一份。删除前对每个文件
  与其 `_textures` 孪生文件做了完整 MD5 比对，一致才删。
- **21 个 `.blend1` / 0.53 GB**：Blender 备份，且仅在对应 `.blend` 仍存在时删除。

保留：`blend\`（120 个成品 + 120 张预览图）、`_textures\`（128 个角色目录全部
都有）、全部 FBX、以及子目录里 `_textures` 没有的 164 个独有 PNG（含 XPS 流程
烘焙的 `roe_eye_baked.png`）。

> **教训**：清理前我判断"两条管线都不受影响"，理由是材质读的是 `_textures`。
> 这个判断漏了 Blender 导入器自己创建的那批数据块——**材质用不到，打包却会碰**。
> 结论是对的（那些副本确实是冗余），但必须先修 `pack_images()` 再删。

---

---

## 2026-08-30 — Rise of Eros：修复 a00 眼球（头身合一、无 Eyeball 骨骼组）

### 新增与修复

- **`export_character_model_blender.py`**：`find_head()` 返回 `None`（头身合一）时，
  按几何特征认出眼球组件（250–800 面 + UV 基本铺满 0–1）并追加
  `module.eye_mat()` 程序化眼球材质；manifest 新增 `fusedHeadEyes` 字段。
  详见[避坑手册 #16](roe-material-pitfalls.md)。

### 问题与根因

a00 通用素体双眼渲染成白褐色碎块。它的网格叫 `pc_a00_nk`（不是 `*_nk_body`），顶点组
只有 `Bip000 *` 骨骼、**没有 `Eyeball` 组**，名字里也没有 `head` 词元——`find_head()`
两条判据全落空返回 `None`，眼/睫/眉分类整个被跳过；裸模 worker 的
`split_combined_nude_body` 又因为名字不匹配 `(?:^|_)nk_body$` 直接返回 `None`。
**两条既有路径都没接住它**（README §4 那句"a00 两网格/两材质"正是这个状态）。

但 a00 的眼球本身完全标准：两个 432 面、UV 铺满 0–1（0.0004–0.9995）的组件，签名与
g06 等角色一致。它们拿到了身体图集，满 0–1 的 UV 去采样身体图就渲成了碎块。

修法是在没有独立 head 网格时按几何特征直接认眼球，而**不是**放宽 `find_head()`——
把整块身体当 head 交给 `classify_head` 会把大半个躯干判成脸，那正是
`split_combined_nude_body` 当初要解决的问题。

### 验证

- a00 命中 864 面（2×432）挂上 `eye_mat`，材质槽 2→3，虹膜贴图
  `pc_a_nk_eye_iris_rgbx_Albedo.png` 进入 textures；特写渲染确认蓝色虹膜、瞳孔、
  眼白都正常。
- 守卫只在完全找不到独立 head 网格时触发，120 个模型里只有 a00 属于这种情况。

---

---

## 2026-08-30 — Rise of Eros：修复 g05 "没有眼球"（显式 face 槽抢走眼球）

### 新增与修复

- **`roe_xps_addon.py` / `classify_head`**：为 F10 加的"显式 face 槽 → 强制 slot 0"
  逐面覆盖增加 `and slot != 1` 例外，组件级判定为眼球的面不再被拉回脸。
  详见[避坑手册 #15](roe-material-pitfalls.md)。
- **`export_character_models.ps1`**：硬告警从只看 `face` 扩展到 `face` + `eye`
  两个槽（其余槽为 0 可能是正常的，判读表见避坑手册）。

### 问题与根因

用户报告 `pc_g05_hd.fbx` 眼睛没有眼球。`headSlots` 一眼定位：g05 的 eye 槽 **0 个面**，
而同体型 g01/g04/g06 都是 864；那 864 个面并进了 face（14,633 = 13,769 + 864），
所以眼球被刷上了脸部贴图。

眼球的连通块识别其实完全正常——428 面、Eyeball 权重 0.998、UV 铺满 0–1，
`w['eyeball'] > 0.9` 直接命中。问题在最后那轮逐面覆盖：g05 的原始槽是
`['pc_g_nk_face', 'pc_g_nk_eyebrow', 'pc_g_nk_tears']`，**没有 `pc_g_nk_eyes`**，
眼球面挂在 face 材质索引上，于是那条为 F10 加的覆盖把判对的眼球又拽回了脸。
g01/g04/g06 都有独立 eyes 槽，所以不受影响。

### 验证

- g05 恢复 `face/eye/lash/brow/overlay = 13769/864/660/228/548`，与同体型一致；
  渲染确认虹膜正常。
- 十个敏感角色（含 F10）改前改后**逐槽面数完全一致**，5 个合成回归测试全过。
- 全量重跑无 `face`/`eye` 为 0 的告警。

### 顺带澄清：槽为 0 不一定是缺陷

新增的 `headSlots` 扫描还查出 f11 `lash=0`、k06 与 i01–i04 `brow=0`。逐个看渲染确认
**都是正常的**：f11 眼部整个被金色面罩盖住、k06 戴眼罩且刘海遮眉、i 体型的眉毛本来
就烘进 face 图（坑 #13 已有记载）。因此硬告警只覆盖 `face` 与 `eye` 两个"为 0 必错"
的槽，其余留在 `headSlots` 供人工判读，避免噪音淹没真问题。

---

---

## 2026-08-30 — Rise of Eros：修复 f05 "没有脸"（残缺原始材质表）

### 新增与修复

- **`roe_xps_addon.py` / `classify_head`**：原始材质槽里有 eye/brow/lash/tear 这类
  特征槽、却**没有任何 face 槽**时，判定这份表不可信，清空 names 与 indices 走几何
  回退。详见[避坑手册 #14](roe-material-pitfalls.md)。
- **`export_character_model_blender.py`**：统计 head 每个材质槽的面数，新增
  `headSlots` 与 `headFacePolygons` 两个 manifest 字段；`export_character_models.ps1`
  在 `headFacePolygons` 为 0 时红字报警。

### 问题与根因

用户报告 `pc_f05_hd.fbx` 与 `pc_f05_outfit1_hd.fbx` 导出后没有脸——一对眼球悬在头发
里，下半张脸空白。**所有既有检查都是绿的**：插件自检 `缺贴图 0`，manifest 的
`untexturedSlots`、`familyMismatches` 全空，face 槽还正确挂着
`pc_f_nk_face_rgbx_Albedo.png`。贴图没问题，**是那个槽一个面都没有**。

这两份 FBX 的 head 只保留了 `pc_f_nk_eyebrow` 和 `pc_f_nk_tears` 两个原始材质槽，
face 和 eyes 槽在打包时就丢了，整张脸的多边形挂在这两个残存索引上。`classify_head`
见到有原始槽名就信任：`source_is_tear` 把 11,172 个面判给透明罩层，
`source_is_brow_or_lash` 把另外 8,376 个面判给睫毛眉毛，face 槽剩 0 个面。

同角色的 `pc_f05_hd (1)` 压根没有原始槽名，走几何回退反而分对了（face 18,322 面）
——**一份残缺的表比完全没有表更有害**，所以正确做法是识别并丢弃它，而不是换 FBX：
`(2)` 才有正确的三槽身体分区，`(1)` 只有一个身体槽且会按通配符错挂成 outfit1 贴图。

### 验证

- f05 两个模型 face 槽由 0 恢复到 18,322 面，渲染确认脸、角、精灵耳与红披风配色正确。
- a06/a07/a08/b02/f06/f10/g09/i03/j01/m02 十个角色改前改后**逐槽面数完全一致**
  （0/10 变化），5 个合成回归测试全过。
- 全量重跑 123 个条目，无 `headFacePolygons=0` 告警。

### 顺带修的一个脚本坑

给 ps1 加中文告警字符串导致整个脚本解析失败（`Unexpected token`、`missing
terminator`），六个分片全部空跑，还把 manifest 覆盖成空的。**PowerShell 5.1 会用 OEM
代码页读取无 BOM 的 .ps1**，多字节中文在 `#` 注释里无害，在**字符串字面量里会拆出引号
破坏解析**。仓库既有 ps1 的中文一律只在注释里，字符串全 ASCII——这条现在写进了文件
注释。教训：改完 ps1 先跑
`[System.Management.Automation.Language.Parser]::ParseFile()` 验证再批量执行。

---

---

## 2026-08-30 — Rise of Eros：穿衣角色批量材质化 + 预览图，新内容盘点

### 新增与修复

- 新增 `scripts/riseoferos/export_character_models.ps1` 与其 Blender worker
  `export_character_model_blender.py`：把每个已提取角色目录里最合适的模型 FBX
  重建材质、把贴图打包进 `.blend`，并在**同一目录**渲染一张三视图预览 PNG
  （3/4 + 正面 + 头部特写，横向拼接）。这是 §4 裸模批量脚本的穿衣角色对应物。
- 全量执行结果：**120 个模型 PASS、0 FAIL、17 NOMESH**，共 7.0 GB。
  产物在 `D:\roe_exports\<id>\blend\<stem>.blend` + `<stem>_preview.png`，
  全量清单 `D:\roe_exports\character_models_manifest.json`。
- **候选回退与 NOMESH**：worker 的第一个参数改为 `;` 分隔的候选列表，按
  `hd → ld → nk → Prefab_nk_model → nk_bs` 顺序逐个导入，**先检查是否真有网格
  再挂材质**。d10 / e11 / i06 只有 0.3MB 的 `*_nk_bs.fbx`（纯骨架壳，本体复用
  同字母基础体），连同另外 14 个只有 `chara_bare_pc_<id>_nk.ab` 的活动 NPC 一起
  记为 `NOMESH`——这是资源本身的性质，不再算作失败。
- **二次贴图解析**（worker 内，未改动共享插件）：插件挂完材质后，仍无 Base Color
  的槽再查一次 Albedo 索引，**只在唯一命中时**才补挂。规则是逐级放宽的探针——
  原名 → 去尾部 `hd/ld` → 去尾部数字 → 武器再试角色自己的 `wp_<id>` 图集。
  修好 12 个模型的武器/护甲槽（`wp_a_R` ← `wp_a_12`、`pc_h08_hd_armor01` ←
  `pc_h08_hd_armor`、`pc_h07_hd_body2` ← `pc_h07_hd_body` 等）。**能匹配到两张
  图的一律不补**：挂错贴图比留灰更糟，e10 的第三个身体槽（只出 body1/body2）
  就按这条留灰。
- 预览渲染用 **Standard** 视图变换而不是 Blender 默认的 Filmic——Filmic 会把
  Albedo 图集去饱和，导致预览图没法用来判断有没有挂错贴图。补白色取自渲染背景
  的角像素，不再是黑边。
- 新增 `-ManifestPath`：默认那一个 manifest 不支持并发写，多进程分片跑时必须
  给每个分片单独一个，跑完再合并。本次即用 6 分片并行（24 核机器约 25 分钟）。
- README 新增 §5 说明本脚本；原 §5–§10 顺延为 §6–§11，正文交叉引用同步更新。
- 新增 `scripts/riseoferos/html/make_gallery.py` 与它生成的 `html/index.html`：
  按 manifest 出一页可搜索/按体型筛选的模型总览，每卡含预览图、模型名、blend
  完整路径（可复制）、网格与材质槽统计、缺图/补挂角标，附录是导出脚本用法。
  179 MB 预览图缩成 2.9 MB 缩略图（平均 25 KB），**写到
  `D:\roe_exports\_gallery\thumbs\` 而非仓库**——仓库不收游戏素材这条规矩不破。
  页面靠 `file://` 引用本机文件，换机器重跑一次即可。
  踩坑记录：`.card` 上的 `display:flex` 会盖掉浏览器对 `[hidden]` 的
  `display:none`，筛选看着失效，必须显式补 `.card[hidden]{display:none!important}`。

### 顺带处理的资源盘点

- **如何判断游戏有没有新内容**：不要看 Steam 安装目录的时间戳——2026-08-01 的
  整包重下把全部 14046 个 `.ab` 刷成了同一个 mtime，按时间比会误报几十个"过期"。
  正确做法是拿运行时缓存（`%USERPROFILE%\AppData\LocalLow\Pinkcore\...`，约 807
  个文件）和安装目录**按文件名 + 大小做差集**：只在缓存里的 = 全新，大小不同的
  = 更新过。
- 据此发现并处理：新角色 **m02**（已导出 FBX + 45 贴图，并材质化为
  `m02\blend\pc_m02_hd.blend`）、j10 / k02 的新装、m01 的女仆装
  （`suit_maid`，产出 `pc_m01_outfit1_hd.fbx`）、3 件 26AUG 新配饰、新敌人
  `en_flesh_horror_001`。
- **配饰的正确导法**：104 个配饰网格全在 `chara_components_common.ab` 一个包里，
  逐件的 `accessory_<hash>_*.ab` 只有几 KB、是索引存根，贴图在配对的
  `chara_tex_<hash>_*_obj001.ab`。按件建目录会得到 104 份完全相同的 FBX；正确做法
  是把 components_common + 全部 `chara_tex_*_obj001` 一次性提取到
  `D:\roe_exports\components_accessories\`（104 FBX / 285 PNG）。
- 删除假目录 `D:\roe_exports\g16`：18 个文件全是 g/f 家族公共贴图加一把
  `wp_g01`，没有任何 g16 文件；游戏里也不存在 `chara_*_pc_g16` 包（"g16" 只出现在
  `mainstageavg16`、`env_tex_painting16` 这类无关包名里）。

### 用户如何操作

```powershell
cd E:\code\othercode\ripper_tpose\scripts\riseoferos
.\export_character_models.ps1 -List            # 看可转清单和各自用的 FBX
.\export_character_models.ps1                  # 全部转换，已有产物跳过
.\export_character_models.ps1 -Only m02 -Force # 重做单个角色
```

`.blend` 内嵌贴图、脱离 `_textures` 也能打开；预览图就在 `.blend` 旁边。缺共享
头部贴图而失败时（b01/g04/g05/l01 本次即如此），先补一次
`.\extract_character.ps1 <id> -ExportTextures` 再重跑。

### 验证

- 123 个候选条目全部跑完：120 PASS / 0 FAIL / 17 NOMESH，磁盘上 120 个 `.blend`
  与 120 张 `_preview.png` 数量一致。
- manifest 审计：`familyMismatches` **全部为空**（没有任何模型挂上别的字母体型的
  公共脸/发贴图）；`untexturedSlots` 从 15 个模型降到 3 个，且都确认为资源本身
  没出对应图（a00 的 `liquid` 特效网格、e10 的第三身体槽、j06 的武器）。
- 目检渲染：a01、j01、h08、g04、m02 的预览图逐张确认脸/眼/睫毛/头发/服装/武器
  贴图正确。

---

---

## 2026-08-30 — Venus Vacation PRISM：素体排查结论与完整裸模组装

### 新增与修复

- 71 个角色候选全部转换目检（export_model.ps1 -Sheet 拼图 + Noesis 兜底）：
  官方素体仅 `0x8baaa1ce.fdata` 内一组模块化展示套件——836 带头假人体
  （皮肤贴图躯干为灰）、**840 无头全裸素体（完整皮肤贴图）**、843 配套头、
  844 配套发、852 手臂；另有 114/118/849 三个内衣体；其余全为服装体。
- 无名模型贴图解析走通：`character_assets.py --component` 的 g1m_id 路径 +
  `_infer_bundle` 包内相邻推断（836 全 21 槽、840 全 10 槽零缺失）；843 有
  6 张贴图缺失，新增 `profiles/nude840.json` 按 Tamaki 模式豁免
  （prune_if_unreferenced）。
- `character_assets.py`：face_v1 虹膜烘焙槽位对参数化
  （`postprocess.face_v1_iris_pairs`，默认 (2,25,26)/(3,35,36) 不变）——
  展示头 843 的眼贴图在 27/28、37/38。
- `blender_assemble_character.py`：`--face` 改为可选（自带头的身体可只配
  发型），无 FACE 时 head_fit 以 BODY 为基准、neck_fit 记为 null；其余
  验证门与产物不变。
- 组装成品：`nude840\complete_nnmhair\Nude840_NNMHair_Aligned.blend`
  （840+843+Nanami 发；face-alpha 1,4,5,7,8,9 修复眼周透明卡片、虹膜烘焙
  正确）。对位勘误：展示件彼此不共位——843 头比标准脸高 ~6.7，840 身体
  领口（zmax 134.7）又低于标准脖口（Nanami 参照 150.6），最初"抬发 +6.92"
  方向错误；正确做法是头 −16.5、发 −9.58（保持发-头相对 +6.92），颈胸
  接缝经 A/B 渲染目检确认消失。native 844 发型版与 836 版一并保留；
  FBX/GLB 为对位前导出，需要时从 Aligned.blend 重导。

### 操作与验证

- `export_model.ps1 -Sheet` 全量 36 候选拼图（Noesis FBX 兜底覆盖 glTF
  关节越界导入失败项）；840 组件三件套 FBX 回读六项验证全过；脸部近景
  目检：虹膜/睫毛/眼影正常，发型对位无露皮。

---

## 2026-08-30 — Venus Vacation PRISM：export_model.ps1 按需浏览候选模型

### 新增与修复

- 新增 `venusvacationprism\export_model.ps1` + `gltf_to_blend_preview.py`：
  `-List` 列出 71 个角色候选（索引/KTID/骨骼数/大小/已命名标注/已转换标记，
  `-AllModels` 看全部 1,527 个）；按索引/0xKTID/内部名称逐个转换
  （FDATA→G1M→gust basic glTF→`.blend`+前后视图 PNG+统计 marker），
  输出 `models\model_<idx>_<ktid>\`。首次运行自动构建 probe 清单与角色名
  对应表。定位是"按需识别原生模型"，带材质完整人物仍走 export_character。
- 排查记录：36 个未命名角色候选中最大的 idx_830（34.4 MiB / 53 网格 /
  317,086 顶点 / 364 骨）实测为**便服套装体**（T恤短裤凉鞋），非素体；
  BODY 类模型无头/由 FACE+HAIR 补全是游戏拆件设计，并非导出缺失。
  素体是否存在的结论待逐个转换其余候选后更新。

### 操作与验证

```powershell
.\scripts\venusvacationprism\export_model.ps1 -List
.\scripts\venusvacationprism\export_model.ps1 830
```

- 实测 `-List`（71 行，命名/转换标注正确）与 idx_830 全链路
  （glTF 720KB、blend 98MB、前后预览渲染成功，高度 148cm 完整）。

---

---

## 2026-08-30 — DOA6 / Throne of Desire：补齐导出总览画廊

三个游戏现在都有和 `riseoferos/html/` 同款的画廊（manifest → 缩略图 → 自包含单页），
结构一致，只是各自的分组维度和附录内容不同。

### 新增

- `scripts\doa6\html\`：DOA6 画廊。网格名在组装时已被重命名为
  `<部件目录>_sm<N>`，据此归类部件；服装部件来自 `<Label>_cos` 暂存目录的即判定为
  **mod 变体**（紫色徽标），facet 是 官方 / mod 变体。附录含三部件表、
  `export_full.ps1` 与 `export_nude_mod.ps1` 用法、A/B 两条材质路线、
  以及"别用 Cethleann 解 DOA6"等坑。24 个模型（含 5 个 mod 变体）。
- `scripts\throneofdesire\html\`：ToD 画廊。递归扫导出根下全部 blend，
  `female_all\` 下归为**批量裸模**、其余归为**单独导出**（facet），并入
  `female_export_manifest.json` 的批量状态；统计含面数与贴图打包数。
  附录说明 NFS+NIF/KFM 格式、`build_codecs.py` 前置、以及"静态网格+未绑定骨架"
  这一当前限制。17 个模型（13 批量 + 4 单独）。
  缩略图按 `<组>_<模型>.jpg` 命名——同名模型可能既在批量里又有单独导出。

### 验证

- DOA6：24 卡片 / 24 缩略图 / 页面 37.0KB，官方与 mod 变体分类正确。
- ToD：17 卡片 / 17 缩略图 / 页面 30.3KB，批量与单独导出分组正确。

---

## 2026-08-30 — DOA5LR：新增导出总览画廊（对齐 riseoferos/html）

### 新增

- `scripts\doa5lr\html\collect_manifest.py`：Blender 无头逐个打开 `_blends\*.blend`，
  按网格名前缀（`WGT_body*`/`WGT_face*`/`WGT_hair*`/`MOT01_Head*`）归类部件，统计
  网格/材质/透明材质/贴图数，写出 `doa5lr_models_manifest.json`；缺脸、缺发、贴图
  过少会记为告警。
- `scripts\doa5lr\html\make_gallery.py`：读 manifest 生成自包含单页
  `html\index.html`（缩略图网格、搜索、按封包筛选、只看告警、点图看原图、
  一键复制 blend 路径）。沿用 ROE 画廊的视觉与交互；缩略图写到
  `D:\doa5lr_exports\_gallery\thumbs\`，**不进仓库**。
- 封包徽标现扫 `chara_common`/`chara_initial` 索引得出，直接对应 `-Archive` 参数。
  踩坑：匹配必须精确到 `<角色>_COS_001.TMC`，用子串会被 `KASUMI_BOSS_COS_001.TMC`
  命中，把霞误标成 `chara_common`。

### 验证

- 21 张卡片、21 张缩略图（共 0.9MB）、页面 35.5KB；霞/绫音正确标注
  `chara_initial`，其余 `chara_common`；两条告警均属实（Alpha-152 素材本身仅 5 张
  贴图、`KASUMI_DLC_011` 是未加 `-Hair` 的光头对照件）。

---

## 2026-08-30 — DOA5LR：修正部件对齐与 Alpha 判据（用户反馈的 4 个缺陷）

### 修复

用户反馈四处问题，逐个定位：

- **红叶/穗香「头发和头没对齐」、女天狗「没有脸」** —— 根因是我加的"对齐"本身。
  实测**绝大多数角色的脸/头发本来就和服装同处一个坐标系**（脸 Z 已接在颈口上方、
  头发顶端已到头顶），直接叠加即正确；早期版本无条件按包围盒对齐，把对的挪歪了：
  马尾的包围盒顶端是发梢而非头顶 → 头发被压到脸前面；女天狗的翅膀把身体包围盒
  撑大 → 脸被误判"不在位"而整个挪走。现在默认不动，判定改用部件**顶端**是否够到
  身体顶端（用底端会被马尾误导），只搬真正不在身体坐标系的部件（霞的头发）。
- **皮肤/衣服半透明起噪点** —— Alpha 判据不够严。仅要求">2% 全透明像素"会被两类
  冒充者骗过：穗香 `Tex_01`（62% 全透明但 alpha 最大只有 0.34）、穗香脸部贴图
  （3% 全透明、max 0.99，但均值仅 0.12 → 几乎没有实心区域）。改为**同时**要求
  **>2% 全透明 且 >4% 全不透明**（镂空遮罩必然"该实的全实、该空的全空"）。
  Honoka 的 alpha 材质数 95→65，Helena 40→21，Rachel 48→19。
- **Alpha-152 材质全白** —— 不是 bug。她三个部件加起来只有 8 张贴图
  （服装 2 张：一张 256×256 带绿调 + 一张 64×64 纯白），游戏里靠特殊半透明
  shader 表现，原始素材本身就没有颜色贴图。已在文档中说明。

### 验证

- 19 个 blend 全部用修正后的逻辑重建，红叶/女天狗/穗香的头部特写渲染确认正常
  （脸可见、头发在头后、皮肤实心），Marie/霞等原本正常的未被改坏。

---

## 2026-08-30 — DOA5LR：19 名女性角色批量导出 + 三部件对齐 + Alpha 语义修正

### 新增与修复

- **发现 DOA5LR 也是三部件**：`COS_NNN` 服装**不含头部**，脸是独立的
  `<角色>_FACE`（无编号），头发是 `<角色>_HAIR_NNN`。此前只导服装+头发会得到无头
  模型。`export_full.ps1` 新增 `-Face` / `-FaceTmc`。
- **三部件对齐逻辑**（`build_blend.py`）：三者坐标系互不相同。服装作基准；脸的 Z
  已在身体坐标系里但 X 有存储偏置（霞实测 +0.0037）→ 只居中 X；头发用自己的局部
  原点 → 整体搬到头部锚点顶部。锚点优先级 `*Head*` 网格 > 已就位的脸 > 身体包围盒
  顶部，故部件顺序强制为 服装 → 脸 → 头发。
- **修正 Alpha 语义**：DOA5LR 部分贴图把高光遮罩塞在 diffuse 的 alpha 里
  （实测 `Tex_27` 取值 0.00~0.91 连续、全透明/全不透明像素占比均为 0%）。无差别
  接到 Principled.Alpha 会让皮肤变成半透明抖动噪点。新增 `has_real_transparency()`
  用 numpy 采样判定（要求 >2% 全透明像素；头发实测 30~39%，身体 0%），只有真透明
  贴图才接 Alpha + HASHED，其余 OPAQUE。19 个成品已用修复后逻辑重建。

### 操作与验证

- 19 名女性角色批量（workflow 并行 19 agent，129 秒）：**19/19 成功**，
  全部 `COS_001 + FACE + HAIR_001` 三部件，4.7~21.4MB。霞/绫音在 `chara_initial`，
  其余 17 人在 `chara_common`。Alpha-152 仅 4.7MB 属正常（无服装半透明克隆体，
  ALPHA_MATERIALS=0）。
- 产物索引见 `D:\doa5lr_exports\README.md`，操作见 `scripts\doa5lr\EXPORT_GUIDE.md`。

---

## 2026-08-30 — DOA5LR：export_full.ps1 支持外部 mod TMC（-TmcFile / -HairTmc）

### 新增与修复

- `export_full.ps1` 新增 `-TmcFile` / `-HairTmc`：直接吃外部 `.TMC`（+同目录同名
  `.TMCL`）出带材质 .blend，用于社区 nude/服装 mod；可与官方部件混用
  （mod 身体 + 官方发型）。`-TmcFile` 也接受目录（取其中第一个 `.TMC`）。
  中转目录 `D:\doa5lr_exports\_mods\<TMC名>\`。
- 修复 PowerShell 函数把内部脚本 stdout 当作返回值的坑：`New-PartFromArchive` 里
  `export_character.ps1` 的输出会混进 `$partDirs`，导致后续路径参数报
  "A parameter cannot be found that matches parameter name 'File'"。内部调用
  统一 `| ForEach-Object { Write-Host $_ }` 消费掉。
- 确认 DOA5LR **无官方 nude**：全部 36 个封包、12,625 个条目名搜
  `nude/naked/bare/skin/under/lingerie` 零命中（此前只查过名称库）。

### 验证

- 外部 TMC（拷官方 TMC/TMCL 到独立目录模拟 mod）+ 官方 `KASUMI_HAIR_001` 混用：
  产物统计与直接从封包导出完全一致（59 材质 / 82 贴图 / 13.7MB），路径正确。

---

## 2026-08-30 — DOA5LR：补齐 .blend 组装链路 + 全封包可解析

### 新增与修复

- `scripts\doa5lr\build_blend.py` + `export_full.ps1`：DOA5LR 现在也能一键出带材质
  `.blend` + 预览图（此前只到 FBX+DDS）。要点：DOA5LR 的 FBX **自带**材质→贴图
  连接（Noesis 的 doa5pc 插件写入 Diffuse/Normal/Specular），因此**不需要** DOA6
  那套材质映射解析；脚本只按统一接法重建（法线 Non-Color + Normal Map、Alpha
  HASHED）。
- 修复 `extract_lnk.py` 把数据体魔数写死为 `CHCM` 的 bug——魔数其实是各封包自己的
  4 字节标签（`CHIN`/`STCM`/`P25C`…），结构一致。改为只做结构校验后，**36 个封包
  全部可解析**（此前只有 chara_common）。据此点清模型总数：TMC 1099 个，
  其中角色模型 678 个 / 34 名角色。
- `build_blend.py` 处理两个 DOA5LR 特有问题：① Noesis 以 scale 0.01 导出，角色仅
  ~1.6cm 高会整个落在相机近裁剪面内（渲染全空）→ 归一到 ~1.7 单位；② 头发是独立
  TMC 且用自己的局部原点、FBX 无骨架 → 按几何对齐到身体 `*Head*` 网格的包围盒
  （X/Y 中心 + 顶部），`export_full.ps1 -Hair` 一并处理。

### 验证

- `KASUMI_DLC_011` + `KASUMI_HAIR_001` → 13.7MB .blend（59 材质、82 贴图打包、
  头发对齐 dz=0.005），渲染正常。

---

## 2026-08-30 — DOA6：19 名女性角色批量导出 + nude/mod 变体管线

### 新增与修复

- `scripts\doa6\export_full.ps1`：官方角色一键出带材质 .blend（三部件提取 →
  matmap → PNG → 组装 + 渲预览）。
- `scripts\doa6\export_nude_mod.ps1` + `mod_matmap.py`：REDELBE layer2 mod
  （zip/目录）→ nude 变体 .blend，自动接官方发型/脸。双路线：mod 替换的服装编号
  本机存在时走原版 ktid 链（精确）；替换未安装 DLC 位时走启发式（按网格顶点数
  分配部位），猜错用 `-Assign "3=f01,5=body"` 纠正。
- `scripts\doa6\EXPORT_GUIDE.md`：官方与 nude 两条路线的完整操作指南（与脚本同目录）。
- `D:\doa6_exports\README.md`：产物索引（19 官方 + 4 变体）、角色花名册、目录结构。

### 操作与验证

- 19 名女性角色批量（workflow 并行 19 agent，4 分钟）：**19/19 成功**，35~60MB/个。
  自动处理特例：NIC/MAI/SNK 的 `COS_000~003` 是无 ktid 占位体，回退 `COS_004`；
  PHF 的 HAIR_001 官方无贴图（白模头发）。
- nude/mod 变体 4 个已验证渲染正确：HEL_Helena_Nude（路线 A）、
  MOM_Momiji_Malf / LIS_Lisa_Malf（路线 B 一次到位）、
  AYA_Ayane_Malf（路线 B + `-Assign` 纠正皮肤/衣物互换）。

---

## 2026-08-30 — DOA6：材质链解析 + 一键组装带贴图 Blend（Momiji 验证）

### 新增与修复

- `scripts\doa6\g1m_matmap.py`：解 g1m G1MG 材质段 + 部件 .ktid + kidssingletondb
  的 TexContext 对象（属性 0x6c7321d2），产出 submesh→g1t 贴图名的精确映射 JSON。
  发现并绕开 Cethleann OBJDB 解析器读不了 DOA6 `_DOK` 容器的问题
  （Nyotengu.KTID 因此只会产出空 g1t）。
- `scripts\doa6\build_blend.py`（Blender 3.6 无头）：导入 COS/HAIR/FACE 三部件
  FBX、按 matmap 挂 albedo+normal（HASHED 透明）、打包贴图、存 .blend 并渲染预览。
  规避 FBX 占位 Image 使 pack_all 失败的问题（逐图 pack）。
- `scripts\doa6\import_mod.ps1`：任意 DOA5LR/DOA6 mod（zip/目录）批量转 FBX+DDS。

### 操作与验证

- Momiji 完整角色：`MOM_COS_001`+`MOM_HAIR_001`+`MOM_FACE_001` 三部件导出、
  30 张 alb/nmh PNG、组装为 `D:\doa6_exports\MOMIJI_COS001.blend`（54.8MB，贴图内嵌）
  并渲出正确预览（脸/马尾/服装纹样/alpha 均正常）。流程见 doa6/README §3.5。

---

## 2026-08-30 — 新增 DOA5LR 与 DOA6 提取管线（自研解包器 + Noesis 转换）

### 新增与修复

- 新目录 `scripts\doa5lr\`：`extract_lnk.py`（.bin/.lnk 解包，Python 移植 Archive
  Tool 1.2.1 的 C# 算法：LFMO 混淆名索引 + file5lr.dat 名称库 + doaKey/动态 key XOR
  解密 + 分块 zlib 解压）与 `export_character.ps1`（按名称前缀批量 TMC/TMCL→FBX+DDS，
  经 32 位 Noesis + doa5pc_custom.py 插件）。
- 新目录 `scripts\doa6\`：`extract_rdb.py`（KTGL v2 RDB 解包：48 字节条目 +
  `offset@size#bin&sub` 地址串 + 内层 IDRK 头 + 分块 zlib/lz4）与
  `export_character.ps1`（CharacterEditor 模型 + MaterialEditor 贴图按服装一键导出，
  经 Noesis64 + ProjectG1M）。
- **修复 Cethleann.DataExporter 的截断 bug**：其 zlib 每块只读一次导致 1536 个 g1m
  中 1300 个在 ~80% 处截断，坏文件令 ProjectG1M 崩掉 Noesis（"打开就 crash"的根因）；
  自研解压后全部大小与 G1M/G1T 头部声明一致。
- 工具落地：`E:\tools\doa5lr\`（doaKey、file5lr.dat、Archive/Texture/DLC Tool、
  Blender TMC importer）、`E:\tools\doa6\`（Cethleann 1.2.1 套件 + filelist CSV、
  ProjectG1M 1.8.1/1.7.4.2）、Noesis 插件就位（32 位 `plugins\`、64 位 `plugins\x64\`）、
  便携 `E:\tools\7zr.exe`。

### 用户如何操作

- DOA5LR：`scripts\doa5lr\export_character.ps1 HONOKA`（或 `-List`）。
- DOA6：`scripts\doa6\export_character.ps1 HON_COS_002`（或 `-List`）。
- 产物分别在 `D:\doa5lr_exports\`、`D:\doa6_exports\`。

### 实现原理与兼容性

- 两游戏格式细节见 `scripts\doa5lr\README.md`、`scripts\doa6\README.md` §3。
- .ps1 带 UTF-8 BOM（PowerShell 5.1 中文脚本必需）；Python 端零第三方依赖
  （lz4 条目才需 `pip install lz4`，DOA6 实测全 zlib）。

### 已执行的验证

- DOA5LR：HONOKA_COS_001 TMC 魔数校验、FBX+30 DDS；HONOKA_HAIR_001 全链路 exit 0。
- DOA6：HON_COS_001.g1m 尺寸==头部声明；HON_COS_002 全链路 FBX 2.6MB + 154/154 DDS；
  `*HONCOS001_*` 定向抽 MaterialEditor 83 个 g1t 零失败（含 22MB 4K 图）。

---

## 2026-08-30 — Venus Vacation PRISM：export_character.ps1 对齐 ROE 操作方式

### 新增与修复

- `venusvacationprism\export_character.ps1` 从单行透传升级为 ROE
  `extract_character.ps1` 风格入口：位置参数直接给名字（中/英/内部代码，
  逗号分隔多名）、`-List`（角色与支持状态）、`-ListModels [-Probe]`
  （生成 models.csv/json/md 清单）、`-Format blend,fbx,glb`、`-Plan`、
  `-Resume`、`-AssetsOnly`、`-GameRoot`/`-OutputRoot` 覆盖默认。
- 旧 GNU 风格调用（`--name 穗香 --formats ...`）检测到 `--` 开头即原样
  透传给 `export_character.py`，完全向后兼容。
- `scripts/README.md` 推荐入口更新为 `export_character.ps1`；目录 README
  增加"快速上手"一节。

### 操作与验证

- 实测四种模式：`-List`（6 名角色状态正确）、`Fiona -Plan`（默认游戏目录/
  输出/工具链解析正确）、`-ListModels`（1,527 个 G1M 清单写出）、
  `--list-characters` 透传（exit 0）。

---

## 2026-08-30 — Stellar Blade：合并为单一主骨骼（可整体 pose）

### 新增与修复

- `validate_eve.py` 新增 `--merge-armatures`：把脸/发型/马尾/短发束骨架合并进
  身体骨架成单一 `Eve_Armature`。要点：①合并后重名骨（`.001`）去重，子骨转挂
  原骨，顶点组权重自然落到身体同名骨；②发型/马尾自己的 `Root` 位于挂点而非
  角色原点，不能与身体 `Root` 去重——改名为 `Hair_Root`/`HairTail_Root` 携带骨
  （连同网格顶点组同步改名）并挂到 `SC_Hair`（无 socket 的 UE Viewer 身体回退
  `Bip001-Head`）/`Ab-TL-HairB01`；③头部小骨挂 `Bip001-Head`；④网格父级与
  Armature modifier 全部改指主骨架。
- 首版曾把发型 Root 直接去重进身体 Root，转头测试暴露头皮不跟随；携带骨方案
  修复后转头渲染确认整个发型（发冠/刘海/侧发/马尾根）随头运动。
- `export_eve.ps1` / `export_outfit.ps1` 默认启用合并，加
  `-KeepSeparateArmatures` 恢复旧的每组件独立骨架结构。

### 操作与验证

- 三个 blend 均已重建为单骨架：标准装 329 骨、裸模 189 骨、Nikke_06 204 骨
  （各去重 17 根）；Nikke_06 上 `Bip001-Head` 旋转 25° 的姿势渲染目检通过。
- 补充（同日）：PSK/UEFormat 导入的骨显示长度固定 1cm，厘米级角色在视口里
  是一团小点。`validate_eve.py` 新增 `resize_bone_display`：有子骨的取到最近
  子骨的距离、末端骨继承父骨 60%（限 1–25cm），只沿现有 Y 轴改长度，不动
  骨头位置/朝向/roll，蒙皮与局部轴不受影响。三个 blend 重建后骨长中位数
  1.0cm → 约 4.35cm，报告新增 `bone_display` 字段记录前后值。

---

## 2026-08-30 — Stellar Blade：眼部预览材质优化

### 新增与修复

- 诊断出旧眼部预览发死的两个原因：`M_MikeEyeBlend_Inst` 与
  `MI_EVE_Eyeshadow_Occlusion` 两层壳的几何覆盖整个眼眶，近黑不透明/半透明
  设置把眼球整体压暗成"重烟熏+黑洞"；虹膜源贴图是为 UE 光照折射栈制作的
  暗色图，平铺进 Eevee 预览时读作全瞳孔。
- `validate_eve.py` 眼部调整：MikeEyeBlend 改为浅暖色 HASHED 半透明
  （alpha 0.10）、eyeshadow occlusion 减淡（alpha 0.55→0.12）、虹膜贴图后
  插入 HSV 提亮（Value 1.8 / Saturation 1.15，标定半径 0.055 不变）、
  EyeLight 眼神光增强（emission 0.15→0.5）。
- 排错记录：一度怀疑半径/粗糙度，经"隐藏全部壳层"的排除性渲染确认暗盘
  来自壳层而非眼球材质本身。

### 操作与验证

- 标准装、裸模、Nikke_06 三个 blend 均已重建；脸部近景目检：眼白透亮、
  虹膜有层次并带眼神光，眼周恢复为柔和红棕妆感。几何/骨骼统计不变。
- 二次微调（同日）：反馈眼仁偏小，可视虹膜半径 0.055→0.07（约放大 27%），
  HSV 提亮 1.8→2.6、饱和度 0.95 让虹膜纹理透出；A/B 渲染对比后定稿，
  三个 blend 再次重建，正面近景虹膜大小与游戏内观感一致。

---

## 2026-08-29 — Stellar Blade：export_outfit.ps1 任意服装一键出 Blender

### 新增与修复

- 新增 `scripts/stellarblade/export_outfit.ps1`：按包名（含 DLC）一条命令产出
  组装好的 `.blend`——PSK 缺失时自动用专用 UE Viewer 导出，随后无头运行
  `validate_eve.py` 把服装身体与共享的 Face_003/发型/马尾/短发束组装、渲染
  并出 JSON 报告；输出 `blender\Eve_<包名>.blend`。依赖 `export_eve.ps1`
  已跑过一次（共享组件、UEFormat 快照与对齐参考 JSON）。
- `validate_eve.py` 的 `--body-diffuse` 现在也接受**贴图目录**：按材质名
  自动匹配各材质槽的 `*_A` albedo（去掉 `MI_/MA_` 前缀精确匹配，退化为
  token 重合度 + 文件大小排序），多材质服装不再整体套一张贴图；报告新增
  `preview_materials.body_assignments` 记录逐材质匹配结果。

### 操作与验证

```powershell
.\scripts\stellarblade\export_outfit.ps1 CH_P_EVE_Nikke_06
```

- 实测 NIKKE Alice（DLC_2，UV1/UV2/Decal 三材质）：5 网格 / 122,988 顶点 /
  221 骨，三个材质分别匹配到 UV1_A/UV2_A/Decal_A，渲染目检粉色连体衣、
  外套、SUPER 贴片、球鞋与共享脸/发型全部正确。

---

## 2026-08-29 — Stellar Blade：Eve 服装清单与粉色判定文档

### 新增与修复

- 新增 [`docs/stellar-blade-eve-outfits.md`](stellar-blade-eve-outfits.md)：
  Eve 全部服装的编号→名称对照（59 个编号装 + 7 个特殊装 + NieR/NIKKE 联动
  DLC 各 4/6 套；名称取自 Modding Guide ID's Library，存在性用 `.utoc` 索引
  核对），以及基于 299 张 albedo 贴图色相统计 + 目检的粉色判定：真正粉色仅
  Pink Bear（45 TypeB）与 NIKKE Alice Cooling Suit（DLC_2 Nikke_06）两套。
- 勘误：本机安装包含 `SB/Content/DLC_1/`（NieR）与 `DLC_2/`（NIKKE）两个联动
  DLC；`list_models.py` 默认过滤 `SB/Content/Art/Character/` 不含 DLC 挂载，
  统计 DLC 需另用 `--path-filter`。

---

## 2026-08-29 — Stellar Blade：修正主发型 180° 朝向（刘海朝后）

### 新增与修复

- 发现主发型 `EVE_HR_01` 自首次验证以来一直反戴：独立 UE Viewer PSK 与马尾
  一样带 180° 局部轴翻转，而旧对齐只把发型 Root **平移**到 `SC_Hair` 插槽位置，
  未恢复旋转，导致刘海在后脑、颈后露出发型底面（即上一条记录里误判为
  "发型紧贴侧区"的裸露带）。
- `validate_eve.py` 主发型对齐改为 `SC_Hair` 完整静置矩阵（位置+旋转），与
  马尾/短发束的共有骨方法一致；`--alignment-reference` 回退路径自动继承修正
  后的完整矩阵。

### 操作与验证

- 标准装与裸模均已用修正后的对齐重建。渲染目检：正面平齐刘海位于额前、
  编发冠与侧发正确环绕面部；后脑马尾高扎、发量完整覆盖，无裸露带。
  组件数量与顶点/骨骼统计不变（5 网格 / 346 骨）。

---

## 2026-08-29 — Stellar Blade：补齐缺失的后颈短发束 EVE_HR_Tail_Short

### 新增与修复

- 确认此前组装的 Eve（标准装与裸模）后脑左侧有一块裸露区域：默认发型实际由
  4 个网格组成，除主发型和长马尾外还有挂在 `Bip001-Head` 下的后颈短发束
  `EVE_HR_Tail_Short`（7,466 顶点 / 7,210 面 / 8 骨），此前未导出。同目录的
  `EVE_HR_01_ShortTail` 则是长马尾的"短马尾"替换选项（仅 Root 锚），不叠加。
- 专用 UE Viewer 补导 `EVE_HR_Tail_Short.psk` 与 `EVE_HR_01_ShortTail.psk` 到
  `umodel_exports`；`validate_eve.py` 新增可选 `--tail-short`，按双方共有的
  `Bip001-Head` 完整静置骨矩阵对齐（误差 0），并入发型验证材质；
  `export_eve.ps1` 组件清单加入 `tail-short`（缺失时自动补导并传参）。

### 操作与验证

- 标准装与裸模均已重建：5 网格；标准装 114,589 顶点 / 141,084 面 / 346 骨。
  后脑视角渲染目检：短发束正确垂落在脑后与背部，原空缺被覆盖（余下发际
  边缘为发型本身的紧贴侧区，位于编发之下）。

---

## 2026-08-29 — Stellar Blade：EveOriginalProportions 裸模导出与组装

### 新增与修复

- 用重新下载并校验的专用 UE Viewer（`umodel_stellar_blade_v6.zip`，SHA256 与
  文档记录一致 `61A641D3…F550`，现存放 `E:\tools\umodel_stellarblade\`）从本机
  `_probe_stash` 中的 EveOriginalProportions Mod 导出全部 4 个变体
  （barefoot / barefoot_pubic / highheels / highheels_pubic）的
  `CH_P_EVE_InnerSuit.psk` 网格与 custombody/heels 贴图，各 12 对象，输出到
  `D:\stellarblade_exports\umodel_mod_exports\<variant>\`。Mod 是独立 IoStore
  三件套，UE Viewer 需要同目录有游戏的 `global.utoc/ucas`，脚本流程用临时
  staging 目录解决。
- `validate_eve.py` 新增 `--alignment-reference`：UE Viewer PSK 不含 socket，
  裸模骨架缺 `SC_Hair`（马尾锚 `Ab-TL-HairB01` 仍在）；该参数从既有验证报告
  JSON 复用记录的发型根变换（两副骨架静置姿态相同），马尾仍按共有骨原生对齐。
  默认行为不变。

### 操作与验证

- 组装产物：`D:\stellarblade_exports\blender\Eve_Nude_Barefoot.blend` 及
  `validation\Eve_Nude_Barefoot.png/_face.png/.json`。
- 实测：4 网格 / 113,229 顶点 / 179,668 面 / 198 骨（裸体 53,742 顶点、
  107,424 面、159 骨、材质 `SkinEve`），马尾锚点误差 ≈1.1e-6，渲染目检
  脸/发型/马尾对位正确、赤足贴地。游戏与 Mod 资产仍不入仓库。

---

## 2026-08-29 — Stellar Blade：list_models.py 模型清单与未导出差集

### 新增与修复

- 新增 `scripts/stellarblade/list_models.py`：纯 Python 只读解析 Paks 下所有
  `.utoc` 的 IoStore 目录索引（FIoStoreTocHeader 144 字节 + FIoDirectoryIndexResource
  目录/文件/字符串表；Stellar Blade 索引未加密，无需 AES、FModel 或 UE Viewer），
  列出全部包路径并与导出根目录里的 `.psk/.uemodel/.fbx/.glb/.gltf/.blend`
  按文件名差集，回答"还有哪些模型没导出"。
- 支持 `--path-filter`/`--glob`/`--include-exported`/`--all-files`/`--csv`；
  "模型包"为命名启发式（排除贴图/材质/动画/物理/碰撞/CameraBone/Facial 等），
  脚本输出中明确标注该局限。

### 操作与验证

```powershell
python scripts\stellarblade\list_models.py                     # 未导出模型包
python scripts\stellarblade\list_models.py --include-exported  # 全表带状态
```

- 本机 1.4.1 实测：7 个 `.utoc` 共索引 224,322 个文件（主容器 221,592，与专用
  UE Viewer 报告的 228,867 同量级，后者含 .pak 内文件）；角色树筛出 1,957 个
  模型包候选，已导出 6 个（与实际状态一致：身体、Face_001/003、Teeth_001、
  主发型、马尾，且逐个列出对应本地文件路径），未导出 1,951 个。

---

## 2026-08-29 — Stellar Blade：一键封装脚本 export_eve.ps1

### 新增与修复

- 新增 `scripts/stellarblade/export_eve.ps1`：把已验证的 Eve 手动流程包成一条命令，
  接口风格与 `riseoferos/extract_character.ps1`、`export_nude_models.ps1` 一致
  （`-List`/`-Check`/`-Force`/`-RefreshHair`，参数化 `-GameRoot`/`-ExportRoot`/
  `-BlenderExe`/`-UmodelExe`/`-UEFormatSource`/`-OutputName`）。
- 流程：①校验 FModel 手动导出（身体 PSK、Face_003 `.uemodel`、身体漫反射，含
  `ACTRHEAD`/`UEFORMAT` 文件头检查；FModel 无法无头运行，缺失时打印配置指引）；
  ②头发/马尾/贴图缺失时用专用 UE Viewer CLI 自动补导，校验 `Found N game files`
  识别错误构建，`~mods` 有 Mod 时告警；③自动解析/下载并补丁 UEFormat 源码；
  ④无头运行 `validate_eve.py` 并解析 `STELLARBLADE_EVE_REPORT=` 结果。
- 重要修正：UEFormat 上游 main 已重构 `importer/logic.py`，
  `ueformat-blender36.patch` 不再适用于 main。自动下载现在钉住补丁基线 commit
  `58d1abf52d6b2e5ad8d00e7c31bc98495231e642`（`importer/logic.py` blob `5020309`
  与补丁前像一致）。另外该补丁是零上下文 diff，`git apply` 必须带
  `--unidiff-zero`，脚本已内置。

### 操作与验证

```powershell
.\scripts\stellarblade\export_eve.ps1 -Check   # 只检查输入
.\scripts\stellarblade\export_eve.ps1          # 组装 + 验证（输出存在则跳过）
```

- 本机全流程实测（独立 OutputName，未覆盖既有验证输出）：自动下载钉版快照、
  `git apply --unidiff-zero` 干净应用、Blender 3.6.15 组装通过，结果与
  2026-08-02 手动验证完全一致：4 网格 / 107,123 顶点 / 133,874 面 / 338 骨、
  53 源 Morph → 54 Shape Keys、发型插槽误差 0、马尾锚点误差 ≈2.1e-6，
  渲染图目检正常。

---

## 2026-08-29 — Operation LOVECRAFT: Fallen Doll 提取调研与脚本骨架

### 新增与修复

- 新增 `scripts/fallendoll/`：`probe_pak.py`（只读探测 pak 版本/加密/索引，不接触
  key）、`prepare_fmodel.ps1`（验证安装、建隔离工作区、打印 FModel 配置指引）、
  `export_models.ps1`（扫描 FModel 已导出的 SkeletalMesh，批量材质化为 Blend/FBX/GLB，
  接口/manifest 与 ROE/FF7RB/ToD 一致）。下游材质直接复用已验证的 FF7 Rebirth
  worker `export_ff7rb_model_blender.py`（两者同为 UE4.26 FModel 导出）。
- 调研结论（`docs/fallen-doll-extraction.md`）：引擎 UE4.26（ChaosCloth 存在、apex
  缺失、pak v9 印证），项目名 Paralogue，Desktop/VR 各一个约 5.4 GiB 的 pak，pak
  version 9 且**索引 AES 加密**。提取被 AES key 阻塞。
- 实测排除本机取 key 途径：零 key、exe 内 64 位 hex 候选、shipping exe 全量滑窗爆破
  （高熵 4 对齐 55 万窗口 0 命中；step-1 全覆盖 11 个候选经严格 mount-point 校验全为
  误报，实为 x86 指令/字符串常量如 `ragePakList`）。**key 不以明文连续 32 字节存在于
  exe 中**；合法获取途径（社区 UE key 库、运行时取 key）记入文档，key 不入仓库。

### 操作与验证

```powershell
python scripts\fallendoll\probe_pak.py         # 探测（不需要 key）
.\scripts\fallendoll\prepare_fmodel.ps1        # 工作区 + FModel 指引
.\scripts\fallendoll\export_models.ps1 -List   # 拿到 key、FModel 导出后使用
```

- `probe_pak.py` 对 Desktop/VR 两个 pak 均正确报告 pak v9 + 索引加密。
- `prepare_fmodel.ps1` 端到端跑通（探测 + 建工作区 + 打印三项 FModel 配置）。
- `export_models.ps1` 两个 ps1 语法解析通过；`-List` 空树与非空（伪造 FModel 布局）
  均正确；委派链用伪造模型端到端跑到真实 Blender worker，如实在「缺 Base Color 贴图」
  处 FAIL 并写 validate 快照 manifest——证明扫描/委派/错误传播/manifest 全部工作，真实
  带贴图导出时即 PASS。
- 待办：AES key 到位后进行真实导出与裸模结构判定。

---

---

## 2026-08-29 — Throne of Desire 裸模批量导出统一入口

### 新增与修复

- 新增 `scripts/throneofdesire/export_nude_models.ps1`：与 ROE 同名脚本约定一致的
  PowerShell 入口（`-List` / `-Only` / `-Format` / `-ValidateOnly` / `-Force`，本机
  默认路径零参数即跑），包装既有 `batch_export_female.py`。模型清单从 Python 模块的
  `FEMALE_MODEL_IDS` 动态读取，保持单一事实源。ToD 女性 h 系模型本体即裸模（衣服为
  默认隐藏的附件网格，FBX 只含基础身体+骨架），无需 mod。
- `-ValidateOnly` 调用既有 `validate_female_exports36.py` 在 Blender 中重开已导出的
  Blend/FBX 复检，报告写独立 `female_export_validation.json`，不触碰导出 manifest。
- 修复 `batch_export_female.py` 的 manifest 覆盖问题（与 ROE `-Only` 同型）：
  `--models` 子集运行改为合并更新 `female_export_manifest.json`，按 13 套规范顺序保
  留未重导出的记录；损坏的旧 manifest 安全忽略。真实导出前预检两个贴图解码器并给出
  `build_codecs.py` 构建提示。

### 操作与验证

```powershell
cd E:\code\othercode\ripper_tpose\scripts\throneofdesire
.\export_nude_models.ps1 -List
.\export_nude_models.ps1 -Only h005,h020 -Force
.\export_nude_models.ps1 -ValidateOnly
```

- 真机 `-List` 正确显示 13 套全部 COMPLETE；`-Only h005` 断点续跑秒级 skip，且
  manifest 保持 13 条完整记录（修复前会被覆盖成 1 条），`requested_models` 如实记录
  本次子集。
- `-ValidateOnly -Only h005,h020` 重开验证 2/2 ok 并写入独立报告。
- 缺解码器时预检报错并给出构建指引；`build_codecs.py` 经 WSL g++ 重建两个解码器后
  恢复正常。纯 Python 单测
  `tests/test_batch_export_female_manifest.py` 5/5 通过（合并、幂等、规范排序、损坏
  manifest 容错）。
- 沿用限制不变：产物为静态网格 + 未蒙皮静止骨架（蒙皮/动画尚未恢复），XPS 不支持。

---

---

## 2026-08-29 — FF7 Rebirth 已导出变体批量材质化

### 新增与修复

- 新增 `scripts/final/export_ff7rb_models.ps1` 与 Blender worker
  `export_ff7rb_model_blender.py`：扫描 FModel 已保存的 Player 变体
  （`PC????_*`），无头导入 ActorX、修 PSK 三角反光、按 FModel 材质 JSON 匹配贴图
  （复用 `ff7rebirth_tools.py` 的模块函数），输出内嵌贴图 `.blend`，可选 FBX/GLB。
  默认输出 `D:\ff7rebirth_exports\materialized`。
- 上游保持手动：FModel 无 CLI，未保存的变体不做自动补提取；无 `Model` 目录的材质
  包（湿身/眼泪、`PC7002_00` 转换失败件）记为 `NO_MODEL` 并跳过，不算失败。
- `.blend` 保留完整节点；FBX/GLB 前做便携简化：分层眼球按 ColorRamp 参数烘成单张
  PNG（smoothstep 近似 EASE），DirectX 法线预翻转 G 通道生成 `*_gl.png` 直连
  Normal Map，`simplified` 字段记录改动。XPS/PMX 未在 FF7RB 骨架上验证，暂不提供。
- 修复跨目录贴图引用：材质 JSON 的引用是精确 Unreal 包路径，常指向本变体之外
  （PC0002_11 换衣模型复用 PC0002_00 的皮肤/头发/服装 atlas；眼白/口腔在
  `Character\Common`）。旧版只扫本变体目录，PC0002_11 的十个材质全部被按名兜底连到
  唯一本地贴图 `Skin_O` 遮罩，整模呈灰白色。现在语义解析在整个已导出 `Character` 树
  上按包路径精确匹配（`texture_reference_score` 按 `End/Content/<相对路径>` 后缀计
  分），按名兜底仍限本变体 + Common；manifest 增记 `indexedTextures`。
- manifest 机制对齐 ROE：`-ValidateOnly` 写独立快照、`-Only` 按扫描顺序合并、失败
  记录 ASCII 转义的 traceback；worker 结果行同样规避 PowerShell 5.1 OEM 解码问题。

### 操作与验证

```powershell
cd E:\code\othercode\ripper_tpose\scripts\final
.\export_ff7rb_models.ps1 -List
.\export_ff7rb_models.ps1                 # 全部有模型变体 -> .blend
.\export_ff7rb_models.ps1 -Only PC0002_00 -Format blend,fbx,glb -Force
```

- 真机全量：9/9 个已保存变体 PASS（8 个 Tifa `.pskx` + Toad Tifa `.psk`），5 个
  `NO_MODEL` 正确跳过；产物 13–141 MB `.blend` 落盘并生成 manifest。
- PC0002_00 三格式导出 PASS：536 骨、188,921 顶点、226,086 面、12 材质，11 张法线
  预翻转，`Common_Mouth_Light` 无 Base Color 如实记入 `missing_base`。
- `-ValidateOnly -Only PC0099_03` 覆盖 `.psk` 旧格式分支并写入
  `ff7rb_models_manifest.validate.json`，不触碰正式 manifest。
- 纯 Python 单测 `tests/test_export_ff7rb_worker.py` 7/7 通过（眼球烘焙数学、最近邻
  重采样、格式白名单与 marker 契约），mock bpy，无需 Blender。
- 跨目录引用修复后全量 `-Force` 重导 9/9 PASS：PC0002_11 的 10/11 材质按 JSON 引用
  连上 `PC0002_00_*_C` 共享 atlas（EEVEE 渲染确认服装/皮肤/头发正确），九个变体的眼
  睛全部转为 sclera+iris 分层混合（此前仅 PC0002_00），`missingBase` 仅剩 PC0002_05
  的发光材质（本就无 Base Color）。语义索引覆盖 179 张已导出贴图。

---

---

## 2026-08-09 — Rise of Eros 基础裸模带材质批量导出

### 新增与修复

- 新增 `scripts/riseoferos/export_nude_models.ps1` 与 Blender worker
  `export_nude_model_blender.py`，批量处理 `a00`、A–M 十三套 `01` 基础体和 E/F/G
  三套 `fm` 变体，默认集中输出到 `D:\roe_exports\nude_materials`。
- 每个 `.blend` 打包实际引用的图片，并生成 `nude_models_manifest.json`；支持
  `-ValidateOnly`、`-Only`、`-Force`、自定义源目录和输出目录。
- `extract_character.ps1 -List` 新增 17 个 `nude:<id>` 独立条目，并可直接执行例如
  `nude:b01 -Format blend,fbx,xps,pmx,glb`。`export_nude_models.ps1 -List` 提供相同清单；
  原有普通角色 ID 与默认 FBX 提取行为不变。
- 材质化裸模新增 Blend/FBX/XPS/PMX/GLB 多格式输出。非 Blender 格式先把程序化眼球
  烘焙成便携虹膜贴图；FBX/GLB 内嵌纹理，XPS/PMX 输出配套 PNG。六槽 nude XPS 会按
  `body / face / eye / lash / brow` 拆成正确 render group，透明 overlay 不导出。
- `-Only` 现在合并更新已有 manifest，并按 17 套规范顺序保留未重导出的记录，不再因
  单独补导一个格式而把完整清单覆盖成一条；manifest 同时记录每种格式的实际路径。
  `-ValidateOnly` 的结果改写入独立快照 `nude_models_manifest.validate.json`：验证运行
  没有输出路径，合并进正式 manifest 会把已记录的导出路径清成空记录。
- `extract_character.ps1 nude:<id>` 在缺少该角色常规提取产物（FBX 或 Albedo 贴图）时，
  先自动执行一次带 `-ExportTextures` 的常规提取再进入裸模流程；普通角色 ID 与
  `blend` 格式混用的错误改为执行前报告；`-Force` 仅作用于 nude 导出（帮助里注明）。
- 加固批量导出链路：裸模六槽在对象上打 `roe_nude_slots` 自定义属性标记，XPS 导出改
  按标记识别（材质名嗅探不稳定——便携眼球烘焙会把 eye 槽换成 `eye_portable`，仅存
  旧 .blend 兜底）；PMX 因 mmd_tools 原地改建骨架而固定最后导出；便携眼球烘焙状态
  记入 manifest（a00 无组合裸模网格时记录 `skipped` 及原因，槽丢失则直接判失败）；
  worker 失败时把 Python traceback 一并写入 manifest；XPS 导出算子已注册时不再要求
  特定插件模块名。
- 修复直接复用 HD 材质流程时的裸模错误：`*_nk_body` 同时含躯干和头部，旧逻辑会把
  所有默认区域都指向 face Albedo。worker 保留既有眼球/睫毛/眉毛分类，再按连通块与
  面部骨权重建立 `body / face / eye / lash / brow / overlay` 六槽。
- 修复 B01 眼球材质槽存在但没有实际面的错误。B01 眼球约按 80% `Eyeball`、20% `Head`
  混合权重，旧版 90% 门槛会把左右眼共 864 面留在 face；现在只有同时符合多数眼球权重、
  250–800 面紧凑拓扑及完整 0–1 虹膜 UV 的连通块才按眼球处理。裸模 worker 也新增
  `eye > 0` 硬校验，避免空眼球槽再次被当作成功。
- Blender worker 的结果行改为 ASCII 转义 JSON，避免 Windows PowerShell 5.1 用 OEM 代码页
  错误解码中文诊断并吞掉字符串结尾，从而生成无法被标准 JSON 解析器读取的 manifest。
- 贴图临时目录只归集同字母体型资源；缺失公共头部贴图时直接读取游戏的
  `chara_tex_bare_pc_<字母>_common*`，并拒绝把其他体型的脸当兜底。

### 操作与验证

```powershell
cd E:\code\othercode\ripper_tpose\scripts\riseoferos
.\export_nude_models.ps1                 # 实际导出
.\export_nude_models.ps1 -ValidateOnly   # 只检查
.\extract_character.ps1 -List
.\extract_character.ps1 nude:b01 -Format blend,fbx,xps,pmx,glb -Force
```

- Blender 3.6 无头验证 17/17 通过：标准裸模各为 2 网格、1 骨架和 7 个材质槽；I/J
  体型眉线已烘进 face，使用 4 张 diffuse，其余使用 5 张；`a00` 是独立的两网格/两材质
  通用体。
- A01 六槽面数为 `36142 / 15042 / 864 / 804 / 228 / 294`；身体和脸分别命中
  `pc_a01_nk_body` 与 `pc_a_nk_face`，没有再把躯干错误映射到脸图。
- B01 修复后六槽面数为 `35414 / 15078 / 864 / 884 / 228 / 0`，眼球使用同体型的
  `pc_b_nk_eye_iris_rgbx_Albedo.png`；合成回归同时覆盖插件与独立脚本的 80/20 权重眼球。
- B01 五格式真实导出并重导入通过：FBX/GLB 均为 2 网格、1 骨架、61,624 面；XPS 为
  body `35414`、face `15078`、eye `864`、lash `884`、brow `228`、hair `9156` 六个分件；
  PMX 合并为 1 网格、1 骨架、6 材质、61,624 面，五张配套纹理均可重新加载。
- 实际保存并重开 A01 `.blend`，确认图片均为 packed；EEVEE 正面渲染确认身体、脸、
  眼睛和头发贴图连续。材质仍是 Blender PBR/程序化近似，不声称复刻 Unity Toon/NPR、
  MGAC 与 Normal 的完整游戏内效果。
- 2026-08-29 加固后复验：`-ValidateOnly` 全 17 套重新 PASS 并写入独立
  `nude_models_manifest.validate.json`，对已有正式 manifest 的目录重复验证后其内容逐
  字节不变；B01 五格式重新导出 PASS，manifest 含 `portableEye`（status/path）与
  `nudeSplit.eye_slot`，XPS 内部分件为 `5_body / 5_face / 5_eye / 7_lash / 7_brow`；
  保存的 `.blend` 重开后 `roe_nude_slots=1` 与 6 槽仍在；空 `-OutputRoot` 下
  `extract_character.ps1 nude:b01` 自动先完成常规提取（34 个角色 FBX、165 张贴图）再
  产出 blend；两个 PowerShell 脚本通过语法解析，对现有 17 套素材的缺源检测全部命中
  「无需补提取」；4 个合成 fixture Blender 回归（head 语义、贴图别名、body 变体、XPS
  alpha 槽）与 FBX bind 兼容测试共 5 项 PASS（3 个需真实 HD 素材参数的矩阵测试未随
  本次运行）。

---

## 2026-08-09 — Venus Vacation PRISM 角色名称对应表

### 新增

- 新增 `scripts/venusvacationprism/map_characters.py`，输出 JSON、CSV、Markdown 三种
  “角色—模型”对应表；支持用中文名、英文名或内部代码筛选角色。
- 在 `prism_rdb.py` 实现 KTGL RDB 名称哈希，并确认六名角色的内部代码为
  `MIS/FON/ELS/TAM/NNM/HON`。只有 G1M 与至少两个 MTL/GRP/OID 同名伴随资源均实际存在时，
  才接受该名称，避免把单个 32 位哈希碰撞误报为角色模型。
- `export_model.py` 新增 `--name`，可直接使用对应表中的 `FACE_FON_000` 等内部基名导出，
  原有 `--index` 和 `--id` 行为不变。

### 结果与验证

- 本机 Steam 安装确认 35 个具备完整哈希证据链的角色 G1M：海咲 8、菲欧娜 6、
  伊莉丝 6、环 5、七海 5、穗香 5。它们包含脸部、头发，以及海咲/七海的
  `COS_*_001` 服装/身体分件；未命名的共用基础身体不作无证据归属。
- 纠正仅凭轮廓作出的候选推测：索引 837 / `0xbcea6c57` 是海咲
  `COS_MIS_001`，索引 839 / `0x16a61601` 是七海 `COS_NNM_001`。
- 实际按 `--name FACE_FON_000` 成功导出索引 860 / `0xa359e61c`，并通过 9 项单元测试；
  名称哈希测试同时覆盖公开的 `HON_HAIR_033.GRP` 向量和 PRISM 的 `COS_MIS_001.G1M`。

---

## 2026-08-08 — Venus Vacation PRISM 原始 RDB/FDATA 解包

### 新增

- 新增 `scripts/venusvacationprism/prism_rdb.py`，只读扫描 KTGL FDATA，并解码该游戏
  `0x00400000` 标志对应的 16 KiB 分块 Zlib 数据；块边界、Zlib 流和最终尺寸均严格校验。
- 新增 `list_models.py`，输出 JSON、CSV、Markdown 三种清单；`--probe` 会补充 G1M
  版本、区块、骨骼数以及角色候选分类。
- 新增 `export_model.py`，可按清单一基索引或十六进制 KTID 导出原生 G1M 和来源
  manifest；可选调用 `eArmada8/gust_stuff` 输出 glTF/BIN。第三方转换失败不会删除已还原 G1M。

### 使用与验证

- Steam 安装实扫 1,527 个 G1M/1,527 个唯一 ID，分布在 69 个 FDATA 包；全部深度探测
  成功，零解包错误。压缩内容共 1,247,942,069 字节，解压后共 2,242,373,324 字节。
- 按骨骼数筛出 71 个角色组件候选；该数字包含身体、脸、服装和共用件，不代表角色人数。
- 实际导出索引 836、KTID `0x7ce546e8`：G1M 5,252,712 字节、924 个骨骼节点、
  17 个网格。glTF 转换及 Blender 3.6.15 后台导入/渲染通过，几何为完整女性基础身体。
- 新增 6 项单元测试，覆盖多块解压、尾部/尺寸损坏、G1M 元数据和 FDATA 实际读取。

---

## 2026-08-02 — ROE XPS Tools v1.1.12 / i03、i04 脸部贴图兼容

### 修复与兼容性

- 修复 i03/i04 点击材质准备或“修复脸部”后仍没有脸部贴图的问题。i 体型资源没有
  `pc_i_nk_eye_iris_rgbx_Albedo.png` 和 `pc_i_nk_eyebrow_rgbx_Albedo.png`；旧逻辑把三张
  head 贴图全部视为必需项，因此在真正设置 face 材质之前取消整个操作。
- i 体型现在只在独立虹膜图缺失时回退到实际存在的
  `pc_i_ld_eyes_rgbx_Albedo.png`。该回退排在标准 `eye_iris` 之后，f/g 等已有高清虹膜
  资源的旧角色不会改变。
- face 与 hair 增加角色专属前缀优先级：i04 使用 `pc_i04_hd_face/hair`，i03 因没有
  角色专属 face/hair 而继续使用 `pc_i_nk_face/hair`。共享图仍是精确角色图未命中后的
  兼容回退。
- i03/i04 的眉毛与眼线已经烘进 face Albedo，而独立 `pc_i_nk_eyebrow` 几何没有对应
  Albedo。仅 i 体型允许该贴图缺失，相关 stroke 材质保持透明；XPS 导出同时跳过任何
  纯透明 head 槽，不再生成 `lash_diffuse.png` 占位片。其他体型缺 eyebrow 时仍报错。

### 使用与验证

1. 覆盖安装插件并彻底重启 Blender 3.6，确认版本为 `1.1.12`。
2. 已打开的 i03/i04 场景无需重新导入；确认对应 HD FBX 和 `_textures` 后点击
   **“修复脸部”**。首次导入仍可使用完整的“检查并准备材质”。
3. Blender 3.6.15 实测 i03 face `11616` 面，使用
   `pc_i_nk_face_rgbx_Albedo.png`；i04 face `12172` 面，使用角色专属
   `pc_i04_hd_face_rgbx_Albedo.png`；两者 eye 均为 `864` 面并烘焙为
   `roe_eye_baked.png`。
4. 两个角色均通过“单独修脸不改身体”、旧的一键流程、XPS 导出和全新场景重导入。
   新增 `test_i_family_materials_blender.py`；F10、G09、e06、b02、g07、g02 既有回归
   同时通过。

---

## 2026-08-02 — ROE XPS Tools v1.1.11 / F10 脸部材质与分区修复按钮

### 修复与新增

- 修复 F10 的脸部材质消失。F10 的 head 在同一连通块内跨越 `pc_f_nk_face` 与
  `pc_f_nk_tears` 原始材质边界；旧版按连通块判断时把 11,596 个脸部面误归为透明
  `eye_overlay`。现在只要 FBX 同时提供明确的 face 与眼部附属槽，就优先按每个面的
  原始材质索引保留 face/tears 语义，再对没有明确语义的面使用既有骨骼、UV 和几何兜底。
- 在“检查并准备材质”下新增 **修复脸部 / 修复身体 / 修复翅膀** 三个按钮：脸部只重建
  head 五槽；身体只处理非 head、非 wing 的身体/衣装/头发槽；翅膀只处理原始槽名或
  对象名含独立 `wing/wings[数字]` 词元的槽。F10 没有翅膀时按钮提示未识别并零修改。
- 原有 **“2. 检查并准备材质”** 完整保留，默认仍一次处理全部材质；“修复眼睛”也保留，
  用于只重建眼球的更窄场景。分区按钮共用相同贴图匹配和原始槽缓存，不另造角色特例。
- 新增 [ROE Blender 材质兼容避坑手册](roe-material-pitfalls.md)，集中记录 F10、G09、
  e06、b02、g07、g02、插件重启、重复 FBX、输出目录清理、原始槽缓存和 XPS 重导验证
  等已确认问题，并固定以后修改材质逻辑时必须执行的最低回归矩阵。

### 兼容性与验证

- Blender 3.6.15 实测 F10：face/eye/lash/brow/overlay 从错误的
  `4148/864/900/228/11596` 恢复为 `15354/864/900/228/390`；face 使用
  `pc_f_nk_face_rgbx_Albedo.png`。单独修脸时身体材质和面索引不变，单独修身体时头部
  不变，单独修翅膀为零修改。
- F10 通过旧的一键流程导出并重新导入 XPS：`5_face` 为 15,354 面并加载正确脸贴图，
  `5_eye` 为 864 面并加载 `roe_eye_baked.png`。
- G09 实机回归通过：脸部分槽仍为 `13626/864/660/228/548`，身体按钮不改两组翅膀，
  翅膀按钮不改 body/skin，最终 XPS render group 仍为 `5/5/7/7`。
- e06 缺失绑定集成测试、g07 多图集、g02 Albedo/Abedo、b02 眼部语义和全部现有 Blender
  回归测试通过；v1.1.10 的临时 FBX bind 修复未改动。

### 使用

1. 覆盖安装插件并彻底重启 Blender 3.6，确认版本为 `1.1.11`。
2. F10 已导入场景只需确认原 FBX 与 `f10\_textures` 路径，点击 **“修复脸部”**；无需
   重新修身体。新导入角色仍可继续使用原来的“一键准备材质”。
3. 以后只有单一区域异常时优先点对应按钮；不确定或首次导入时仍点完整准备按钮。

---

## 2026-08-02 — ROE XPS Tools v1.1.10 / e06 FBX 缺失绑定兼容

### 修复与兼容性

- 修复 e06 HD FBX 在 Blender 3.6 导入时因 `wp_e_06` 缺少骨架绑定矩阵而触发
  `KeyError: Root` 的问题。旧流程会在异常后留下 4 个无材质网格和 1 个未完成骨架；
  这些对象只是导入半成品，不能继续准备材质或导出。
- 插件仅在 Blender FBX 导入器已把网格归入骨架、但该网格没有 `armature_setup` 时，
  使用网格世界矩阵和骨架 bind matrix 补齐缺项。已有绑定绝不覆盖；补丁只在本次
  `bpy.ops.import_scene.fbx` 调用期间生效，完成或异常后都会恢复 Blender 原方法。
- 主“1. 导入 FBX”和旧场景从源 FBX 恢复材质分区两条路径共用同一兼容入口；不依赖
  修改 Blender 安装目录。若新版 Blender 不暴露 3.6 的内部辅助类，插件会退回其原生
  FBX 操作，不施加版本相关补丁。

### 使用与验证

1. 覆盖安装插件并彻底重启 Blender 3.6，确认版本为 `1.1.10`；删除异常导入留下的
   e06 半成品。
2. e06 选择带 `(1)` 的完整文件
   `pc_e06_hd (1)\FBX_GameObjects\pc_e06_hd\pc_e06_hd.fbx`，贴图目录选择
   `e06\_textures`，再按正常三步流程操作。无 `(1)` 的同名副本本身缺少材质分区。
3. Blender 3.6.15 实机验证得到 169 根骨骼；body 2 个原始槽、head 4 个原始槽、
   hair/weapon 各 1 槽，武器保留 `ball_scale` 权重和 Armature 修改器；材质准备后 head
   正常重建为 5 槽。
4. 新增 `test_fbx_missing_bind_compat_blender.py`，覆盖缺项补齐、正常绑定不覆盖、重复
   调用幂等、临时补丁恢复和 e06 完整导入/材质准备。既有 G07、B02、G02、G09 四组
   Blender 回归测试同时通过。

---

## 2026-08-02 — ROE XPS Tools v1.1.9 / g09 Blender 3.6 翅膀视口修复

### 修复与兼容性

- 根据 Blender 3.6 实际截图补充修复：g09 的两组翅膀材质在准备阶段改用 Alpha Clip，
  避免 Alpha Hashed 在重叠羽毛片上显示黑色散点和卡片状噪声；XPS 导出仍使用 RG7。
- 复用严格的 g09 槽识别函数，同时限定 `pc_g09_hd/ld_body` 对象名与
  `pc_g09_hd/ld_wing(s)[数字]` 原始槽名。非 g09 角色、普通 body/skin、头发和手工
  覆盖的历史分支不改变。
- 回归测试额外固定 Blender 材质模式：g09 `body/skin=HASHED`、
  `wings/wings2=CLIP`，并继续验证非 g09 wing 不进入特例；测试还会模拟旧场景中主翼
  错挂 `wings2 + HASHED`，确认再次准备材质能够原地修复。

### 使用

1. 覆盖安装插件并彻底重启 Blender 3.6，确认版本为 `1.1.9`。
2. 对已经打开的旧 g09 场景重新执行“2. 检查并准备材质”；旧材质数据不会仅靠导入
   插件文件自动刷新。之后再执行“3. 导出 XPS(.mesh)”。

---

## 2026-08-02 — ROE XPS Tools v1.1.8 / g09 翅膀透明材质

### 修复

- 修复 g09 的 `pc_g09_hd_wings` 与 `pc_g09_hd_wings2` 在 XPS 导出后出现黑底、
  硬边或实心羽毛片的问题。两槽与 body/skin 共用 `pc_g09_hd_body` 网格，旧逻辑把
  所有 ROE body 槽统一导为不透明 RG5，因而丢失翅膀 Albedo 的 alpha。
- 修复贴图前缀歧义：`pc_g09_hd_wings*Albedo*.png` 会同时命中 `wings` 与
  `wings2`，且旧排序优先选择 `wings2`。现在先按完整的 `_rgbx_Albedo` 文件干精确
  查找，主翼和独立羽毛片分别使用自己的图集。
- 新增按原始材质槽名选择 XPS render group：普通 body/skin 保持 RG5；仅 g09 HD/LD
  的 `wing`、`wings`、`wings2` 等槽在材质确实使用 alpha 时导为 RG7；头发仍为 RG7。
  角色 ID 与 body 对象名采用双重限定，其他旧角色即使有同名 wing 槽也维持原来的 RG5。
- 新增 Blender 回归测试 `test_xps_alpha_slots_blender.py`，固定 g09 的四槽期望为
  `body=5`、`skin=5`、`wings2=7`、`wings=7`，并验证非 g09 的 alpha wing 槽仍为
  RG5、没有 alpha 的 g09 wing 也不改变。

### 使用

1. 覆盖安装 `scripts/riseoferos/roe_xps_addon.py` 并重启 Blender，版本应为 `1.1.8`。
2. 现有 g09 场景无需重新导入；重新执行“2. 检查并准备材质”，再执行
   “3. 导出 XPS(.mesh)”。

---

## 2026-08-02 — Throne of Desire X-Legend NFS/Gamebryo 调研与样本验证

### 新增与修正

- 确认 Steam App `4496710` 不使用 Unreal/Unity，而是 HyenaPC 包装层、X-Legend NFS
  封包和 Gamebryo NIF/KFM 模型动画格式。
- 新增 [`scripts/throneofdesire`](../scripts/throneofdesire/) 独立流程和
  [提取调研文档](throne-of-desire-extraction.md)，不复用 FFVII/Stellar Blade 的
  FModel、mapping 或 Unreal profile。
- `extract_nfs.py` 支持 `0x20190503` packageindex、低 32 位 XOR 偏移/大小、
  `FileListPC.txt` 映射、zlib 解压、格式扫描、按哈希提取和按编号模型组提取。

### 用户如何操作

1. 用 `scan` 建立完整 JSON 清单；
2. 用 `extract-model --model h001` 一次提取匹配 KFM 和紧随其后的基础 NIF；
3. 先在 X-Legend/Aura Kingdom 专用 NIF 查看器中验证，再尝试 Noesis 转 FBX/DAE 后
   导入 Blender 3.6；解析失败时才退回 Ninja Ripper。

### 原理与兼容性

- 当前模型/KFM 均为带 16 字节容器头的 zlib 流；部分非模型资源为自定义 LZMA 或未知
  纹理编码，脚本会分类但不会错误地套用标准 LZMA 解码。
- NIF 版本为 `20.3.3.2`。通用 NifTools/Noesis 对 X-Legend 自定义块的兼容性尚未在
  当前机器验证，因此本次不声明已生成 Blender 文件。

### 验证

- 全量扫描 32,780 条当前索引：5,957 个 NIF、323 个 KFM、295 个 XML；其中
  15,377 条为 zlib、1,877 条为 X-Legend LZMA、15,526 条压缩/编码尚未识别。
- 成功提取 `m001` 基础样本和 `h001` 角色候选组；`h001.nif` 906,860 字节、
  `h001.kfm` 62,650 字节，输出大小与 FileList 清单一致，SHA-256 已写入 manifest。
- Python 语法检查、完整索引扫描和两个 `extract-model` 回归命令均通过；游戏目录保持
  只读，未改动原始 NFS 或索引。

---

## 2026-08-01 — Stellar Blade PC 导出分析与 Eve Blender 3.6 验证

### 新增与修正

- 新增独立的 [`scripts/stellarblade`](../scripts/stellarblade/) 流程和
  [Stellar Blade 导出文档](stellar-blade-extraction.md)，不复用 FFVII 的 profile、
  mapping 或包路径。
- 确认 Steam build `19963153` 为 UE4 IoStore、无 AES，FModel 精确 profile 为
  `GAME_StellarBlade`；社区 `StellarBlade_1.1.0.usmap` 已能解析并导出当前身体和脸。
- FModel 成功导出 Eve 标准身体 PSK 和完整 Face_003 UEFormat；其 4.4.4 版本在头发/牙齿 Extract 发生
  `NullReferenceException`，改用社区指南链接的 Stellar Blade 专用 UE Viewer v6
  补导默认主发型与长马尾。
- 新增 `import_uemodel36.py`、UEFormat Blender 3.6 兼容补丁和 `validate_eve.py`：检查
  ActorX/UEFormat 文件头，用 `SC_Hair` 和 `Ab-TL-HairB01` 静置骨矩阵组合模块，保留
  Face_003 全部 53 个 Morph，再生成 Blender 3.6 `.blend`、全身/脸部 PNG 和 JSON。
- 新增 [Eve 验证资产路径清单](stellar-blade-eve-assets.txt)。游戏资产、mapping 和
  第三方程序仍只保存在本机，不提交仓库。

### 用户如何操作

1. 按文档配置 FModel 的 `GAME_StellarBlade` 和 local mapping，临时禁用 `~mods`。
2. FModel 导出身体 PSK 和 Face_003 UEFormat；单个组件复现异常时，使用专用 UE Viewer v6 补导。
3. Blender 3.6 安装 `io_scene_psk_psa 5.0.6`，并给官方 UEFormat 源码应用本仓库兼容补丁，按
   [`scripts/stellarblade/README.md`](../scripts/stellarblade/README.md) 运行验证命令。
4. 输出位于 `D:\stellarblade_exports`；完成导出后恢复 Mod，保持游戏包原始名称。

### 原理与兼容性

- Eve 是模块化角色。主发型以局部原点导出，按身体 `SC_Hair` 插槽移动；长马尾以双方
  共有的 `Ab-TL-HairB01` 完整静置骨矩阵对齐，不能把所有 PSK 直接堆在世界原点。
- PSK 导入器将 Mesh parent 到 Armature；脚本只变换对象层级根，避免父子都移动造成
  双倍位移。组件骨架、权重和对象层级保持不变。
- 手动重导 PSK 时应选 **Don't Export Bone Sockets**。完整角色生产仍优先统一使用
  FModel `.uemodel`，避免不同提取器之间潜在的颈缝。

### 验证

- 专用 UE Viewer 扫描到 `228,867` 个游戏文件，并实际输出两个头发 PSK；三个验证
  PSK 都非空且以 `ACTRHEAD` 开始，Face_003 以 `UEFORMAT` 开始。
- Blender `3.6.15` 实际生成 4 个网格、4 套原始 Armature、107,123 顶点、133,874 个面；
  Face_003 为 24,350 顶点、35,992 个面、11 个材质槽，并保留 54 个 Shape Keys（含 Basis）；
  主发型插槽误差为 `0`，马尾骨锚点误差约 `0.000002`。
- 输出 `Eve_Standard_validation.blend`、全身/脸部 PNG 和 JSON 均已生成并视觉检查；游戏
  `.pak/.utoc/.ucas` 名称未改动。已安装 Eve Mod 当前仍在隔离目录，启动游戏前恢复。

---

## 2026-08-01 — FF7 Remake / Rebirth Player 主模型清单复核

### 新增与修正

- 新增 Remake 与 Rebirth 两份一行一个 Unreal 包路径的 Player 主模型清单。
- Remake 原版 pak 的主模型包总数保持为 `36`；安装到 `~mods`、覆盖已有包路径的
  Mod 不重复计数。
- Rebirth 的统计口径由 `109` 个一级资源目录细分为 `85` 个主模型包和 `24` 个
  纯材质、贴图等资源变体，避免把效果目录误算成模型。

### 用户如何操作

- 按 [Remake 主模型文件列表](ff7remake-player-model-files.txt) 或
  [Rebirth 主模型文件列表](ff7rebirth-player-model-files.txt) 中的完整路径，在
  UModel/FModel 中定位对应的 `SkeletalMesh` 主资产并导出。

### 原理与兼容性

- 主模型采用 `Player/<变体>/Model/PC????_??.uasset` 路径约定识别；Skeleton、
  PhysicsAsset、BNM、Condition、材质和贴图不计入主模型数。
- Rebirth 使用本机安装目录下全部 `51` 个 `.utoc` 的目录索引只读枚举，不修改、
  解包或回写游戏文件。

### 验证

- Remake 清单 `36` 行、`36` 个唯一值，与现有详细清单逐项一致。
- Rebirth 清单 `85` 行、`85` 个唯一值，与全部 IoStore 目录索引逐项比较差异为 `0`。
- 两份清单均通过完整路径格式检查，`git diff --check` 无错误。

---

## 2026-07-26 — ROE XPS Tools v1.1.7 / g07 身体贴图与手动材质修复

### 新增与修复

- 修复 g07 身体三个材质槽找不到颜色贴图的问题。原始槽名为
  `pc_g07_hd_skin`、`pc_g07_hd_body1`、`pc_g07_hd_body2`，实际 PNG 却命名为
  `pc_g07_body1_rgbx_Albedo.png` 和 `pc_g07_body2_rgbx_Albedo.png`，省略了
  `_hd_`；旧版只按完整前缀查找，因此三个身体槽都生成了无图片材质。
- 插件和独立材质脚本新增 `_hd_/_ld_` 省略命名兼容。仍先尝试原始槽名精确匹配，
  只有未命中时才去掉一次 LOD 标记重试。
- “当前槽用途”新增 **透明罩/隐藏**。人工指定后生成纯 `Transparent BSDF`，
  ROE XPS 导出也会跳过该槽，便于手工处理 tear、泪膜或眼镜状透明卡片。
- 新增 [ROE 材质手动修复指南](roe-manual-material-repair.md)，统一记录身体槽贴图
  覆盖、透明罩隐藏、头部逐面分类、撤销与保存方法。

### 用户如何操作

1. 安装或覆盖 `scripts\riseoferos\roe_xps_addon.py`，重启 Blender，版本应为
   `1.1.7`。本次当前 Blender 已热加载新版本。
2. g07 已打开的场景无需重新导入；保持模型来源与
   `D:\roe_exports\g07\_textures\`，点击一次“检查并准备材质”。
3. 自动结果仍有局部偏差时，按
   [手动修复指南](roe-manual-material-repair.md) 使用高级材质调整：
   当前槽保存用途/贴图覆盖，或在 Edit Mode 标记头部所选面。
4. 检查无误后保存 `.blend`。

### 原理与兼容性

- g07 正确映射为：`skin → body1`、`body1 → body1`、`body2 → body2`。修复只扩展
  文件名解析，不修改 UV、顶点、面、骨架、权重或原始材质槽。
- 精确文件名前缀的优先级不变，因此 a06/a07/a08、g08 和标准命名角色不会被宽松
  回退抢走贴图；g02 的 `Abedo` 拼写兼容也继续保留。
- 透明槽采用持久化槽覆盖，不需要删除几何；清除当前槽覆盖即可恢复自动判断。
  头部逐面人工分类仍存储在网格属性中，二者都会随 `.blend` 保存。

### 验证

- 当前 g07 Blender 3.6 场景应用返回 `FINISHED`：3 个网格，缺贴图 `0`。
- 身体三个槽保持原面数 `14312 / 7034 / 24219`；前两个连接
  `pc_g07_body1_rgbx_Albedo.png`，第三个连接
  `pc_g07_body2_rgbx_Albedo.png`。
- Blender 合成回归同时覆盖插件与独立脚本的 g07 LOD 省略命名；b02 头部语义和
  非 head tear 透明槽、g02 `Albedo/Abedo` 回归继续通过。

---

## 2026-07-26 — ROE XPS Tools v1.1.6 / b02 下睫毛与左眼透明片

### 新增与修复

- 修复 b02 下睫毛被分到脸材质的问题。两侧下睫毛共 `300` 面，原始材质属于
  `pc_b_nk_eyebrow`，但 Eyelid 权重低于 other，旧规则把它们留在 face 槽。
- 修复左眼附近像“眼镜片”的错误几何。它不是独立眼镜模型，而是
  `pc_b_nk_tears` 的透明眼部罩层。head 内旧规则把其中 `60` 面当成脸、`56` 面
  当成睫毛；此外身体网格 `pc_b02_hd.002` 还有一个同名 `32` 面材质槽。
- v1.1.5 已修复 head 内的分区，但没有处理身体网格里的同名 tear 槽；v1.1.6 将
  所有非 head 网格的 `tear/tears` 原始槽也改为纯透明材质，完成左眼“眼镜片”修复。
- 插件和独立脚本现在都保留骨骼权重的优先判定，并增加原始材质名兜底：
  `tear/tears` 直接进入透明罩层；`brow/eyebrow/lash` 只在权重无法判定时，按相对
  眼球高度拆分眉毛和睫毛。

### 用户如何操作

1. 安装或覆盖 `scripts\riseoferos\roe_xps_addon.py`，版本应为 `1.1.6`。
2. 已经打开的 b02 场景不需要重新导入；确认模型来源与贴图目录仍指向 b02 后，
   点击一次“检查并准备材质”。
3. 本次当前 Blender 已热加载并执行完成；以后重启 Blender 会直接使用磁盘上的
   v1.1.6。
4. 检查无误后保存 `.blend`，否则本次场景内的逐面材质索引不会持久化。

### 原理与兼容性

- b02 的 `pc_b_nk_eyebrow` 同时装有眉毛、上睫毛和下睫毛，不能把整个原始材质槽
  直接映射为单一目标槽；新规则仍优先使用历史 Eyebrow/Eyelid 骨骼权重，仅处理
  权重不明确的连通块。
- `pc_b_nk_tears` 是运行时眼部效果使用的透明卡片，Blender 基础预览应统一映射到
  `Transparent BSDF` 的 `eye_overlay`，而不是赋予脸色或眉睫贴图。该规则同时应用
  于 head 的逐面分类和其他网格的原始材质槽。
- 没有修改贴图、UV、顶点、骨架或权重。g02 的 `Abedo` 回退、a08 眼球材质名兜底
  以及 a06/a07 的历史骨骼权重分类继续保留。

### 验证

- b02 当前 Blender 3.6 场景应用返回 `FINISHED`，3 个网格，缺贴图 `0`。
- b02 头部分槽：face `13920`、eye `864`、lash `804`、brow `228`、
  eye_overlay `116`。
- b02 身体网格 `pc_b02_hd.002` 的 `pc_b_nk_tears` 槽共 `32` 面，已连接到只含
  `Transparent BSDF` 与 Material Output 的透明材质。
- 真实 FBX 回归覆盖 a06、a07、a08、g02、g03：眼球均保持 `864` 面，各角色既有
  骨骼优先分类继续生效。
- 新增 Blender 合成网格测试，同时验证插件与独立脚本的脸、眼球、上下睫毛、眉毛、
  tear 罩层语义；与 g02 `Albedo/Abedo` 回归测试均通过。

---

## 2026-07-26 — ROE g03 白脸 / 旧导出贴图补全

### 问题与修复

- `D:\roe_exports\g03\_textures\` 是早期的不完整导出，只包含 g03 的 HD/LD
  身体 Albedo、MGAC、Normal，没有 g 体型共用的
  `pc_g_nk_face`、`pc_g_nk_eye_iris`、`pc_g_nk_eyebrow`、`pc_g_nk_hair`
  贴图。
- Blender 中身体的 Albedo 已正确连接，但头部没有材质槽；插件因缺少
  face、eye_iris、eyebrow 三项必需贴图而中止头部材质准备，所以脸显示为白色。
- 使用当前 `extract_character.ps1` 在隔离目录重新提取 g03，确认能够导出
  31 张贴图；将其中缺失的 6 张 g 体型共用贴图补入原 `_textures` 后，重新执行
  “检查并准备材质”，当前 Blender 场景已恢复。

### 用户如何操作

若旧角色出现身体有贴图、脸或头发为白色，推荐重新提取：

```powershell
cd E:\code\othercode\ripper_tpose\scripts\riseoferos
.\extract_character.ps1 g03 -ExportTextures
```

重提取会清空并重建 `D:\roe_exports\g03\`，请先把自己生成的 `.blend`、`.mesh`
或烘焙贴图移到该目录之外。随后在 Blender 的 ROE 面板重新选择：

1. 模型来源：完整的 g03 HD FBX；
2. ROE 贴图目录：`D:\roe_exports\g03\_textures\`；
3. 点击“检查模型”以及“检查并准备材质”。

### 原理与兼容性

- g02、g03、g08 的 `pc_g_nk_*` 文件 SHA256 完全一致，证明它们是 g 体型公共资源，
  不是角色专属贴图。
- 当前提取脚本会合并角色包、`chara_armor_common*` 和
  `chara_*_pc_<体型>_common*`，因此新提取能补齐公共头部贴图。
- 本次没有修改 FBX、UV、骨架、权重或 Blender 材质分类算法，也没有改变 g02
  的 `Abedo` 兼容及 g08 的标准 `Albedo` 优先级。

### 验证

- 隔离重提取 g03：`28` 个 AssetBundle、`10` 个 FBX、`31` 张 PNG。
- 共用脸、虹膜、眉毛、头发及脸部 MGAC/Normal 与 g02、g08 对应文件哈希一致。
- Blender 3.6 当前场景材质准备返回 `FINISHED`：3 个网格，恢复 1 个头部原始分区，
  未恢复 0，缺贴图 0；头部恢复为 face、eye、lash、brow、eye_overlay 五个材质槽。

---

## 2026-07-26 — `scripts` 根目录清理与开发工具归档

### 整理内容

- 删除 `scripts` 根目录下 `19` 个未跟踪、未被仓库引用的一次性 Blender 诊断文件，
  包括 a07/a08 热重载、临时渲染、会话保存、材质对比和依赖本机旧路径的手工测试。
- 保留可复用的 Blender MCP TCP 客户端，并从
  `scripts\_blender_mcp_client.ps1` 移到
  `scripts\dev\blender_mcp\execute_code.ps1`。
- 新增 `scripts\dev\blender_mcp\README.md`，记录启动条件、命令、端口参数和任意代码
  执行的安全边界。
- 正式目录 `scripts\riseoferos`、`scripts\final`、两者的测试目录，以及旧命令兼容
  入口 `scripts\extract_character.ps1` 均保留。

### 用户如何操作

- ROE 与 FF7 Rebirth 的正常操作不变，继续从 `scripts\riseoferos` 和
  `scripts\final` 进入。
- 只有开发诊断时才使用：

  ```powershell
  .\scripts\dev\blender_mcp\execute_code.ps1 -CodeFile .\path\to\probe.py
  ```

### 原理与兼容性

- 删除项全部未被 Git 跟踪且全仓库无引用；其中多个测试仍硬编码已经迁移前的
  `scripts\roe_xps_addon.py`，继续保留会造成误用。
- 通用 MCP 客户端本身不含角色或版本逻辑，因此归档到 `dev/blender_mcp`；正式用户
  入口路径没有改变。

### 验证

- 清理后 `scripts` 根目录只剩 `README.md` 和兼容入口 `extract_character.ps1`。
- 重新检查仓库引用与 Markdown 相对链接，确认没有指向已删除的一次性脚本。
- ROE `Abedo` 回归测试与 FF7 Rebirth helper 测试仍位于各自游戏目录。

---

## 2026-07-26 — ROE XPS Tools v1.1.4 / g02 `Abedo` 材质兼容

### 新增与修正

- 修复 `D:\roe_exports\g02` 导入后身体材质缺失。g02 原始 HD/LD 身体颜色贴图把
  `Albedo` 拼成了 `Abedo`，而旧版只搜索 `*Albedo*.png`，导致身体网格生成无图片
  节点的平面材质。
- `roe_xps_addon.py` 与独立的 `blender_face_materials.py` 现在都先匹配标准
  `Albedo`，未命中时再匹配 g02 的 `Abedo`；若两个文件同时存在，标准拼写优先。

### 用户如何操作

1. 在 Blender 3.6 中覆盖安装 `scripts\riseoferos\roe_xps_addon.py`，然后重启
   Blender，确认插件版本为 `1.1.4`。
2. “模型来源”选择 g02 的有效 HD FBX，“ROE 贴图目录”选择
   `D:\roe_exports\g02\_textures\`。
3. 点击“导入 FBX”→“检查模型”→“检查并准备材质”。旧场景也可重新指定上述路径后，
   直接再次点击“检查并准备材质”。
4. 身体材质的 Image Texture 应连接
   `pc_g02_hd_body_rgbx_Abedo.png`，脸、眼睛、眉毛和头发继续使用共享的标准
   `Albedo` 贴图。

### 原理与兼容性

- 修复只扩展颜色贴图的文件名解析，不重命名或改写 PNG，不改变 g08 等标准
  `Albedo` 角色的优先匹配结果。
- MGAC、Normal、UV、骨架、权重、材质槽恢复和眼睛分类逻辑均未改动。

### 验证

- 对比本机 `g02` 与正确的 `g08`：g02 的 HD/LD 身体贴图均为 `Abedo`，g08 为标准
  `Albedo`，其他共享脸/眼/眉/发贴图命名一致。
- Blender 3.6 回归脚本覆盖插件和独立材质脚本：只有 `Abedo` 时能够回退命中；同时
  存在 `Albedo` 与 `Abedo` 时仍选择标准 `Albedo`。

---

## 2026-07-26 — FF7 Rebirth Player 待导出清单与手动流程

### 新增内容

- 新增
  [`ff7rebirth-player-export-inventory.md`](ff7rebirth-player-export-inventory.md)，
  记录 FModel 虚拟 `Player` 目录 `109` 项、本机已经写入的 `14` 项和待核查/待导出的
  `95` 项完整差集。
- 已有 14 项进一步区分为：`9` 个有效 ActorX 模型、`2` 个 Tifa 纯材质效果、
  `1` 个尚未转换的 PC7002 原始模型资源，以及 `2` 个仅含共享贴图的 Cloud 依赖目录。
- 95 项按角色建立可维护的 Markdown 复选框；`Wet/Tear/Hologram/Dirty/Blood`
  等疑似效果变体标记为先核查，避免把资源目录数误写成独立模型数。

### 用户如何操作

1. 在 FModel 中进入 `End > Content > Character > Player`，搜索清单中的完整变体名。
2. 先判断是否存在 `Model`，并打开资产确认 3D Viewer/Outliner 中是否为
   `SkeletalMesh`。
3. 模型使用 **Save Model**；整目录可使用
   **Save Folder's Packages Models**。
4. `Material` 使用 **Save Folder's Packages Properties (.json)**，
   `Texture` 使用 **Save Folder's Packages Textures**。
5. 导出后检查日志、PNG/JSON 和 PSK/PSKX；ActorX 文件头必须为 `ACTRHEAD`，再更新
   清单复选框和输出文件名。

### 原理与兼容性

- FModel 输出目录设为 `D:\ff7rebirth_exports\fmodel_exports` 并启用
  `Keep Directory Structure` 后，会把 Unreal 虚拟包路径映射为磁盘上的
  `End\Content\...` 层级；因此该目录是 FModel 导出结果，不是 Blender 创建的。
- 一级资源变体可能只有材质/贴图。只有存在 `Model` 且确认是 `SkeletalMesh` 时才执行
  Save Model；没有 Model 的效果项导出 JSON/PNG 后记录为“无独立网格”。
- 当前 FF7 Rebirth 的 glTF tangent 路径仍可能失败，骨骼模型继续使用 ActorX 和
  `First Level Only`。PC7002 当前只保留原始 UASSET，不标记为 Blender 可用。

### 验证

- 直接读取当前 FModel Folders 视图，确认 `Player` 为 `109 folders`，并取得全部一级
  目录名。
- 递归盘点本机 Player 输出：`14` 个一级目录、`266` 个文件；其中 `.pskx 8`、
  `.psk 1`、`.uasset 5`、`.json 99`、`.png 152`、`.hdr 1`。
- 对 109 项与磁盘 14 项取差集得到 95 项，分组复算
  `20+8+17+7+8+3+3+4+4+3+3+9+6=95`。
- 9 个 PSK/PSKX 均验证以 `ACTRHEAD` 开始。

---

## 2026-07-26 — FF7 Rebirth Tools v0.3.0 / 材质、法线与同骨架配件

### 新增与修正

#### 1. 材质改为优先读取 FModel JSON

- 插件会同时扫描“FModel 导出目录”和“贴图目录”中的 MaterialInstance JSON 与图片，
  读取 JSON 顶层 `Textures` 表中的 Unreal 参数名和资源引用。
- `Color/BaseColor/PM_Diffuse`、`Normal`、`Roughness`、`Metallic`、
  `ORM`、`Coverage/Opacity` 等参数先按语义解析，再按 `/Game/...` 包路径在保留层级的
  FModel 输出中定位同名 PNG；只有没有可用 JSON 时才退回文件名启发式匹配。
- `/Game/Renderer/Texture/...` 下的白色、黑色等渲染器占位贴图不会替代真正的角色贴图。
  Base Color 以 `sRGB` 读取，Normal、Roughness、Metallic、ORM、Opacity 以
  `Non-Color` 读取。
- 旧版把 `PC0002_00_Arms_O` 误判为 ORM，是因为在 `Arms` 中做子串匹配时命中了
  三字母通道标记 `ARM`，随后错误地把该图的 G/B 通道接到 Roughness/Metallic。
  现在 `ARM/RMA/MRA/ORM` 只有作为完整尾部词元时才算打包通道图；`Arms_O` 不再命中。
  无 JSON 的兼容回退仍识别 FF7 的 `Mg` 为 Roughness、`Mr` 为 Metallic。
- 勾选“覆盖已有基础贴图”再点击“重新匹配基础贴图”，会清理本插件旧版本生成的
  `FF7RB_` 节点后重新建立连接；不会以同名弱匹配在多个 Unreal 包之间随意选图。

#### 2. DirectX 法线转换与分级强度

- Unreal 的切线空间法线采用 DirectX `Y-`，Blender 的 Normal Map 节点按 OpenGL
  `Y+` 解释。插件现在把 Normal 图设为 `Non-Color`，保留 R/B，只对绿色通道执行
  `G' = 1 - G`，再组合后送入 Normal Map；不再把凹凸方向反着显示。
- 皮肤与眼睛需要比衣物更柔和的微表面：材质名含
  `skin/head/arms/eye/mouth` 时 Normal Strength 为 `0.35`，其他材质默认 `0.7`。
  这些值只控制 Blender 预览节点，不修改原始 PNG。

#### 3. Tifa 眼睛改为共享巩膜与角色虹膜分层

- `Eye` 材质不再把 `PC0002_00_Eye_C` 当作整颗眼球的 Base Color。该图只包含
  Tifa 的虹膜颜色，直接铺满会把眼白染暗或染红。
- JSON 的 `Color` 解析为共享巩膜 `Common_Eye_Player_C`，`IrisColor` 解析为
  `PC0002_00_Eye_C`；眼睛法线继续按 JSON 的 `Normal` 引用解析。
- Blender 节点使用 `VTXW0000` UV，以 `(0.5, 0.5)` 为虹膜中心计算二维距离：
  半径 `0.18` 内使用虹膜，`0.22` 外使用巩膜，中间用 `EASE` 色带平滑过渡。
  这能恢复可用的眼白与虹膜预览，但仍不是 Unreal 的角膜折射、湿润层和运行时眼球
  Shader 的完整复刻。

#### 4. PSK/PSKX 有效性、事务导入与三角反光修复

- 扫描时先检查 `.psk/.pskx` 至少 `32` bytes 且文件头以 `ACTRHEAD` 开始；
  结构可识别的 PSKX/PSK 优先于 FFVII Rebirth 当前可能含非法 tangent 的 glTF。
  手动指定的“模型文件”仍按用户选择导入，不会被扫描器擅自改写。
- “替换上次导入”不再在调用导入器前删除旧批次。导入器返回成功且创建对象后，还会
  先完成法线、缩放、材质等后处理；全部成功才删除旧批次并提交新批次。异常、取消、
  零对象或后处理失败都会清理本次残留对象，原模型保留。
- Blender 3.6 使用官方
  [DarklightGames/io_scene_psk_psa 5.0.6](https://github.com/DarklightGames/io_scene_psk_psa/releases/tag/5.0.6)。
  操作符检测兼容 Blender 动态 `bpy.ops` 命名空间在未注册时抛出的 `KeyError`，并支持
  `import_scene.psk`；其他版本若提供新版 `psk.import_file` 也可使用。
- `io_scene_psk_psa 5.0.6` 会把 FF7 PSK 的自定义分裂法线与 `30° Auto Smooth`
  一起带入 Blender；在这些高密度网格上几乎每个三角形都会形成可见明暗边界，因此
  即使贴图连接正确，皮肤和衣物仍会像皱纸或金属三角片。
- v0.3.0 默认勾选“PSK 导入后修复三角反光”：仅对 PSK/PSKX 新建网格把所有面设为
  Smooth，并关闭不兼容的 Auto Smooth，让 Blender 使用连续的平滑顶点法线；不改
  顶点、面、UV、骨架或权重。旧场景可在“基础材质”区点击“修复 PSK 三角反光”。

#### 5. 一键导入并绑定 Tifa 标准服装默认手套

- `PC0002_00` 主体只保留与手套衔接的手指段；掌部和手套不是权重丢失，而是独立的
  Weapon SkeletalMesh。默认皮手套的精确 FModel 虚拟路径是：

  ```text
  End/Content/Character/Weapon/WE0002_00_Tifa_LeatherGlove/Model/WE0002_00.uasset
  ```

- 在 FModel 精确搜索 `WE0002_00_Tifa_LeatherGlove`，打开 `Model/WE0002_00`，
  在 3D Viewer Outliner 右键 **Save Model**。本次实际输出为：

  ```text
  D:\ff7rebirth_exports\fmodel_exports\End\Content\Character\Weapon\WE0002_00_Tifa_LeatherGlove\Model\WE0002_00.psk
  ```

- 同时保留 `WE0002_00_Body`、`WE0002_00_Alpha`、`WE0002_00_Materia`
  Material JSON，以及 `WE0002_00_Body_A/C/Mg/Mr/N/O` 图片和原目录层级。
- v0.3.0 的 **“导入并绑定同骨架配件”** 会导入所选 PSK/PSKX，并逐个检查配件网格：
  每个实际带权 vertex group 必须在当前主体骨架中有同名骨骼，公共骨骼的
  `matrix_local` 最大元素差必须不超过 `0.01`。
- 验证通过后，按钮保留配件原权重与相对变换，把 Armature modifier 和 Parent 改为
  当前主体骨架，删除配件导入产生的重复骨架，将配件加入主体当前批次，并按当前选项
  自动修复三角反光、准备材质。任一网格不兼容时会回滚本次全部配件对象，主体不变。

### 如何操作

1. 主体按既有流程导出 `PC0002_00.pskx`。在 FF7RB 导入区保持默认勾选
   “PSK 导入后修复三角反光”，再点击“导入选中模型”。
2. 如果是 v0.3.0 以前保存的旧场景，点击“修复 PSK 三角反光”；该按钮只处理当前
   FF7RB 批次网格，无需重新导入。
3. 在材质目录层级完整的前提下，勾选“覆盖已有基础贴图”，点击一次
   “重新匹配基础贴图”；确认腿部不再使用 `Arms_O` 的 G/B 通道，眼睛同时出现眼白和
   居中的棕色虹膜、法线凹凸方向正确后，关闭该勾选项。
4. 按上述 Weapon 路径从 FModel 保存 `WE0002_00` 及其 Material/Texture。
5. 在 **“4. 独立配件/武器”** 的“配件/武器模型”选择 `WE0002_00.psk`，点击
   **“导入并绑定同骨架配件”**。无需修改“模型文件”，也无需关闭“替换上次导入”。
6. 成功提示应说明配件网格已绑定到主体骨架；在 Pose Mode 轻微旋转腕/手指骨确认
   手套随主体变形并立即撤销，然后另存 `.blend`。

### 实现原理与兼容性

- JSON 是材质实例对实际纹理包的显式引用，优先级高于相似文件名；保留 FModel
  目录层级可以消除不同 Unreal 包中同名贴图的歧义。
- 眼球分层使用 FF7 Player Eye 的两个颜色来源和 UV 径向蒙版，是 Blender 基础预览
  的确定性近似，不承诺还原游戏全部 Shader 参数。
- DirectX 绿色通道翻转解决法线方向，PSK 平滑修复解决几何分裂法线/Auto Smooth；
  两者原因不同，不能互相替代。
- PSK 主体事务导入保护 FF7RB 当前批次，不会删除 ROE 或未标记对象。配件按钮不会
  开启新的当前批次：验证成功的配件网格直接加入主体批次；失败则删除本次新建对象。
- 配件重绑只复用 PSK 已有权重，不计算自动权重。材质修复与骨架重绑仍是两条独立
  链路：材质正确不能证明骨骼兼容，骨骼兼容也不能代替材质 JSON。

### 验证

- Tifa 主体 `188,921` 顶点、`226,086` 三角面、`12` 材质、`536` 骨骼和
  `480,494` 权重记录的 PSKX 已在 Blender 3.6 导入。
- JSON 引导的无界面验证覆盖全部 `12` 个主体材质：腿部解析为
  `Legs_C/Mg/Mr/N`，眼睛解析为 `Common_Eye_Player_C` +
  `PC0002_00_Eye_C`，嘴部、头发和透明贴图也按各自 JSON 引用定位。
- 材质、扫描、法线强度、平滑修复与事务导入辅助测试共 `11` 项通过；其中覆盖
  导入器成功但材质后处理失败时回滚新对象并保留旧批次。强制重匹配
  可重复执行，不会不断叠加旧 `FF7RB_` 节点。
- 已验证新法线节点对 DirectX Normal 执行 `G' = 1 - G`，并分别写入皮肤/眼睛
  `0.35`、其他材质 `0.7` 的 Strength；主体和手套 PSK 导入后均执行平滑修复。
- FModel 已确认保存 `WE0002_00.psk`（`1,380,580` bytes）；预览为 `229`
  骨骼、`17` sockets、`3` 材质。v0.3.0 的“导入并绑定同骨架配件”已用该文件实测
  通过：自动完成骨骼/静止姿势验证、重绑主体骨架、删除重复骨架、材质准备与三角
  反光修复。

---

---

## 2026-07-26 — FF7 Rebirth Tifa 导出验证 / ActorX workaround

### 新增与修正

#### 1. 固化 UE4SS mapping 生成流程

- 已验证 UE4SS `v3.0.1 Beta #0`（Git SHA `c838a8ac`）可通过内置
  Keybinds 的 `DumpUSMAP()` 生成 FFVII Rebirth mapping。
- 稳定配置是将 `UE4SS-settings.ini` 中所有 `Hook...` 项设为 `0`，
  `Mods\mods.txt` 中关闭其他 Mod，只保留 `Keybinds : 1`。
- 游戏进入可响应键盘的界面后按 `Ctrl+Numpad6`；日志确认：
  `Mappings Generation Completed Successfully!`。
- UE4SS 临时输出 `--c838a8ac.usmap` 已复制为：

  ```text
  D:\ff7rebirth_exports\mappings\FF7Rebirth-4.26-20260726-c838a8ac.usmap
  ```

- 文件大小为 `2,205,102` bytes，源文件与稳定副本的 SHA256 均为：

  ```text
  5675ABC2024CA3ABC98F078B000FEE1C48EC65C015D02EB1D6CC8D107FA4BFD0
  ```

启动游戏只用于让 UE4SS 从运行时 Unreal 反射数据生成 mapping。生成并核对哈希后，
FModel 离线读取 `.pak/.utoc/.ucas`，不需要游戏继续运行；后续游戏 Fatal Error
不会使已经完整写出的 mapping 失效。

#### 2. 确认 FModel 必须使用 FFVII Rebirth 专用 profile

- 本次使用 FModel `4.4.4.0`
  (`b2708293f64ffc858b4901ff785a9078b99c67f4`)。
- Directory Selector 选择游戏根目录，不选 `End\Content\Paks`。
- 手动 profile 使用
  `GAME_FinalFantasy7Rebirth = 68812805`，不能以通用
  `GAME_UE4_26` 或 `GAME_UE4_LATEST` 代替。
- FModel 加载上述稳定 mapping 后，日志同时确认
  `GAME_FinalFantasy7Rebirth` 与
  `Mappings pulled from 'FF7Rebirth-4.26-20260726-c838a8ac.usmap'`。

#### 3. 核对 Player/Tifa 目录和标准版模型

- FModel 虚拟 IoStore 索引的 `End/Content/Character/Player` 下确认有 `109`
  个角色/服装变体目录；这些数字不是物理导出目录数。
- 其中有 `12` 个名称含 Tifa 的直接变体目录：`10` 个 PC0002 变体，另有
  `PC0099_03_Toad_Tifa` 和 `PC7002_00_Tifa_StandardCFEnd2`。
- 标准版是 `PC0002_00_Tifa_Standard`，共 `65` 个 packages：
  Material `13`、Model `7`、Texture `45`。
- Model 子目录的 `7` 项中，`Model/PC0002_00` 和
  `Model/PC0002_00_Condition` 是两个 SkeletalMesh。
- 标准主体应打开 `PC0002_00.uasset`，而不是优先选择 Condition 变体。

#### 4. 记录 glTF `Invalid Tangent` 根因并改用 ActorX

- reader 的
  `Read incorrect amount of tangent bytes ... behind: -217552`
  来自 FFVII Rebirth tangent bulk 的 stride 与精度标志不一致。
  `217,552 = 27,194 × 8`：`27,194` 个顶点的 header 声明每顶点 `8` 字节，
  解析器却按高精度每顶点 `16` 字节读取。
- glTF 保存阶段的
  `Accessor[2] TANGENT[18]: Invalid Tangent`
  是另一个独立问题：CUE4Parse 对整个 tangent `Vector4` 做归一化，破坏了 glTF
  要求的 XYZ 单位长度和手性 `W = ±1`，随后被 SharpGLTF 1.0.6 Strict 校验拒绝。
- 当前 UI workaround：
  **Settings > Models > Mesh Format > ActorX (psk / pskx)**，
  **Level Of Detail Format > First Level Only**；再打开 `PC0002_00.uasset`，
  在 3D Viewer 的 Outliner 中右键模型并选择 **Save Model**。
- ActorX 写位置、法线、UV、骨架和权重，不经过 glTF 的 `VEC4 TANGENT`
  校验。`First Level Only` 控制输出 LOD 数量，但不是 reader 修复；日志仍可能出现
  tangent bytes 错误。
- 长期修复方向是：FFVII Rebirth reader 按 tangent `itemSize` 选择 8/16 字节精度；
  glTF 只归一化 XYZ、单独保持 W 为 `±1`，或使用 SharpGLTF
  `ValidationMode.TryFix`。不建议只用 `ValidationMode.Skip`。

### 实际操作

1. UE4SS 关闭全部 Hook，只启用 Keybinds。
2. 启动游戏，按 `Ctrl+Numpad6`，等待 mapping 成功日志后关闭游戏。
3. 固定 mapping 文件名并核对 SHA256。
4. 在 FModel 为游戏根目录选择专用 `Final Fantasy VII Rebirth` profile，
   加载稳定 mapping。
5. **Settings > Models** 选择 ActorX、First Level Only、PNG，并保持目录层级。
6. 进入
   `End/Content/Character/Player/PC0002_00_Tifa_Standard/Model`，
   双击 `PC0002_00.uasset`。
7. 在 3D Viewer Outliner 右键模型，点击 **Save Model**。
8. Blender 3.6 使用 `io_scene_psk_psa 5.0.6` 导入生成的 `.pskx`；
   FF7RB 插件扫描结果不正确时手动指定该文件。

### 验证

- FModel 日志于 `2026-07-26 14:54:37` 确认成功保存：

  ```text
  D:\ff7rebirth_exports\fmodel_exports\End\Content\Character\Player\PC0002_00_Tifa_Standard\Model\PC0002_00.pskx
  ```

- 文件大小 `20,480,844` bytes，SHA256：
  `568B7280E0CB556BB7280CE18E67786257E19E0471E1221CF124C6D625DA1980`。
- PSKX chunk 边界完整，统计为 `188,921` 顶点、`226,086` 三角面、`12`
  材质、`536` 骨骼、`480,494` 权重记录和 `2` 组额外 UV。
- ActorX 导出过程不再出现 SharpGLTF `Invalid Tangent`；reader 的 tangent bytes
  日志仍存在，但没有阻止本次完整 PSKX 写出。

---

---

## 2026-07-25 — FF7 Rebirth Tools v0.1.0 / 脚本按游戏分目录

### 新增与调整

#### 1. 新增独立的 FFVII Rebirth 流程

- 新建 `scripts\final\prepare_fmodel.ps1`。
- 已按本机安装验证游戏资源位于 `End\Content\Paks`，包含成对的
  `.utoc/.ucas`，属于 Unreal IoStore，不能使用 ROE 的 AssetStudioModCLI。
- 脚本检查 archive 配对，建立
  `D:\ff7rebirth_exports\fmodel_exports/blender/xps`，并可启动用户已有的 FModel。
- 提取阶段不内置 AES key、mapping 或猜测的固定 UE 版本；这些内容与用户合法拥有的
  游戏构建相关。

#### 2. 新增 FF7 Rebirth Blender 插件

- 新建 `scripts\final\ff7rebirth_tools.py`，与 ROE 插件完全分离。
- Blender 侧边栏新增 **FF7RB** 页签，第一步就是选择 FModel 导出目录。
- 可递归扫描 `.glb/.gltf/.fbx/.pskx/.psk/.obj`，优先 glTF/FBX 与 LOD0。
- PSK 同时兼容新版 `psk.import_file` 和旧版 `import_scene.psk` 操作符。
- 根据材质名/贴图名匹配 Base Color、Normal、Roughness、ORM、Opacity；默认不覆盖
  已有 Base Color 连接。
- “替换上次导入”只处理本插件标记的上一个导入批次，不删除 ROE 或用户其他对象。

#### 3. ROE 脚本迁入专属目录并保留旧入口

- ROE 正式源码迁到 `scripts\riseoferos\`：
  `extract_character.ps1`、`convert_fbx.py`、`roe_xps_addon.py`、
  `blender_face_materials.py`。
- `scripts\extract_character.ps1` 保留为兼容转发入口，原命令继续可用。
- 文档链接已更新；现有 Blender 用户插件目录中的 ROE 插件不受仓库整理影响。

### 如何操作

#### FFVII Rebirth

```powershell
cd E:\code\othercode\ripper_tpose\scripts\final
.\prepare_fmodel.ps1
```

1. 在 FModel 的 Directory Selector 选择 FFVII Rebirth 游戏根目录。
2. 将 Model Export Directory 设为
   `D:\ff7rebirth_exports\fmodel_exports`，优先导出 glTF/LOD0/PNG。
3. Blender 3.6 安装 `scripts\final\ff7rebirth_tools.py`。
4. `N` → **FF7RB** → 选择 FModel 导出目录 → 扫描 → 导入。
5. PSK/PSKX 需要兼容 Blender 3.6 的 `io_scene_psk_psa 5.0.6`；glTF 不需要。

#### Rise of Eros

新路径：

```powershell
cd E:\code\othercode\ripper_tpose\scripts\riseoferos
.\extract_character.ps1 a08 -ExportTextures
```

原来的 `scripts\extract_character.ps1 ...` 仍可使用。

### 实现原理与兼容性

- 两套流程只共享文档入口，不共享引擎提取核心或 Blender Scene 属性。
- FFVII 插件只处理 FModel 的导出物，不直接访问 `.utoc/.ucas`。
- glTF/FBX 使用 Blender 内置导入器；PSK/PSKX 调用已安装的第三方导入器。
- 基础材质匹配使用规范化文件名词段、字符串相似度和贴图角色后缀评分；复杂 Unreal
  皮肤、眼球、头发 Shader 不会伪装成已经完整还原，仍需人工校正。
- ROE 的材质槽缓存、a07 腿部与 a08 眼睛修复代码没有改变，只调整了仓库路径。

### 验证

- 本机 FFVII Rebirth 安装目录检查到 `global.utoc/global.ucas` 及多组
  `pakchunk*.utoc/.ucas`。
- `prepare_fmodel.ps1` 通过 PowerShell 语法检查及隔离临时目录运行测试。
- `ff7rebirth_tools.py` 通过 Python 语法编译与 Blender 3.6 注册/注销测试。
- FF7RB 的贴图角色识别、LOD0 选择评分与 Principled Base Color 节点连接测试通过。
- 已安装到本机 Blender 3.6 用户插件目录并保存启用状态；当时 MCP 端口未监听，因此
  已打开的旧 Blender 窗口需要重启后显示 **FF7RB** 页签。
- ROE 正式脚本内容迁移后进行哈希/语法检查；旧 PowerShell 入口转发参数测试通过。

---

---

## 2026-07-25 — ROE XPS Tools v1.1.3

### 新增与修复

#### 1. 新增 Universal / ROE 双工作流

- “自动识别”根据对象名判断是否为 Rise of Eros 模型。
- “通用模型”保留任意 FBX/OBJ/glTF 的现有材质和关联骨架，可直接转 XPS。
- “ROE 增强”继续处理脸、眼睛、睫毛、眉毛、皮肤和多图集身体材质。
- 处理范围支持“最新导入”“所选网格”“所有可见”，并可采用其他插件导入的所选模型。
- 新增模型诊断、当前材质槽用途/贴图覆盖、头部选中面人工分类及高级眼睛/睫毛参数。

#### 2. 恢复原始材质分区，修复 a07 腿部贴图

- 导入时缓存原始材质槽名称和每个面的材质索引。
- 旧场景已经被压成单一材质槽时，可从“模型来源”指定的原始 FBX 临时恢复分区。
- a07 的身体恢复为四槽分区：
  `pc_a07_hd_body 2 / skin / body 1 / skin2`，分别使用 `body1/body2` Albedo。
- a07 应使用：
  `D:\roe_exports\a07\pc_a07_hd (1)\FBX_GameObjects\pc_a07_hd\pc_a07_hd.fbx`。
  无后缀的 `pc_a07_hd` 本身只有一个身体材质槽，不能用于恢复。

#### 3. 新增“修复眼睛”按钮，修复 a08 眼球误判

- a08 虽然存在 `Eyeball` 顶点组，但 864 个眼球面的 Eyeball 权重不足。
- 旧算法发现语义骨骼组后会关闭几何兜底，因而把眼球全部判成脸，表现为纯白或脸色眼球。
- v1.1.3 新增原始 `eye/eyes/iris` 材质名兜底，并在 ROE 面板增加独立
  **“修复眼睛”** 按钮。
- 按钮只重建眼球材质，并修正眼球槽及误入眼球槽的面；已有有效缓存时不会恢复或扰动
  整个头部材质分区。

#### 4. 提取脚本合并 Steam 安装资源与 LocalLow 缓存

- `extract_character.ps1` 新增 `-CacheRoot`。
- 同时扫描游戏安装目录和
  `%USERPROFILE%\AppData\LocalLow\Pinkcore\Rise of Eros\AssetBundles`。
- 同名 AssetBundle 优先选择更新时间较新的文件；时间相同时优先运行时缓存，并从安装目录
  补齐公共包。
- `-List` 同时识别 `chara_armor` 与 `chara_bare` 模型包，可列出新角色、活动角色和
  只有裸模的 NPC。

### 如何操作

#### 更新插件

1. Blender 3.6 → `Edit > Preferences > Add-ons > Install...`。
2. 选择 `scripts\riseoferos\roe_xps_addon.py` 并覆盖安装。
3. 重启 Blender；仅覆盖磁盘文件不会替换当前内存中的旧代码。

#### 新提取并导入角色

```powershell
.\extract_character.ps1 a08 -ExportTextures
```

1. 在 Blender 3D 视口按 `N`，打开 **ROE** 页签。
2. 工作流选“自动识别”或“ROE 增强”，处理范围选“最新导入”。
3. “模型来源”选择包含完整材质槽的 HD FBX。若有同名 `(1)` 目录，应检查并优先选择
   带完整材质槽和贴图引用的那一份。
4. “ROE 贴图目录”选择 `D:\roe_exports\<角色>\_textures\`。
5. 点击“导入 FBX”→“检查模型”→“检查并准备材质”。
6. 若眼球仍为纯白或脸色，点击 **“修复眼睛”**。
7. 设置 XPS 输出路径后导出。

#### 修复已有场景

1. 在“模型来源”重新指定该角色的原始 FBX，在“ROE 贴图目录”指定 `_textures`。
2. 点击“检查并准备材质”，恢复丢失的身体/头部原始分区。
3. 仅眼球不对时直接点击“修复眼睛”，无需重新导入整个角色。
4. 确认效果后另存 `.blend`；按钮修改的是当前场景内存，未保存不会持久化。

### 实现原理

#### 原始材质布局缓存与恢复

- 对象属性 `roe_source_materials` 保存 FBX 原始材质槽名。
- 面属性 `roe_source_material_index` 保存每个面的原始槽索引。
- `roe_source_fbx` 保存来源 FBX。
- 旧场景缺缓存时，插件临时导入来源 FBX，按对象规范名、顶点数、面数及逐面拓扑匹配，
  复制材质布局后立即删除临时对象。
- 多图集身体根据原始 `body/skin/body1/body2` 槽名寻找对应 Albedo，不再把所有面压到
  第一个贴图。

#### 眼部识别

head 网格先按顶点连通块拆解，再组合以下信号分类：

- `Eyeball / Eyebrow / Eyelid` 骨骼权重；
- 连通块面数、中心高度和尺寸；
- UV 是否位于 `[0,1]`、UV 跨度及是否收缩到小区域；
- 原始材质名中的 `eye/eyes/iris`、`eyebrow/lash`、`tear` 等语义。

a06 没有语义骨骼组时继续使用几何兜底；a07 优先使用有效骨骼权重；a08 在权重不足时
由“眼睛材质名 + 眼球几何”兜底，因此兼容旧角色且不会把整块脸材质误认成眼球。

#### 资源目录合并

提取脚本先建立两个 AssetBundle 根目录的统一清单，再按文件名分组。每组选出更新时间
最新的候选，时间相同时用来源优先级打破平局，最后复制到角色临时 staging 目录交给
AssetStudioModCLI。

### 验证

- a06：眼球 864 面；修复按钮前后脸、睫毛、眉毛、罩层分配不变。
- a07：眼球 864 面；身体四槽面数为 `10017 / 10319 / 22679 / 2948`。
- a08 与 `a08_outfit1`：眼球从脸槽恢复为 864 面，使用
  `pc_a_nk_eye_iris_rgbx_Albedo.png`。
- a08 原始 FBX 可不先准备材质，直接点击“修复眼睛”生成完整五槽头部材质。
- 通用模型材质保留、旧场景缓存恢复、损坏缓存恢复和手工头部区域覆盖测试通过。

