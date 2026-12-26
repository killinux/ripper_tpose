# Rise of Eros：用游戏自己的材质数据导出高精度 .blend

> 2026-09-27。起因：用户问 riseoferos 现在导出的模型是不是精度最高的，Blender 里能不能更高。
> 先拿 Inase（a01）做了试验，用户确认后改了批量导出脚本，再用新脚本导出了 g05（Luf）。
> 仓库里只有脚本和说明；材质数据、贴图、导出物都不进仓库。

## 0. 结论

- **几何已经是最高的**：用的是 HD 模型；游戏里的网格没有压缩；每个顶点最多 4 根骨骼权重，游戏数据本来就是 4 根；
  游戏本身没有形态键。导出的 .blend 顶点数、自定义法线和游戏完全一致。
- **贴图分辨率也已经是最高的**：身体 2048，服装部件最高 4096，解码无损。
- **差在材质**。游戏每个部件都有颜色、法线、MGAC 三张图，脸上还有细节法线，头发有自己的法线、发丝遮蔽和发色，
  原来的 .blend 只接了颜色贴图。现在这些都用上了：
  - `.blend` 和预览图用完整材质；
  - XPS 带上颜色、AO、法线、高光四张图（XNALara render group 24 / 25）；
  - PMX 的颜色贴图里烘进发色和 AO；
  - GLB 不变。
- **顺带修正了发色**：头发颜色是 `_BaseColor` 乘上一张灰色贴图。原来没乘，Luf（g 家族）的头发一直是浅灰，
  游戏里是深棕。Inase 的发色系数接近白色，所以看不出区别。

## 1. 精度检查（a01_hd，UnityPy 读游戏包，对比已导出的 .blend）

| 项目 | 游戏数据 | 原来的 .blend |
|---|---|---|
| 网格 | HD：身体 18,585 / 头 8,708 / 头发 12,594 个顶点（LD 约三分之一），`m_MeshCompression = 0` | 用的 HD，顶点数完全相同，自定义法线保留 |
| 骨骼权重 | 每顶点最多 4 根，没有 `m_VariableBoneCountWeights` | 最多 4 根（头发 3 根） |
| 形态键 | 0 | 0 |
| UV / 顶点色 | 头部另有 UV1、UV2 和顶点色 | 顶点色在，UV1 / UV2 在 FBX 转换里丢了（材质用不到） |
| 贴图 | DXT1 / DXT5，2048–4096 | PNG 无损解码，分辨率相同 |
| 材质 | 颜色 + 法线 + MGAC，皮肤、头发、眼睛另有专用贴图 | **只有颜色贴图** |

## 2. 游戏的材质数据

- **真正的材质不在模型预制体上**。预制体的渲染器挂的是占位材质 `default_material_armor`
  （`chara_mat_armor__system_share_prelude.ab`），运行时才换成真正的材质。真正的材质在：
  - `chara_mat_armor_pc_<id>_hd & ld_hd.ab`：身体、皮肤；
  - `chara_mat_bare_pc_<家族>_common_head*.ab`：脸、眼睛、眉毛、头发、泪膜；
  - `chara_mat_bare_common_prelude.ab`：牙齿。
- 各家族的包名不一样（a 家族叫 `…_head_tutorial`，g 家族叫 `…_head_prelude`），所以按规则找包，不写死名字。
- 发丝遮蔽、头发法线、皮肤细节法线、皮肤 LUT、眼白、眼睛遮蔽、虹膜遮罩这 9 张公共贴图都在
  `chara_tex_bare_common_prelude.ab`。这个包名里没有角色 ID，原来的提取脚本不会去读它。
- 通道含义都在渲染图上核对过：
  - **法线**：Unity DXT5nm，R 恒为 1，G = B = Y，A = X。要重建 Z，转成标准 RGB 法线；
  - **MGAC**：R 金属度（只有金饰是白的）、G 光滑度、B 环境光遮蔽，A 和 G 几乎一样（相关系数 0.98–0.997）；
  - **头发**：`_BaseMap` 是 512 的灰色贴图（alpha 做裁切），颜色来自 `_BaseColor`；
    公共 `hair_rgbx_MGA` 的 R（= B）是发丝遮蔽，和颜色贴图的裁切区域一一对应；
  - **2026 版头发**（c09_outfit1 起，12-11 更新的 g03_outfit1、m04 也是）：`_BaseMap` 是带颜色的贴图，另一张
    `_SpecularOcclusionShadowMaskMap`（文件名 `…_hair_rgbx_MGAC`）按名字顺序 R 高光遮罩（发根暗、发梢亮）、
    G 发丝遮蔽（和旧版 MGA 的 R 一样）、B 阴影遮罩（发片的形状，旧版 MGA 的 G）；关键字 `_TRANSMISSION`，
    参数 `_AnisoHairParam1/2`。没有 `_ShiftNoiseMap`、没有 `HAIR_AM`（2026-12-12 才认出来，见第 5 节末尾）；
  - **皮肤**：有 `_SkinLutMap` 和 `_TranslucentColor`（透光）；
    脸的 `_DetailNormalMap` 是 256 的毛孔法线，平铺 70 倍（裸体身体 120 倍），强度 0.4；
  - **眼睛**：程序化着色器，用虹膜、眼白、遮罩、视差等参数。
- **颜色是 sRGB**：Unity 把材质颜色按 sRGB 存，在线性色彩空间里转成线性再交给着色器。
  Blender 的颜色插口吃线性值，所以要先转换。g 家族的发色系数 (0.54, 0.41, 0.41) 转成线性是 (0.25, 0.14, 0.14)，
  高光色 (0.88, 0.62, 0.43) 也是暖色，和棕发对得上（Inase 的高光是白色，银发）。
- **a01 自己的脸部颜色贴图**：运行时的头部包 `chara_tex_bare_pc_a_common_head.ab` 里只有 `pc_a01_hd_face`，
  和公共的 `pc_a_nk_face` 只差头皮颜色：前者是浅色，配她的银发；后者是深灰带发际线。给 a01 用它自己的这张。

## 3. 做法

```
游戏包 ──hq_material_data.py（系统 Python + UnityPy）──> <缓存>\<id>.json + textures\*.png（+ __nrm.png）
                                                              │
FBX ──插件挂颜色贴图材质──> 场景 ──hq_materials_blender.apply()──> 游戏完整材质 ──> 预览图、.blend
                                                   └──revert()──> 颜色贴图材质 ──> XPS / GLB / PMX（和以前一样）
```

- `hq_material_data.py`：
  - 选包：名字含 `pc_<id>`、`pc_<家族>_common`，以及公共 bare / armor / system 包，加上配对的 `chara_tex_*` 包；
    10-04 起再加游戏包清单 `Manifest.ab` 里这些材质包依赖的贴图包（别的角色的也算，见下面「槽挂错材质的修正」）；
  - 选材质：按名字（插件从 FBX 存下来的材质名），或者按它用的颜色贴图；同名材质出现两次（HD 和 LD 头部）时，
    取贴图更大的那个；
  - 只解码选中材质用到的贴图，法线另存一份标准 RGB 版 `<名字>__nrm.png`；
  - 缓存：每个角色一个 `<id>.json`，`textures\` 所有角色共用，原子写入，并行跑也安全。
  - 套装（2026-10-01 起）：再读 `accessory_components_pc_<id>_suit_*`（材质）+ `chara_tex_components_pc_<id>_suit_*`
    （贴图），魔化（fm）套的共用部件读 `accessory_components_common_*`。腿环、臂毛、腿毛这些老部件在
    `accessory_<8 位哈希>_common_<部件>.ab` 里，按颜色贴图名 `Common_<部件>_rgbx_Albedo` 找；
    fm 这一组整组读（8 个小包）：臂毛的贴图放在 `…_common_fmmleghair_obj001` 包里，按名字对不上。
    查过的部件记在 `<id>.json` 的 `pieces` 里，同一角色后面再跑别的套装也不会把它们丢掉。
  - **名字不能当身份**（schema 4，2026-10-01）：
    - 贴图：g01 HD 服装的 MGAC 也叫 `pc_g01_nk_body_rgbx_MGAC`，和裸体身体自己的那张同名。原来按名字只解码先遇到的那张，
      g01 的套装和裸模身上就套了服装的 MGAC，皮肤上一块块深色斑。秘书装的胸罩，不透明版和透明版也是两张同名贴图。
      现在每个槽记下它真正引用的对象（`source` = CAB + path_id）；一个名字下有内容不同的几张图时，
      材质用自己那张，存成 `<主干>__<md5 前 8 位>_rgbx_<类型>`，写进 `overrides`。内容相同的拷贝照旧用原名。
      全游戏跨包同名而内容不同的贴图有 35 个：HD / LD 两份、几个角色的套装部件、g01 这张，见 §6；
    - **只差大小写也算同名**（2026-10-02）：`textures\` 是 Windows 文件夹，不分大小写。
      k01 战斗装的 `Clara_Eyemask_…` 和圣诞装的 `Clara_EyeMask_…` 是同一个文件，战斗装的眼罩就成了圣诞装的黑眼罩。
      现在按不分大小写分组判断；全游戏只有 k01 的眼罩和袖子两组；
    - 材质：两个套装可以有同名部件（g01 睡衣和瑜伽服都有 `Rouffe_Underwear_obj001`，一件黑蕾丝、一件白色运动款），
      原来只留贴图大的那个，瑜伽服就用了睡衣的。现在每个套装自己的定义另存一份 `<材质>@<套装>`，
      `pick_material()` 在 `pc_g01_yoga.blend` 里优先选 `…@yoga`。
- `hq_materials_blender.py`：
  - **槽对应游戏材质**：以槽的颜色贴图为主键，去找 `_BaseMap` 是这张图的游戏材质。插件存的材质名
    （`roe_source_materials` 加每个面的 `roe_source_material_index`）只用来决胜负：身体和皮肤用的是同一张颜色贴图。
    g05 的头发就没有存名字，只能靠颜色贴图找到。10-04 起，存的名字指向的材质和按贴图找到的不一样时，多数情况以存的名字为准，
    见下面「槽挂错材质的修正」；
  - **材质构建**：
    - pbr：颜色 × `_BaseColor` × AO，法线，金属度 = R × `_Metallic`，粗糙度 = 1 − G × `_Smoothness`，
      高光 = 0.5 × AO；
    - 皮肤：pbr 加次表面散射，脸再加细节法线，和主法线在切线空间用 UDN 方式合成；
    - 头发：颜色 × 发色 × 发丝遮蔽，alpha 按 `_Cutoff` 裁切，加头发法线；
    - alpha 测试、透明、自发光按游戏的开关处理。插件原来设成透明的槽，保留它的混合设置；
  - 眼睛、眉毛 / 睫毛保留插件原来的材质，只换贴图（2026-10-02，见下一条）；泪膜不动。
- **眉毛 / 睫毛和虹膜照游戏的着色器**（2026-10-02，用户说 pc_m01_nk 的睫毛不对）：
  - 先排除了数据问题：m01 的睫毛贴图和游戏包里解出来的逐像素相同；睫毛片就是游戏头部网格的眉毛子网格
    （996 个三角形，其中 22 个是游戏里重复画两遍的，Blender 导入时去掉了）；UV 和贴图上的笔触对得上。
    除 a 以外的 10 个家族用的是同一种睫毛画法（一簇簇粗的），m01 和 g01、d01 看起来一样。
  - 差在着色。插件给睫毛的颜色压到 0.55、alpha 乘 1.5，m 家族的睫毛贴图本身就是深棕，结果成了一排黑刺。
    游戏的 `Pinkcore/Heros/Eyebrow`（格斗游戏工程的 `RoeEyebrow.shader` 从编译后的代码读出来的）是：
    颜色贴图 × `_BaseColor` × 0.96 的 Lambert，不加高光；`_ALPHAPREMULTIPLY_ON` 先把颜色乘一次 alpha，
    混合 `SrcAlpha / OneMinusSrcAlpha` 再乘一次：画出来是 颜色 × alpha² 盖在 脸 × (1 − alpha) 上，
    笔触边缘发暗，眉毛读起来更浓（c 家族 `SrcBlend = One`，只乘一次）。
  - 眼睛：游戏的 `Pinkcore/Heros/Eye` 把虹膜乘 `_IrisColor`（按它的 alpha 混合）。55 个眼睛材质里 31 个有染色，
    原来全没乘：m 家族的虹膜贴图是浅蓝，游戏里乘 (0.59, 0.32, 0.59)（线性 0.31 / 0.09 / 0.30）成了深紫，
    抽卡视频里 Miyahi 就是紫红色的眼睛；c 家族偏红，j 偏粉，g 偏暖黄，e05 / h04 / m03 / a07 / k07 也都有明显的色调。
  - 做法：`apply()` 碰到插件的 `lash` / `brow` 槽，按游戏材质（按颜色贴图找到的 `pc_<家族>_nk_eyebrow`）
    把贴图算成 颜色 × alpha（线性空间里乘，再转回 sRGB），存成 `<缓存>\export\<游戏材质>__stroke.png`，
    材质里去掉插件的加深 / alpha 增益，高光 0、粗糙度 1。普通的直通 alpha 混合画这张图，就正好是游戏的结果，
    所以 .blend、PMX（MMD）、XPS（XNALara）都直接用它。`eye` 槽按虹膜贴图（或 FBX 里记的材质名）找到游戏的眼睛材质，
    虹膜乘 `_IrisColor` 存成 `<游戏材质>__iris.png`；PMX / XPS 的眼睛是从这张烘出来的。
  - 原贴图留在 .blend 里（假用户），材质上记 `roe_hq_source_image`，再跑一次（`--rebuild`）还是从原图算，不会叠乘。
    报告里多了 `strokes` / `irises` 两项。
- **高光也要压 AO**：领口内衬的光滑度是 0.9、AO 是 0.55。只压底色的话，它会把整片灰色天空反射出来，
  深红皮革变成灰色。游戏也会压间接高光，所以高光也乘上 AO。
- **槽挂错材质的修正**（2026-10-04，用户：「处理其他的挂错材质的模型」）。10-03 的普查发现，124 个主模型里有 32 个，
  部分槽用的不是游戏记录的材质。查下来是三个原因：
  1. **按颜色贴图名配材质会配错**。插件按名字给槽挂贴图，对不上就挂别的：
     - 头发网格上的槽都挂头发贴图：a08 的发圈、f09 和 h09 的服装件、h01 的头皮片；
     - 名字对不上就挂网格的第一张图：b04 的毛线，材质叫 `pc_b04_hd_yam`，贴图叫 `pc_b04_hd_yarn_…`；
       f08 的羽毛用的是 f04 的贴图；
     - e05 的尾巴错开了一格；
     - j07、b14 主模型的头发挂的是 outfit1 的头发贴图。

     现在由 `source_material()` 判断，它取代了只管头发网格的 `hair_piece_source()`。FBX 记下的游戏材质名
     （`roe_source_materials`）在三种情况下优先：
     - 它是有光照的材质（pbr / 皮肤 / 头发），颜色贴图又和按贴图找到的那个不同；
     - 它没有颜色贴图（玻璃、发光件），而按贴图找到的那个有；
     - 颜色贴图一个都没对上（e08 的头发、j06 的武器、e10 的透明层），而它是有光照的材质。

     两种槽不动：
     - 插件自己的头部槽（face / eye / lash / brow / eye_overlay）。这些槽存的名字不可靠，e04 的脸就记成了眉毛；
     - 按贴图找到的是家族脸部材质的槽。裸模的脸并在身体网格里，l01 裸模的脸记成了 `pc_l_nk_body`。

     还有一类原来被跳过：只有颜色贴图、但用的是有光照着色器的材质（关键字 `DIRECT_SPECULAR`），即 b04 的毛线、
     a01 的玻璃鞋、e10 的透明层。它们原来和眉毛一起被当成「只有颜色贴图、保留」，现在按 pbr 建。
  2. **游戏里有材质引用别的角色的贴图包**。游戏自带的包清单 `Manifest.ab` 是一个 MonoBehaviour，`m_Keys` / `m_Values`
     列出每个包依赖哪些包，0.2 秒就能读完。清单里有 32 个材质包依赖别的角色的贴图包：
     - k06 的头发用 k04 的贴图。游戏里她是银白发，我们原来导出的是粉色；
     - e06 的头发用 d 家族的贴图，e08 的用 e05 的；
     - i 家族的眼睛和眉毛用 h 家族的贴图，j 家族的用 d 家族的；
     - 还有一批身体的自发光遮罩。这批材质的自发光本来就关着，看不出差别。

     原来只按名字选包，这些槽读出来是空的。现在 `hq_material_data.py` 的 `manifest_deps()` 读这份清单，
     把每个材质包依赖的 `chara_tex_*` 一起加载。缓存升到 schema 5，114 个 `<id>.json` 10-04 全部刷新过。
  3. **玻璃和发光件没有颜色贴图**。Unity 在这种情况下用默认的白图，颜色就是 `_BaseColor`。插件给它们挂了身体贴图，
     画成了不透明：
     - h06 的透明雨衣成了「黑夹克 + 皮肤色外套」，因为雨衣的 UV 正好落在身体贴图的夹克和皮肤区域；
     - c05 的眼镜成了金色墨镜；
     - d04 法杖上的球贴着条纹。

     `flat_kind()` 认出这类材质：透明的叫 glass，不透明的叫 flat。游戏的玻璃用的是 URP Lit 的预乘透明
     （`_ALPHAPREMULTIPLY_ON`，混合方式 `One / OneMinusSrcAlpha`）：漫反射乘 alpha，反射不乘。所以 `_BaseColor`
     alpha 为 0 的镜片，只看得到反光。

     .blend 里照这个做（`keep_reflections()`）：
     - 表面按 alpha 在两者之间混合：一边是透明 + 反射 + 自发光，另一边是完整的 BSDF；
     - 反射是一个金属 BSDF，颜色用材质的 F0：非金属是 0.04 灰，金属是本色，按金属度混合；
     - 粗糙度和法线跟主 BSDF 一样；
     - 混合模式 BLEND，不投影。

     h06 雨衣自己的贴图是一张彩虹色的全息塑料图，金属度 0.53，所以反光是彩虹色的。
  - **XPS / PMX**：
    - 透明材质的 alpha 再乘上 `_BaseColor` 的 alpha。
    - 这两种格式画不出反光，预乘玻璃的 alpha 是 0 就会整个看不见，所以至少留 `GLASS_ALPHA` = 0.25。
      这个值用环境变量 `ROE_GLASS_ALPHA` 调（导出时也认它），设好以后重出模型，受影响的贴图会自动重算。
    - 没有颜色贴图的材质导出 8×8 的纯色图，发光件用自发光的颜色。
    - 每个材质都会有 bump 图，没有法线的给一张平的。render group 24 / 25 要四张图，原来缺的那张会写成 `missing.png`。
    - 这些透明槽在 XPS 里进 alpha 组：`apply()` 在材质上记 `roe_hq_alpha`，范围由 `xps_alpha()` 决定，包括无贴图的玻璃，
      以及 `_BaseColor` alpha 小于 1 的透明材质。插件的 `roe_xps_render_group()` 见到这个记号就给 7（→ 25）。
  - 每个材质的导出贴图是用哪些输入做的，记在 `<id>.json` 的 `export_signatures` 里。输入一变就重算，
    比如清单补上了贴图，或者 alpha 规则改了。
- **worker 接入**（`export_character_model_blender.py` 里几处小改动）：
  1. 挂完插件材质后调 `apply()`；
  2. 预览图和 `.blend` 用新材质；
  3. 写完 `.blend` 调 `revert()` 换回插件材质再导 XPS / GLB；
  4. PMX 之前调 `use_pmx_textures()`，把颜色贴图换成烘好的那张；
  5. 结果里多一个 `hq_materials`，批量脚本写进 manifest 的 `hqMaterials`，控制台打印一行。
- **XPS / PMX 的贴图**：它们跑不了节点，由 `hq_material_data.py` 预先算好，放在 `<缓存>\export\`：
  - XPS 颜色 = 颜色贴图 × `_BaseColor`（在线性空间里乘，再转回 sRGB；头发的 alpha 保留）；
  - XPS lightmap = 和 .blend 一样强度的 AO；
  - XPS bump = 法线，绿通道翻转。XPS 文件头默认的切线空间标志就是反 Y（XPS Tools `flagsDefault`）；
  - XPS specular = √（光滑度 × `_Smoothness`）。XPS Tools 读回时按 粗糙度 = 1 − spec² 解释，正好对上；头发给 0.35；
  - PMX 颜色 = 颜色 × `_BaseColor` × AO。
  - `apply()` 把这些路径记在材质的 `roe_hq_xps` / `roe_hq_pmx` 属性上。插件导 XPS 时读到 `roe_hq_xps`，
    就把这四张图接到 XPS Shader 的 Diffuse / Lightmap / Bump Map / Specular 插口，渲染组改成 24（透明的 25），
    高光强度 0.4；没有这个属性的槽（眼睛、睫毛、眉毛）照旧。
- **插件按钮**：`roe_xps_addon.py` 新加「**2.5 游戏原始材质（高精度）**」，调的是同一个 `apply()`，
  手动和批量结果一样。
  - v1.1.15 起导入的 PMX 也能点。mmd_tools 把 `pc_a08_hd.pmx` 的模型叫成 `Pc A08 Hd`（网格 `Pc A08 Hd_mesh`），
    按钮依次从网格名、父物体（MMD 根）、FBX 路径、.blend 文件名认角色，都没有再看贴图名。
  - 遇到 MMD 模型就原地加（`in_place=True`，和 ROE Game Materials 插件一样），刚体 / 关节网格跳过。
  - v1.1.14 只认以 `pc_<字母><数字>` 开头的 FBX 网格名，导入 PMX 后点会报「认不出角色代号」。
- **失败处理**：这一步出错不会让模型失败，该模型保留颜色贴图材质。

## 4. 验证

| 模型 | 结果 |
|---|---|
| a01（试验，`E:\game_export\RiseOfEros\_hq_trial\pc_a01_hd\`） | 5 个槽换成游戏材质（身体、皮肤、脸 ×2、头发），眼睛 / 睫毛 / 眉毛 / 泪膜保留；顶点数不变；12 张贴图全部打包 |
| g05（批量脚本 `-Only g05 -Format blend -Force`，42 秒） | `hq materials: 6 slots, kept 4, errors 0`；.blend 31.9 → 77.6 MB，15 张贴图全部打包 |
| g05 全流程第一版（blend + XPS + PMX，写到临时目录） | PASS，32 秒；那时 XPS / PMX 还用颜色贴图材质，贴图和原产物完全相同（各 6 张），PMX 撕裂 0、付与顺序错误 0 |
| g05 XPS / PMX 带游戏材质（`_hq_trial\pc_g05_hd\export\`，24 秒） | XPS Tools 读回：身体 / 皮肤 / 脸 = render group 24，头发 = 25，每个都有 Diffuse / Lightmap / Bump / Specular；眼睛 5、睫毛眉毛 7 不变。mmd_tools 读回：6 个槽用的都是烘好的颜色贴图，眼睛 / 睫毛 / 眉毛不变；撕裂 0、付与顺序错误 0 |
| 手动流程（插件按钮 1 → 2 → 2.5 → 清理 + 打包 → 保存 → 3，无头跑） | 全部 FINISHED；2.5 换了 6 个槽；导出的 XPS 带齐四张图 |
| a08 全格式（`_hq_trial\pc_a08_hd\export\`，blend + XPS + PMX，91 秒） | PASS；7 个槽换成游戏材质（身体 ×2、皮肤、脸、头发 ×3），保留 4，错误 0；PMX 烘了 5 张颜色贴图，mmd_tools 读回无误。和 09-06 的旧 PMX 比：顶点同为 53,213；表情 9 → 58（面部表情插件）；关节 75 → 103（裙子格子物理）。胸部仍是模板 A，旁边另有 `pc_a08_hd_bustB.pmx`（`tune_bust_pmx.py` 默认值：下垂 15°、±25°）。对比图 `_hq_trial\pc_a08_hd\pmx_old_vs_hq.png` |
| 2.5 按钮点在导入的 a08 PMX 上（v1.1.15） | 认出 a08，原地换 7 个材质，激活游戏材质输出，`mmd_base_tex` 不变；a08 的 FBX 手动流程照旧全部 FINISHED |
| 全部主模型（10-01，blend + XPS + PMX） | 124 PASS / 0 失败（另 18 个 NOMESH）；700 个槽换成游戏材质、保留 499、错误 0；归档 464/464 自检通过 |
| a / g / j 的套装 + 裸模（10-01，就地升级） | 22 套 + 5 个裸模逐槽检查：全部是游戏材质或该保留的槽，没有灰色占位、没有缺贴图的睫毛；预览逐张看过；归档 51 个文件，自检 150/150。对比图 `_hq_trial\suits_agj\`（魔化耳朵、偶像装双丸子和睫毛、g01 皮肤斑块、22 套总图） |
| a / g / j 的套装 + 裸模 PMX（10-01） | 26 个（22 套 + 4 个裸模）全部 PASS：撕裂 0、付与顺序错误 0、表情 58、胸部物理两侧、头发物理；26 个胸部 B 版；PMX 里引用的贴图全部存在（第一轮 3 个裸模的睫毛贴图是 C 盘死路径，已修）；衣服顶点被头发链拽住的扫描 0；26 个用 mmd_tools 读回渲染逐张看过；冷艳主管 PMX 和 .blend 预览对比无差异 |
| 同名贴图核对（schema 4） | a/g/j 36 个角色的数据重读：需要各用各贴图的只有 g01（身体 MGAC、3 套内衣 / 胸罩）、g10（HD / LD）、j07 / j10（`_DissolveMap`，Blender 材质不用）。a/g/j 主模型实际用到的贴图和应有的逐张比对一致 |
| 槽挂错材质（10-04，新规则先普查再重建样本） | 普查了 199 个文件：124 个主模型、61 套、14 个裸模，h、i 的套装和裸模不在内。结果是 26 个主模型和 a01 婚纱要换材质；另有 3 个（b08_outfit1、j05、j01 defeatgod）只有 XPS / PMX 的透明度要改。先在临时目录重建了 10 个样本（D 盘原文件不动），逐个和游戏抽卡视频的截图对照，全部对上：h06 透明雨衣、c05 透明眼镜、d04 发光球、b04 毛线、e05 狐尾、k06 银发（原来粉色）、j07 粉发（原来蓝色）、e04 紫毛（原来粉色带斑点）、b14 黑发（原来白粉色）、f08 黑羽毛。对比图在 `_hq_trial\挂错材质修正\`，每张三行：改前、改后、游戏视频。c05 / h06 的测试 XPS：玻璃在 render group 25，四张图齐全；测试 PMX：玻璃贴图 alpha 0.25，雨衣 0.12 |
| 槽挂错材质的批量重出（10-04） | 30 个点名的模型，加上顺带重出的 b14_outfit1、j07_outfit1，共 32 个，全部成功（`export_hq.py`，一次一个，约 25 分钟）。归档自检 96/96，画廊 1060 个链接，缺 0。e06 由粉发变金发、e08 变银灰发，都和游戏视频对上了。重出后跑 `hq_slot_survey.py`：这 32 个和全部 199 个文件都没有要改的槽。预览总览图：`_hq_trial\挂错材质修正\批量重出_预览总览.jpg` |
| m01 裸模的睫毛和虹膜（10-02，`export_hq.py pc_m01_nk_bs --archive`） | `strokes` 2（睫毛、眉毛 → `pc_m_nk_eyebrow__stroke.png`）、`irises` 1（`pc_m_nk_eyes__iris.png`）；PMX 两版的睫毛 / 眉毛都引用新贴图，烘好的虹膜取样 (71, 42, 87)；XPS 读回睫毛 / 眉毛是新贴图；撕裂 0、表情 58。和游戏抽卡视频同样像素大小对比：睫毛从黑刺变成棕色，眉毛有发丝，眼睛从浅蓝变成紫色 |

对比图（同一套灯光：预览用的灰色世界 + 两盏太阳光，Eevee）：`_hq_trial\pc_a01_hd\compare_old_vs_hq.png`、
`_hq_trial\pc_g05_hd\compare_old_vs_hq.png`。看得出的区别：
- 衣服的皮革纹理、缝线、褶皱出来了，金饰有金属感；
- 皮肤有毛孔和透光，嘴唇有光泽；
- 头发的发丝有层次；
- Luf 的发色从浅灰变成深棕。

g05 原来的 .blend 和预览图备份在 `D:\roe_exports\_hq_materials\_old\g05\`。

## 5. 用法

```powershell
cd E:\code\othercode\ripper_tpose\scripts\riseoferos
.\export_character_models.ps1 -Only g05 -Format blend -Force     # 只重做 .blend + 预览，XPS / PMX 不动
.\export_character_models.ps1 -Format blend -Force               # 全部重做 .blend（XPS / PMX 不受影响）

# 单独升级一个已有的 .blend
& $blender -b --factory-startup <旧.blend> --python hq_materials_blender.py -- <新.blend>

# 只看材质数据
python hq_material_data.py g05 --out E:\game_export\RiseOfEros\_meta\_hq_materials --all

# 改了规则或数据以后：哪些模型的哪些槽重出会换材质（只读，不导出；2026-10-04）
python hq_slot_survey.py                      # 全部主模型 / 套装 / 裸模（h、i 的套装裸模除外）
python hq_slot_survey.py b04 pc_a01_marry     # 只看这几个

# 套装 / 裸模（就地升级，--preview 重出预览图）
& $blender -b --factory-startup D:\roe_exports\j01\blend\pc_j01_idol.blend `
    --python fix_suit_slots_blender.py --python hq_materials_blender.py -- D:\roe_exports\j01\blend\pc_j01_idol.blend --preview
# 已经升级过的文件：再跑一次只补还是颜色贴图的槽；数据修过以后加 --rebuild 全部重建

# 套装 / 裸模的 PMX（和主模型同一套转换）+ 胸部 B 版
& $blender -b --factory-startup D:\roe_exports\j01\blend\pc_j01_idol.blend `
    --python export_suit_pmx_blender.py -- D:\roe_exports\j01\blend\pmx\pc_j01_idol\pc_j01_idol.pmx
python ..\mmd_physics\tune_bust_pmx.py <.pmx> <同目录>\pc_j01_idol_bustB.pmx

# 套装 / 裸模的 XPS（2026-10-02，和主模型同一个导出：RG 24 / 25 + AO / 凹凸 / 高光）
& $blender -b --factory-startup D:\roe_exports\j01\blend\pc_j01_idol.blend `
    --python export_suit_xps_blender.py -- D:\roe_exports\j01\blend\xps\pc_j01_idol\pc_j01_idol.mesh

# 上面几步一条命令（推荐）：重拼 → 修槽 + 游戏材质 → PMX + 胸部 B 版 → XPS，--archive 再归档到 E 盘 + 画廊
python export_hq.py pc_j01_idol --archive
python export_hq.py --list                 # 每个模型在 E 盘缺什么；--todo --skip h,i 把缺的都做了
```

`export_hq.py` 的全部用法见 `scripts/riseoferos/README.md` §8.5。

`export_suit_pmx_blender.py` 调主模型的 `export_pmx()`：Convert_to_MMD5 骨架、胸 / 布料 / 头发物理、58 个表情、撕裂门禁、
付与顺序回读。转换前补三步，`.blend` 不保存：
- 高清材质换成烘好的 PMX 颜色贴图（`roe_hq_pmx`），和主模型导 PMX 时一样；
- 眼睛槽按材质名 `eye` 找，烘成贴图。套装的头在身体网格上，眼睛不在主模型的第 1 槽；
- 挂在骨头上的部件改成 100% 蒙皮到那根骨。mmd_tools 只写顶点权重，不认物体父级。

打包在 `.blend` 里、原文件已经不在的贴图，会先写到 PMX 旁边。裸模的睫毛贴图指向一个删掉的 C 盘临时目录，
不这样做 PMX 里会存一个死路径。游戏本身给服装做了胸部骨骼权重（马甲、胸罩、外套都有），所以服装会跟着胸部物理动。

`fix_suit_slots_blender.py` 补 10-01 之前拼好的套装 / 裸模的问题，放在升级前面跑，没问题的文件什么都不改：
- i / j 族的睫毛、眉毛卡片是透明的（插件 v1.1.16 之前），按 `EYEBROW_TEXTURE_FAMILY` 换上 h / d 族的贴图；
- 魔化耳朵 `FMRear_L/R`：存根里它的材质指向 `chara_mat_bare_pc_f01_fm_nk.ab` 的 `pc_f01_fm_nk_face`，拼装没读这个包，
  所以是灰色。各家族脸部贴图的布局相同，连尖耳朵那块都有，所以换成本套装自己的脸部材质；
- 魔化部件（耳朵、两对角、光环、臂毛、臂环、腿环、腿毛）的顶点都是按 f01 的身材建的，拼装不论哪个角色都放在 f01 身上的位置。
  每件按挂它的骨头（头、上臂、前臂、大腿、小腿）相对 f01 的差平移，再改挂到那根骨头上（2026-10-02；10-01 只挪了耳朵），
  见 [roe-suit-assembly.md](roe-suit-assembly.md)「2026-10-02：魔化部件是按 f01 的身材建的」；
- 魔化身体（e01、f01、g01 魔化套和魔化裸模的底模）的脸、头发和魔化耳朵还挂着家族共用贴图（`pc_f_nk_face/_hair`）的，
  换成该角色的魔化贴图（`pc_f01_fm_nk_face/_hair`），游戏材质那一步就会选中魔化材质：f01 魔化身体自带的角在普通脸部贴图里
  是灰米色的一块，叠上游戏 AO 发黑；魔化脸的肤色更红、头发更浅（2026-10-02）。
  **2026-10-25 修**：这一步原来每换一个槽就新建一个材质，名字都叫 `face` / `hair`。插件的 `albedo_mat()` 建材质前会先删掉
  同名的，于是前面已经换好的槽、还在共用那个材质的槽都跟着变空，只有最后一个槽留住。
  e01、f01 魔化套的两只耳朵（物体名排在身体前面）就这样成了「没有材质」：Blender 里是默认白色，e01 的预览里白耳朵很显眼；
  f01 的魔化身体自带一对位置相同的耳朵，挡住了，看不出来。现在先收齐要换的槽，每种材质只建一次（合成场景复现过：
  耳朵和脸共用家族 `face` 时，旧版换第一个槽就报 `StructRNA of type Material has been removed`，换下的材质已被删掉；
  新版两只耳朵和脸、头发都换成魔化贴图）。
  E 盘这两套的 .blend / PMX / XPS 还是旧的，重出之前画廊卡片保留「缺图」。在它们的副本上跑一遍修好的脚本，
  两只耳朵都换成了各自魔化脸的游戏材质（`HQ_pc_e01_fm_nk_face__UVMap`、`HQ_pc_f01_fm_nk_face__UVMap`）；
  **2026-10-31 已重出**（用户说都做完）：存档的 .blend 上跑修复 + 游戏材质（`--preview`），再出 PMX、bust B、XPS，换掉 E 盘的，
  旧文件在 `E:\game_export\RiseOfEros\_meta\backup_替换前_20261031\`；画廊两张卡片 `--recheck-slots` 去掉了「缺图」，缩略图换新。
  - 顺带查出一个 bug：游戏材质缓存 2026-10-17 从 `D:\roe_exports\_hq_materials` 搬到了 `E:\...\_meta\_hq_materials`，
    这之前做的 .blend，材质上记的 PMX / XPS 贴图（`roe_hq_pmx` / `roe_hq_xps`）还指向 D 盘。重出时这一步对「上次已经换好」的材质
    原样跳过，导出就找不到烘好的贴图：PMX 的 12 个材质全退回到原始颜色贴图，脸连贴图都没有；XPS 只剩颜色贴图（没有 AO、凹凸、高光，
    渲染组 5/7 而不是 24/25，50 个文件只剩 22 个）。
  - 修：`hq_cache.relocate()` 把不存在的缓存路径换成现在缓存里的同一个文件；`hq_materials_blender.py` 跳过旧材质前先改它记的路径
    （报告里 `relocated_export_paths`，这两套各 60 条），`use_pmx_textures()`、`export_suit_pmx_blender.py` 读路径时也走一遍。
    之后 PMX 0 个退回、XPS 48 个文件（渲染组 24 / 25 回来了）。
  - e01 魔化套的瞳孔从偏绿变成红色：10-02 以后「瞳孔乘游戏的 _IrisColor」这一版第一次用在这个文件上（10-02 那次没重出），按游戏数据算的。
  - e01 的 PMX 关节 23 → 25：头发物理用的是现在的工具。
- 裸模身体缺六槽标记 `roe_nude_slots` 的（8 个）补上：插件导 XPS 靠这个标记认出槽 0 是身体，没有它会把身体当成脸、漏掉眉毛；
- 偶像装双丸子的第 2 个材质槽，游戏里是角色头发 `pc_j_nk_hair`（在 `chara_mat_bare_pc_j_common_head.ab`，拼装也没读），
  原来是灰色，换成头发网格的材质；
- 一点权重都没有的蒙皮部件（a01 婚纱头纱、j01 新年装耳环、j01 降神装面纱）：游戏里它们只绑在自带的物理骨骼上，
  拼装没把这些骨骼接上骨架。现在按 suit.json 的部位骨整体绑定（这 4 个都是 `Bip001 Head`），能跟着头动，没有自己的摆动。
借来的 HQ 材质会复制一份，UV 节点改成部件自己的第一层 UV（部件叫 UVMap，身体 / 头发叫 UV0）。

环境变量：
- `ROE_HQ_MATERIALS=0`：关掉；
- `ROE_HQ_CACHE`：缓存目录。不设时由 `scripts/riseoferos/hq_cache.py` 决定：E 盘存档的
  `E:\game_export\RiseOfEros\_meta\_hq_materials`（有的话），否则 `<导出根目录>\_hq_materials`。
  2026-10-17 起缓存放在 E 盘，清 D 盘不再丢；批量导出和两个 Blender 插件都自动找到它；
- `ROE_PYTHON`：装了 UnityPy 的 Python。

游戏更新后不用手动删：槽要的游戏材质或颜色贴图在 `<id>.json` 里找不到、而游戏里这个角色有比它新的材质 / 贴图包
（安装目录或运行时缓存里 `chara_mat_` / `chara_tex_` / `accessory_components_pc_` / `chara_tex_components_pc_`
开头、名字带 `pc_<id>` 的包），导出时自动重读一次（2026-12-12 起，`hq_materials_blender.newer_bundles`）。
重读会读这个角色的全部包，读完 json 比包新，不会反复重读。贴图本身换了（同名材质换了图）的更新不会触发，
那种还是删掉 `<id>.json` 和那几张贴图。

### 手动操作（Blender 界面）

一次性准备：
- Blender 3.6；
- ROE 插件 `scripts/riseoferos/roe_xps_addon.py`（安装见 `scripts/riseoferos/README.md` §1）；
- 导 XPS 还要 XNALaraMesh（XPS Tools）；
- 系统 Python 装了 UnityPy（本机已装），第 5 步要用。

以 g05 为例：

1. **提取**（没提取过的角色才要做）：
   ```powershell
   cd E:\code\othercode\ripper_tpose\scripts\riseoferos
   .\extract_character.ps1 g05 -ExportTextures
   ```
   结果在 `D:\roe_exports\g05\`。
2. 打开 Blender，删掉默认方块，按 `N` 打开侧栏，切到 **ROE** 页签，工作流选 **ROE**。
3. 填两个路径：
   - 「模型来源」FBX：`D:\roe_exports\g05\pc_g05_hd (1)\FBX_GameObjects\pc_g05_hd\pc_g05_hd.fbx`。
     要用带 `(1)` 的那份，不带的缺材质分区；
   - 「贴图目录」：`D:\roe_exports\g05\_textures`。
4. 点「**导入 FBX**」，再点「**2. 检查并准备材质**」。
5. 点「**2.5 游戏原始材质（高精度）**」。某个角色第一次点要几十秒（从游戏包读材质），之后走缓存。
   底部状态栏会显示「游戏原始材质：换了 N 个槽」。视口按 `Z` 选「材质预览」就能看到法线和金属效果。
6. **保存**：
   1. 文件 → 清理 → 清理未使用的数据（递归）；
   2. 文件 → 外部数据 → 打包资源；
   3. 文件 → 另存为。

   不先清理的话，打包会对 FBX 导入器留下、没人用的图片报「找不到文件」。结果不受影响，但错误一大串。
7. **要 XPS**：「XPS 输出」填一个不在 `D:\roe_exports\<角色>\` 里的路径（重新提取会清空那里），再点「**3. 导出 XPS(.mesh)**」。
   第 5 步点过的话，XPS 自动带上法线、AO、高光贴图。
8. **要 PMX**：用批量脚本最省事，发色和 AO 会烘进颜色贴图。
   ```powershell
   .\export_character_models.ps1 -Only g05 -Format pmx -Force
   ```
   会覆盖 `D:\roe_exports\g05\blend\pmx\` 里的 PMX。手动用 ROE PMX Tools 转的话，PMX 里没有烘好的发色和 AO。

### 导入 PMX 以后在 Blender 里用：ROE Game Materials 插件

用户的动画是在 Blender 里做的：把 PMX 导进来，用 MMD 骨架、物理和 VMD 动作。所以另做了一个独立插件
`scripts/blender_addons/roe_game_materials/`，已经用目录联接装好，勾选后在侧栏 MMD 标签页「ROE 游戏材质」。

- 用法：
  1. mmd_tools 导入 PMX；
  2. 选中模型，点「换上游戏原始材质」；
  3. 「游戏材质 / MMD 着色」可以来回切；
  4. 法线、毛孔、AO、光滑度、金属度、皮肤透光、头发粗糙度的滑块实时生效，1.0 = 游戏原始值。
- 做法：`hq_materials_blender.py` 的 in_place 模式。
  - 在每个 PMX 材质里另加一套 `hq_*` 节点和一个自己的输出节点，切换只改「哪个输出是激活的」；
  - mmd_tools 的节点一个不删。原因是 mmd_tools 改 MMD 材质时，只要发现自己的着色器输出没连着，就会把它连回输出。
    两边一直都连着，它就不会动；
  - 导出 PMX 读的 `mmd_base_tex` 也不变。
- 识别：
  - 贴图名 `<材质>__pmx_diffuse` / `__xps_diffuse` 直接对应游戏材质；
  - 老 PMX 的颜色贴图名在游戏材质的 `_BaseMap` 里查，身体和皮肤共用一张贴图，按材质名里的 skin 区分；
  - 角色代号从模型名或贴图名认。
- 踩到的坑：用 `is` 比较 Blender 的节点永远不成立（每次访问都是新的 Python 包装对象），
  结果两个输出都被设成非激活，Blender 退回第一个。要用 `==` 或按名字比较。
- 验证：
  - g05 bustB PMX：换了 6 个材质，保留 4 个（眼睛、睫毛、眉毛、泪膜）；
  - 切到 MMD 再切回、改 MMD 材质的漫反射色以后，激活的仍是游戏材质输出；
  - 法线滑块 1 → 2 实时生效；
  - 再导出 PMX，7 张贴图和原来一样；
  - 老的 Inase a01 PMX（原颜色贴图名）：换了 5 个材质，身体 / 皮肤分对，脸用了 a01 自己的脸部贴图；
  - 对比图 `_hq_trial\pc_g05_hd\pmx_mmd_vs_game.png`。
- 2026-10-25 修：一个模型上有几个角色的材质；full 的身体；「衣服非表示」。
  - 起因：用户给 `_混搭\a08_full_穿g05衣服_v2`（a08 full 穿 g05 的衣服）换游戏材质，只有 a08 的变了。
    插件只按模型名认一个角色（a08），只读 a08 的材质数据。g05 的 37 个材质（贴图 `pc_g05_hd_body_1__pmx_diffuse`）
    在里面找不到，身体 `pc_a01_nk_body`（家族底模的）也找不到，都留成 MMD 着色：50 个材质只换了 7 个。
  - 修法（in_place 模式，也就是插件）：本角色数据里找不到、贴图名又写着别的角色的材质，去那个角色的数据里找。
    结果是「a08 + a01×2 + g05×37」，换了 46 个。普通 a08 full 从 7 个变成 9 个（多了两份身体）；
    普通 g05 和以前完全一样，四张渲染逐像素相同。批量导出不变。
  - 「衣服非表示」：游戏材质那套节点以前不管 mmd_tools 的透明度，拉表情 a08 自己的衣服也不消失。
    身体也换上游戏材质以后，裸体那份（文件里透明度 0）默认就会露出来，从衣服里透出来。
    现在游戏材质的透明度再乘一个 `hq_alpha_mmd`，接 mmd_tools 着色器的 Alpha：
    - 绑定了表情滑块时，接 mmd_tools 插进来的表情节点（`mmd_bind*`）；没绑定时，就是材质本身的透明度；
    - mmd_tools 解绑、重新绑定时会删掉、新建这些节点，所以 `set_mode()` / `apply_params()` 每次都重新接（`sync_mmd_alpha()`）；
    - 插件换材质前，模型有材质表情就先绑定滑块。
  - 验证：
    - 默认状态两套衣服都显示，裸体那份不露；拉 1 时 a08 的衣服消失，裸体穿 g05，全是游戏材质；
    - 先换材质、再解绑、再绑定、点「游戏材质」，结果一样；
    - 对比图 `_混搭\a08_full_穿g05衣服_v2\游戏材质_改前改后.jpg`。
  - 留下的：b08_outfit1、k03、k07 的 full / 裸体版，身体调过的肤色（tone_match）游戏材质里没有，见插件 README。
- 2026-11-15 修：全量检查找出插件换不上的两类，都改在 `hq_materials_blender.py`。
  - 全量检查是只读的：491 个 PMX 逐个导入、点插件，插件读游戏那一步被拦住；没缓存的角色只读材质定义来比对。见 §6。
  - **j、k、m 三家的全套 / 裸体版（38 个 PMX）：裸体那份身体保持 MMD 着色。**
    - 原因：这三家（还有 l）的裸模身体材质名只写家族字母（`pc_j_nk_body`），定义在家族 01 号角色的包里
      （`chara_mat_bare_pc_j01_nk_tutorial`）。插件按贴图名找别的角色时，只认带编号的（`pc_b01_nk_body` → b01），这个认不出。
    - 修法：`other_cid()` 把 `pc_<字母>_nk_…` 的导出贴图 / 颜色贴图对到 `<字母>01`。眼睛、眉毛、睫毛不算，它们本来就不换。
  - **9 套魔化 fm 套装的腿环、小腿环、手臂毛保持 MMD 着色。**
    - 原因：这些共用小件在单独的包里（`accessory_<hash>_common_fmllegring_obj001`）。`hq_material_data.py`
      要看到小件的颜色贴图名（`Common_FMLlegring_obj001_rgbx_Albedo`）才去读；PMX 里是导出名
      （`Common_Legs_LegsArea_FMLlegring_obj001__pmx_diffuse`），从来没触发。
    - 修法：`piece_albedos()` 从导出名的最后两段拼出颜色贴图名，一起交给数据脚本。读到一个 fm 小件，就会读全部 fm 小件。
  - 验证：真的读游戏，但缓存指到临时目录，E 盘缓存没动。下面每个都只剩眼睛、睫毛、眉毛，错误 0。
    - j02 全套：「j02 + j01×2」，换 8 个；k02 裸体：「k02 + k01×1」，换 4 个；m02 全套：「m02 + m01×2」，换 7 个；
    - a01 魔化：换 12 个（原来 8 个）；k01 魔化：换 5 个；
    - b10 全套、g05 和改前一样，8 个、6 个。
    - 原来就能用的 140 个 PMX 重跑一遍：138 个结果完全一样。另外 2 个是 a01、g01 魔化，现在第一次点要读一次共用小件的包，
      读完就是上面 a01 魔化那样。
  - 同日两处导出漏了贴图的部件补上以后，插件也能换了。比如 j06 的武器：PMX 里补了贴图（`pmx_tools/pmx_textures.py set`），
    j06 从 4 个变成 5 个。
- 2026-11-15 修：选材质的规则（`pick_material`，批量导出和插件共用）。起因是 f01 鬼角套装 oni 整头头发变红。
  - **原因有两个：**
    - 那缕挑染 `Rana_Onihair_obj001@oni` 用的是家族头发贴图 `pc_f_nk_hair`，再乘橙红色。旧规则只要同一张贴图上有
      「本套装」版本（`@oni`）就选它，于是主头发也被它抢了。
    - 那缕挑染自己在拼装时拿不到贴图：拼装器只在套装自己的包里找，家族头发贴图在头部的包里。没有贴图名，就匹配不到。
  - **改成三条：**
    1. 先在不带 `@` 的名字里选；选中的部件如果有本套装的版本，再换成那个版本。这样只在「同名部件的两个版本」之间挑，
       不再去抢别的部件。
    2. 几个候选还分不出来时，按名字分开：套装部件的槽（名字带 `_obj001`）用部件的材质，其他槽
       （`pc_f01_nk_hair_00_hair_mat`、`hair`、`body`）用家族 / 模型的材质。
    3. 没有颜色贴图的槽按名字找：拼装器给部件起的名字是「游戏材质名 + `_mat`」。被截短的名字按开头匹配，取最短的那个。
  - **对比验证**：500 个 .blend 的 5,444 个槽，新旧规则各选一次，只有 19 个不同，都在意料之中：
    - oni 的主头发（改回 `pc_f_nk_hair`）和那缕挑染（按名字找到 `Rana_Onihair_obj001@oni`）；
    - f01 另外 5 套的主头发：文件里本来就是 `pc_f_nk_hair`。但 11-13 更新把挑染材质加进了 f01 的数据，
      旧规则重导这 5 套也会选错；新规则和现有文件一致；
    - 没贴图的部件按名字找到了游戏材质：4 套眼镜的镜片（玻璃）、latex / latex_v2 的三片亮面。
      这些要重导才会生效，目前还没重导。
  - **f01:oni 同日重导**（`export_new.py f01:oni`；旧文件的备份当晚已删）。
    - 改后 .blend 22 个材质里 18 个是游戏材质，眼睛 / 睫毛 / 眉毛以外没有普通材质；
    - PMX 主发是 `pc_f_nk_hair`，挑染是 `Rana_Onihair_obj001@oni`，结果是银发配一缕红色挑染；
    - 插件换 18 个，错误 0。
- 2026-12-12 修两处（12-11 更新的新模型暴露出来；批量导出和插件共用）：
  - **2026 版头发着色器没认出来**（`role_of`，`hq_materials_blender.py` 和 `hq_material_data.py` 两边同一条规则）。
    - 现象：m04（天乃宫妃·圣槌祈铃）游戏里是深玫红头发，导出是浅粉；g03_outfit1（露妃·墨染金香的新配色）游戏里是
      **蓝发**（颜色系数 0.38 / 0.50 / 0.85，配蓝裙子），导出是棕发。
    - 原因：这种头发只有 `_BaseMap` 和 `_SpecularOcclusionShadowMaskMap`（第 2 节），没有 `_ShiftNoiseMap`、`HAIR_AM`。
      旧规则按「只有颜色贴图」处理，槽保留 FBX 的普通材质：不乘颜色系数、没有发丝遮蔽。g03_outfit1 的 `_full`
      更糟，头发被配成了家族的 `pc_g_nk_hair`（棕色）。
    - 改法：有 `_SpecularOcclusionShadowMaskMap` 的也是头发（`HAIR_MASK`）；发丝遮蔽取它的 G 通道（旧版头发取
      `_OcclusionMaskMap` 的 R，`hair_occlusion()`）。PMX / XPS 的贴图同样乘颜色系数和遮蔽。
    - R 通道（高光遮罩，发根暗）还没用上：我们的头发材质对所有头发都是白色高光、不用游戏的彩色高光
      （`_PrimarySpecularColor` 等）。m04 改后比游戏视频还浅一点，主要差在这里和游戏的暖光。对比图
      `E:\game_export\RiseOfEros\_hq_trial\头发着色器_m04_g03\`。
    - 用到它的材质（E 盘缓存里查到 3 个）：`pc_c09_hd_outfit1_hair`（10-17 导出，还没重导）、
      `pc_g03_hd_hair_outfit1`、`pc_m04_hd_hair`（这两个同日已重导）。11-15 检查记下的 b14_outfit1 头发可能也是这种，没查。
  - **新套装的材质数据没读**（`load_data`）。
    - 现象：m01:race（天乃宫妃 赛马装）27 个槽只换了 3 个，牛仔裤和上衣像乳胶一样反光，透明袖子一块块灰斑。
    - 原因：`m01.json` 是 12-06 做的，没有 race 的材质。缓存检查只看「要的材质在不在 json 里、在的话贴图齐不齐」，
      不在的直接跳过，所以没有重读游戏。同一批的 a01:2026xmas 碰巧因为别的条件重读了，没出事。
    - 改法：槽要的材质或颜色贴图 json 里没有，而游戏里这个角色有比 json 新的材质 / 贴图包（`newer_bundles()`，
      第 5 节「游戏更新后」），就重读一次。重读后 json 比包新，不会反复读。
    - 验证：重导 m01:race，日志 `[hq] m01.json lacks a slot's material and is older than 4 bundle(s) of the game …:
      rebuilt`，27 个槽换了 26 个（剩下的是眼睛覆盖层 `eye_overlay`，所有模型都不换），self-check 3/3。

## 6. 限制和待办

- **2026-11-15 全量检查**（只读）。检查脚本和每个模型的明细见 CHANGELOG 同日条目。
  - **.blend**：500 个里 494 个是游戏材质。没有的 6 个是 h01 魔化 / 泳装、i01 魔化 / 水手服 / 泳装 / 裸模，
    这是 10-02 定的 h、i 不转，它们只有 .blend。
  - **PMX / XPS**：491 个的主要部件都是烘好游戏材质的贴图。导出时就没换上游戏材质的部件，PMX / XPS 一样：
    - a01 教师、g01 秘书、g01 睡衣、f01 奶牛的眼镜镜片：PMX 里是不透明的浅灰色，挡住眼睛。这几个早于 10-04 的玻璃规则。
      选材质规则改过以后（§5），重导就会变成玻璃，目前还没重导；
    - f01 鬼角套装 oni（11-14 导出）：主头发被配成了刘海那缕挑染的材质，整头变红；那缕挑染自己没有贴图。
      **同日已修并重导**，见 §5「选材质的规则」；
    - b14_outfit1、c09_outfit1 的头发：游戏里是另一种头发着色器（2026-12-12 工具已能认出，见 §5 末尾；
      这两个要重导才会生效，还没重导）；
    - e01 latex / latex_v2 的三片半透明亮面：颜色贴图是法线图，渲染里不明显；
    - a00 的液体身体。
  - **插件**：140 个 PMX 的数据已在缓存里，点了就换；其余 351 个第一次点要先读游戏，每个角色 20–75 秒。
  - **路径**：47 个 .blend 有几张图没打包，在同文件夹的 `textures\` 里（都在），所以 .blend 也要连文件夹一起拷。

- **睫毛 / 眉毛 / 虹膜的修正（10-02）只在重出过的模型上**：m01 裸模，10-03 的 a08、a08_outfit1、g04 补全版，
  以及 10-04 挂错材质那一批（见 §4）。其余模型 E 盘上还是旧的：睫毛压黑、虹膜没染色。要全部换新得整批重导
  （`export_hq.py` 逐个重出，或主模型的批量脚本），等用户决定。
- 槽挂错材质（10-04）普查后保持原样的两处：
  - f01 身体上有 312 个面用的是眼睛材质 `pc_f_nk_eyes`，看不出是什么；
  - b14_outfit1 的头发用的是另一种着色器（`_TRANSMISSION` + `_SpecularOcclusionShadowMaskMap`），继续用插件的颜色贴图材质。
- 预乘玻璃在 XPS / PMX 里留 0.25 的透明度（`ROE_GLASS_ALPHA`）是折中：两种格式都没有反光，按游戏的 0 就看不见了。
  d04 球的自发光在 Blender 里用的是游戏的 HDR 颜色，预览（Standard 显示）里看着是饱和的青色，游戏里是带泛光的白芯青绿。
- 没有逐项复刻的部分：
  - 眼睛着色器的其余部分：虹膜视差、角膜缘颜色 `_LimbusColor`、瞳孔大小、虹膜遮罩（只做了 `_IrisColor` 染色）。
    2026-10-18 起在 Blender 里有了：插件的「2.6 游戏原版眼睛」（`roe_eye_blender.py`），见 `scripts/riseoferos/README.md`；
    导出的 PMX / XPS 仍然是烘好的那张眼睛贴图；
  - 头发的各向异性双高光（`_PrimaryShift` / `_SecondaryShift`）；
  - 皮肤 LUT；
  - AO 乘在底色上，游戏只压间接光，所以凹处会比游戏里略暗。
- XPS 没有带脸上的毛孔细节法线。XNALara 的 render group 22 / 23 有 microbump 可以放，还没做；
  XPS 的效果只在 Blender 里用 XPS Tools 读回看过，没在 XNALara / XPS 本体里打开过。
- PMX 格式本身没有法线和金属度，只能把发色和 AO 烘进颜色贴图；手动用 ROE PMX Tools 转的 PMX 不带这一步。
- 124 个主模型 10-01 全部用新脚本重导（blend + XPS + PMX），已归档到 `E:\game_export\RiseOfEros`。
- **2026-10-02 起：除 h、i 外，全部套装和裸模都是高清 `.blend` + PMX（含胸部 B 版）+ XPS，已归档**（`export_hq.py`，
  75 个模型：36 套服装 + 10 个裸模整套；f01 2024 圣诞、f01 新年、k01 战斗补 PMX + XPS；a / g / j 的 22 套 + 4 个裸模补 XPS）。
  同时修了魔化部件的位置、魔化身体的脸和头发、8 个裸模的六槽标记（见 §5）。`python export_hq.py --list` 随时看 E 盘缺什么。
- h、i 没转（用户的决定）。h01 护士 10-02 已是游戏材质版（无 PMX / XPS）；其余 h01 魔化 / 泳装 / 裸模、i01 魔化 / 水手 / 泳装 / 裸模
  在 E 盘上是只有颜色贴图的旧版（10-02 被误同步过一次，已按原流程重新生成放回，见 CHANGELOG 同日条目）；D 盘上是 10-01 没检查过的
  游戏材质版，归档台账里这 7 个文件有说明，完整归档不会拿 D 盘的覆盖 E 盘。
  以后要转：`python export_hq.py --todo --family h,i --lanes 4 --archive`。
- 以下是 10-01 / 10-02 上午的记录：
- 套装和裸模：`.blend` 就地升级（`hq_materials_blender.py`）。a / g / j 另外出了 PMX + 胸部 B 版（`export_suit_pmx_blender.py`），
  XPS 都还没有（10-02 已补）。
  - 用户 10-01 说只要 a / g / j：这三个角色的 22 套服装 + 5 个裸模逐槽查过、修过、归档了，
    22 套 + 4 个裸模有 PMX（a00 的裸模就是主模型 a00，本来就有）；
  - 拼装留下的两处 10-02 修好了，原因是同一个：自带物理骨的配件放错了位置。
    改的是 `suit_bundle.py` 的放置公式，见 [roe-suit-assembly.md](roe-suit-assembly.md)「2026-10-02：自带物理骨的配件」：
    - **j01 新年装耳环**：两只原来都藏在头的正中间，现在左右各挂在耳垂下；
    - **a01 婚纱头纱**：原来向后平伸（10-01 只修了「落在脚边」，用的还是错的放法），现在罩在头上垂到肩膀；
    - 这两套 10-02 重做了一遍：重拼 → 插槽修复 + 游戏材质 → PMX + 胸部 B 版 → 画廊 → 归档；
    - 用户随后要 a/g/j 以外的也修，渲染对比后实际坏的是 4 套：f01 2024 圣诞（帽子挂在后脑勺下）、f01 新年（右流苏叠在左边）、
      h01 护士（左耳环叠在右边）、k01 战斗（耳环在头里）。这 4 套走了同样的流程（重拼 → 插槽修复 + 游戏材质 → 画廊 → 归档），
      它们本来就没有 PMX，所以没出；
    - d01 魅魔、f01 牛重拼后和旧版一样，配件建在原位，本来就对。E 盘上的没换，D 盘上的是重拼后的游戏材质版；
    - k01 战斗装的眼罩、袖子贴图名和圣诞装 / 婚纱装只差大小写，缓存里串成了一个文件（眼罩变黑）。
      `hq_material_data.py` 已改成不分大小写判断同名，见 [roe-suit-assembly.md](roe-suit-assembly.md)「贴图名只差大小写」；
  - 其余角色的套装 / 裸模在 D 盘上也升级了（批量在收到「只要 a g j」之前就跑完了），但**没检查、没归档**，已知还有：
    - b / c / d / e / f / h / i / k / l / m 的魔化套：耳朵是灰色的（除 f01 外还挂在锁骨），腿环、臂毛、腿毛没换材质
      → 跑一遍 `fix_suit_slots_blender.py` + `hq_materials_blender.py`；
    - i01 的套装和裸模没有睫毛（拼装早于插件 v1.1.16），同上；
    - b01 police / wulin、c01 bohemia / student、d01 archer、k01 swim / weddingdress 有同名部件，
      要 `--rebuild` 才会用上各自的贴图；d01 succubus、k01 combat 10-02 已经用新数据重拼。
- 以后重新拼套装（`export_suits.py --force`）会丢掉 `fix_suit_slots_blender.py` 的修改（`export_hq.py` 每次重拼后都会接着跑修复和
  游戏材质，用它就不用管）：
  - 魔化部件、魔化身体的脸 / 头发、双丸子要再跑一次修复脚本，PMX 也要重出；
  - i/j 睫毛新拼出来就是对的（插件 v1.1.16）；
  - 头纱 / 耳环的权重拼装器自己会绑（10-02 起）。
  根治要在 `suit_bundle.py` 里解析指向别的包的材质引用（存根引用了 `pc_f01_fm_nk_face`、`pc_j_nk_hair`），还没做。
- 升级后的 `.blend` 里留着几张没人用的图片（被换掉的插件材质在保存那一刻还算它们的用户），指向原来的解包目录。
  不影响打开和渲染，归档时会自动打包补齐。
