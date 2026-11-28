"""v13 body materials (statue colours): purple scale armour, bronze leg armour, black iron, amber crackle panels,
glossy leather, grey top, sword blades."""
import numpy as np

import mats
from mats import _ramp, _save, _uv, gloss, material, tex_plate


def _voronoi(w, h, n, seed, aspect=2.0):
    u, v = _uv(w, h)
    rng = np.random.default_rng(seed)
    pts = rng.random((n, 2)).astype(np.float32)
    pts[:, 1] *= aspect
    d = np.sqrt((u[..., None] - pts[:, 0]) ** 2 + (v[..., None] * aspect - pts[:, 1]) ** 2)
    idx = np.argmin(d, axis=-1)
    d.sort(axis=-1)
    return u, v, d[..., 1] - d[..., 0], rng.random(n).astype(np.float32)[idx]


def tex_amber_panel():
    """Skirt membrane: glowing amber cells between dark red cracks, a dark purple frame along both edges."""
    u, v, edge, cell = _voronoi(256, 512, 80, 5)
    crack = np.clip(1 - edge / 0.03, 0, 1)[..., None]
    body = _ramp(v, [(0.0, (0.80, 0.22, 0.03)), (0.4, (1.0, 0.44, 0.05)), (0.8, (1.0, 0.64, 0.12)), (1.0, (1.0, 0.80, 0.26))])
    body = body * (0.82 + 0.3 * cell)[..., None]
    rgb = body * (1 - crack) + np.array((0.33, 0.045, 0.02), dtype=np.float32) * crack
    frame = np.clip((np.abs(u * 2 - 1) - 0.74) / 0.07, 0, 1)[..., None]
    rgb = rgb * (1 - frame) + np.array((0.15, 0.04, 0.18), dtype=np.float32) * frame
    return _save('v13_amber_panel', rgb)


def tex_purple_panel():
    """Long skirt plate: purple, lighter ridge and rim, vein cracks over its lower half."""
    u, v, edge, _cell = _voronoi(256, 512, 46, 8)
    d = np.abs(u * 2 - 1)
    body = _ramp(v, [(0.0, (0.13, 0.035, 0.17)), (0.3, (0.31, 0.09, 0.36)), (1.0, (0.36, 0.12, 0.40))])
    ridge = np.exp(-(d / 0.08) ** 2)[..., None] * 0.5
    rim = np.clip((d - 0.88) / 0.12, 0, 1)[..., None] * 0.6
    k = np.clip(ridge + rim, 0, 1)
    rgb = body * (1 - k) + np.array((0.64, 0.40, 0.70), dtype=np.float32) * k
    vein = (np.clip(1 - edge / 0.022, 0, 1) * np.clip((v - 0.45) / 0.2, 0, 1))[..., None]
    rgb = rgb * (1 - 0.75 * vein) + np.array((0.55, 0.30, 0.16), dtype=np.float32) * (0.35 * vein)
    return _save('v13_purple_panel', rgb)


def tex_sword():
    """Sword blades: dark red spine down the middle, deep orange at the guard, yellow toward the tip."""
    u, v = _uv(128, 512)
    d = np.abs(u * 2 - 1)
    body = _ramp(v, [(0.0, (0.55, 0.10, 0.02)), (0.25, (0.95, 0.36, 0.04)), (0.65, (1.0, 0.58, 0.08)), (1.0, (1.0, 0.86, 0.30))])
    spine = (np.clip(1 - d / 0.16, 0, 1) * np.clip(1.15 - v, 0, 1))[..., None]
    rgb = body * (1 - 0.85 * spine) + np.array((0.22, 0.02, 0.02), dtype=np.float32) * (0.85 * spine)
    edge = np.clip((d - 0.8) / 0.2, 0, 1)[..., None]
    rgb = rgb + np.array((0.10, 0.10, 0.04), dtype=np.float32) * edge
    return _save('v13_sword', rgb)


def build():
    m = {}
    # gloss(key, kw): the armour gets the glossy overrides + sphere map when mats.GLOSS is on (初代 / v14)
    m['purple'] = material('v13_purple', tex_plate('v13_purple', (0.12, 0.03, 0.16), (0.33, 0.10, 0.38), (0.66, 0.42, 0.72), seed=4),
                           **gloss('purple', dict(color=(0.33, 0.10, 0.38), rough=0.38, spec=0.55, metallic=0.15, clearcoat=0.25,
                                                  mmd_spec=(0.5, 0.35, 0.55), shininess=40)))
    m['purple_panel'] = material('v13_purple_panel', tex_purple_panel(),
                                 **gloss('purple_panel', dict(color=(0.33, 0.10, 0.38), rough=0.4, spec=0.5, metallic=0.12,
                                                              clearcoat=0.2, double=True, mmd_spec=(0.45, 0.32, 0.5), shininess=35)))
    m['amber_panel'] = material('v13_amber_panel', tex_amber_panel(), color=(1.0, 0.5, 0.06), rough=0.25, spec=0.6,
                                emit=0.55, clearcoat=0.4, double=True, mmd_spec=(0.7, 0.5, 0.3), shininess=50)
    m['bronze'] = material('v13_bronze', tex_plate('v13_bronze', (0.10, 0.05, 0.04), (0.33, 0.185, 0.14), (0.74, 0.52, 0.40), seed=6),
                           **gloss('bronze', dict(color=(0.33, 0.19, 0.14), rough=0.36, spec=0.6, metallic=0.85,
                                                  mmd_spec=(0.75, 0.55, 0.42), shininess=45)))
    m['iron'] = material('v13_iron', tex_plate('v13_iron', (0.012, 0.012, 0.016), (0.05, 0.05, 0.06), (0.36, 0.36, 0.40), seed=7),
                         **gloss('iron', dict(color=(0.05, 0.05, 0.06), rough=0.42, spec=0.6, metallic=0.75,
                                              mmd_spec=(0.55, 0.55, 0.6), shininess=50)))
    m['leather'] = material('v13_leather', mats.tex_flat('v13_leather', (0.075, 0.042, 0.052), 0.04, 2), color=(0.075, 0.042, 0.052), rough=0.26, spec=0.6, clearcoat=0.5,
                            mmd_spec=(0.45, 0.4, 0.42), shininess=55)
    m['sheer'] = material('v13_sheer', mats.tex_flat('v13_sheer', (0.33, 0.32, 0.36), 0.03, 3), color=(0.33, 0.32, 0.36), rough=0.55, spec=0.3,
                          mmd_spec=(0.2, 0.2, 0.22), shininess=20)
    # 初代 (gen1) armour trim: polished bronze bands / rings / rivets on the shoulder plates (thin parts need a
    # brighter, less metallic look than the leg bronze or they read as dark stripes)
    m['trim'] = material('v13_trim', mats.tex_flat('v13_trim', (0.70, 0.47, 0.24), 0.05, 6),
                         **gloss('trim', dict(color=(0.70, 0.47, 0.24), rough=0.30, spec=0.7, metallic=0.45, clearcoat=0.3,
                                              mmd_spec=(0.85, 0.65, 0.40), shininess=60)))
    # 初代 (gen1) breast cups: dark grey-purple under the purple claws
    m['cup'] = material('v13_cup', mats.tex_flat('v13_cup', (0.11, 0.05, 0.13), 0.04, 5),
                        **gloss('cup', dict(color=(0.11, 0.05, 0.13), rough=0.30, spec=0.6, clearcoat=0.4,
                                            mmd_spec=(0.45, 0.35, 0.5), shininess=50)))
    m['glove'] = material('v13_glove', mats.tex_flat('v13_glove', (0.25, 0.07, 0.29), 0.04, 4), color=(0.25, 0.07, 0.29), rough=0.42, spec=0.5, clearcoat=0.2,
                          mmd_spec=(0.45, 0.32, 0.5), shininess=35)
    m['sword'] = material('v13_sword', tex_sword(), color=(1.0, 0.5, 0.06), rough=0.14, spec=0.8, emit=0.5,
                          clearcoat=0.6, double=True, mmd_spec=(0.9, 0.7, 0.4), shininess=60)
    m['crystal'] = bpy_material('v13_crystal') or material('v13_crystal', mats.tex_crystal(), **gloss('crystal', dict(
        color=(1.0, 0.5, 0.06), rough=0.10, spec=0.8, emit=0.6, clearcoat=0.6, mmd_spec=(0.9, 0.7, 0.4), shininess=60)))
    # the greatsword has its own materials (same textures) so a PMX material morph can hide it
    img = lambda key: m[key].node_tree.nodes['mmd_base_tex'].image          # noqa: E731
    m['gs_sword'] = material('v13_gs_blade', img('sword'), color=(1.0, 0.5, 0.06), rough=0.14, spec=0.8, emit=0.5,
                             clearcoat=0.6, double=True, mmd_spec=(0.9, 0.7, 0.4), shininess=60)
    m['gs_iron'] = material('v13_gs_guard', img('iron'), color=(0.05, 0.05, 0.06), rough=0.42, spec=0.6, metallic=0.75,
                            mmd_spec=(0.55, 0.55, 0.6), shininess=50)
    m['gs_crystal'] = material('v13_gs_crystal', img('crystal'), **gloss('crystal', dict(
        color=(1.0, 0.5, 0.06), rough=0.10, spec=0.8, emit=0.6, clearcoat=0.6, mmd_spec=(0.9, 0.7, 0.4), shininess=60)))
    return m


def bpy_material(name):
    import bpy
    return bpy.data.materials.get(name)
