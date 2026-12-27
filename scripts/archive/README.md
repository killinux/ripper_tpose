# 导出归档：把 D 盘的导出搬到 `E:\game_export`

D 盘快满了（2026-09-26 只剩 91 GB），各游戏的导出一共约 470 GB（其中 153 GB 是 FF7 的 pak 硬链接，
不占额外空间）。这里的脚本把**已经做好的模型**按 `<游戏>\<角色>\<格式>\<造型>\` 复制到
`E:\game_export`，逐个校验、逐个在 Blender 里打开自检，然后列出 D 盘哪些目录已经可以整个删掉。
**删除由人手动做**，脚本只拷不删。

以后某个游戏又导出了新角色（新文件照旧先落在 D 盘各自的导出目录），再跑一次同样的命令：只会拷新的和
改过的文件，目录清单、可删除清单、画廊链接一起更新。

**2026-12-27 起归档实际在 `D:\game_export`，`E:\game_export` 是指向它的目录联接**，文档和脚本里的
`E:\game_export\...` 路径照常可用。那天按用户的要求把归档精简成「blend + pmx 成品 + 高清材质」，xps 等不再保留，
见下面「精简并搬到 D 盘」一节。

## 用法

```powershell
cd scripts\archive
python archive_exports.py --list                  # 已登记的游戏、D 盘来源、归档过没有
python archive_exports.py doa6 --dry-run          # 只看计划：哪些造型、归到哪个角色、拷 / 打包 / 移动多少
python archive_exports.py doa6                    # 拷贝 + 校验 + 自检 + 改画廊链接 + 刷新两份清单
python archive_exports.py all                     # 全部已登记的游戏
python archive_exports.py doa6 --only Ayane       # 只处理一个角色（或一个造型 id）
python archive_exports.py naraka --recheck        # E 盘上登记过的造型全部重新自检（包括 D 盘已经删掉的）
python archive_exports.py --report                # 不拷贝，只按 D 盘现状重算两份清单
python archive_exports.py --relink                # 只改画廊页里的 D 盘链接（画廊重新生成过以后用）
python tests\test_archive.py                      # 离线测试，最后一行 ARCHIVE_TEST=PASS
```

其它选项：`--dest`（默认 `E:\game_export`）、`--blender`（默认 3.6.15）、`--no-check`、`--workers`（拷贝线程，默认 4）、
`--lanes`（并行 Blender 进程，默认 6）。

`--report` **不要带游戏名**：`python archive_exports.py roe --report` 不是「只算清单」，而是把 roe 完整归档一遍再算清单，
D 盘上比 E 盘新的文件全部拷过去。2026-10-02 就这样把 h、i 套装在 D 盘上没检查过的游戏材质版盖掉了 E 盘上用户要留着的旧版，
旧版没有别的副本。只想重算清单就只写 `--report`；想看会拷什么，先 `--dry-run`。

`--only` 只拷造型本身，**不拷 `_meta` 下的东西**：画廊缩略图、manifest 都不动。画廊页的缩略图读的是
`E:\game_export\<游戏>\_meta\gallery\thumbs\`，所以重生成画廊后接着跑 `--only` 的话，页面上还是旧缩略图。
这时要么不带 `--only` 再跑一次，要么把改过的缩略图手动拷过去。2026-10-01 ROE 只归档 a/g/j 时就碰到过：
22 张服装缩略图是手动拷的。

## 归档后的结构

```
E:\game_export\
  README.md                  总目录：每个游戏有哪些角色、多少造型、哪些格式（自动生成）
  catalog.json               同样内容的 JSON
  D盘可删除清单.md            每次运行现算
  <游戏>\
    README.md                每个角色一张表：造型、说明、各格式的主文件链接、大小、预览；自检问题 / 源文件本来就缺的东西
    <角色>\<格式>\<造型>\     一个能单独打开的完整目录
    _meta\
      ledger.json            账本：每个 D 盘源文件的大小 / 修改时间 / md5 / 在 E 盘的位置
      models.json            每个造型的说明、主文件、预览、来源、自检结果（D 盘删了也还在）
      dirmap.json / moves.json   源目录 -> 归档位置（改画廊链接用）
      原来的清单、缩略图、日志、mod 原文件、对照图……
```

- **角色**：同一个角色的所有造型（服装、裸体基础、mod、变体）放在一起。怪物按种族、物品归到 `Items` / `武器` 这类组。
- **格式**：`blend` / `xps` / `pmx` / `fbx` / `glb` / `vam` / `duf` ……，每种格式各自一套完整目录，
  所以同一套贴图在 blend 和 xps 里各存一份——这是“每个目录都能单独拷走”的代价。
- **造型**：沿用导出时的 id（`PCF_003`、`pc_j01_prouniform`），说明文字在游戏的 `README.md` 里。

## 各游戏怎么归（`games.py`）

| 游戏 | E 盘目录 | 角色从哪来 | 特殊处理 |
|---|---|---|---|
| Vindictus | `Vindictus` | 清单 `body`（PCF → Fiona，PCM → Lethita），怪物按种族 | VaM 版 Fiona（`bring_to_vam.py`）放 `Fiona\vam\FionaDF` |
| The First Descendant | `TheFirstDescendant` | 清单 `char` | AES key 拷到 `E:\tools\firstdescendant\_keys`（不进归档目录） |
| Throne of Desire | `ThroneOfDesire` | h-编号 | 每个模型拆成 `blend`（贴图已打包）和 `fbx`（+ `textures\`） |
| DOA6 / DOA5LR | `DOA6` / `DOA5LR` | 清单 `char` 代码 → 本体名（mod 归到本体角色下） | `D:\doa_mods`、`D:\doa_mod_fbx` 的 mod 原文件进 `DOA6\_meta\mod_sources` |
| FF7 Remake | `FF7Remake` | 清单 `char` | `.blend` 贴图外链到 `player\GameContents` → **打包** |
| FF7 Rebirth | `FF7Rebirth` | 清单 `char`；Reika mod 单独一个角色 | pmx 目录里的 `_converted.blend` 用绝对路径 → 打包；`D:\ff7_mods` 的 mod 原文件和零散文件进 `_meta` |
| Stellar Blade | `StellarBlade` | Eve；Vindictus Fiona / Gantz Reika mod 各自一个角色 | 用 `packages\`（独立包），`blender\` 那份贴图外链、算重复；画廊里 `blender\*.blend` 指到包 |
| VaM | `VaM` | VaM 包名（作者.包.版本 的中间段） | 只拷 `blend\`，贴图缓存 `_textures\` 和 `.blend1` 不要；Fiona 18 的 `.duf` 放 `Fiona18\duf` |
| NARAKA | `NARAKA` | 服装家族 → 英雄中文名（`naraka_catalog.FAMILY_HERO`） | E 盘原来的 `outfits\<id>` **直接移动**；D 盘样本和 E 盘批量重复的不拷 |
| HoneySelect 2 | `HoneySelect2` | 角色卡里的名字（`scene.json` 的 `character`） | `parts\`（npz 中间数据）不拷 |
| Venus Vacation PRISM | `VenusVacationPRISM` | 目录名 | 每个角色的 `complete\` 交付包整个拿走（里面 .blend + .fbx + .glb） |
| Rise of Eros | `RiseOfEros` | 代号字母 → 名字（`character-roster.md`） | pmx 下的跳舞 / 布料 / 表情场景和视频放进对应造型的 `_scenes\` 并打包；官方裸体基础模型在 `nude_materials` |
| Hotel VIP | `HotelVIP` | —（2D 游戏，没有 3D 模型） | 2D 美术按类别放 `2D\png\<类别>` |
| ELDEN RING / SEKIRO | `EldenRing` / `Sekiro` | 名字里 `mod<编号>_` 后面那个词（`mod4684_Tifa_Gantz_黑_全覆盖` → Tifa） | 两个游戏共用 `fromsoft_collector`；`work\` 是中间文件，可重新生成 |
| 零散目录 | `_misc` | — | `D:\export` 的视频进 `_misc\_meta`；`D:\test`、`D:\tmp`、`D:\_claude_wip` 算可删 |

## 怎么保证“单独能打开”

复制只是第一步，拷完以后在 **E 盘这份** 上逐个自检：

| 格式 | 自检 |
|---|---|
| `.blend` | Blender 无头打开（`blend_selfcheck.py`），`bpy.utils.blend_paths(absolute=True, packed=False)` 列出全部外部文件（贴图、声音、链接库、缓存……），每个都必须存在而且在这个造型目录里面 |
| `.xps` / `.mesh` | 从二进制里找贴图名（7-bit 长度前缀的字符串），逐个在目录里找 |
| `.pmx` | 解析 PMX 头、跳过顶点和面，读贴图表，逐个找 |
| VaM | 预设 / 物品 JSON 里的 `Custom/...`（含 `SELF:/`）引用逐个找 |

缺的文件会换算回 D 盘再看一次（按账本找到引用它的文件在 D 盘的位置）：D 盘上也没有 = **源文件本来就缺**
（例如 ROE 早先清理掉的 `pc_<id>_hd (1)\` 法线贴图），只记为提醒；D 盘上有 = 归档漏拷了，记为问题。
没过的造型在游戏 `README.md` 里标 ⚠。

**打包（`package=True`）**：`.blend` 引用了造型目录外的文件时，不按字节拷，而是 `blend_package.py` 在
Blender 里打开源文件，把外部贴图 / 声音拷进造型目录（目录内的按原相对位置，目录外的进 `textures\`，重名且
内容不同就加 `_2`），改成绝对路径 `save_as` 到 E 盘，`make_paths_relative` 再存一次，重新打开核对。
`save_version = 0`，不留 `.blend1`。声音轨（VSE 里的 BGM）按新路径重建，见下面的坑。

**自动补救**：规则里没标 `package` 的 `.blend` 按字节拷过来以后，如果自检发现它还引用着造型目录外的文件，或者缺的
文件在 D 盘上其实有（例如 ROE 的 `pc_f10_hd.blend` 引用了原始解包目录 `pc_f10_hd (1)\` 里的法线贴图），就自动改用打包
重做这一个文件，再查一次。

## 校验和账本

- 每个文件边拷边算 md5，写进 `.part` 再改名，然后从 E 盘读回来再算一次，对不上就报错停下。
- 拷贝前后各取一次源文件的大小 / 修改时间，变了（别的窗口正在写）就不记账，报出来，下次再拷。
- 账本 `_meta\ledger.json` 记下源文件的大小、修改时间、md5 和去向。重跑时大小 / 修改时间都没变、E 盘副本还在的
  文件直接跳过；D 盘上重新导出过的文件（修改时间变了）会重新拷。E 盘上用户改过的文件不会被旧的 D 盘版本覆盖
  （只要 D 盘那份没变）。E 盘多出来的旧文件不会自动删，只增不减。
- 源在 E 盘的（NARAKA 的 `outfits\`）直接改名移动，记在 `_meta\moves.json`。

## D 盘可删除清单怎么算

每次运行都重新走一遍登记过的 D 盘来源目录，逐个文件判断：

1. 在（任何一个游戏的）账本里、大小和修改时间没变、E 盘副本还在 → 已归档；
2. 属于登记过的中间产物（`games.py` 的 `regenerable`，可以带通配符：原始解包、探测输出、`.blend1` 备份、
   已被更新版本取代的早期演示）→ 可以用仓库脚本重新生成；
3. 其它 → 还没归档。

一个目录里全是 1 或 2 才算“可以整个删除”，清单里只列最上层的那一级；不能整个删的目录会列出其中可以整个删的
子目录和还没归档的文件。另外：

- **能腾出**：16 MB 以上、硬链接数 > 1 的文件（和游戏安装目录共用数据，比如 `D:\ff7_mods\_stage` 里 153 GB 的
  pak）删了不腾空间，不计入。
- **最近还有写入**：目录里两小时内有文件被改过，清单上加粗提醒“可能有别的窗口在用”。
- 最后一节是还没登记的导出目录和大小。

中间产物删掉以后，想重新构建某个模型要先重新解包（需要游戏客户端，有的还要 AES key）。只是打开、使用已经
归档的模型不需要它们。

要我来删的时候用 `delete_archived.py`（2026-09-26 用它删了除 `D:\roe_exports` 外的 23 个目录，D 盘 97.7 → 311.9 GB）：

```powershell
python delete_archived.py                                   # 只列：能不能删、多大、能腾出、最近写入
python delete_archived.py --delete D:\hs2_exports           # 删指定的
python delete_archived.py --delete-all --keep D:\roe_exports
```

每个目录删之前的一刻再核对一遍（每个文件都已归档且没改过、或是登记过的中间产物），有 junction / 符号链接的不删
（递归删除不能顺着链接删到别处），最近 30 分钟（`--min-age`）内有写入的不删。

## 临时文件清点（多窗口）：`temp_survey.py` + `delete_paths.py`

`delete_archived.py` 只管 `games.py` 里登记过的 D 盘导出目录。用户问「还有哪些临时文件，多窗口的都检查下」时，
要看的地方还有这些：

| 位置 | 是什么 |
|---|---|
| `%TEMP%\claude\<项目哈希>\<会话 id>\scratchpad` | 各窗口现在的临时目录（2026-11-14 升级 Claude Code 后的路径） |
| `%TEMP%\claude\E--code-othercode-ripper-tpose\<会话 id>\scratchpad` 等 | 升级前的旧路径：会话还开着，也不再往里写 |
| `D:\<游戏>_exports`、`D:\<任务名>` | 各窗口的工作目录，没登记的也算 |
| `%TEMP%\*_autosave.blend`、`quit.blend` | Blender 的崩溃恢复文件。文件名里是进程号：那个 Blender 还开着、或者是当天的，就留着 |
| `%LOCALAPPDATA%\CrashDumps` | 崩溃转储 |
| `E:\game_export\<游戏>\_meta\backup_*`、`<游戏>\_work` | 修复前的备份、导出缓存 |

会话 id 是哪个窗口：看 `~\.claude\projects\<项目>\<会话 id>.jsonl` 里最后一个 `"agentName"`。
`temp_survey.py --claude-temp` 会自动标出来。

```powershell
python temp_survey.py --claude-temp                        # 每个窗口的临时目录：大小、最新写入、属于哪个窗口
python temp_survey.py D:\sbm D:\hs_gantz                   # 指定目录：大小、文件数、最新写入、硬链接、数据量、链接点
python temp_survey.py --children $env:TEMP --exclude claude
python temp_survey.py --find "backup|_work$|trial" --depth 4 E:\game_export   # 存档里的备份 / 缓存目录
python temp_survey.py --breakdown <目录>                   # 大目录里是什么：按子目录、按扩展名、渲染帧占多少
python delete_paths.py --dry-run D:\sbm                    # 先看会删什么
python delete_paths.py D:\sbm D:\hs_gantz                  # 整个删
python delete_paths.py --data-only --keep-ext .jpg,.mp4,.gif <旧临时目录>   # 只删数据：脚本、日志、json、jpg 对比图、mp4 留着
python delete_paths.py --frames-only <旧临时目录>         # 只删渲染帧（30 张图以上的文件夹里的非 jpg 图）、.blend1、.pyc
```

做法（用户定的规矩）：
1. 先清点，出一张表，分成「我的 / 缓存 / 别的窗口的 / 用户自己的 / 保留」。每行写全路径、大小、是什么、谁做的。
2. 用户勾了哪几行就只删哪几行。登记过的 D 盘导出目录用 `delete_archived.py --delete` 删。
3. 删完核对，报每个盘腾出多少；删到别的窗口的东西，要发消息告诉那个窗口。

`delete_paths.py` 的保护：
- 拒绝删盘符根目录、`E:\Downloads`、系统目录和 `~\.claude`。
- 目录里 30 分钟内（`--min-age`）有文件被写过就跳过：可能有别的窗口在用。
- junction 和符号链接：整个删时只删链接本身，部分删（`--data-only` / `--frames-only`）时不碰。
- 部分删的时候，原来就是空的文件夹不删。

注意：
- 硬链接的文件删了不腾空间。比如 `E:\marvelrivals_work` 的 81.6 GB 里，81.5 GB 是游戏文件的硬链接。
  `temp_survey.py` 的 linked 一栏单独列出这部分。
- 部分删完以后，别的窗口笔记里指向旧临时目录里 .pmx / .blend / .png 的路径就失效了。

2026-11-15 第一次用（用户：「D:\sdef_compare 删了吧，还有哪些临时文件也清理一下，多窗口的都检查下」）。
用户在表里勾了这些，删掉以后 C 盘多出 64.7 GB、D 盘 22.7 GB、E 盘 6.0 GB：
- D:\sdef_compare；
- D:\eldenring_exports、D:\sekiro_exports（用 `delete_archived.py --delete` 删）；
- D:\sbm、D:\hs_gantz、D:\stellarblade_npc；
- `E:\game_export\CCFF7R\_work\raw`；
- ROE 11-15 的修复前备份 `backup_替换前_20261115`；
- 六个窗口旧临时目录里的数据，一共 64.5 GB。

## 精简并搬到 D 盘（2026-12-27，`slim_move\`）

用户：「E:\game_export 下面导出的想做个清理，目前已经导出的完整的 blender和pmx ，按游戏目录，把有用的都移动到D:盘，
保留高清材质的，然后E盘的清理掉」「最终按游戏分类只留一份」。当时 E 盘只剩 59 GB，归档 462.8 GB（合集是硬链接，
实占 430.8 GB）。做完以后 `D:\game_export` 有 116,813 个文件，贴图去重后实占约 240 GB，E 盘腾出 431 GB。

| 保留 | 不留（已删，没有别的副本） |
|---|---|
| `<游戏>\<角色>\blend\<造型>`、`pmx\<造型>`（.pmx、贴图、检查图和视频） | `xps` 目录（61 GB） |
| 高清材质：ROE `_meta\_hq_materials`、剑星 `_meta\hq_materials`、`_raymmd` | pmx 目录里的 `*_converted.blend`，`_scenes` / `_check` 下的测试 .blend（22 GB） |
| 有 `_HQ.blend` 的造型只留 `_HQ.blend`；美服洛英有 `_HD` 目录的造型只留 `_HD` | 对应的普通版（5 GB）。例外写在 `keep_exceptions.txt`：mishi / 对战游戏的工具当输入用的 6 个剑星普通版 .blend 等 |
| `_混搭`、`_18系列_ウィンク修正`、`_表情移植`、`_抽奖模型`、试验 / 演示目录、`backup_*`、动作 / vam / 2D 图 | `_meta\mod_sources`（21 GB）、`_work` 缓存（10 GB）、ThroneOfDesire 的 `fbx`（3 GB） |
| 合集（`_GANTZ合集`、`_毒液合集`、ROE `_合集`）：硬链接照旧，合集自己的文件照搬 | 合集里指向上面这些的链接 |

只有 fbx 一种格式的造型（ROE `Enemy\en_flesh_horror_001`）留着。普通版造型的检查图（`preview*.png`）放到了它的
`_HD` 目录里。

```powershell
cd scripts\archive\slim_move
python walk_index.py --db index.sqlite --link-min 0 E:\game_export   # 文件索引：大小、时间、硬链接
python classify.py --by-game                                         # 每一类多大；分类规则就在 classify.py 里
python migrate.py options --keep T-trial,B-backup --drop S-plain,S-converted,S-scenes,M-mods
python migrate.py plan                                               # 每个游戏搬多少、不搬多少
python migrate.py copy                                               # 边拷边算 md5、回读核对；原来的硬链接在目标盘照做
python migrate.py verify --rehash                                    # 从目标盘把全部文件重读一遍
python migrate.py selfcheck                                          # Blender 打开每个 .blend，查每个 .pmx 的贴图
python migrate.py swap --root E:\game_export_old_20261227            # 旧目录改名 + 原位置建联接，路径几乎不中断
python migrate.py delete --root E:\game_export_old_20261227 --approve <类别,...> [--apply]
python migrate.py dedupe [--apply]                                   # textures 目录里内容相同的贴图 → 硬链接
python relink_hq.py --apply                                          # 画廊里指向普通版的链接 → 高清版
python link_check.py --after                                         # 画廊 / 教程页现在的失效链接
python d_leftovers.py --apply                                        # 删 D 盘工作目录前，把日志和清单存进归档的 _meta
```

`copy` / `delete` / `dedupe` / `relink_hq` 不带 `--apply` 都只是预览。`delete` 只删两种文件：清单里已经在目标盘、
大小一致、拷完以后源文件没再改过的，和 `--approve` 点名的类别；别的原样留下并列出来。
记录在 `D:\game_export\_meta\migrate_20261227\`：`manifest.sqlite`（每个文件的 md5 和怎么来的）、
`index_before_swap.sqlite`（删之前 E 盘的完整文件表）、`selfcheck_*.json`、`tools\`（当时用的脚本）。

留意：

- **贴图是硬链接**。各造型 `textures\` 里内容相同的贴图（34,889 个文件，70 GB）共用一份数据。要改贴图就写到新文件
  再替换（`os.replace`），不要原地打开改写，否则共用它的造型会一起变。`_meta\_hq_materials`、`backup_*`、预览图
  没有合并。
- 爆衣插件、胸部六种对比这些演示场景的 BGM 用相对路径指到 `E:\Downloads\mmd\...`：从 `E:\game_export\...` 打开
  正常，直接从 `D:\game_export\...` 打开会找不到声音。北方遗迹场景等用的是 `E:\game_export\...` 绝对路径，靠联接。
- 画廊页里的 XPS 按钮（约 1,640 个链接）点不开了。`archive_exports.py` 的规则没改：以后归档新导出时仍会拷 xps
  和 `_converted.blend`。
- `delete_archived.py` 判断「已归档」要看归档里的副本还在不在，所以 D 盘工作目录里的 xps、普通版会显示成没归档。
- 同一天按用户的话删了 D 盘的 `stellarblade_exports`、`roe_exports`、`hs2_exports`、`venom_mods`（日志、清单和
  `roe_exports` 里没归档过的 0.3 GB 在各游戏的 `_meta\<目录名>_leftovers_20261227\`）、`ninjar`、`vindictus`
  （洛英美服客户端）。

## 画廊链接

各游戏的画廊页（`scripts\<游戏>\html\index.html`）里的图片和链接是 `file:///D:/...` 绝对路径。归档后
`--relink`（归档时自动做）按账本 / `dirmap.json` / `moves.json` 把能对上的改成 E 盘位置：URL 形式、反斜杠形式、
小写的搜索文本都改，`<pre>` / `<code>` 里的命令示例不动，换行符保持原样。画廊用各自的 `make_gallery.py` 重新
生成后又会指回 D 盘，再跑一次 `python archive_exports.py --relink` 即可。

归档过来的列表页（NARAKA / HS2 的 `_list\index.html`，用相对链接）按页面原来的位置解析每个相对链接，改成从新位置
出发的相对路径。

## 跨游戏的主题合集（`make_collection.py`）

```powershell
python make_collection.py collections\gantz.json        # → E:\game_export\_GANTZ合集\
python make_collection.py collections\venom.json        # → E:\game_export\_毒液合集\（2026-11-21，13 个来源 26 个模型）
```

把好几个游戏里同一个主题的成品放到一个目录下，再配一个注明出处的画廊。清单是 JSON（`collections\gantz.json`）：输出目录、归档根目录，
然后每个来源一节：游戏、标题、作者、链接、日期、下载了哪些文件、怎么转的、缺什么，以及哪些归档目录属于它（`glob`，相对 `E:\game_export`，
形如 `<游戏>/<角色>/<格式>/<造型>`；格局不同的目录写 `fmt`）。脚本：

- 把这些目录里的每个文件**硬链接**到 `<输出>\<来源目录>\<格式>\<造型>\`：和归档在同一个盘，不另占空间；在合集里改文件就是改归档里那一份。
  重新跑会换成新的链接；每个造型目录是归档目录的镜像，归档里已经没有的文件（重新导出后不再生成的旧贴图）在合集里也删掉，
  输出里 `pruned` 是删了几个（2026-11-21 加的：She-Venom 重导后，合集里还留着替身版的贴图）。清单里不再有的来源目录不动（会列出来）。
- 每个造型一张缩略图（`_thumbs\`，从预览图来，或者用 `thumb_from` 指定）；来源的宣传图（mod 页面的图）放 `_thumbs\source\`。
  预览图是正面 / 侧面 / 背面拼成一长条的（ELDEN RING / 只狼的 .blend 预览，2700×1200），在那一项写 `"thumb_panels": 3`，
  缩略图只取最左边的正面；不写的话整条缩进竖卡片，人很小。
  预览图下面还有一排特写的（`scripts/marvelrivals`、`re_engine`、`marvelheroes` 的预览：上排 4 个全身、下排 4 个头部特写，
  2640×1560），再写 `"thumb_top": 0.577`，只留上排（900 / 1560）。
- 目录里的检查视频（`*.mp4`，比如 `pmx\<造型>\_check\dance.mp4`）在卡片上加一个「▶ 舞蹈」链接。
- 写 `index.html`（本地画廊，只引用本地文件）和 `说明.md`。

归档目录下划线开头的文件夹不进总表，`_GANTZ合集` 不会被当成游戏。

## 加一个游戏

在 `games.py` 里写一个 `Game(...)` 并加进 `GAMES`：

- `sources`：要报告能不能删的 D 盘目录；
- `regenerable`：其中可以重新生成的中间产物（列表或返回列表的函数），每项带一句为什么，路径可以带 `*`；
- `collect()`：返回 `(products, metas)`。`Product(角色, 格式, 造型, 源目录, main=主文件, preview=预览图, desc=说明)`
  默认拷整个源目录；`include=[(源相对路径, 目标相对路径)]` 只挑几项并改名（可以用 `..\` 取上一级的文件）；
  `exclude` 按通配符排除；`package=True` 打包外链贴图；`move=True` 同盘移动。`Meta(源, 名字, dest=别处)` 放进 `_meta\`；
- `galleries`：要改链接的画廊页；`list_pages`：归档过来的相对链接列表页；`aliases(game_dir)`：额外的 旧路径 → 新路径；
- `character_names`：角色的中文说明；`notes`：写进可删除清单的备注。

先 `--dry-run` 看分组对不对，再正式跑。

## 踩过的坑

- **`bpy.utils.blend_paths(packed=...)` 的文档是反的**：Blender 3.6 实测 `packed=False` 才跳过已打包的数据
  （一个 30 张贴图全打包的 .blend：`packed=False` 返回 0 条，`packed=True` 返回 30 条）。第一版用反了，把打包贴图的
  原路径当成外部文件，报了一堆假缺失。
- **声音轨自己还记着一份路径**：VSE 的声音轨除了引用 `Sound` 数据块，内部还存着添加时的目录 + 文件名；
  `blend_paths()` 报的是它，播放用的是数据块。只改数据块的 `filepath`，自检仍会报“引用了目录外的文件”
  （ROE 跳舞场景的 `E:\Downloads\mmd\...\BGM.wav`）。Python 改不到那份路径，只能按新路径 `sequences.new_sound()`
  重建声音轨（名字、通道、起止帧、音量照搬）。
- **目录名里的 `[` `]`**：VaM 的 `BooMoon.[Looks]_Miya` 被 `glob` 当成字符集，两个外观漏掉；`glob.escape` 目录部分。
- **Blender 存两次会留 `.blend1`**：打包时先 `save_as` 再 `make_paths_relative` 后 `save`，要先把
  `preferences.filepaths.save_version` 设成 0。
- **硬链接**：`D:\ff7_mods\_stage` 是 FF7 Rebirth 游戏 pak 的硬链接（`fsutil hardlink list` 可查），目录大小 153 GB，
  删了一个字节都不腾。
- **别在导出还在跑的时候归档那个游戏**：拷贝前后比对大小 / 修改时间能挡住正在写的文件，但它会一直显示“还没归档”，
  等那边做完再跑一次。
- `E:\game_export\NARAKA\outfits\` 被移走以后，NARAKA 的 `batch_export.py`（按 `outfits\<id>` 是否存在跳过）再跑会重导
  全部；新导出的仍落在 `outfits\`，再跑一次归档就会移到英雄目录下。
