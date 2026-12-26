# Rise of Eros 脚本说明

Rise of Eros 角色提取、材质整理与格式转换脚本。整体链路：

```
游戏 AssetBundle
   │  ① extract_character.ps1      （游戏机 PowerShell，调 AssetStudioModCLI）
   │      ├─ convert_fbx.py        （加 -Format 时被它自动调用，白模转换）
   │      └─ export_nude_models.ps1（nude:<id> 时被它自动委派，带材质批量导出）
   ▼
FBX + 贴图 PNG  （D:\roe_exports\<角色>\）
   │
   ├─ ② roe_xps_addon.py           （Blender 插件：导入 → 挂材质 → 导出 XPS）
   │     ▼
   │  .mesh + 贴图  （XNALara / XPS 直接打开）
   │
   └─ ③ export_character_models.ps1（无头批量：挂材质 → 打包贴图 → 渲预览）
         ▼
      .blend + 预览 PNG  （D:\roe_exports\<角色>\blend\）
```

> 提取内核是 **AssetStudio**（命令行版 AssetStudioModCLI，aelurum 维护分支）。
> **不是 AssetRipper**——那个只当过备选、没用上（名字相近，别记混）。背景见
> [rise-of-eros-extraction.md](../../docs/rise-of-eros-extraction.md) §2。

| 脚本 | 在哪运行 | 作用 | 详细文档 |
|---|---|---|---|
| `extract_character.ps1` | 游戏机 PowerShell | 从 AssetBundle 提取带骨架 FBX（+贴图/格式转换/裸模入口） | [usage.md](../../docs/usage.md) |
| `export_nude_models.ps1` | 游戏机 PowerShell | A–M 基础裸模批量生成带材质 Blend/FBX/XPS/PMX/GLB | 本页 §4 |
| `export_nude_model_blender.py` | 被上一脚本调用（Blender 无头） | 裸模身体/脸六槽分区、材质校验、贴图打包 | 内部 worker |
| `export_character_models.ps1` | 游戏机 PowerShell | **穿衣**角色批量生成带材质 .blend + 预览图 | 本页 §5 |
| `export_character_model_blender.py` | 被上一脚本调用（Blender 无头） | 穿衣角色材质重建、贴图打包、三视图预览合成 | 内部 worker |
| `html/make_gallery.py` | 任意 Python 3 | 按 manifest 生成可浏览的模型总览网页 | 本页 §5 |
| `prune_exports.py` | 任意 Python 3 | 清理导出目录里的重复贴图副本与 Blender 备份 | 本页 §5 |
| `pmx_copy_face_morphs.py` | 任意 Python 3（numpy + mmd_tools 的 pmx 模块） | 给没有脸部骨骼的 PMX 从同家族的 PMX 搬表情（Inase 泳装、a03–a06） | 本页 §5「节日服装」 |
| `pmx_body_follows_cups.py` | 任意 Python 3（numpy + mmd_tools 的 pmx 模块） | 补全的带衣服版：衣服下那份身体的胸在晃动骨上的权重跟罩杯一样，胸一晃不穿出来 | [roe-complete-nude.md](../../docs/roe-complete-nude.md) 第 19 节 |
| `pmx_breast_anchor_swing.py` | 任意 Python 3（numpy + mmd_tools 的 pmx 模块） | 只有一根骨、上面已有静止刚体的胸（c06 右胸）：把那个刚体改成会晃的球 | [roe-complete-nude.md](../../docs/roe-complete-nude.md) 第 19 节 |
| `roe_xps_addon.py` | Blender 3.6 插件 | HD 角色一步步转带材质的 XPS（**主推**） | [xps-addon.md](../../docs/xps-addon.md) |
| `../blender_addons/roe_pmx_tools` | Blender 3.6 插件 | 在 Blender 里手动四步转 PMX（与批处理同一套函数） | [roe-pmx-manual-guide.md](../../docs/roe-pmx-manual-guide.md) |
| `blender_face_materials.py` | Blender 脚本 | 挂材质（插件第 2 步的独立脚本版） | [face-eye-materials.md](../../docs/face-eye-materials.md) |
| `convert_fbx.py` | 被 ps1 调用（Blender 无头） | FBX → XPS/PMX/GLB **白模**转换 | 本页 §8 |
| `suit_parts.py` | 任意 Python 3（需 UnityPy） | 列出一套 suit（服装变体）由哪些部件网格组成 | [roe-suit-assembly.md](../../docs/roe-suit-assembly.md) |
| `assemble_suit_blender.py` | Blender 无头 | 把裸模 + 头发 + suit 部件拼成一个带材质、绑到底模骨架的 .blend | [roe-suit-assembly.md](../../docs/roe-suit-assembly.md) |
| `suit_bundle.py` | 任意 Python 3（需 UnityPy） | 直接从 bundle 读一套 suit：部件网格 / 蒙皮 / 放置 / 材质贴图 → `_suits\<id>\<suit>\`，并算「穿好」状态 | [roe-suit-assembly.md](../../docs/roe-suit-assembly.md) |
| `export_suits.py` | 任意 Python 3（需 UnityPy，调 Blender） | 批量把全部 suit 拼成 `.blend`（`--list` / `--only` / `--exclude` / `--force` / `--lanes`），清单 + 预览拼图 | [roe-suit-assembly.md](../../docs/roe-suit-assembly.md) |
| `suit_overrides.json` | 数据 | 「穿好」规则的人工覆盖表（按 `<id>:<suit>` include / exclude 部件；`"from"` 定义变体套装，如 `e01:latex_v2`） | [roe-suit-assembly.md](../../docs/roe-suit-assembly.md) |
| `export_new.py` | 任意 Python 3（调 PowerShell / Blender） | 游戏更新后：`--list` 看新出的模型 / 套装，按编号或名字一条命令导出高清 .blend / PMX / XPS（+ `_nude` / `_full`）并归档、加画廊卡片 | 本页 §2 |

产物用的是 `a01`/`g11` 这类代号——字母是角色、数字是服装变体，
字母与角色名的对照见 [character-roster.md](character-roster.md)。

功能新增、操作变化和实现原理统一追加到 [更新日志](../../docs/CHANGELOG.md)。

---

## 1. 环境准备（一次性）

依赖工具的路径写死为脚本参数默认值，环境不同用参数覆盖：

| 依赖 | 默认路径 | 覆盖参数 | 用途 |
|---|---|---|---|
| 游戏本体 | `D:\Program Files (x86)\Steam\steamapps\common\Rise of Eros` | `-GameRoot` | AssetBundle 来源 |
| 运行时资源缓存 | `%USERPROFILE%\AppData\LocalLow\Pinkcore\Rise of Eros\AssetBundles` | `-CacheRoot` | 运行时下载的新角色 |
| AssetStudioModCLI | `E:\tools\AssetStudioModCLI_net472\AssetStudioModCLI_net472_win32_64\AssetStudioModCLI.exe` | `-CliExe` | FBX/贴图提取 |
| Blender 3.6 | `D:\Program Files\blender-3.6.15-windows-x64\blender.exe` | `-BlenderExe` | 格式转换、裸模导出、插件宿主 |
| Noesis | `E:\tools\noesisv\Noesis.exe` | `-NoesisExe` | 可选，XPS 快速通道 |
| 输出根目录 | `D:\roe_exports` | `-OutputRoot` / `-SourceRoot` | 所有提取产物 |

Blender 侧插件（装进 **被调用的那个** Blender 3.6）：

| 插件 | 需要它的功能 |
|---|---|
| **roe_xps_addon.py**（本仓库） | HD 角色带材质 XPS（§6）；裸模 worker 也复用它的算子 |
| **XNALaraMesh**（或 b2xps） | 一切 XPS 导出；addons 目录名 `XNALaraMesh` / `XNALaraMesh-master` 均可识别 |
| **mmd_tools** | 仅 PMX 导出 |

`roe_xps_addon.py` 安装：`Edit > Preferences > Add-ons > Install...` 选本文件并勾选启用
（实际复制到 `%APPDATA%\Blender Foundation\Blender\3.6\scripts\addons\`）。

> **⚠️ 更新插件后必须重启 Blender**——Install 覆盖的只是磁盘文件，内存里跑的还是
> 旧代码。旧版遗留的残缺 'XPS Shader' 节点组会让导入 .mesh 报 `KeyError: 'Alpha'`
> （新版会自愈，但前提是新代码真的加载了）。

> **⚠️ 脚本放置：所有 .ps1 与它们的 worker 必须在同一目录。** 每个 ps1 都按
> **自身所在目录**找同伴：`extract_character.ps1` 要 `convert_fbx.py`、
> `export_nude_models.ps1`、`export_nude_model_blender.py`、`roe_xps_addon.py`；
> `export_character_models.ps1` 要 `export_character_model_blender.py` 和
> `roe_xps_addon.py`。拆开搬运会报 `... not found`（目录整体放哪都行，文件要成组搬）。

---

## 2. 快速开始

### 游戏更新后：看有什么新的，按名字一条命令导出高清版（`export_new.py`，2026-11-14）

```powershell
cd E:\code\othercode\ripper_tpose\scripts\riseoferos
python export_new.py --list                  # 游戏里有、E 盘还没有的：模型（含觉醒配色 outfit）、套装
python export_new.py i05                     # 按编号：i05 和它的 outfit（i05_outfit1）一起
python export_new.py "Sera 5" "Alana 13"     # 按名字 + 编号（Alana = 游戏里 f 家族的名字，我们的文件夹叫 Rana）
python export_new.py f01:oni e01:latex_v2    # 套装
python export_new.py i05 --detach            # 放到单独的进程里跑（打印日志路径），关掉终端也不停
```

一个模型依次做：
1. 提取（安装目录 + 运行时缓存，更新的新文件常常只在缓存里）；
2. 导出高清 `.blend` / PMX / XPS；
3. PMX 补表情（头没有表情骨骼时从家族的 `pc_<字母>01_hd.pmx` 复制）和胸部物理（+ `_bustB.pmx`）；
4. 准备家族裸模；
5. `_nude` / `_full`（§8.6，身形和家族裸模不一样时自动跟随模型自己的皮肤）；
6. 它们的表情、胸部，以及带衣服版的身体跟着罩杯动；
7. 只把这几个模型复制到 E 盘、加画廊卡片、检查画廊每个链接。

套装：没提取过底模先提取，然后 `export_hq.py <编号>:<套装>`，最后归档。
- 2026-12-12 实测（12-11 更新的 5 个一次跑完，33 分钟）：一个模型 5–6 分钟；套装 1–2 分钟，第一次还要提取底模
  （a01 9 分钟、m01 6 分钟）。身形跟随（§8.6）每个版本再加约 4 分钟。
- 游戏更新带来新套装时，角色的游戏材质缓存（`<id>.json`）会自动重读一次，不用手动删（2026-12-12，
  [roe-hq-materials.md](../../docs/roe-hq-materials.md) 第 5 节末尾）。
- 日志和结果在 `D:\roe_exports\_new_runs\<名字>\`。
- 中途停了用 `--from <步骤>` 接着做，步骤：extract、export、post、nude、complete、variants、archive。

| 选项 | 作用 |
|---|---|
| `--no-nude` | 不做 `_nude` / `_full` |
| `--no-archive` | 都留在 D 盘，不进 E 盘和画廊 |
| `--dry-run` | 只打印要跑的命令 |

- 家族裸模（`pc_<字母>01_nk_bs`）只在 `D:\roe_exports\nude_materials` 里用（没有就从 E 盘复制一份，再按游戏材质重建），
  **不会复制回 E 盘**：h / i 家族在 E 盘上保持非高清（2026-10-02 的约定）。
- 画廊只更新这次的卡片（`make_gallery.py --only`）。全量重建会把 D 盘上的裸模也做成卡片，而它们不进 E 盘。
- 套装的变体（同一套衣服换了零件）写在 `suit_overrides.json` 的 `"from"` 里：`e01:latex_v2` 是 latex 套装把粉色
  紧身衣换成 11-13 更新的 v2（黑色网格纹）；`a01:2026xmas_open` 是伊娜丝·圣夜赠礼换上「胸罩(开)」（卡池 A040 的样子，
  `include` 加回规则去掉的 `XmasBraOpen`、`exclude` 去掉闭合的 `XmasBra`）。规则当成替代态去掉的部件，如果游戏道具表里
  有自己的名字，就是能穿出来的外观，可以这样做成变体（[roe-suit-assembly.md](../../docs/roe-suit-assembly.md) 2026-12-26 一节）。

### 单独的步骤

```powershell
cd E:\code\othercode\ripper_tpose\scripts\riseoferos

# 列出全部可提取角色 ID + 17 套材质化裸模
.\extract_character.ps1 -List

# 场景 A：提取一个 HD 角色（FBX + 贴图，之后进 Blender 挂材质）
.\extract_character.ps1 g11 -ExportTextures

# 场景 B：导出一套带材质的基础裸模（缺源时自动先补常规提取）
.\extract_character.ps1 nude:b01 -Format blend,fbx,xps,glb

# 场景 C：HD 角色快速转白模 XPS（无材质，一般不如走插件）
.\extract_character.ps1 g11 -Format xps

# 场景 D：把已提取的穿衣角色批量做成带材质 .blend + 预览图（无头，不用开 Blender）
.\export_character_models.ps1 -Only g11
```

- 场景 A 之后 → 打开 Blender，按 §6 的插件三步得到带材质 XPS。
- 场景 B 产物在 `D:\roe_exports\nude_materials\`，`.blend` 内嵌贴图开箱即用。
- 场景 C 产物是**白模**；要材质必须走 §6 或场景 D。
- 场景 D 产物在 `D:\roe_exports\g11\blend\`，`.blend` 旁边就是预览图；不加
  `-Only` 就是全量批处理（见 §5）。

---

## 3. extract_character.ps1 —— 提取角色

在**游戏所在机器**上用 PowerShell 运行。

### 参数

| 参数 | 说明 |
|---|---|
| `<ids>`（位置参数） | 角色 ID，逗号分隔（`a01,b02`）；`nude:<id>` 走裸模流程 |
| `-Format` | 普通角色：`xps,pmx,glb`（FBX 之外追加转换）；裸模：`blend,fbx,xps,pmx,glb`，缺省 `blend` |
| `-ExportTextures` | 同时导出全部贴图 PNG 到 `_textures\`（**推荐**，后面挂材质要用） |
| `-IncludeShare` | 加载 `*share*` 公共包（慢，个别角色缺件时用） |
| `-List` | 列出全部角色 ID 与 17 套 `nude:<id>` |
| `-KeepStage` | 保留中间 stage 目录（排查用） |
| `-Force` | **仅作用于 `nude:<id>`**：覆盖已有裸模产物；普通提取本来就总是重跑并覆盖 |
| 路径参数 | 见 §1 依赖表 |

常用命令：

```powershell
.\extract_character.ps1 -List                    # 列出全部可提取角色 ID
.\extract_character.ps1 g11 -ExportTextures     # FBX + 全部贴图
.\extract_character.ps1 nude:b01 -Format xps,fbx # 导出材质化 B01 裸模
```

脚本会合并游戏安装目录与运行时下载缓存；同名 AssetBundle 优先使用更新时间更晚的
版本，同时从安装目录补齐公共包。`-List` 同时识别 armor 和 bare 模型，因此新角色、
活动角色和只有裸模的 NPC 不需要等待 Steam 安装目录更新。

`nude:<id>` 会委派给 `export_nude_models.ps1`（§4），并在 `D:\roe_exports\<id>\`
缺少 FBX 或 Albedo 贴图时**自动先补一次带 `-ExportTextures` 的常规提取**——新机器上
直接 `nude:b01` 即可，无需手动预热。

### 提取结果中的关键目录（以 a07 为例）

`D:\roe_exports\a07\` 里用于 Blender 挂材质的关键内容是：

- **模型来源**：`pc_a07_hd (1)\FBX_GameObjects\pc_a07_hd\pc_a07_hd.fbx`
- **ROE 贴图目录**：`D:\roe_exports\a07\_textures\`

`(1)` 不是模型版本号，而是 AssetStudio 遇到同名 Unity 根对象时自动添加的防覆盖
后缀。当前 a07 的无后缀 `pc_a07_hd` 只有一个身体材质槽，会导致双腿和服装错误地
共用 `body1`；`pc_a07_hd (1)` 才保存了正确的四槽 `body1/body2` 面分区。因此在
ROE 面板中不要只凭目录名选择第一份 FBX，应优先选择这份带 `(1)` 且包含完整材质
分区的 FBX，并把 `_textures` 指定为贴图目录。

> **⚠️ 重跑会清空输出目录：** 再次提取同一角色时，`D:\roe_exports\<角色>\`
> **整个目录**（含 `_textures\`）先删后建。自己的产物——XPS 导出、烘焙贴图、
> 改过的文件——**不要放在这个目录里**，放到外面（如 `D:\roe_exports\xps_export\`）。
> 踩过的坑：导出的 .mesh 旁边的贴图被重提取连带清空，导回全黑。

### 旧导出出现白脸

如果身体已有贴图，但脸或头发仍为白色，先检查 `_textures` 是否包含当前体型的
公共头部贴图。例如 g03 至少需要：

```text
pc_g_nk_face_rgbx_Albedo.png
pc_g_nk_eye_iris_rgbx_Albedo.png
pc_g_nk_eyebrow_rgbx_Albedo.png
pc_g_nk_hair_rgbx_Albedo.png
```

缺少这些文件通常表示角色目录由旧版流程或不完整的 AssetBundle 集合导出。当前
脚本会自动合并 `pc_g_common` 公共包，备份自己的产物后重新运行
`.\extract_character.ps1 g03 -ExportTextures`，再在 Blender 中重新点击
“检查并准备材质”即可。不要通过修改 UV、权重或把身体贴图强行挂到脸上来处理；
那些数据并没有损坏。

---

## 4. export_nude_models.ps1 —— 批量导出带材质裸模

游戏的角色编号按字母共享基础裸体：`a02/a03/...` 使用 `a01` 基础体，B–M 同理。
本脚本一次处理 17 套：

- `a00`（独立通用体，两网格/两材质）；
- `a01` 至 `m01` 的 13 套字母基础体；
- `e01_fm`、`f01_fm`、`g01_fm` 三套额外变体。

```powershell
cd E:\code\othercode\ripper_tpose\scripts\riseoferos
.\export_nude_models.ps1                 # 全部 17 套，默认输出内嵌贴图的 .blend
```

本脚本读取 `-SourceRoot`（默认 `D:\roe_exports`）里各角色的常规提取产物。经
`extract_character.ps1 nude:<id>` 入口调用时，缺失的角色会自动先补一次带
`-ExportTextures` 的常规提取；**直接运行本脚本时请先自行提取对应角色**。

### 参数

| 参数 | 说明 |
|---|---|
| `-Only` | 只处理指定基础体（`a01,b01` 或 `nude:b01` 写法均可） |
| `-Format` | `blend,fbx,xps,pmx,glb` 任意组合，缺省 `blend` |
| `-ValidateOnly` | 只导入 + 校验材质，不写任何产物 |
| `-Force` | 覆盖已有产物（缺省时全部产物已存在的模型会 SKIP） |
| `-List` | 列出 17 套可选裸模 |
| `-IncludeA00` / `-IncludeFm` | 布尔，缺省 `$true`；排除 a00 或 fm 变体 |
| `-KeepTemp` | 保留贴图临时归集目录 |
| `-OutputDir` | 输出目录，缺省 `D:\roe_exports\nude_materials` |
| 其余路径参数 | 见 §1 依赖表 |

常用检查：

```powershell
.\export_nude_models.ps1 -ValidateOnly                            # 只验证
.\export_nude_models.ps1 -Only a01,b01,l01                        # 只处理指定基础体
.\export_nude_models.ps1 -List                                    # 查看 17 套清单
.\export_nude_models.ps1 -Only b01 -Format blend,fbx,xps,pmx,glb -Force  # B01 全格式
```

### 产物与 manifest

输出的每个 `.blend` 都把用到的图片打包进文件，不依赖原 `_textures` 路径；FBX、XPS、
PMX、GLB 分别进入同名子目录。便携格式会先把 Blender 程序化眼球烘成眼白+虹膜贴图；
XPS/PMX 同目录保留所需 PNG，FBX 与 GLB 内嵌纹理。同目录另有
`nude_models_manifest.json`，记录源 FBX、各格式路径、材质数、贴图名、身体/脸分区、
便携眼球烘焙状态和失败原因（含 traceback）。`-ValidateOnly` 的结果单独写入快照
`nude_models_manifest.validate.json`，不会触碰正式 manifest 里已记录的导出路径。
`-Only` 补导单个模型/格式时按 17 套规范顺序**合并**进已有 manifest，不会把完整清单
覆盖成一条。

### 六槽分区原理与限制

裸模与 HD 服装不同：头、身体、眼睛和口腔部件在同一个 `*_nk_body` 网格中。普通 ROE
材质操作会把未识别区域都当作 face；批处理 worker 因此额外建立六槽分区：
`body / face / eye / lash / brow / overlay`，并在对象上写 `roe_nude_slots` 标记供 XPS
导出识别（XPS 内部分件为 `5_body / 5_face / 5_eye / 7_lash / 7_brow`，overlay 不导出）。
身体、脸和眼球必须同时有非零面数，否则该模型判定失败。B01 的眼球约为 80% `Eyeball`、
20% `Head` 权重；脚本会同时检查球体拓扑和完整 0–1 虹膜 UV，不会再因旧版 90% 权重
门槛把眼球误分到脸。贴图归集只接受同字母体型；缺少公共脸部贴图时从
`chara_tex_bare_pc_<字母>_common*` 临时解码，不会错误回退到其他角色的脸。

材质范围是当前仓库已验证的 Blender 近似：身体与脸 Albedo、皮肤饱和度、程序化眼球、
睫毛/眉毛透明和头发 Alpha。Unity 原生 Toon/NPR Shader、MGAC 全通道和法线表现没有
1:1 复刻；因此这里的“带材质”不等于游戏渲染器逐像素一致。

---

## 5. export_character_models.ps1 —— 批量导出穿衣角色 blend + 预览图

§4 只处理 17 套**裸模基础体**。本脚本是它的**穿衣角色**对应物：把
`extract_character.ps1` 提取出来的每个角色目录挑出最合适的模型 FBX，用插件算子重建
材质，写出内嵌贴图的 `.blend`，并在旁边渲染**一张**三视图预览 PNG（3/4 + 正面 +
头部特写）。

```powershell
cd E:\code\othercode\ripper_tpose\scripts\riseoferos

.\export_character_models.ps1 -List          # 看有哪些可转、各自用哪份 FBX
.\export_character_models.ps1                # 全部转换，已有产物跳过
.\export_character_models.ps1 -Only m02,g11  # 只转指定角色
.\export_character_models.ps1 -Force -Format blend,glb
.\export_character_models.ps1 -Format xps -NoPreview   # 给已有 blend 的角色补带材质 XPS
```

### 参数

| 参数 | 说明 |
|---|---|
| `-Only` | 只处理指定角色；写 `<id>` 会连同该角色的 `outfit` 变体一起选中，写 `<id>_outfit1` 只选那一套 |
| `-Format` | `blend`、`glb`、`xps`、`pmx` 任意组合，缺省 `blend`；不加 `-Force` 时只补缺的格式 |
| `-IncludeOutfits` | 布尔，缺省 `$true`；关掉则只转每个角色的主模型 |
| `-NoPreview` | 不渲染预览图。省下的时间很少（实测 g11 单模型 5.1s → 4.7s，约 9%），耗时大头是导入和打包，一般没必要关 |
| `-ValidateOnly` | 只导入 + 检查材质，不写任何产物 |
| `-Force` | 覆盖已有产物（缺省时 `.blend` 与预览图都在的模型会 SKIP） |
| `-List` | 列出可转模型、源 FBX 和输出目录 |
| `-ManifestPath` | 自定义 manifest 路径；**多进程分片并行时必须给每个分片各一个**，默认那一个文件不支持并发写 |
| `-SourceRoot` / `-BlenderExe` | 见 §1 依赖表 |

### 产物

每个角色的产物都留在自己的目录里，不集中到一处：

```text
D:\roe_exports\<id>\blend\<stem>.blend          # 贴图已打包进文件
D:\roe_exports\<id>\blend\<stem>_preview.png    # 三视图合成预览
D:\roe_exports\<id>\blend\glb\<stem>.glb        # 仅 -Format glb 时
D:\roe_exports\<id>\blend\xps\<stem>\<stem>.mesh # 仅 -Format xps 时，同目录放贴图 PNG + 烘焙眼球
D:\roe_exports\<id>\blend\pmx\<stem>\<stem>.pmx  # 仅 -Format pmx 时（mmd_tools，贴图复制到同目录，眼球先烘焙）
D:\roe_exports\character_models_manifest.json   # 全量清单
```

> **PMX 走 Convert_to_MMD5 转换**（`E:\code\othercode\Convert_to_MMD5`，Blender 3.6 插件，需与 mmd_tools
> 一起启用），导出的 PMX 直接能吃 VMD。worker 里的四步：
>
> 1. **烘变换**：清掉 FBX 导入留下的父级空物体并应用旋转。骨架空间必须 Z 朝上，否则插件按几何识别时
>    会把腿认成手臂。紧接着把插件要删的脊柱饰骨（分类为 merge 的，如 a08 的 `Collar`）先并进父骨
>    （`premerge_spine_helpers`，见下面「踩过的坑」）。
> 2. **解析骨槽**（`resolve_roe_slots`）：ROE 全是 3ds Max Biped，但拼写不统一——男性裸模是 `Bip000`，
>    部分服装骨架去掉空格（`LUpArm`/`LThigh`/`LCalf`），大小写也不一致（`Eyeball_L` 对 `eyeball_L`、
>    `Breast_L` 对 `chest_L`），d09 的小腿甚至叫 `LCalfTwist`。所以按前缀 + 多拼写 + 大小写不敏感匹配，
>    仍缺的关节再用「下一节骨的父级」补。盆骨映射到 下半身 保住臀部权重，センター 留空由插件重建。
> 3. **A-pose**：上臂绕世界 Y 轴放到 MMD 标准的 37°，用插件的 `_bake_pose_delta_to_rest` 连网格一起
>    烘成新休息姿势。VMD 的旋转是相对休息姿势的，T-pose 直接导会让手臂整体高 37°。
> 4. **一键转换 + 补齐 + 物理**：改名、补 センター/腰/腰キャンセル/上半身1、足ＩＫ/つま先ＩＫ、腿 D 骨、
>    腕捩/手捩、肩P/肩C、掌骨、付与、显示枠；补 MMD 的 両目 控制骨（插件不建，缺了 VMD 的视线关键帧就空转）；
>    用面部骨生成 PMX 骨骼 morph——2026-09-19 起调 **`scripts/blender_addons/mmd_face_morphs`**（独立插件，37 个标准表情：眉 6 / 目 11 / 口 20，见其 README），worker 自带的 9 个（まばたき/笑い/ウィンク/ウィンク右 + あいうえお）只在插件包缺席时兜底；
>    再加身体碰撞刚体和裙/披风/头发物理；最后按 12.5 导出。
> 5. **表情默认写成顶点表情**（2026-10-04 起，用户：所有导出的 PMX 表情默认做成顶点表情，骨骼表情只在指定时才出）：
>    导出前 `bake_bone_morphs` 把每个骨骼表情在转换好的骨架上摆一遍，被它带动的网格读回来存成同名形态键
>    （mmd_tools 把形态键写成顶点表情，分类、英文名、在「表情」栏里的位置都照原来的），然后删掉骨骼表情。
>    - 烘之前按 PMX 的规矩把每个顶点的骨骼权重截到 4 个（mmd_tools 写出时也是留最大的 4 个再归一化）：转换后
>      d08 的头有 194 个顶点超过 4 个，不截的话张嘴差 1.4 mm；截了以后 58 个表情和骨骼表情版逐个比，最大差 0.08 mm
>      （mmd_tools 写顶点表情时省掉位移 < 0.001 单位的顶点）。
>    - 要骨骼表情：批量设环境变量 `ROE_PMX_MORPHS=bone`（`export_character_models.ps1` 也认），
>      `export_hq.py` / `complete_nude.py` 加 `--pmx-morphs bone`，`export_suit_pmx_blender.py` 在 PMX 路径后加
>      `--pmx-morphs bone`；侧边栏 ROE PMX Tools 第 ④ 步上面有「表情：顶点表情 / 骨骼表情」。
>    - 报告里是 `face_morph_kind` 和 `vertex_morph_bake`（转了几个、每个网格几个形态键、最大位移）。PMX 大约大 1 MB
>      （d08 带衣服版 6.1 → 7.1 MB）。
>    - 已经导出的 PMX 不用重出：`pmx_vertex_morphs.py` 在 PMX 文件里直接把骨骼表情换成同名顶点表情（按 MMD 的骨骼
>      变换算位移，序号不变，文件其余字节不变；和导出时烘的结果差 ≤ 0.08 mm）。E 盘归档的 842 个 PMX 10-04 晚已经
>      转了；骨骼表情的原版就是 D 盘 `roe_exports` 里的工作副本（没转）。
>      `python pmx_vertex_morphs.py <pmx 或文件夹> --backup <备份目录> --base <路径的起点>`（`--dry-run` 只报告）。
>
> **踩过的坑（都已修，改动在 worker 里）**
>
> - **领口被辫子拽走**（`premerge_spine_helpers`，2026-09-27，用户报告「a08 导出的 pmx，脖子和头发粘连了」）：
>   a08 的领口（choker）在游戏里挂在 `Collar` 上，这是 `Bip001 Spine2` 下的一根叶子饰骨。Convert_to_MMD5
>   把这类居中的脊柱饰骨判为 merge 删掉，并把每个顶点的权重交给「骨头头部离它最近」的变形骨。头发和布料骨
>   不会被删，但照样能接收权重。辫子正好从头上沿脖子右侧垂下，`Braid02` / `Braid03` 的头部贴着领口，于是
>   领口右半圈 85 个顶点（最多 100%）挂到了辫子上：辫子一摆，领口就被拽出一条金片连到辫子上。
>   游戏里的 FBX 没有这些权重，是转换加的。旧的 `restore_stray_weight_transfers` 看不到它：辫子骨本来就带着
>   辫子的皮肤，而这些顶点原来的骨已经被删了。修法和 Stellar Blade（Eve 脖子根被交给侧发骨）一样：转换前
>   把 merge 饰骨的权重并进它的父骨（游戏里它本来就跟着父骨一起动），插件就没有可转移的了。
>   a08：`Collar -> Bip001 Spine2`，服装上挂头发物理骨的顶点 85 → 0，撕裂 0。
>   对比图 `E:\game_export\RiseOfEros\_hq_trial\pc_a08_hd\neck_fix_before_after.png`。
>
>   饰骨成串时（a11 的 `collar_B02` 挂在 `collar_B01` 下，c09 的 `necklace_02` 挂在 `necklace_01` 下），
>   要一直往上找到不会被删的骨；只并进上一级的话，那一级随后也被插件删掉，权重照样按「最近的骨」转走。
>   Stellar Blade 那份原版没处理这一点。
>
>   **影响范围**（2026-09-27 扫了 `D:\roe_exports` 的 123 个 PMX）：20 个有服装顶点一半挂在从头上垂下的
>   头发链、一半挂在躯干骨上。它们在游戏原始 FBX 里全是 0，都是转换加的：
>   a08、a08_outfit1、a11、b09、c05、c09、d02、d06、d09、e05、e07、e10、f05、f05_outfit1、f06、f07、f09、
>   h06、k04、k04_outfit1。f07 最多（1184 个顶点，`Collar` 和 `Buddhist beads*`），a11 次之（764 个）。
>   抽查 a11 / c09 / f05 / f07 用新代码重导，全部降到 0，撕裂 0。其余的重导后同样修好。
>
> - **辅助骨的跟随比例**（`plan_joint_helper_moves` + `apply_helper_grants`，三次用户报告同一根因）：
>   ROE 的肢体辅助骨挂在哪根骨上比较随意，但它们承担大量蒙皮，于是肢体一动、这部分皮肤留在原地。
>   - *手腕被撕开*：前臂扭转骨 `ForeTwist` 挂在**上臂**下、是前臂的兄弟骨，承担的手腕蒙皮比手骨还多
>     （男性裸模 309 顶点/权重 246，手骨才 193）。插件第 1.5 步拉直前臂时它不跟着转，手腕就断开。
>   - *膝盖有断层*：大腿扭转骨 `ThighTwist` 挂在**脊椎**下，带着从胯到膝盖上方的皮肤（j10 是 393 顶点/权重 229）。
>     动作时膝盖以上跟躯干、以下跟小腿，膝盖处出现一圈接缝。**静止时看不出来，撕裂门禁抓不到，只有摆姿势渲染才能发现。**
>   - *膝盖鼓包*：把它们改挂到远端骨之后，这块刚性的皮肤孤岛吃满了整个关节的旋转，
>     而周围平滑混合的皮肤只吃一半，孤岛被剪出表面。`knee_L` 的 994 个顶点从膝上 t=-0.21 铺到膝下 t=+0.26，
>     跟大腿会撕、跟小腿会鼓。
>
>   所以不是二选一，而是量：骨名要符合 Biped 的肢体辅助骨命名（`twist|elbow|knee|ankle|muscle strand`，
>   是通用约定不是逐模型硬编码），蒙皮重心要投影在某个肢段上（对每段按「横向距离 + 超出骨段的惩罚 +
>   偏向远端骨」打分取最优），**再**把它的每个顶点投影到远端骨上算跟随比例：越过关节 0.35 个骨长完全跟随，
>   反向 0.35 个骨长完全不跟随，按权重取平均。转换前统一挂到远端骨（这样插件掰直前臂、A-pose 压手臂时
>   它们都跟着走，休息姿势不会撕），转换后再把比例不足 97% 的往上提一级、加一条 MMD 回転付与。
>   a10 实测：`knee_L` 52%、`muscle_elbow` 46%、`UpArmTwist` 63%、`CalfTwist` 79%、`ForeTwist` 82%、
>   `ThighTwist` 89%，末端的 `*Twist1` 都是 99–100%。
>   名字这一关是必需的：纯几何判据会把同样贴近大腿根/肩部的 `butt_*`、`skirt_*`、`Pauldrons_*` 一并挂到肢体上，
>   横向容差放宽后甚至把 `knee_L` 挂到了右腿。
> - **插件的布骨词表不认识 ROE 的叫法**（`cloth_chain_bones`）：插件按词表找布骨
>   （`skirt|coat|cloak|cape|mantle|shawl|veil|scar[ft]|hangings|drape|apron|robe|frill|sash|ribbon`
>   加头发另一套），通用性不错但不是 ROE 的用词。g12 的裙子叫 `Dress_F_*`/`Dress_B_*`，
>   一个刚体都没拿到，同一个模型上的 `Cape*` 却建了 165 个；d09 的叫 `F_dress_*`，
>   b13 的袖摆叫 `Sleeve_L1_*`，e10 的叫 `Streamer_*`/`Bowknot_*`，a12 的叫 `Rope_*`。
>
>   与其继续猜词，不如**认形状**：布骨 = 有实际蒙皮 + 还没有刚体 + 既不是 MMD 标准骨
>   （日文名）、不是 Biped 骨（身体骨架保留 `Bip001` 前缀，这一条把下巴嘴唇挡在外面）、
>   不是肢体辅助骨、也不在头部之下（脸在那儿，头发另有词表）。再把这些骨按父子关系分成
>   连通块，**只保留 2 根以上的**——垂下来的布必然成链，而 `butt_L`、`shoulder_R`、
>   单根的 `Armor_L1_01` 护板本来就该是硬的。
>
>   **手持道具要排除，Biped 自己就标好了**：手里拿的东西一律挂在 `Bip001 Prop1`/`Prop2` 下。
>   那底下全是「有蒙皮的链」，不挡就会被当成布——e05 的伞是 60 根 `ribs`/`stretcher`，
>   j10 手里 66 根 `wp_*` 武器，i01 一对 `Bone_Wep*`，全都不该软。加了这一条之后
>   e05 从 105 个刚体回到 43、j10 从 302 回到 236（触手和翅膀留着，武器不动了）、
>   i01 从 66 回到 32（只剩腰带）。剩下的都挂在身体上，那才是布该待的地方。
>
>   第一版是把识别出来的骨名临时并进插件的 `CLOTH_RE` 再调它的算子（g12 实测 165→180
>   刚体，多出来的正好是 `Dress_B_01..06`、`Dress_F_01..05`、`ChestTie_L/R_01..02`）。
>   2026-09-12 起改为调 **`scripts/blender_addons/mmd_cloth_physics`**（独立 Blender 插件，
>   见其 README）：同一套认形状逻辑，再把链按 (锚骨, 名字词干) 归成一件件衣服、分
>   ring / sheet / strand，按类型套预设（skirt / coat / ribbon / sleeve / tassel / hair /
>   ornament），刚体宽厚按蒙皮量、质量和限位沿链递变、裙子相邻链之间加 PMXEditor 圈子
>   标准的横向格子关节（防腿穿裙），弹簧只给需要保形的饰物——插件 skirt.py 对所有布一律
>   弹簧 30，宽飘带会整段舞停在 T-pose 造型（m03）。插件不可导入时回退到旧路径。
>   b14_outfit1 实测：5 件衣服（Skirt 11 链×6 行 + 54 横向关节、Sleeve 9 节、Decoration
>   保形、Tassel、Hair），137 关节，掉落测试无拉断。结果记进 manifest 的 `physics.garments`
>   / `lattice_joints`，`cloth_chains` 改为每件衣服一行摘要。
> - **权重被转移到毫不相干的骨上**（`restore_stray_weight_transfers`）：插件退役一根骨时会把它的权重
>   按几何最近分给别的骨。a10 上这把 11 个背包顶点（原本是 `backpack_D` 0.7 + `backpack_all` 0.3）
>   分给了 `Point_elbow_R`——一根本来一点蒙皮都没有的肘部垫骨，于是手臂一动，背包上一片红皮革就被
>   拉成一根长刺伸向手肘。判据卡得很窄：插件**新建**的骨拿到权重是正常的（`足D` 链、`上半身2`、
>   `足先EX` 就是干这个的），本来就有蒙皮的骨拿到更多也正常；只有**源骨架里就存在、原本一点蒙皮
>   都没有、转换后却有了**的骨才是被硬塞的，把那些顶点的原始权重还回去。120 个里有 7 个触发，
>   收权重的清一色是配饰/约束骨：a10 还回 467 个顶点（`AC_suspenders_*`、`AG_Spine1_*_tag`、
>   `AG_buckle_LB`、`Point_elbow_R`），e07 还回 383 个（其中 381 个是身体皮肤被焊到了枪套
>   `AC_holster_L` 上），f06 48 个（`Clock_constraint`），f05 与 f05_outfit1 各 10 个（`AC Head`），
>   a07 6 个（`AC collar_L/R`），c05 2 个（`AC cheek_bone_*`）。
>   顶点自己的骨要是被插件退役了就不动它——那种情况下转移是唯一出路，e07 的枪套网格就是这样从
>   `holster_L` 挪到父骨 `AC_holster_L` 上的，属于正常合并，同一根骨上那 381 个身体顶点才是要还回去的。
>   只还权重不动几何：塞错的权重在插件自己烘姿势时就已经生效，那 11 个顶点在休息姿势里也偏了两厘米，
>   撕裂门禁报的 4 条边就是这个残留（试过按骨骼位移反推顶点位置，结果 4 条变 30 条，作罢）。
> - **付与的变形顺序**（`verify_grant_order`）：MMD 按「变形阶层 + 骨序号」依次变形，
>   付与只有在**来源骨先变形**时才生效。这一条在 Blender 里完全看不出来——mmd_tools 用约束实现付与，
>   约束按依赖关系求值，跟骨序号无关。实测：`両目` 是 worker 追加的，排在骨列表末尾（如 m02 是 128 号），
>   而它驱动的 `左目`/`右目` 是 86/87 号，于是在 MMD 里 VMD 的视线关键帧根本不起作用。
>   凡是被付与驱动的叶子骨（両目 的两只眼睛、所有部分跟随的辅助骨）都放到变形阶层 1。
>   导出后会把 PMX 读回来逐条校验，违例记进 manifest 的 `grant_order_violations` 并在批量输出里报红。
> - **纯透明槽要以 alpha 0 导出**（`hide_transparent_materials`）：头部被拆成 face/eye/lash/brow/eye_overlay
>   五个槽，没东西可画的槽挂的是一个裸 Transparent BSDF——`eye_overlay` 永远是（游戏里它是泪膜
>   `pc_<族>_nk_tears`：透明度 0、只反光）。PMX 没有混合模式，mmd_tools 写的是材质的 `mmd_material` 块，默认不透明的 0.8 灰，
>   于是 j10 的 10 590 个睫毛顶点在 MMD 里变成盖住眼睛的一块灰白。把 MMD alpha 设成 0 才是 PMX 里的「别画」。
> - **i / j 两族的睫毛贴图在别的族的包里**（`EYEBROW_TEXTURE_FAMILY`，2026-10-01，用户报告「j07 的睫毛好像有问题」）：
>   i/j 的贴图包里没有 eyebrow 贴图，插件原来以为这两族把睫毛和眉毛画进了脸部贴图，就把 lash/brow 设成透明。
>   其实脸部贴图只画了眉毛和眼线，**没有睫毛**，于是 i/j 的模型一根睫毛都没有（j07 有 3530 个面的睫毛网格）。
>   游戏包里 `pc_i_nk_eyebrow` / `pc_j_nk_eyebrow` 材质的 `_BaseMap` 是跨包引用：i 用 h 族的
>   `pc_h_nk_eyebrow_rgbx_Albedo`，j 用 d 族的 `pc_d_nk_eyebrow_rgbx_Albedo`（按外部 CAB 名 + path_id 解析核实；
>   其余 11 族都用自己的）。插件现在先在本角色贴图目录找，找不到就去同一导出根下那个族的兄弟角色
>   （如 `D:\roe_exports\d01\_textures`）里找；都没有才保持透明。j07 修复前后对比：
>   `E:\game_export\RiseOfEros\_hq_trial\pc_j07_hd\lash_fix_before_after.png`。
> - **几何完整性门禁**：转换只做刚性旋转，边长本应保持，所以边长突变就是撕裂。`mesh_distortion` 用
>   「边长 >3 倍 **且** 绝对增长 >包围盒对角线 0.8%」判定，实测能区分真撕裂（手腕 7 倍 / +33mm）和
>   正常形变（腋下皱褶 2.4 倍 / +8mm）。结果记进 manifest，批量输出会报警。
>
>   **剩下 6 个告警逐个查清了**（用 `locate_tears2.py` 的做法：跑完整流程后按门禁自己的判定
>   逐条列出边，报出两端各由哪根骨驱动、属于哪个材质、在身高百分之几处）：
>
>   | 模型 | 边数 | 位置 | 两端骨 | 结论 |
>   |---|---|---|---|---|
>   | i04 | 49 | 身高 45%，身前 | `AC_handcuff_L/R` ↔ `上半身2` | 双手被手铐链在一起，A-pose 把两只手分开，链条那圈布只能拉长。**模型自带**，任何动作都会拉 |
>   | e10 | 8 | 81~82% 肩部 | `shoulder_L/R` ↔ `左肩/右肩` | 服装肩甲骨不跟手臂走，手臂下放 37° 时肩缝张开 |
>   | g11 | 7 | 85% 领口 | `collar_L/R_01` ↔ `UpArmTwist` | 同上，是领子与肩的接缝 |
>   | e03 | 2 | 75% 腋下 | `LUpArmTwist` ↔ `上半身3` | 同上，腋下 |
>   | a05 | 1 | 85% 肩 | `左肩` ↔ `左肩`（次权重不同） | 同上 |
>   | a10 | 4 | 70% 右肘 | `Point_elbow_R` ↔ `右ひじ` | **不是接缝**，是上面那条乱转权重的残留 |
>
>   前五个都是同一件事：**手臂下放 37° 时，服装的肩/领骨留在原地**。这是 A-pose 的必要代价——
>   不下放手臂，VMD 的旋转就整体偏 37°，模型全程举着手跳舞。已经用 `relax_shoulder_weights`
>   软化过一次；再软化会把硬挺的领子和肩甲揉成一团，不值当。**逐个渲图看过，接受。**
> - **肩部松弛**：手臂下放 13~47° 会在躯干与手臂权重的硬边界剪切皮肤，烘焙前先轻度平滑肩/腕/ひじ 权重。
> - **骨名不统一**：见上面第 2 步。
>
> manifest 的 `mmdConvert` 记录骨数、Biped 前缀、手臂角、权重孔洞、重挂的辅助骨（`reparentedHelpers`）
> 与它们的付与比例（`helper_grants`）、隐藏的透明材质（`hidden_materials`）、
> 撤销的乱转权重（`stray_weights`）、付与顺序违例（`grant_order_violations`）、撕裂统计、
> 刚体/关节数、表情列表和没匹配上的骨槽。
>
> **验收要看新渲的视频**：`<id>\blend\pmx\<stem>_dance.mp4` 是单独一步渲出来的，改了 worker 之后
> 不重渲就还是旧模型。a10/m02 报上来的「大腿根和膝盖有问题」就是这么来的——PMX 里
> `ThighTwist` 已经挂到 `足D` 了，视频里还挂在 `上半身`。要确认视频对应的是哪一版，
> 打开 `_dance.blend` 看 `Bip001 LThighTwist` 的父级即可。
> 仍未做：游戏自带扭转辅助骨保留但无 VMD 驱动；裙骨等英文名骨会留在显示枠里。眉毛/舌头/嘴型等表情 2026-09-19 起由 mmd_face_morphs 插件补齐（manifest 里 `face_morphs` 列表、`face_style` 拼法）。
> 男性裸模 a00 / a03–a06 没有可量尺寸的面部骨（只有牙齿和 Xtra 骨），插件拒绝在猜的尺寸上建，表情数为 0（属正常）。

manifest 逐模型记录源 FBX、产物路径、网格/材质槽/贴图数与三个检查字段：

| 字段 | 含义 |
|---|---|
| `untexturedSlots` | 最终仍没有 Base Color 的槽（纯透明槽不算），需要人工确认 |
| `recoveredSlots` | 被下面的二次解析补挂的槽，格式 `网格[槽] <- 贴图名` |
| `familyMismatches` | 挂上了**别的**字母体型的公共脸/发贴图——出现即异常，必须排查 |

失败条目另带 `error` 与完整 traceback。

### 选模规则

- 候选按 `pc_<id>_hd.fbx` → `pc_<id>_ld.fbx` → `pc_<id>_nk.fbx` →
  `Prefab_pc_<id>_nk_model.fbx` → `pc_<id>_nk_bs.fbx` 收集**全部**匹配项，
  同名多份按体积取大的那份（即 §3 说的带 `(1)`、材质分区完整的那份）。
- worker 按顺序逐个导入，**先检查真有网格再挂材质**，第一个出网格的胜出。
  `*_nk_bs.fbx` 常常只是骨架壳，放在最后正是为此。
- `pc_<id>_outfit<N>_hd.fbx` 作为独立条目追加，key 为 `<id>_outfit<N>`。
- 贴图目录取 `<id>\_textures\`，没有该目录时退回角色目录本身。

### NOMESH：不是失败

两种角色不产出模型，记为 `NOMESH`：只有 `chara_bare_pc_<id>_nk.ab` 的活动 NPC
（包里只有场景/道具数据），以及全部候选都是纯骨架壳的（d10 / e11 / i06 只有
0.3 MB 的 `*_nk_bs.fbx`）。这两类的本体都复用同字母基础体，是资源本身的性质。

### 节日服装（家族款，2026-10-06）

游戏里还有 9 套按家族发的节日服装，名字里没有角色编号：`pc_a_swimsuit01`、`pc_c_swimsuit01`、`pc_d_swimsuit01`、
`pc_f_swimsuit01`（泳装），`pc_b_halloween01`、`pc_d_halloween01`（万圣节），`pc_e_xmas01`、`pc_f_xmas01`、
`pc_h_xmas01`（圣诞）。字母是家族（a = Inase …），每套都是完整的穿衣模型（身体、头、头发）。各脚本认角色编号的
规则（`[a-z]\d+`）都加了一种 `[a-z]_[a-z]+\d+`，key 就是 `a_swimsuit01` 这样，原来的编号照旧：

```powershell
.\extract_character.ps1 a_swimsuit01 -ExportTextures                      # 家族共用的脸 / 眼 / 头发贴图按首字母找
.\export_character_models.ps1 -Only a_swimsuit01 -Format blend,pmx,xps -Force
python complete_nude.py a_swimsuit01                                      # _nude / _full，裸模用家族的 pc_a01_nk_bs
```

和带编号的服装不一样的两处，PMX 导出后要补：

- **Inase 泳装的头没有脸部骨骼**（另外 8 套有，PMX 自带 56–58 个表情）：导出器的表情是摆脸部骨骼再烘成顶点表情，
  这套没有骨骼可摆，PMX 里一个表情都没有。它的脸就是家族的脸网格，`pmx_copy_face_morphs.py --family` 从
  `pc_a01_hd.pmx` 把 58 个表情按位置搬过来：同一贴图坐标的顶点优先（这套的牙齿和舌头整体偏了 2.6 mm），其次是
  重合且朝向相同的顶点（闭嘴时上下唇重合），其余按距离和朝向加权。
- **Inase / Kart / Misa 的胸骨名字导出器不认识**（`Xtra01Opp` / `Xtra01`、`OPAI_L` / `OPAI_R`，和 a03–a06、
  b01–b06、c03–c06 一样），没加胸部刚体：`scripts\mmd_dances\pmx_add_bust.py in.pmx out.pmx` 补刚体、关节，
  改名 左胸 / 右胸，并出 `_bustB.pmx`。补全身体时（`complete_nude_body_blender.py` 的 `ALIASES`）裸模的胸部权重
  也挂到服装自己的这几根胸骨上，一个刚体同时带动身体和泳衣。Erin / Miri / Rana / Fen 的几套导出器自己就加了胸部物理。

### 二次贴图解析

插件挂完材质后，仍没有 Base Color 的槽会再查一次 Albedo 索引，探针逐级放宽：
原名 → 去尾部 `hd/ld` → 去尾部数字 → 武器再试角色自己的 `wp_<id>` 图集。这解决
网格比图集编号更细的情况（`pc_h08_hd_armor01` ← `pc_h08_hd_armor`）以及武器网格
按手部插槽命名的情况（`wp_a_R` ← `wp_a_12`）。

> **只在唯一命中时才补挂。** 能匹配到两张图的一律留灰——挂错贴图比留灰更糟。
> e10 只出 body1/body2 两张图却有三个身体槽，第三个就按这条留空。

### 总览网页

`html\make_gallery.py` 读 manifest，把 120 张预览图缩成 JPEG 缩略图，生成一页可搜索、
可按体型筛选的总览：

```powershell
python html\make_gallery.py          # 产出 html\index.html，浏览器直接打开
python html\make_gallery.py --force  # 预览图变了但时间戳没变时强制重建缩略图
python html\make_gallery.py --only "a_swimsuit01*,h_xmas01*"   # 只重做这几张卡片
python html\make_gallery.py --relayout   # 不做卡片，只按页面上已有的卡片重排（D 盘清空后改版面用）
python html\make_gallery.py --relayout --recheck-slots "*_fm"   # 用 Blender 重查这些套装卡片的「缺图」
```

**默认是合并**（2026-10-11 起）：
- D 盘上有的模型做成卡片，换掉页面里同名的卡片，其余卡片原样留着；
- 为什么：D 盘的导出归档到 E 盘后会清掉（10-06 清过一次），这时只按 D 盘重建，页面就只剩 D 盘上那几个模型；
- `--fresh` 才是只按 D 盘整页重建，只在 D 盘还是全的时候用；
- `--only` 写卡片上的名字（`a08`、`a08_hd_nude`、`b01_jeans`、`a01_nk_bs`），可以用通配符；
- 新卡片的 D 盘链接由归档改到 E 盘：`archive_exports.py roe` 时自动改，也可以单独跑 `--relink roe`；
- 缩略图可以用 `--thumb-dir E:\game_export\RiseOfEros\_meta\gallery\thumbs` 直接写到 E 盘；
- `--recount a0[3-6],b01`：PMX 在 E 盘上就地改过（补了胸部物理、表情）而 D 盘上没有整套文件时，不重做卡片，只按卡片
  链接的那个 PMX 重数刚体、关节、表情。
- `--relayout`（2026-10-25）：不做卡片、不读 D 盘，只把页面上已有的卡片按现在的版面重排，头部数字重算，
  「生成于 / 导出根目录」保持原样；`--recount` 照样能用。为什么：D 盘清空后合并模式找不到
  `D:\roe_exports\character_models_manifest.json` 就退出，E 盘 `_meta` 里那份是 10-01 的旧清单，拿它跑页头日期会倒退。
- 套装卡片的「缺图」（缺基色贴图）来自拼装清单 `_suits\manifest.json`，是 export_hq 修槽之前写的。
  `fix_suit_slots_blender.py` 会补上的部件（它的 `BORROWED`：魔化耳朵、偶像装双丸子）在套装有了 XPS / PMX 以后
  不再算缺（2026-10-25 起；之前 12 张魔化卡片都标着耳朵缺图，其中 8 张其实早修好了）；
- `--recheck-slots "*_fm"`（2026-10-25）：页面上留着的套装卡片，按卡片链接的 .blend 用 Blender 重查「缺图」里的部件
  （`slot_textures_blender.py`，只读），已经有颜色贴图的从角标里去掉，全去掉就没有角标；`--blender` 指定 Blender。
- **卡片上的官方中文名**（2026-12-26）：编号下面一行是游戏自己的名字（`g03_outfit1` → 露妃·星海琉璃，
  `a01_2026xmas` → 伊娜丝·圣夜赠礼），搜索框能搜中文名和英文名。来源是 `official_names.py`：读游戏文本
  `%USERPROFILE%\AppData\LocalLow\Pinkcore\Rise of Eros\anvil\LOCALIZATION_DATASET`（每次更新游戏都会重下），
  写成 `html\official_names.json`（仓库里有一份，别的机器没装游戏也能生成页面）。
  ```powershell
  python official_names.py            # 读游戏文本，写 html\official_names.json
  python official_names.py --check    # 再列出画廊里还没有名字的卡片
  python html\make_gallery.py --relayout   # 不读 D 盘，把名字补到页面上每张卡片
  ```
  - 模型 / 觉醒配色 / 季节款按编号规则对：`suit_<族名>_<N>_name` → `<字母><NN>`，`<族名>_<N>_outfit1_name` →
    `<字母><NN>_outfit1`，`suit_<族名>_swim_1` → `<字母>_swimsuit01`（halloween、xmas 同理）。
  - 套装编号是包名，和游戏的套装名字面对不上（`marry` = 纯白誓约，`newyear` = 赤裸流苏），对照表 `SUIT_SETS` 手写在
    `official_names.py` 里；有两个是按部件对上的：`j01:defeatgod` = 神秘舞娘（头饰、面纱、颈圈……九件一一对应），
    `m01:doctor` = 淫欲俏护（眼镜、白衬衫、听诊器）。游戏出了新套装就在表里加一行。
  - 括号里是我们加的说明：补全裸体卡片「（裸体 / 完整版）」、裸模「（官方裸模）/（魔化裸模）」、魔化套装「（魔化部件）」
    （游戏里没有套装名）、泳装（上衣名 / 泳裤名，来自 `Accessory_<族名>_liteswim_*`）、变体（胸罩开、v2 黑色网格）。
  - `export_new.py` 归档前会先跑一次 `official_names.py`，新模型的卡片自动带名字。

**版面**（2026-10-25 起）：套装卡片全部在页面下方的「套装」区，按编号排，同一角色的套装挨在一起；顶部「套装 ↓」
和工具栏「套装区 ↓」跳过去。裸模卡片仍紧跟在各自角色的卡片后面。筛选两个区一起筛，一个区筛空了连标题一起隐藏。

每张卡片给出模型名、源 FBX、blend 完整路径（带复制按钮）、网格/材质槽/贴图数与体积，
缺贴图和被二次解析补挂的槽各有一个角标；有 XPS/PMX 的多一行路径，PMX 那行还带
骨数/刚体/关节/表情数（刚体、关节、表情按 PMX 文件现在的样子数：补胸部物理、搬表情这些导出后的步骤会改它们，
导出报告不会跟着变；骨数是导出报告里的）。**有跳舞预览的直接内嵌一个播放器**（`preload="none"`，不点不加载），
「跳舞」那一行链的是 mp4 本身而不是所在目录；预览比 PMX 旧会标「已过期」。
附录是导出脚本用法；末尾列出 17 个 NOMESH 的 ID。页面用 `file://` 链接本机文件，**缩略图写到
`D:\roe_exports\_gallery\thumbs\` 而不是仓库**——仓库不收任何游戏素材。换机器或换
导出根目录后重新跑一次即可（`--source-root` 可改）。

### 清理导出目录（prune_exports.py）

`extract_character.ps1` 每次运行都会把**每张贴图存两遍**：一份进 `<id>\_textures\`，
另一份跟着每个对象再复制到 `<id>\<对象>\FBX_GameObjects\` 下。管线只读 `_textures`，
后者纯属占地方——128 个角色的树上这部分有 **18 GB**。重新提取会再长回来，所以这是
一个需要不时跑一次的维护脚本。

```powershell
python prune_exports.py            # 空跑，只报告
python prune_exports.py --apply    # 真删
```

删除前逐个文件校验，不靠猜：

- 贴图副本**必须**在本角色 `_textures` 里有同名文件、且两者**哈希一致**才删；
- `.blend1` **必须**对应的 `.blend` 还在才删（孤儿备份是唯一副本，保留）；
- `_textures\` 与 `blend\` **不进入遍历**，成品和贴图本体碰不到。

缺省是空跑，`--apply` 才动手；`--skip-textures` / `--skip-backups` 可单独关掉某一类。
回归测试 `tests\test_prune_exports.py`（纯 Python，无需 Blender 和素材）用合成目录
覆盖了同名不同内容、无 `_textures` 的角色、受保护目录里的同名文件、孤儿 `.blend1`
等情形，并验证重复执行是幂等的。

> 顺带一提：**清理之前必须先有"只打包用到的贴图"那个修复**（见
> [避坑手册 #17](../../docs/roe-material-pitfalls.md)）。旧版 `pack_images()` 会去碰
> FBX 导入器创建、但没有任何材质使用的图片数据块，副本一删就打包失败。

### 游戏原始材质（高精度，2026-09-27 起）

`.blend` 和预览图用的是**游戏自己的完整材质**，不只是颜色贴图。几何、权重、贴图分辨率本来就是游戏里最高的，
差的只是材质；做法和验证见 [roe-hq-materials.md](../../docs/roe-hq-materials.md)。

- 法线贴图：游戏里是 Unity DXT5nm（R=1、G=B=Y、A=X），转成标准 RGB 法线后接上；
- MGAC：R 金属度、G 光滑度、B 环境光遮蔽（A 是 G 的拷贝）；AO 同时压暗高光，免得凹处的光滑面反射整片天空；
- 皮肤：次表面散射 + 脸上平铺 70 倍的毛孔细节法线；
- 头发：`_BaseColor` 发色、发丝遮蔽、头发法线、按 `_Cutoff` 裁切。
  发色原来没乘，g 家族（Luf）的头发因此一直是浅灰，游戏里是深棕；
- 材质颜色按 sRGB 转线性，和游戏一样；
- 眼睛、眉毛 / 睫毛、泪膜保留插件原来的材质；
- 玻璃 / 镜片 / 发光件（游戏里没有颜色贴图，2026-10-04 起）：按游戏的预乘透明做成「透明 + 保留反光」，
  发光件按自发光颜色；原来被画成不透明的身体贴图（h06 的透明雨衣、c05 的眼镜、d04 的发光球）。

槽对应哪个游戏材质：先按颜色贴图找，**FBX 记下的游戏材质名和它不一样时多数情况以记下的为准**（2026-10-04 起；
原来插件按名字挂贴图，挂错的有 b04 的毛线、e05 的尾巴、j07 / b14 的头发挂成了 outfit1 的贴图）。
脸、眼睛、眉毛 / 睫毛这些头部槽不按这条换。

材质数据由 worker 自动调用 `hq_material_data.py`（系统 Python + UnityPy），直接从游戏包里读取，缓存在
`E:\game_export\RiseOfEros\_meta\_hq_materials\`（`<id>.json` + 共享的 `textures\` + 各格式用的 `export\`），同一家族的头部贴图只解码一次。
缓存位置由 `hq_cache.py` 统一决定：`ROE_HQ_CACHE` → E 盘存档里的这个文件夹（有的话）→ `<导出根目录>\_hq_materials`。
批量导出、两个 Blender 插件（「ROE 游戏材质」、插件的 2.5 按钮）和几个辅助脚本都用它。2026-10-17 以前缓存在
`D:\roe_exports\_hq_materials\`，每次清 D 盘就丢一次，现在搬到了 E 盘。`python hq_cache.py` 打印当前用的位置。
选包时还会读游戏的包清单 `Manifest.ab`，把材质依赖的别的角色的贴图包一起加载（2026-10-04 起：k06 的头发用 k04 的贴图，
游戏里是银白发，原来读不到、导出成了粉色）。

XPS 和 PMX 跑不了 Blender 节点，各带上格式本身能装的部分：

| 格式 | 带什么 |
|---|---|
| XPS | XNALara render group **24**（带透明的是 **25**）：颜色（已乘发色）+ lightmap（AO）+ bump（法线，绿通道翻转：XPS 默认的切线空间就是反 Y；没有法线的给一张平的）+ specular（光滑度开方）；眼睛 / 睫毛 / 眉毛照旧 5 / 7；玻璃、透明雨衣这类透明槽进 25 |
| PMX | 颜色贴图里烘进发色和 AO（MMD 没有法线、金属度、AO 输入）；透明槽的透明度在贴图的 alpha 里 |

玻璃在游戏里只看得到反光（底色透明度是 0），XPS / PMX 画不出反光，所以至少留 **0.25** 的透明度，不然整个看不见。
要改这个值，设环境变量再重出模型，受影响的贴图会自动重算：
`$env:ROE_GLASS_ALPHA = "0.35"; python export_hq.py c05`。

改了材质规则或数据以后，先查哪些模型会变（只读，不导出）：`python hq_slot_survey.py [名字…]`。它会列出每个模型里
要换游戏材质的槽，以及头部还没换成 10-02 眉毛 / 睫毛 / 虹膜画法的模型数。
| GLB | 仍是插件的颜色贴图材质 |

这一步失败不会让模型失败：该模型保留颜色贴图材质，原因写在 manifest 的 `hqMaterials` 里，控制台也会打印一行。

| 环境变量 | 作用 |
|---|---|
| `ROE_HQ_MATERIALS=0` | 关掉，恢复只有颜色贴图的旧材质 |
| `ROE_HQ_CACHE` | 材质数据缓存目录（缺省 `E:\game_export\RiseOfEros\_meta\_hq_materials`，没有这个文件夹时 `<导出根目录>\_hq_materials`） |
| `ROE_PYTHON` | 装了 UnityPy 的 Python（缺省 PATH 里的 `python`） |

已经导出的 `.blend` 也可以单独升级，不用重跑整条流水线：

```powershell
& $blender -b --factory-startup <旧.blend> --python hq_materials_blender.py -- <新.blend>
```

`.blend` 会变大（法线图和 MGAC 也打包进去），g05 从 31.9 MB 变成 77.6 MB。手动操作时插件里是
「**2.5 游戏原始材质（高精度）**」按钮（§6）。**导入 PMX 以后**在 Blender 里做动画的，用独立插件
[`blender_addons/roe_game_materials`](../blender_addons/roe_game_materials/README.md)：
- 侧栏 MMD 标签页「ROE 游戏材质」；
- 一键换上同样的材质，参数可调，能切回 MMD 着色；
- 不影响再导出 PMX。

### 限制

“带材质”不等于游戏渲染器逐像素一致：游戏的眼睛着色器（虹膜视差、角膜缘）、头发的各向异性高光、
皮肤 LUT 没有逐项复刻，AO 乘在底色上（游戏只压间接光）。预览图用 **Standard** 视图变换而不是 Blender
默认的 Filmic——Filmic 会把 Albedo 图集去饱和，那样的预览没法用来判断有没有挂错图。

---

## 5.5 fix_limb_helpers.py —— 肢体辅助骨挂错父级的诊断与修复

**什么时候用**：模型跳舞时某个关节出现「断层」——皮肤在膝盖、手腕、肘部裂开或错位，
但静止站着看不出来。PMX 导出流程里已经自动做了这件事，这个脚本是给**其它模型/其它来源**
用的独立工具，也可以用来复查。

```powershell
# 只诊断，不改动
blender --background --python fix_limb_helpers.py -- --input model.blend

# 修复并另存
blender --background --python fix_limb_helpers.py -- --input model.blend --fix --save model_fixed.blend

# 修复并覆盖原文件
blender --background --python fix_limb_helpers.py -- --input model.blend --fix --save -
```

输入可以是 `.blend`，也可以是 `.pmx`（用 mmd_tools 导入；`--save` 只写 .blend，PMX 要从中重新导出）。
关节骨优先用 ROE 的 Biped 解析器识别，识别不出来就退回 MMD 骨名，所以转换前后都能跑。

**原理**：游戏骨架里有一批「辅助骨」——扭转骨（`ForeTwist`/`ThighTwist`/`CalfTwist`/`UpArmTwist`）
和关节垫（`Point_elbow`/`AC elbow`/`knee_L`/`muscle_elbow`）。它们不是摆设，往往承担的蒙皮比关节骨本身还多
（ROE 男性裸模的 `ForeTwist` 在手腕有 309 顶点/权重 246，手骨才 193）。
但游戏把它们挂在当时顺手的骨上，靠运行时的约束纠正，而这些约束导不出来：

- `ForeTwist` 挂在**上臂**下，是前臂的兄弟骨；
- `ThighTwist` 挂在**脊椎**下，是大腿的兄弟骨。

皮肤却仍然属于前臂和大腿。于是肢体一动、辅助骨不动，同一块表面就被撕成两半：
拉直肘部进入 MMD 休息姿势时手腕裂开；跳舞时大腿皮肤跟着躯干、小腿跟着腿，膝盖处出现一圈接缝。
**膝盖这种只在动作中出现，静止时看不见，导出流程的几何门禁抓不到，必须摆姿势渲染才能发现。**

**只重挂父级还不够**。辅助骨是一整块刚性的「皮肤孤岛」，周围的皮肤是平滑混合的。
把它直接挂到远端骨上，它就吃满了整个关节的旋转，而旁边的皮肤只吃一半——孤岛被剪出表面，
膝盖上鼓出一个肉瘤。`knee_L` 最典型：它的 994 个顶点从膝关节上方 t=-0.21 一直铺到下方 t=+0.26，
跟着大腿（0%）会撕，跟着小腿（100%）会鼓，**只有一半才像个膝盖**。

**判据**：所以不是分类，而是量。三步：

1. **名字**符合 3ds Max Biped 的辅助骨命名（`twist`/`elbow`/`knee`/`ankle`/`muscle strand`），
   或者它的头部正好落在某个关节上。这是骨架通用约定，不是针对单个模型的硬编码。
   这一条挡住了 `butt_*`、`skirt_*`、`Pauldrons_*`——它们同样紧贴大腿根和肩部，
   挂到肢体上会让裙子跟着腿甩。
2. **蒙皮**：把该骨驱动的顶点算加权重心，投影到每条肢段（肩→肘、肘→腕、胯→膝、膝→踝），
   按「横向距离 + 超出骨段的惩罚 + 偏向远端骨的小偏置」给每条肢段打分，取最优。
3. **跟随比例**：把它的每个顶点投影到远端骨上，越过关节一个混合宽度（`GRANT_BLEND`，
   骨长的 0.35）就完全跟随，反向一个混合宽度就完全不跟随，按权重取平均。
   骑在关节上的护垫落在 0.5 左右，肢体中段的扭转骨落在 1.0 附近。

导出时先把所有辅助骨**统一挂到远端骨**——插件会掰直前臂、导出流程会把手臂压成 A-pose，
掉队的骨会在休息姿势里撕开皮肤，那是之后再也补不回来的。等转换完成、腿长出 D 骨链之后，
再把「只该跟一部分」的骨往上提一级（挂到关节的近端骨），并给它一条 MMD 的
**回転付与**（付与），比例就是上面算出来的数。重挂父级保持 head/tail/roll，休息姿势下网格不动，
变的只有动画。付与的来源取远端骨的 FK 骨（`ひざ` 而不是 `ひざD`），避免 PMX 里出现付与套付与。

a10 实测：`knee_L` 52%、`muscle_elbow` 46%、`UpArmTwist` 63%、`CalfTwist` 79%、
`ForeTwist` 82%、`ThighTwist` 89%，末端的 `*Twist1` 都是 99–100%。

已经转换成 MMD 的模型另外识别 D 骨链（`足D`/`ひざD`），挂在 D 骨下属于正常，不会误报。

输出表逐骨列出：当前父级、蒙皮实际属于哪条肢段、投影位置 t、横向偏移比例、跟随比例和判定
（`misparented` = 现在的父级带不动它的皮肤 / `over-following` = 跟得太满 / `ok` /
`ok (twist chain)` / `no skin`）。已经修好的模型会读出「想要 79%、实际 79%」这样的一行，
所以对转换前后的骨架都能用：刚性子骨（含挂在 `足D`/`ひざD` 上的）算 100%，被提上去的算它的付与比例。

---


## 5.6 render_pmx_dance.py / .ps1 —— PMX 跳舞预览

骨骼问题只有动起来才看得见，所以每个 PMX 旁边放一段用真实 VMD 渲的 mp4。

```powershell
.\render_pmx_dance.ps1 -List                     # 看哪些预览过期了
.\render_pmx_dance.ps1 -Only a02,g12,j10         # 渲指定编号
.\render_pmx_dance.ps1 -PerCharacter             # 13 个角色各一个（取编号最大的那套服装）
.\render_pmx_dance.ps1 -Stale                    # 渲所有比 PMX 旧的
.\render_pmx_dance.ps1 -Only a02 -Frames 300     # 只渲前 300 帧，快速看一眼
.\render_pmx_dance.ps1 -Stale -Parallel 6        # 同时开 6 个 Blender
```

`-PerCharacter` 按「**字母 = 角色，数字 = 服装变体**」（见
[character-roster.md](character-roster.md)）分组，每个字母只取编号最大的那套：
a12 / b14_outfit1 / c10 / d09 / e10 / f11 / g13 / h09 / i04 / j10 / k07 / l01 / m03。
同编号还有 `_outfit1` 时取 outfit 那套。

一段 2291 帧的 EEVEE 动画单个要好几分钟，串行渲一批就是一下午，所以默认 `-Parallel 4`
同时跑四个 Blender 进程；各自的日志在 `%TEMP%\roe_dance_logs\<id>.log`。

产物 `D:\roe_exports\<id>\blend\pmx\<stem>_dance.mp4`，同名 `.blend` 一起留下，
方便回头从同一个场景补渲静帧、量骨骼。默认用 `来杯好茶摇一摇` 那套 VMD，`-Vmd` 可换。

> **导入要带 `PHYSICS`，导完还要 `Model(root).build()`，两步缺一不可。** mmd_tools 的
> `import_model(types=...)` 不写 `PHYSICS` 就根本不导刚体和关节；写了也只是把刚体、关节
> **对象**建出来——Bullet 会算它们，但没有任何骨骼在读：把骨骼绑到 dynamic 刚体上的
> `mmd_tools_rigid_track` 约束是 `Model.build()`（物理面板那个 Build 按钮）才建的，导入器
> 不会调。两种情况下裙子披肩触手都只是硬跟着父骨走——**这样的预览既看不出布在飘，也看不出
> 布炸了**，而预览的全部意义就在这两件事上。踩过两次：g12 的披肩 165 个 dynamic 刚体，视频
> 里四帧纹丝不动，一度以为是物理参数太硬（漏了 `PHYSICS`）；补上之后那批"带物理"的预览其实
> 仍是 0 根骨绑到刚体（漏了 `build()`，打开 `_dance.blend` 数 `mmd_tools_rigid_track` 就能
> 看出来），直到 b14 一米长的袖子横着从前臂伸出去像块板才露馅。另外要开
> `scene.rigidbody_world.enabled` 并把 point cache 的帧范围铺满，Bullet 才会随着逐帧渲染推进。
> worker 打印 `physics: N rigid bodies, M bones driven by dynamic ones`，M 为 0 就是没绑上。
一个角色目录里可能有两个 PMX（`a08` 同时放 `pc_a08_hd` 和 `pc_a08_outfit1_hd`），
脚本按 **PMX 逐个**建任务，不是按目录，所以 outfit 变体不会被漏掉。

**比 PMX 旧的预览默认跳过并标 STALE**，要重渲得加 `-Force`。这条规则是有代价换来的：
a10 和 m02 报上来的「大腿根和膝盖有问题」，实际是 mp4 比 PMX 早了 50 分钟——
PMX 里 `ThighTwist` 已经挂到 `足D`，视频里还挂在 `上半身`。改完 worker 一定要重渲。

> 这个 ps1 带 UTF-8 BOM：默认 VMD 路径里有中文，PowerShell 5.1 读无 BOM 的脚本会按
> ANSI 解码，路径直接变乱码。目录里其它 ps1 是纯 ASCII，所以不需要。

---


## 5.7 游戏动作 → VMD（export_roe_motions.py / render_roe_motion_videos.py）

把每套服装自带的展示动作和战斗动作导出成 VMD，套在本仓库导出的 PMX 上用（MMD，或 Blender + mmd_tools），
再出「游戏原版 vs PMX」对照视频和带物理的预览：

```powershell
python scripts\riseoferos\export_roe_motions.py a08            # → E:\game_export\RiseOfEros\Inase\vmd\pc_a08_hd\
python scripts\riseoferos\render_roe_motion_videos.py a08      # 同一文件夹里的视频
python scripts\riseoferos\export_roe_eros.py a08               # H 场景：女方（裸体底模）+ 男方（a00）各一套 VMD → …\pc_a08_hd\eros15\
python scripts\riseoferos\render_roe_eros_videos.py a08        # H 场景的两人对照视频和物理预览
```

用法、参数、输出结构、在 MMD/Blender 里怎么用、已知限制见 [README_motion.md](README_motion.md)；
原理见 [docs/roe-motion-to-vmd.md](../../docs/roe-motion-to-vmd.md)。

**PMX 骨骼名（2026-10-01）**：VMD 给每根骨骼只留 15 字节的名字。所以导出程序（`export_pmx()` 和 roe_pmx_tools ④）
现在先把超长、截断后会撞名的骨骼名改短，再写 PMX：`Bip001 eyebrow_LC` → `eyebrow_LC`，原名存进骨骼的英文名。
规则在 `pmx_bone_names.py`。已经导出的 PMX 用 `pmx_short_bone_names.py` 原地改过（E 盘 234 个、D 盘 285 个；
备份在 `E:\game_export\RiseOfEros\_meta\pmx_old\longnames_20261001\`）。裸体底模（`_nk` / `_nk_bs`）走这个导出程序时，
会先做裸体流程的身体/脸部拆分，否则整个躯干会套上脸部贴图。

---


## 6. roe_xps_addon.py —— HD 角色带材质 XPS（主推）

安装见 §1。3D 视口按 `N` → **ROE** 页签，按序点：
**1 导入 FBX → 2 检查并准备材质 → 2.5 游戏原始材质（高精度）→ 3 导出 XPS(.mesh)**。

**2.5 游戏原始材质（高精度，2026-09-27 起）**：身体 / 皮肤 / 脸 / 头发换成游戏自己的完整材质（法线、金属度 /
光滑度 / AO、皮肤透光和毛孔、发色），和批量导出的 `.blend` 完全一样（同一个 `hq_materials_blender.py`）。
第一次用某个角色时会调系统 Python + UnityPy 从游戏包读材质，要几十秒；之后走缓存 `D:\roe_exports\_hq_materials\`。
点过它再「3 导出 XPS」，XPS 自动带上法线 / AO / 高光贴图（render group 24 / 25）；不点就和以前一样只有颜色贴图。
导入的 **PMX** 也可以直接点（v1.1.15 起）：mmd_tools 把 `pc_a08_hd.pmx` 叫成 `Pc A08 Hd`，按钮会从模型名、
父物体、文件名或贴图名认出角色，并像「ROE 游戏材质」插件一样原地加材质（MMD 贴图不动，再导出 PMX 不变）。
v1.1.14 只认 FBX 导入的网格名，导入 PMX 后点会报「认不出角色代号」。
详见 [roe-hq-materials.md](../../docs/roe-hq-materials.md)。

**2.6 游戏原版眼睛（v1.1.17，2026-10-18 起）**：眼睛换成游戏自己的眼球着色器（`Pinkcore/Heros/Eye`）。PMX / XPS 的眼睛
只是一张烘好的图（纯色眼白 + 原尺寸虹膜），瞳孔只有虹膜的 11%，没有角膜缘颜色、眼白贴图、眼睑阴影和景深；这个按钮按游戏
每帧做的那样，用 5 张游戏贴图现场合成：虹膜、眼白、虹膜遮罩（R 虹膜范围、G 角膜高度）、眼睑遮蔽（白色 = 被眼睑挡住）、
眼白凹凸；瞳孔缩放、角膜视差、角膜缘颜色、金属度 / 光滑度都用游戏材质的数值，算法照着游戏编译后的着色器
（`roe_fighter_unity` 里还原的 `RoeEye.shader`）。代码在 `roe_eye_blender.py`，插件从仓库读它（和 2.5 的
`hq_materials_blender.py` 一样）。
- 旁边的「瞳孔」滑条：0 = 游戏展示视频里的大小（默认）。材质里存的是 0.56（a08）/ 0.76（g04），游戏运行时会改它。
- PMX 和 FBX 模型都能点，2.5 点没点都行；节点加在原来的眼睛材质里，「ROE 游戏材质」面板的 MMD / 游戏切换和移除
  对眼睛一样管用，再导出 PMX 不变。
- 第一次点某个家族时，缺的游戏贴图（比如 a 族的 `pc_a_nk_eye_iris`）由 2.5 用的同一个后台脚本从游戏包读出来。
- 光照是 Blender 的：Principled BSDF 用游戏的粗糙度（1 − 光滑度，同一种感知粗糙度）、金属度和 4% 的反射率。游戏把高光
  重塑成边缘清楚的圆斑，用小角度的日光灯照时很接近，但不完全一样；Unity 的光照探针、色调映射也和 Blender 不同。
- 核对过（a08，侧 40°）：视差让瞳孔朝镜头一侧偏移约虹膜半径的三分之一，左右眼方向都对（镜像的那只眼也对）。

**手动存 `.blend`**：先「文件 → 清理 → 清理未使用的数据（递归）」，再「文件 → 外部数据 → 打包资源」，最后另存为。
不先清理的话，打包会对 FBX 导入器留下的、没有任何材质在用的图片报「找不到文件」（它们在
`FBX_GameObjects` 里的副本被 `prune_exports.py` 删了），虽然不影响结果，但错误一大串。

首次导入或不确定问题范围时使用完整的“检查并准备材质”。只有某一区域异常时，
可分别点击 **“修复脸部 / 修复身体 / 修复翅膀”**；三个按钮只替换各自识别到的材质槽，
不会顺带重建另外两类。翅膀与身体共用 mesh（如 g09）也按原始槽名隔离。
若眼球仍为纯白或脸色，点 **「修复眼睛」**，它会兼容骨骼权重缺失但仍保留
原始 `eye/eyes/iris` 材质名的角色（如 a08），只重新识别和设置眼球面。
**4 修正XPS骨架方向** 是导回 .mesh 后骨架躺地上时用的。
字段说明和故障排查见 [xps-addon.md](../../docs/xps-addon.md)。

> **⚠️ 路径填写：**
> - 「模型来源」→ a07 使用
>   `D:\roe_exports\a07\pc_a07_hd (1)\FBX_GameObjects\pc_a07_hd\pc_a07_hd.fbx`；
>   无后缀的 `pc_a07_hd` 缺少身体四槽材质分区。
> - 「贴图目录」→ 提取时 `-ExportTextures` 生成的 `D:\roe_exports\<角色>\_textures\`。
> - 「XPS 输出」→ **别放进 `D:\roe_exports\<角色>\`**（重提取会被清空，见 §3）。
>   输出目录和贴图目录不同时，插件会把用到的贴图自动复制过去；
>   之后手动挪 `.mesh` 的话同目录的 PNG 必须一起挪（XPS 按同目录文件名找贴图）。

自动准备后仍有局部材质错误时，按
[ROE 材质手动修复指南](../../docs/roe-manual-material-repair.md) 修复身体槽、透明罩
或头部所选面，不要直接删除几何或修改 UV/权重。

---

## 7. blender_face_materials.py —— 挂材质独立脚本

插件第 2 步的独立版本，**用插件就不需要它**；适合无头批处理或单独调参。

- 用法 A（GUI）：导入 FBX 后，Text Editor 打开本文件，
  **改文件头部的 `TEX_DIR`** 为贴图目录，再 Run Script。
- 用法 B（无头）：
  `blender --background --python blender_face_materials.py -- <fbx路径> <贴图目录> [输出.blend]`

眼球/睫毛/眉毛的原理和可调参数（虹膜半径、降饱和等）见
[face-eye-materials.md](../../docs/face-eye-materials.md)。

---

## 8. convert_fbx.py —— 格式转换助手（白模）

一般不直接用：`extract_character.ps1 <id> -Format xps/pmx/glb` 时被自动调用。手动调用：

```
blender --background --python convert_fbx.py -- <输入.fbx> <输出目录> <xps|pmx|glb>
```

| 格式 | 依赖（装在被调用的那个 Blender 里） |
|---|---|
| xps | XNALaraMesh（或 b2xps）插件已启用 |
| pmx | mmd_tools 插件 |
| glb | 无（Blender 内置） |

> **注意：这条转换不处理材质/贴图，导出的是白模。**
> 要带材质（含眼球/睫毛/眉毛修复）的 XPS，用 §6 的 roe_xps_addon.py；
> 要带材质的裸模多格式，用 §4 的 export_nude_models.ps1。

FBX 里没有网格/骨架时会明确报错退出（有的角色的 `nk_bs` 是纯空节点层级，
如 g02）；ps1 调用时会自动换下一个候选 FBX（一般是 `pc_<id>_hd`）重试。

---

## 8.5 拼装「套装」(suit) —— 把服装变体导成一个模型

角色的服装变体（内部叫 *suit*，如林恩的「冷艳主管」ProUniform）**不是**一个整体
FBX：它 = 裸体底模 + 头发 + 一堆分开的部件网格（外套/领饰/手套/长袜/高跟/桂冠…），
全部蒙皮到同一副骨架，游戏运行时叠上去。拼装线：

```bash
# 1) 正常提取该角色（会顺带 stage components / suit 贴图）
.\extract_character.ps1 j01 -ExportTextures
# 2) 列出这套 suit 有哪些部件
python suit_parts.py --game "<AssetBundles 目录>" --id j01 --suit prouniform
# 3) 挑「穿好」的部件拼装（去掉替代态/道具）
blender --background --factory-startup --python assemble_suit_blender.py -- \
    --root <提取目录> --tex <贴图目录> \
    --out D:\roe_exports\j01\blend\pc_j01_prouniform.blend \
    --base pc_j01_nk --parts <逗号分隔部件名> --glb 1
```

产物是内嵌贴图、绑到底模 `Root_G` 骨架的 `.blend` + 三视图预览（+ 可选 glb）。两个坑
（部件 FBX 不带材质、蒙皮部件顶点对但物体变换错导致飘 1.5 m）与完整原理、ProUniform
实例、限制见 [ROE 套装拼装](../../docs/roe-suit-assembly.md)。

**批量（2026-09-19 起的正式路线，不经 AssetStudio）**：`suit_bundle.py` 直接从 bundle 读部件、蒙皮、
放置和材质贴图，`export_suits.py` 把 13 个角色的全部 suit（`common` 配件池除外）各拼成一个 `.blend`：

```bash
python export_suits.py --list                      # 全部 suit（2026-10-17：68 套），哪些已拼
python export_suits.py --lanes 4                   # 全部没拼的（每套 7–17 秒）
python export_suits.py --only j01:idol,b01:* --force
python export_suits.py --exclude fm --force        # 跳过魔化（fm）套
python export_suits.py --sheet                     # 只重拼预览总图
```

**游戏更新新出的 suit 先在运行时缓存里**（`%USERPROFILE%\AppData\LocalLow\Pinkcore\Rise of Eros\AssetBundles`），
安装目录里还是旧包。2026-10-17 起 `suit_bundle.py` / `export_suits.py` 把两处一起读，同名包取较新的那份，
和 `extract_character.ps1` 一样（那次的 e01 sm 只在缓存里，原来 `--list` 看不到）。`export_hq.py` 的清单也直接读
游戏的 suit 列表，D 盘没拼过的 suit（新出的、或者 D 盘清空以后）也能 `python export_hq.py e01:sm` 一条命令做完。

产物 `D:\roe_exports\<id>\blend\pc_<id>_<suit>.blend` + `_preview.png`，中间数据 `D:\roe_exports\_suits\<id>\<suit>\`，
清单 `_suits\manifest.json`，拼图 `_suits\_contact.png`。前提只有底模已提取（`extract_character.ps1 <id>`，
要 `pc_<id>_nk` 的 FBX 和 `_textures\`）。规则判错的穿法在 `suit_overrides.json` 里按 `<id>:<suit>` 改，
然后 `--only <id>:<suit> --force`。同一套衣服的另一版写成变体：`"e01:latex_v2": {"from": "latex", "exclude": [...]}`
读 latex 的包，排除列表换一个，`--list` 里也会列出来（2026-11-14：11-13 更新给 latex 加了一件 v2 紧身衣，同一个
网格、黑色网格纹贴图，贴图只在 `chara_tex_components_pc_e01_suit_latex_update_1.ab` 里，套装的贴图包现在连
`_update_N` 一起读）。拼完 `python html\make_gallery.py` 重生成画廊，套装卡片都在页面下方
的「套装」区，按编号排（2026-10-25 起；工具栏「套装区 ↓」跳过去，「套装」筛选照旧）。部件坐标系的五种情况、「穿好」规则、验证见
[ROE 套装拼装](../../docs/roe-suit-assembly.md)。

**游戏原始材质（2026-10-01）**：拼出来的套装只有颜色贴图，再就地升级一遍（套装加 `--preview` 重出预览图）：

```powershell
& $blender -b --factory-startup <套装.blend> --python fix_suit_slots_blender.py `
    --python hq_materials_blender.py -- <同一个路径> --preview
```

`fix_suit_slots_blender.py` 补拼装留下的几处问题，没问题的文件什么都不改：
- i / j 族睫毛透明：插件 v1.1.16 之前拼的；
- 魔化耳朵是灰色的：材质指向 f01 的 fm 脸部材质，换成该角色自己的脸部材质；
- 魔化部件（耳朵、两对角、光环、臂毛、臂环、腿环、腿毛）都是按 f01 的身材建的，拼装不论哪个角色都把它们放在
  f01 身上的位置：c01 的头比 f01 高 20 cm，羊角挂到了脖子上、光环套在脸上、臂环离手臂 6 cm。现在每件按挂它的骨头
  （头、上臂、前臂、大腿、小腿）相对 f01 的差平移，并改挂到那根骨头上（角原来挂在脸颊 / 嘴唇骨上，做表情会跟着动）。
  2026-10-02 起；10-01 的版本只挪了耳朵；
- 偶像装双丸子的第 2 个槽：其实是角色头发；
- 魔化身体（e01、f01、g01 的魔化套和魔化裸模用的底模）在游戏里有自己的脸和头发贴图 `pc_<id>_fm_nk_face/_hair`：
  肤色更红，身体自带的那对角在脸部贴图里画成深蓝，头发更浅。插件按家族给的却是普通的 `pc_f_nk_face/_hair`，
  f01 魔化的角成了灰米色，换上游戏材质后发黑。还挂着家族贴图的脸、头发、魔化耳朵换成魔化贴图，
  游戏材质那一步再按贴图名选中魔化材质（g01 没有魔化脸，只换头发）。2026-10-25 修：原来每换一个槽就新建一个
  同名材质，插件的 `albedo_mat()` 先删同名的，前面换好的槽跟着变空，e01、f01 魔化套的耳朵因此没有材质
  （E 盘这两套重出之前还是旧的）；现在先收齐要换的槽，每种材质只建一次；
- 裸模身体的六槽标记 `roe_nude_slots`（槽 0 身体、1 脸、2 眼、3 睫毛、4 眉毛）：c01 d01 f01 f01_fm g01_fm k01 l01 m01
  八个裸模存档时没带，插件导 XPS 会把身体当成脸、漏掉眉毛；眼睛在第 2 槽的身体补上标记。

前两处的材质引用都指向拼装没读的包。同名贴图 / 同名部件（g01 裸体身体的 MGAC、瑜伽服和睡衣的内衣）
以前会串用，现在按引用对象区分，数据修过的文件用 `--rebuild` 重建。细节、各套装状态和其余角色的待办见
[roe-hq-materials.md](../../docs/roe-hq-materials.md) §3、§5、§6。

**PMX（2026-10-01）**：升级过的套装 / 裸模 `.blend` 走主模型同一套转换（`export_character_model_blender.export_pmx`：
Convert_to_MMD5 骨架、胸 / 布料 / 头发物理、58 个表情、撕裂门禁、付与顺序回读），再按主模型的做法出一份胸部 B 版：

```powershell
& $blender -b --factory-startup D:\roe_exports\j01\blend\pc_j01_prouniform.blend `
    --python export_suit_pmx_blender.py -- D:\roe_exports\j01\blend\pmx\pc_j01_prouniform\pc_j01_prouniform.pmx
python ..\mmd_physics\tune_bust_pmx.py <上面的 .pmx> <同目录>\pc_j01_prouniform_bustB.pmx
```

`export_suit_pmx_blender.py` 在转换前补三步，`.blend` 不保存：
- 高清材质换成烘好的 PMX 颜色贴图：发色和 AO 已乘进去，记在材质的 `roe_hq_pmx` 上；
- 套装的头在身体网格上，眼睛槽按材质名 `eye` 找（不是主模型的第 1 槽），烘成贴图；
- 挂在骨头上的部件（桂冠、戒指、角、耳朵…）改成 100% 蒙皮到那根骨。

打包在 `.blend` 里、原文件已经不在的贴图（裸模的睫毛贴图指向早就删掉的 C 盘临时目录）先写到 PMX 旁边。
裸模的 PMX 放在对应角色的 `<id>\blend\pmx\<stem>\` 下。

**自带物理骨的配件（2026-10-02）**：耳环、头纱、帽子、流苏这类只挂在自己物理骨上的配件，有 6 套放错了。
- 新年装和 k01 战斗装的耳环藏在头里，婚纱头纱向后平伸，圣诞帽挂在后脑勺下；
  f01 新年装的右流苏、h01 护士装的左耳环叠在另一只上。
- 原因：存根里有个中间节点，等于挂点骨世界变换的逆；放置应该是「挂点骨静止矩阵 × 存根的绑定位置」，
  拼装却把网格放在了它自己根骨的空间里。成对的另一只，平移只写在这个节点里，原位读法用不上。
- 现在 `suit_bundle.py` 按这个公式放。拼装器给标了左右的配件也提供挂点读法，放到另一侧的读法会被罚分；
  这类配件 100% 绑到挂点骨。
- 6 套都已重做并归档：a01 婚纱、j01 新年装（含 PMX）、f01 2024 圣诞、f01 新年、h01 护士、k01 战斗。
- 原理和验证见 [roe-suit-assembly.md](../../docs/roe-suit-assembly.md)「2026-10-02：自带物理骨的配件」。
  同一天还修了贴图名只差大小写会在缓存里串（k01 眼罩变黑），见同一文档。

**XPS（2026-10-02）**：套装 / 裸模的 `.blend` 也能出带游戏材质的 XPS，走主模型同一个导出（插件的「3. 导出 XPS」：
眼球烘成贴图、头按槽拆开、render group、贴图复制到 `.mesh` 旁边）：

```powershell
& $blender -b --factory-startup D:\roe_exports\b01\blend\pc_b01_jeans.blend `
    --python export_suit_xps_blender.py -- D:\roe_exports\b01\blend\xps\pc_b01_jeans\pc_b01_jeans.mesh
```

- 游戏材质的槽是 render group 24（带透明 25）：颜色 × 发色、AO、凹凸、高光四张图，和主模型一样；
- 挂在骨头上的部件先改成 100% 蒙皮（同 PMX）；
- 透明的部件保留透明：插件对 ROE 模型除头发外一律写成不透明（身体图集的 alpha 是垃圾值），这里只给
  「材质不是不透明、而且贴图在它自己的 UV 上真有 ≥2% 面积 alpha < 0.9」的部件改成 7 → 25，比如头纱、
  透明丝袜、渔网、蕾丝；身体、脸、头发照插件的规则；
- 导完用 XNALaraMesh 读回来自检（网格名、贴图都在、没有零权重顶点），写 `<stem>.report.json`。

**一条命令出高清版：`export_hq.py`（2026-10-02）**。上面几步（重拼 → 修槽 + 游戏材质 + 预览 → PMX + 胸部 B 版 →
XPS → 归档 + 画廊）串成一个入口，以后想单独转哪个就写哪个：

```powershell
python export_hq.py --list                         # 每个模型在 E 盘的状态：高清 .blend / PMX / XPS，缺什么
python export_hq.py pc_b01_jeans                   # 一套服装：重拼、游戏材质、PMX + 胸部 B 版、XPS
python export_hq.py b01:jeans pc_b01_nk_bs --archive   # 再加一个裸模，做完复制到 E 盘、刷新画廊
python export_hq.py pc_a01_marry --formats xps     # 只出 XPS（用现有的 .blend）
python export_hq.py a08 --formats pmx              # 主模型（写编号或 stem）：只重出 PMX
python export_hq.py --todo --skip h,i --lanes 4    # --list 里没做全的全部做（h、i 除外），4 路并行
python export_hq.py --archive-only pc_b01_jeans    # 不导出，只归档 + 画廊 + 缩略图
python export_hq.py c01:student --dry-run          # 只打印要跑的命令
```

| 写法 | 指什么 |
|---|---|
| `pc_<id>_<suit>` 或 `<id>:<suit>` | 一套服装（`pc_b01_jeans` / `b01:jeans`） |
| `pc_<id>_nk_bs` / `pc_<id>_fm_nk_bs` | 裸模（魔化形态带 `_fm`） |
| `a08` / `a08_outfit1` / `pc_a08_hd` | 主模型 |

- `--formats blend,pmx,xps`（默认三样都出）。服装的 `blend` = `export_suits.py --force` 重拼 + 修槽 + 游戏材质 +
  预览（`--keep-blend` 不重拼）；裸模的 `blend` = 修槽 + 游戏材质重建（`--rebuild`）；主模型交给
  `export_character_models.ps1 -Only <key> -Format <formats> -Force`。
- 产物：`.blend` 原地；PMX `D:\roe_exports\<id>\blend\pmx\<stem>\`（含 `_bustB.pmx`）；XPS `...\blend\xps\<stem>\`。
  裸模的 PMX / XPS 也放在对应角色的 `<id>\blend\` 下。
- `--todo` 按 E 盘的状态挑：`.blend` 不是高清的（日期早于 2026-10-01）三样全做，否则只补缺的 PMX / XPS。
  `--family b,c` / `--skip h,i` 按角色字母筛。
- `--lanes N` 同时跑 N 个，同一角色的模型排在同一路（它们共用 `_hq_materials\<id>.json`）；`--budget 18`
  过了 18 分钟不再开新模型，配 `--skip-done` 重跑就接着做（后台任务约 30 分钟会被杀）。
- `--archive`：`html\make_gallery.py` → `archive_exports.py roe --only <这些 stem>` → 缩略图复制到
  `E:\game_export\RiseOfEros\_meta\gallery\thumbs`（`--only` 不复制 `_meta`）→ 检查画廊每个链接都在。
- 日志和结果在 `D:\roe_exports\_hq_runs\<stem>\`（每步一个 `.log` + `result.json`）。
- 重出 PMX 会丢掉别的脚本后加的东西，脚本会提醒：g04 的扇子缩小表情、a08 的大剑、a01 / g01 裸模的 H 场景表情、
  a00 的液体表情（见 [roe-motion-to-vmd.md](../../docs/roe-motion-to-vmd.md)）。

## 8.6 补全身体：穿衣模型去掉衣服后的完整裸模（complete_nude.py，2026-10-03）

主模型（穿衣服的造型，比如 a08 金色女武神）里，衣服盖住的皮肤游戏是删掉的：a08 只剩裸模身体 36,142 个面里的
16,325 个，小腿、脚背、乳头、前臂、脖子都是洞，把衣服藏起来或者用爆衣插件炸开，身体是残的。同一角色的裸模
（`nude_materials\pc_<字母>01_nk_bs.blend`）是同一张皮的完整版，`complete_nude.py` 把它装到穿衣模型的骨架上，
每个模型出两份：`_nude`（去掉衣服）和 `_full`（衣服还在、下面是完整身体），各 .blend + XPS + PMX（+ 胸部 B 版）。

```powershell
python complete_nude.py a08 g04 --archive    # 两个模型各出两份，做完复制到 E 盘、刷新画廊
python complete_nude.py <编号>               # 别的穿衣模型：主模型的编号（a08、a08_outfit1）或 stem
python complete_nude.py g04 --variants full --formats pmx   # 只重出带衣服版的 PMX
python complete_nude.py a08 --archive-only   # 不导出，只归档 + 画廊
python complete_nude.py a08 --weapon no      # 不加战斗武器（默认：模型自己没有 wp_* 网格才加）
python complete_nude.py pc_g04_hd --nude pc_g01_nk_bs --dry-run   # 指定裸模；只打印要跑的命令
python complete_nude.py i05 --follow yes     # 身体先变成模型自己的样子、用她自己的皮肤（默认 auto：需要时才做）
```

- **体型和家族裸模不一样的模型**（i05，2026-11-14）：模型的皮肤（手、脚、头、脖子不算）有 5% 以上离裸模超过 2 cm 时，
  裸模身体先跟着模型的皮肤变形（`follow_skin`：胸、胯、腿），再把模型自己的皮肤贴图按位置搬过去（`transfer_skin`：
  纹身、乳晕；衣服盖着的、画着衣服的地方还是裸模的贴图）。`--follow no` 关掉，`yes` 强制。做法和走过的弯路在
  [roe-complete-nude.md](../../docs/roe-complete-nude.md) 第 20 节。
  - 2026-12-12 起是 2 cm（原来 1 cm）：a13 的束腰把乳沟往上挤了最多 1.4 cm，按 1 cm 算触发了跟随，裸体版的胸变成了
    罩杯的形状。紧身衣挤出来的偏差在 1 cm 上下，真正体型不同的 i05 是几厘米（p95 59 mm）。报告里
    `skin_off_regions` 写着偏在身体哪一块（20.4 节）。

| 产物（`D:\roe_exports\<id>\blend\` 下） | 是什么 |
|---|---|
| `<stem>_nude.blend` + `_preview.png` | 去掉衣服：原模型的头、头发（a08 的辫子和金发圈）、武器、骨架 + 裸模的完整身体 |
| `xps\<stem>_nude\<stem>_nude.mesh` | XPS，和套装同一个导出（游戏材质 render group 24 / 25），武器是可选部件 |
| `pmx\<stem>_nude\<stem>_nude.pmx` + `_bustB.pmx` | PMX（Convert_to_MMD5：MMD 骨架、58 个表情、胸部 + 头发物理） |
| `<stem>_full.blend` + `_preview.png` | 衣服还穿着、下面是完整身体，给爆衣插件用；身体收进衣服里，原样的形状在形态键 `裸体形状` |
| `xps\<stem>_full\<stem>_full.mesh` | XPS：衣服、武器是可选部件（`+outfit` / `+weapon`）；脱衣服 = 取消 outfit、勾上 nude |
| `pmx\<stem>_full\<stem>_full.pmx` + `_bustB.pmx` | PMX：身体有两份（穿衣的、裸体的）；组表情「衣服非表示」= 衣服藏起 + 换上裸体那份（`pmx_two_bodies.py`，2026-10-05 起） |

- **认零件**：
  - 皮肤槽按形状找（槽里 ≥60% 的顶点离裸模身体不到 1.5 mm）；
  - 头 = 眼球骨（`eyeball_L` / `eye_L`）权重顶点最多的网格，找不到就用挂着 `eye` 材质的网格；头发 = 名字带 hair；
  - 武器 = `wp_*` 或加进来的战斗武器，两份都保留；
  - 尾巴（材质名带 `tail`，或大半顶点在 `tail*` 骨头上）是身体部件，两份都保留，不算衣服；
  - 用脸材质的零件算「保留」，其余都是衣服。

  没有一个槽够 60%（f06：皮肤和衣服同一个材质），报告里记 `skin_note`，这个槽归衣服。
  - 皮肤槽再按颜色查一遍（槽的 `hq_albedo` 和裸模身体同一位置的颜色比），报告里是 `painted`：
    - 整个槽差得多（中位数 > 0.08）是贴在皮肤上的衣服，归衣服（l01 的连体衣 + 丝袜）；
    - 带衣服版里，成片差得多的面（> 0.12，至少 12 个）是画在皮肤上的，挪到新槽归衣服，留在身体上面（m02 的藤蔓纹）。
- **骨架**：身体用到的每根裸模骨头，依次找（2–5 都要在裸模骨头 3 cm 以内）：
  1. 同名；
  2. 只差大小写（`Bip001 Chin` / `chin`）；
  3. 只差空格、下划线（d08 的 `Bip001 LThigh` / `LCalf`，裸模叫 `Bip001 L Thigh` / `L Calf`）；
  4. 别名（`ALIASES`：g04 的胸骨叫 `chest_L`，裸模叫 `Breast_L`）；
  5. 子骨头在模型里对应的那根骨头的父骨头（d08 的上臂 `LUpArm` 是 `L Forearm` 的父骨头，d09 的小腿 `LCalfTwist` 是
     `L Foot` 的父骨头）；
  6. 都没有的，按裸模的位置加进原骨架。a08 加 71 根、g04 加 76 根：生殖器、脚趾、臀、乳头、肌肉辅助骨。

  没认出来的同一根骨头会变成第二套腿 / 手臂（d08 原来就是这样）：PMX 选了裸模那套，挂在模型自己那套上的衣服不跟动作走。
- **静止姿势**：模型骨架的某条肢体和裸模差 ≥ 10°（`POSE_MIN`，只有 c10：和服的手臂垂下 44°）时，先把裸模这条肢体的
  骨头逐根转到模型的方向，身体按权重跟着变形，再定为裸模的静止姿势（`repose_nude`，报告里是 `reposed`）。
- **脖子**：头网格没盖住的那部分裸模脸槽（g04 的头只到下巴）接上，替掉模型自己的脖子片。
  - 「盖住」：
    - 顶点都在头顶点 1 mm 以内；
    - 或者有一个顶点沿法线 8 mm 内碰到头的皮肤（c02 的脸和裸模差 1–5 mm）；
    - 和身体不连着的碎片（从眼睛、鼻孔透出来的）也删。
  - 和头的接缝挪到头的顶点上，抄头的权重和法线。头开口和裸模脖子不是同一套顶点时（c02：44 对 48），`stitch` 把脖子上沿
    按周长比例挪到头开口上（可以落在两个头顶点之间，按两边插值），补细三角，附近 2 cm 的顶点跟着挪一点。
- **权重**：整个身体用裸模自己的权重。原皮肤的权重没有沿用：它靠游戏动画驱动的辅助骨（a08 的小腿扭转骨挂在大腿下面），
  混进去以后一弯膝盖小腿就被拉开。
- **肤色**（`tone_match`，10-04 晚）：模型的脸和家族的颜色不一样时（b08_outfit1 晒黑，k03、k07 偏白偏粉），身体按
  模型的肤色调色，消掉脖子上的色差线。
  - 在 PMX 漫反射贴图上量：模型接缝两边颜色之比，除以裸模自己接缝两边颜色之比，得到身体每个通道（线性 RGB）要乘的倍数。
  - 乘到 `.blend` 身体材质的 `_BaseColor`（`hq_tint`）上；XPS / PMX 漫反射贴图各调一份，放在
    `D:\roe_exports\_hq_materials\tone\<模型>\`，文件名不变。
  - 差 ≥ 1.5（ΔE，`TONE_MIN`）才调；前后半圈的倍数相差超过 10%（`TONE_SPREAD`，b14）不调。报告里是 `tone`。
- **带衣服版**：
  - 原来有皮肤的地方贴回原皮肤；
  - 新补的部分往骨头那边收到衣服里面 1.5 mm（尖头鞋里的脚趾变细，不会折叠），最后按「看不看得见」再查一遍；
  - 收进去的是基础形状，原样的形状存成形态键 `裸体形状`。
  - **两份身体**（2026-10-05 起，用户定的做法）：MMD 的顶点表情不重算法线，一份身体靠 `裸体形状` 变回去，光照还是
    收在衣服里那个形状的（胸部凹坑、指甲黑口）。所以身体放两份：
    - XPS 把整个身体写两份（`+outfit` 收在衣服里的、`-nude` 原样的），各带各自形状的法线；
    - PMX 里 `pmx_two_bodies.py` 在文件里直接加一份裸体身体（材质 `<身体>_nude`，文件里透明，法线从 nude 版 PMX 拿），
      `裸体形状` 原地改成换身体的材质表情，「衣服非表示」（组表情）照旧一拉就脱，其余字节不变。脖子在脸材质里的模型
      脸也复制一份，表情跟着复制。`complete_nude.py` 出完带衣服版的 PMX 自动跑，单独用：
      `python pmx_two_bodies.py <pmx 或文件夹> [--nude <nude 版 pmx>] [--backup <备份目录> --base <起点>] [--dry-run]`
      （已经是两份身体的跳过）。
- **战斗武器**：
  - `weapon_dump.py` 从战斗包读出蒙皮的武器网格；
  - `add_weapon_blender.py` 装进 .blend（a08 的大剑：Point007_L/R、chain 骨头，游戏材质），XPS 里是可选部件；
  - PMX 转换前拿掉，由 `pmx_add_weapon.py` 照原版的做法加回去（带「武器非表示」）。导出时索引宽度已经把武器算进去了
    （`reserve_indices`）。
- **PMX 补丁**：`PMX_PATCHES` 里的照原模型再做一遍（g04 的「扇子縮小」）。
- **A 字姿势**：`export_suit_pmx_blender.py` 给 Convert_to_MMD5 的 A 字姿势一步包了一层，带形态键的网格也会一起放下手臂
  （原来会跳过）。
- **扭转骨**：PMX 导出按辅助骨带的皮肤判它属于哪段肢体，A 字姿势前挂过去。带衣服版里模型的皮肤换成了裸模身体，
  模型自己的扭转骨可能只剩几块衣服、判不出来（f10 的 `LUpArmTwist`，袖子被拉长 2–4 cm）；名字带 twist 的现在改按
  骨头自己的位置判（`export_character_model_blender.py` 的 `plan_joint_helper_moves`）。
- 日志在 `D:\roe_exports\_hq_runs\<stem>_nude\`；画廊「裸模」分类里是标「补全裸模」的卡片，「带衣服」几行是 `_full` 的
  blend / XPS / PMX。原理、数字和踩过的坑见 [roe-complete-nude.md](../../docs/roe-complete-nude.md)。
- **胸骨不是 Breast 的衣服**（Inase a03–a06 的 `Xtra01`、Kart b01–b06 / Misa c03–c06 的 `OPAI`，2026-10-11 重做）：
  - 身体的胸按别名挂到这些骨头上；
  - `scripts\mmd_dances\pmx_add_bust.py` 给主模型、`_nude`、`_full` 补胸部刚体和 `_bustB`；
  - c06 的右胸只有一根骨，上面是饰品链的挂点，单独处理；
  - `_full` 再过 `pmx_body_follows_cups.py`，衣服下那份身体跟着罩杯晃，主文件和 `_bustB` 都要过；
  - 做法和数字见 [roe-complete-nude.md](../../docs/roe-complete-nude.md) 第 19 节。

---

## 9. 已知兼容坑速查

历史踩坑的根因、正确基线和禁止做法统一维护在
[ROE Blender 材质兼容避坑手册](../../docs/roe-material-pitfalls.md)；这里只留
「看到什么症状 → 做什么」的速查（自对应插件版本起自动处理，只需更新插件、重启
Blender 后重做对应步骤，**不要**改贴图文件名/UV/权重）：

| 角色 | 症状 | 自版本 | 操作 |
|---|---|---|---|
| g02 | body 贴图名把 `Albedo` 拼成 `Abedo`，身体白模 | v1.1.4 | 重新“检查并准备材质” |
| b02 | 左眼“眼镜片”状物（实为 `pc_b_nk_tears` 罩层）、下睫毛肤色 | v1.1.6 | 重新“检查并准备材质”；正确头部分槽 face `13920` / eye `864` / lash `804` / brow `228` / overlay `116`，身体 tear 槽 `32` 面纯透明 |
| g07 | 身体槽名含 `_hd_` 但 PNG 名省略，body1/body2 匹配失败 | v1.1.7 | 重新“检查并准备材质” |
| g09 | 翅膀黑底/实心卡片/黑色散点 | v1.1.9 | 重新准备材质并导出；wing 槽 Alpha Clip + RG7，身体仍 RG5 |
| e06 | 导入报 `KeyError: Root`，留下 4 个无材质半成品 | v1.1.10 | 删除半成品，用 `pc_e06_hd (1)` FBX 重新导入 |
| F10 | 身体正常但脸大面积消失/透明 | v1.1.11 | 点“修复脸部”；正确五槽 `15354/864/900/228/390` |
| i03/i04 | face 无贴图，日志报缺 `eye_iris`/`eyebrow` | v1.1.12 | 点“修复脸部”；i 体型回退 `pc_i_ld_eyes`，眉毛已烘进 face |
| B01 裸模 | 眼球槽存在但无面（80/20 权重混合） | nude 流程 | `nude:b01` 自动处理，worker 有 `eye > 0` 硬校验 |

---

## 10. 测试

`tests/` 下是 Blender 3.6 无头回归。**5 个合成 fixture 测试**无需任何素材：

```powershell
cd E:\code\othercode\ripper_tpose\scripts\riseoferos
& "D:\Program Files\blender-3.6.15-windows-x64\blender.exe" --background --factory-startup --python tests\test_head_material_semantics_blender.py
```

同样方式可跑 `test_texture_aliases`、`test_body_texture_variants`、
`test_xps_alpha_slots`、`test_fbx_missing_bind_compat`。每个测试成功时最后打印
`*_TEST=PASS` 标记。

`test_prune_exports.py` 是**纯 Python**、不需要 Blender：

```powershell
python tests	est_prune_exports.py
```

> **⚠️ Blender 在 Python 异常后仍可能以退出码 0 结束**，判断通过与否必须看
> `*_TEST=PASS` 标记，不能只看退出码。

**3 个集成测试**需要 `--` 之后传真实素材路径与期望值（按各文件头部的 assert 提示）：

| 测试 | 参数 |
|---|---|
| `test_face_family_matrix_blender.py` | `<fbx> <贴图目录> <face图> <eye图> <槽面数json> <transparent\|textured> [brow图]` |
| `test_i_family_materials_blender.py` | `<i体型fbx> <贴图目录> <期望face图名> <期望face面数>` |
| `test_source_texture_hint_body_blender.py` | `<pc_i03_hd.fbx> <i03贴图目录>` |

`test_fbx_missing_bind_compat` 也接受可选 `<E06 FBX> <贴图目录>` 做真实导入集成。
期望基线（面数矩阵）见[避坑手册](../../docs/roe-material-pitfalls.md)的回归矩阵表。

---

## 11. 当前部署速查（远程游戏机 haoni）

| 内容 | 位置 |
|---|---|
| 仓库同步副本 | `E:\code\othercode\ripper_tpose`（脚本在 `scripts\riseoferos\` 下，成对齐全） |
| 提取脚本副本 | `E:\tools\extract_character.ps1` + `convert_fbx.py`（从仓库复制；**只有这两个文件，`nude:<id>` 在这份副本上不可用**——裸模请在仓库目录运行，或把 §1 列出的脚本成组补齐） |
| 插件（已装） | `C:\Users\haoni\AppData\Roaming\Blender Foundation\Blender\3.6\scripts\addons\roe_xps_addon.py` |
| XNALaraMesh | 同上 addons 目录下 `XNALaraMesh-master\` |
| 提取输出 | `D:\roe_exports\<角色>\` |
| 裸模产物 | `D:\roe_exports\nude_materials\` |
