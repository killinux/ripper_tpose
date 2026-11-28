"""v13 materials: Principled node trees (for the .blend) that also carry what mmd_tools needs to export a PMX
(a texture node named mmd_base_tex + the mmd_material properties).  Textures are painted here with numpy:
u = across the part, v = along it (root 0 .. tip 1), see shapes.py.
"""
import os

import bpy
import numpy as np

TEX_DIR = None          # set by the build script
HAIR = 'pink'           # 'pink' = the statue / today's skin, 'blue' = the first-generation (初代) poster's grey-blue
GLOSS = False           # glossy armour (初代 / v14, user 11-28 "盔甲再修得有光泽一点"): see GLOSSY and gloss()
CRYSTAL = 'gradient'    # 'facets' (初代 / v14, user 11-28 "v14_arm_crystal 类似这种做的不像"): tex_crystal_facets
HAIR_DETAIL = False     # 初代 / v14 ("头发再自然一点"): fine strands + highlight band in tex_hair, anisotropic sheen, band sphere

# glossy armour: smoother, full clear coat, sharper / brighter MMD highlight, plus the additive sphere map
GLOSSY = {
    'purple': dict(rough=0.16, spec=0.8, metallic=0.30, clearcoat=1.0, mmd_spec=(0.85, 0.75, 0.95), shininess=90),
    'purple_panel': dict(rough=0.20, spec=0.75, metallic=0.25, clearcoat=0.9, mmd_spec=(0.8, 0.7, 0.9), shininess=80),
    'bronze': dict(rough=0.18, spec=0.8, metallic=0.90, clearcoat=0.6, mmd_spec=(1.0, 0.8, 0.6), shininess=90),
    'trim': dict(rough=0.14, spec=0.85, metallic=0.55, clearcoat=0.8, mmd_spec=(1.0, 0.85, 0.6), shininess=100),
    'iron': dict(rough=0.20, spec=0.8, metallic=0.80, clearcoat=0.7, mmd_spec=(0.9, 0.9, 0.95), shininess=90),
    'cup': dict(rough=0.14, spec=0.8, clearcoat=1.0, mmd_spec=(0.85, 0.75, 0.9), shininess=90),
    'visor': dict(rough=0.12, spec=0.85, clearcoat=1.0, mmd_spec=(0.95, 0.6, 0.6), shininess=100),
    'cuff': dict(rough=0.15, spec=0.8, clearcoat=0.9, mmd_spec=(0.85, 0.7, 0.85), shininess=90),
    'crystal': dict(rough=0.05, spec=1.0, clearcoat=1.0, emit=0.75, mmd_spec=(1.0, 0.9, 0.7), shininess=110),
    'blade': dict(rough=0.05, spec=1.0, clearcoat=1.0, emit=0.7, mmd_spec=(1.0, 0.9, 0.7), shininess=110),
    'pale': dict(rough=0.05, spec=1.0, clearcoat=1.0, emit=0.6, mmd_spec=(1.0, 0.95, 0.8), shininess=110),
}
_SPHERE = []


def gloss(key, kw):
    """kw (material() keyword arguments) with the glossy overrides and the sphere map when GLOSS is on."""
    if GLOSS and key in GLOSSY:
        kw = dict(kw, **GLOSSY[key])
        kw['sphere'] = sphere_gloss()
    return kw


def sphere_gloss():
    """Additive sphere map for MMD (mapped by the view-space normal): a key-light spot up left and a faint rim at
    grazing angles, black everywhere else so it only adds a highlight.  A broad glow (first try) lifted every
    surface and washed the purple out to lavender and the bronze to grey."""
    if _SPHERE:
        return _SPHERE[0]
    w = h = 256
    u, v = _uv(w, h)
    x, y = u * 2 - 1, v * 2 - 1                          # y up (row 0 = bottom of the image)
    r = np.sqrt(x * x + y * y)
    spot = 0.55 * np.exp(-(((x + 0.35) ** 2 + (y - 0.45) ** 2) / 0.18 ** 2))
    rim = 0.10 * np.clip((r - 0.80) / 0.20, 0, 1) ** 2 * (1.0 + 0.5 * np.clip(y, 0, 1))
    val = np.clip(spot + rim, 0, 1)
    val[r > 1] = 0
    rgb = val[..., None] * np.array((1.0, 0.98, 0.96), dtype=np.float32)
    _SPHERE.append(_save('v13_sphere_gloss', rgb))
    return _SPHERE[0]

# hair colour along a lock (root 0 .. tip 1) and how much the green channel is held back in the shadows
HAIR_PALETTES = {
    'pink': ([(0.0, (0.80, 0.69, 0.73)), (0.25, (0.93, 0.86, 0.88)), (0.75, (0.97, 0.93, 0.94)), (1.0, (0.90, 0.80, 0.84))],
             0.985, (0.95, 0.88, 0.90)),
    # measured on the 初代 poster's hair: shadows (0.30 0.33 0.40), mid (0.44 0.53 0.59), light (0.57 0.68 0.73)
    'blue': ([(0.0, (0.36, 0.44, 0.52)), (0.25, (0.52, 0.63, 0.70)), (0.75, (0.66, 0.78, 0.83)), (1.0, (0.58, 0.70, 0.77))],
             1.0, (0.62, 0.72, 0.78)),
}


def _save(name, rgb, alpha=None):
    h, w, _ = rgb.shape
    img = bpy.data.images.new(name, w, h, alpha=alpha is not None)
    px = np.ones((h, w, 4), dtype=np.float32)
    px[..., :3] = np.clip(rgb, 0, 1)
    if alpha is not None:
        px[..., 3] = np.clip(alpha, 0, 1)
    img.colorspace_settings.name = 'sRGB'
    img.pixels.foreach_set(px.ravel())          # byte images keep display (sRGB) values as they are
    path = os.path.join(TEX_DIR, name + '.png')
    img.filepath_raw = path
    img.file_format = 'PNG'
    img.save()
    img.source = 'FILE'
    img.filepath = path
    img.reload()
    return img


def _uv(w, h):
    u = (np.arange(w, dtype=np.float32) + 0.5) / w
    v = (np.arange(h, dtype=np.float32) + 0.5) / h
    return np.meshgrid(u, v)             # row 0 = v 0 (bottom of the image = root of the part)


def _ramp(t, stops):
    """stops: [(pos, (r, g, b)), ...] -> rgb array for t."""
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,), dtype=np.float32)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        m = (t >= p0) & (t <= p1)
        k = ((t - p0) / max(p1 - p0, 1e-6))[m]
        for ch in range(3):
            out[..., ch][m] = c0[ch] + (c1[ch] - c0[ch]) * k
    return out


def _noise1(n, seed, octaves=4):
    rng = np.random.default_rng(seed)
    out = np.zeros(n, dtype=np.float32)
    amp = 1.0
    for o in range(octaves):
        k = 4 * 2 ** o
        pts = rng.random(k + 2).astype(np.float32)
        x = np.linspace(0, k, n, endpoint=False)
        i = x.astype(int)
        f = x - i
        f = f * f * (3 - 2 * f)
        out += amp * (pts[i] * (1 - f) + pts[i + 1] * f)
        amp *= 0.5
    out -= out.min()
    return out / max(out.max(), 1e-6)


def tex_hair():
    """Hair (HAIR palette): strand streaks run along v; darker toward the root and inside the lock."""
    stops, green, _ = HAIR_PALETTES[HAIR]
    if HAIR_DETAIL:
        return tex_hair_detail(stops, green)
    w, h = 256, 512
    u, v = _uv(w, h)
    streak = _noise1(w, 7, 6)[None, :] * 0.5 + _noise1(w, 11, 3)[None, :] * 0.5
    fine = _noise1(w, 23, 7)[None, :]
    base = _ramp(v, stops)
    shade = 0.80 + 0.20 * streak + 0.05 * (fine - 0.5)
    edge = 1.0 - 0.22 * np.abs(u * 2 - 1) ** 3          # the lock's edges fall into the gaps
    rgb = base * (shade * edge)[..., None]
    rgb[..., 1] *= green                                # pink: keep the pink cast in the shadows
    return _save('v13_hair', rgb)


def tex_hair_detail(stops, green):
    """Natural hair (HAIR_DETAIL): many fine strands with real contrast, dark gaps between strand bunches, darker
    roots, a broken highlight band (angel ring) at v 0.30, the lock's edges falling into shadow."""
    w, h = 512, 512
    u, v = _uv(w, h)
    # individual strands: white noise per column blurred ~3 px (a lock is ~3-4 cm wide -> ~1 mm strands);
    # smooth multi-octave noise alone only gives broad soft stripes
    rng = np.random.default_rng(29)
    col = rng.random(w + 24).astype(np.float32)
    kern = np.exp(-0.5 * (np.arange(-9, 10) / 3.0) ** 2)
    fine = np.convolve(col, kern / kern.sum(), mode='same')[12:12 + w]
    fine = (fine - fine.min()) / max(float(fine.max() - fine.min()), 1e-6)
    fine = fine[None, :]
    mid = _noise1(w, 7, 6)[None, :]
    gaps = np.clip((_noise1(w, 41, 5)[None, :] - 0.70) / 0.30, 0, 1)
    shade = 0.70 + 0.22 * mid + 0.34 * (fine - 0.5) - 0.32 * gaps
    shade = shade * (0.72 + 0.28 * np.clip(v / 0.22, 0, 1))
    # sheen painted in (EEVEE / the viewport ignore anisotropic shading): a band broken by the strands + a fainter one
    band = (np.exp(-((v - 0.30) / 0.055) ** 2) * 0.42 + np.exp(-((v - 0.58) / 0.08) ** 2) * 0.14) * (0.25 + 0.75 * fine ** 1.5)
    rgb = _ramp(v, stops) * shade[..., None] + band[..., None] * np.array((0.92, 0.96, 1.0), dtype=np.float32)
    rgb *= (1.0 - 0.30 * np.abs(u * 2 - 1) ** 2.5)[..., None]
    rgb[..., 1] *= green
    return _save('v13_hair', np.clip(rgb, 0, 1))


def sphere_hair():
    """Additive MMD sphere for hair: a soft horizontal band for normals tilted up (a ring of light on the head)."""
    w = h = 256
    u, v = _uv(w, h)
    x, y = u * 2 - 1, v * 2 - 1
    val = 0.26 * np.exp(-((y - 0.42) / 0.10) ** 2) * np.clip(1 - (x / 0.95) ** 4, 0, 1)
    val[np.sqrt(x * x + y * y) > 1] = 0
    return _save('v13_sphere_hair', val[..., None] * np.array((0.92, 0.97, 1.0), dtype=np.float32))


def tex_blade_facets(pale=False, ridge=0.42):
    """Helmet blades as faceted crystal (CRYSTAL = 'facets'): blade UV u 0 lead edge .. 1 trail edge, ridge at
    `ridge`, v base -> tip.  The lead-side facet bright, the trail-side facet darker, bright lines on the ridge and
    the lead edge, a few diagonal inner facet lines; deep red at the base -> orange -> yellow -> almost white tip
    (pale: light yellow throughout); the main blades keep a little of the statue's crimson low on the lead side."""
    w, h = 256, 512
    u, v = _uv(w, h)
    lead_side = u < ridge
    tone = np.where(lead_side, 1.15, 0.78).astype(np.float32)
    if pale:
        stops = [(0.0, (1.0, 0.62, 0.22)), (0.5, (1.0, 0.84, 0.50)), (1.0, (1.0, 0.95, 0.75))]
    else:
        stops = [(0.0, (0.62, 0.10, 0.03)), (0.25, (0.95, 0.36, 0.04)), (0.6, (1.0, 0.56, 0.08)), (0.88, (1.0, 0.78, 0.22)),
                 (1.0, (1.0, 0.94, 0.62))]
    rgb = _ramp(v, stops) * tone[..., None]
    lines = np.exp(-((u - ridge) / 0.02) ** 2) * 0.6 + np.exp(-(u / 0.03) ** 2) * 0.35
    rgb += lines[..., None] * np.array((1.0, 0.9, 0.6), dtype=np.float32)
    # three parallel facet boundaries across the blade (crossing random lines read as scratches): a small tone step
    # at each and a thin bright line on it
    for i, a in enumerate((0.22, 0.48, 0.72)):
        t = v - (a + 0.35 * (u - 0.5))
        rgb *= (1.0 + (0.08 if i % 2 == 0 else -0.08) * (t > 0))[..., None]
        rgb += (np.exp(-(t / 0.006) ** 2) * 0.35)[..., None] * np.array((1.0, 0.88, 0.6), dtype=np.float32)
    if not pale:
        k = (np.clip((0.30 - u) / 0.10, 0, 1) * np.clip((0.55 - v) / 0.3, 0, 1))[..., None] * 0.7
        rgb = rgb * (1 - k) + np.array((0.35, 0.04, 0.03), dtype=np.float32) * k
    return _save('v13_pale' if pale else 'v13_blade', np.clip(rgb, 0, 1))


def tex_blade():
    """Helmet blades (statue): amber, yellower toward the tip; the lower front (u < 0.44, gone by v 0.78) is crimson."""
    if CRYSTAL == 'facets':
        return tex_blade_facets()
    w, h = 128, 512
    u, v = _uv(w, h)
    body = _ramp(v, [(0.0, (0.93, 0.38, 0.04)), (0.35, (1.0, 0.48, 0.05)), (0.75, (1.0, 0.60, 0.10)), (1.0, (1.0, 0.78, 0.24))])
    k = (np.clip((0.44 - u) / 0.10, 0, 1) * np.clip((0.78 - v) / 0.35, 0, 1))[..., None]
    dark = np.array((0.30, 0.03, 0.03), dtype=np.float32)
    glow = 1.0 - 0.25 * np.abs(u - 0.7)[..., None]
    rgb = body * glow * (1 - k) + dark * k
    return _save('v13_blade', rgb)


def tex_crystal():
    """Body crystals: orange foot, bright body, yellow tip (CRYSTAL = 'facets': tex_crystal_facets)."""
    if CRYSTAL == 'facets':
        return tex_crystal_facets()
    w, h = 128, 256
    u, v = _uv(w, h)
    rgb = _ramp(v, [(0.0, (0.72, 0.16, 0.03)), (0.3, (0.98, 0.36, 0.04)), (0.7, (1.0, 0.58, 0.08)), (1.0, (1.0, 0.86, 0.30))])
    return _save('v13_crystal', rgb)


def tex_crystal_facets():
    """Amber crystal facets after the official art: 6 vertical strips = 6 facets (shapes.shard puts facet k on
    strip k; the old 6-sided crystals land one face per strip too), each a different brightness; deep red at the
    foot -> orange -> yellow -> almost white at the tip; a bright line along one edge of every facet, a softer one
    on the other; per facet a light inner reflection line and a thin dark red crack; a glowing core."""
    strips = 6
    w, h = 64 * strips, 512
    u, v = _uv(w, h)
    k = np.minimum((u * strips).astype(int), strips - 1)
    s = u * strips - k
    tone = np.array([1.12, 0.80, 0.60, 0.95, 1.22, 0.70], dtype=np.float32)[k]
    base = _ramp(v, [(0.0, (0.50, 0.08, 0.02)), (0.22, (0.90, 0.30, 0.03)), (0.55, (1.0, 0.52, 0.06)),
                     (0.85, (1.0, 0.74, 0.18)), (1.0, (1.0, 0.93, 0.60))])
    rgb = base * tone[..., None]
    edge = np.exp(-(s / 0.06) ** 2) * 0.55 + np.exp(-((1 - s) / 0.04) ** 2) * 0.25
    rgb += edge[..., None] * np.array((1.0, 0.85, 0.55), dtype=np.float32)
    rng = np.random.default_rng(13)
    for kk in range(strips):
        on = (k == kk).astype(np.float32)
        a, b = rng.uniform(0.2, 0.5), rng.uniform(0.5, 0.9)
        light = np.exp(-((v - (a + (b - a) * (s - 0.1) / 0.8)) / 0.012) ** 2) * 0.45 * on
        c0, c1 = rng.uniform(0.1, 0.4), rng.uniform(0.3, 0.7)
        dark = np.exp(-((v - (c0 + (c1 - c0) * s)) / 0.008) ** 2) * 0.35 * on
        rgb += light[..., None] * np.array((1.0, 0.9, 0.6), dtype=np.float32)
        rgb *= 1 - dark[..., None] * np.array((0.2, 0.6, 0.9), dtype=np.float32)
    core = np.exp(-((s - 0.45) / 0.25) ** 2) * np.clip((v - 0.3) / 0.6, 0, 1) * 0.18
    rgb += core[..., None] * np.array((1.0, 0.8, 0.4), dtype=np.float32)
    return _save('v13_crystal', np.clip(rgb, 0, 1))


def tex_pale():
    if CRYSTAL == 'facets':
        return tex_blade_facets(pale=True, ridge=0.5)
    w, h = 64, 256
    u, v = _uv(w, h)
    rgb = _ramp(v, [(0.0, (1.0, 0.62, 0.20)), (0.5, (1.0, 0.82, 0.48)), (1.0, (1.0, 0.92, 0.66))])
    return _save('v13_pale', rgb)


def tex_plate(name, dark, mid, light, seed=3):
    """Armour plate: dark root -> mid body, lighter along the ridge (u 0.5) and the rim, fine brushed noise."""
    w, h = 256, 512
    u, v = _uv(w, h)
    d = np.abs(u * 2 - 1)
    body = _ramp(v, [(0.0, dark), (0.35, mid), (1.0, mid)])
    ridge = np.exp(-(d / 0.10) ** 2)[..., None] * 0.55
    rim = np.clip((d - 0.86) / 0.14, 0, 1)[..., None] * 0.65
    tipl = np.clip((v - 0.9) / 0.1, 0, 1)[..., None] * 0.4
    k = np.clip(ridge + rim + tipl, 0, 1)
    rgb = body * (1 - k) + np.array(light, dtype=np.float32) * k
    grain = (_noise1(h, seed, 6)[:, None] * 0.5 + _noise1(w, seed + 1, 6)[None, :] * 0.5)
    rgb = rgb * (0.90 + 0.14 * grain)[..., None]
    return _save(name, rgb)


def material(name, tex=None, color=(0.8, 0.8, 0.8), rough=0.5, metallic=0.0, emit=0.0, alpha=1.0, spec=0.5,
             sss=0.0, clearcoat=0.0, double=False, mmd_spec=(0.25, 0.25, 0.25), shininess=30.0, toon=2, edge=False,
             edge_color=(0.05, 0.02, 0.03, 1.0), ambient=(0.55, 0.55, 0.55), sphere=None, aniso=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (400, 0)
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.location = (100, 0)
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Specular'].default_value = spec
    bsdf.inputs['Subsurface'].default_value = sss
    bsdf.inputs['Clearcoat'].default_value = clearcoat
    bsdf.inputs['Alpha'].default_value = alpha
    if sss:
        bsdf.inputs['Subsurface Color'].default_value = (*color, 1)
    if aniso:
        # hair sheen: highlight stretched across the locks (tangent = the UV's u direction = across a lock)
        bsdf.inputs['Anisotropic'].default_value = aniso
        tg = nt.nodes.new('ShaderNodeTangent')
        tg.direction_type = 'UV_MAP'
        tg.uv_map = 'UVMap'
        tg.location = (-300, 250)
        nt.links.new(tg.outputs['Tangent'], bsdf.inputs['Tangent'])
    if tex is not None:
        tn = nt.nodes.new('ShaderNodeTexImage')
        tn.name = 'mmd_base_tex'
        tn.label = 'MainTexture'
        tn.image = tex
        tn.location = (-300, 0)
        nt.links.new(tn.outputs['Color'], bsdf.inputs['Base Color'])
        if emit:
            nt.links.new(tn.outputs['Color'], bsdf.inputs['Emission'])
    elif emit:
        bsdf.inputs['Emission'].default_value = (*color, 1)
    bsdf.inputs['Emission Strength'].default_value = emit
    if alpha < 1.0:
        mat.blend_method = 'BLEND'
        mat.shadow_method = 'HASHED'
    mat.use_backface_culling = not double
    mat.diffuse_color = (*color, alpha)
    mat.roughness = rough
    mat.metallic = metallic
    m = mat.mmd_material
    m.name_j = name
    m.name_e = name
    m.diffuse_color = (1.0, 1.0, 1.0) if tex is not None else color
    m.alpha = alpha
    m.ambient_color = ambient
    m.specular_color = mmd_spec
    m.shininess = shininess
    m.is_double_sided = double
    m.enabled_toon_edge = edge
    m.edge_color = edge_color
    m.edge_weight = 0.6
    m.enabled_self_shadow = True
    m.enabled_self_shadow_map = True
    m.enabled_drop_shadow = True
    m.is_shared_toon_texture = True
    m.shared_toon_texture = toon
    if sphere is not None:
        # MMD sphere map: mmd_tools exports the image of the node named mmd_sphere_tex; '2' = add (加算)
        sn = nt.nodes.new('ShaderNodeTexImage')
        sn.name = 'mmd_sphere_tex'
        sn.label = 'SphereTexture'
        sn.image = sphere
        sn.location = (-300, -300)
        m.sphere_texture_type = '2'
    keep_principled(mat, bsdf)
    return mat


def keep_principled(mat, bsdf):
    """mmd_tools answers every mmd_material property change by building its own 'mmd_shader' group and wiring it
    to the material output (MMD shading: dark colours turn grey from the ambient term).  Put the Principled BSDF
    back on the active output and park the mmd shader on a second, inactive output - it is 'linked', so mmd_tools
    leaves the active output alone from then on; the PMX export only reads the properties and mmd_base_tex."""
    nt = mat.node_tree
    out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None)
    if out is None:
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        out.is_active_output = True
    for link in list(out.inputs['Surface'].links):
        nt.links.remove(link)
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    sh = nt.nodes.get('mmd_shader')
    if sh is not None:
        park = nt.nodes.get('v13_mmd_park')
        if park is None:
            park = nt.nodes.new('ShaderNodeOutputMaterial')
            park.name = 'v13_mmd_park'
            park.label = 'mmd shader parked here (unused)'
            park.location = (sh.location.x + 400, sh.location.y)
        park.is_active_output = False
        out.is_active_output = True
        if not sh.outputs['Shader'].is_linked:
            nt.links.new(sh.outputs['Shader'], park.inputs['Surface'])


def tex_flat(name, color, grain=0.05, seed=1):
    """Plain colour with a little grain: untextured materials would be lit by MMD's ambient term alone."""
    w = h = 64
    rng = np.random.default_rng(seed)
    rgb = np.ones((h, w, 3), dtype=np.float32) * np.array(color, dtype=np.float32)
    rgb *= (1.0 - grain + 2 * grain * rng.random((h, w, 1)).astype(np.float32))
    return _save(name, rgb)


def assign(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    return ob


def build_head_materials():
    m = {}
    if HAIR_DETAIL:
        m['hair'] = material('v13_hair', tex_hair(), color=HAIR_PALETTES[HAIR][2], rough=0.36, spec=0.5, aniso=0.75,
                             sphere=sphere_hair(), mmd_spec=(0.45, 0.5, 0.55), shininess=30)
    else:
        m['hair'] = material('v13_hair', tex_hair(), color=HAIR_PALETTES[HAIR][2], rough=0.55, spec=0.25, sss=0.0,
                             mmd_spec=(0.35, 0.33, 0.34), shininess=25)
    m['blade'] = material('v13_blade', tex_blade(), **gloss('blade', dict(color=(1.0, 0.45, 0.05), rough=0.12, spec=0.8, emit=0.55,
                                                                          clearcoat=0.6, double=True, mmd_spec=(0.9, 0.7, 0.4), shininess=60)))
    m['crystal'] = material('v13_crystal', tex_crystal(), **gloss('crystal', dict(color=(1.0, 0.5, 0.06), rough=0.10, spec=0.8, emit=0.6,
                                                                                  clearcoat=0.6, mmd_spec=(0.9, 0.7, 0.4), shininess=60)))
    m['pale'] = material('v13_pale', tex_pale(), **gloss('pale', dict(color=(1.0, 0.85, 0.5), rough=0.15, spec=0.8, emit=0.5,
                                                                      clearcoat=0.5, double=True, mmd_spec=(0.9, 0.8, 0.6), shininess=60)))
    m['visor'] = material('v13_visor', tex_plate('v13_visor', (0.045, 0.006, 0.012), (0.115, 0.012, 0.03), (0.42, 0.07, 0.09)),
                          **gloss('visor', dict(color=(0.12, 0.015, 0.03), rough=0.22, spec=0.7, metallic=0.25, clearcoat=0.8,
                                                mmd_spec=(0.7, 0.35, 0.35), shininess=70)))
    m['cuff'] = material('v13_cuff', tex_plate('v13_cuff', (0.07, 0.015, 0.06), (0.17, 0.04, 0.14), (0.44, 0.20, 0.40), seed=9),
                         **gloss('cuff', dict(color=(0.17, 0.04, 0.14), rough=0.35, spec=0.6, metallic=0.15, clearcoat=0.3,
                                              mmd_spec=(0.5, 0.35, 0.5), shininess=45)))
    return m
