"""花木兰·水晶猎龙者 仿制 v13 - build script (Blender 3.6 + mmd_tools).

blender -b --python build.py -- --out <dir> [--stages head,legs,torso,arms,skirt,weapons] [--shots head,show,body]
                                 [--variant gen1]

Everything except the base body (Inase a08 nude: body, face, eyes) is modelled here from the official design sheet
and the DAMTOYS statue photos.  Nothing of v1..v12 is used.

--variant gen1 builds the skin's FIRST generation (初代, the 2016 poster before cloth was added; delivered as v14):
grey-blue hair, no top (cups gripping the outer breasts), a high-cut bikini with a thong instead of the pants,
thigh-high stockings, a smaller shoulder, no short swords (gen1_*.py); the new parts / materials / textures are
renamed v14_*.
"""
import argparse
import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402

import armor as A  # noqa: E402
import finish  # noqa: E402
import head  # noqa: E402
import mats  # noqa: E402
import mats_body  # noqa: E402
import scene as S  # noqa: E402

ALL = 'head,legs,torso,arms,skirt,weapons'
ARM_BONES = ('腕', 'ひじ', '手', '指', 'Fore', 'ArmTwist', 'elbow', 'Strand022', 'Strand040', 'Strand079', 'Strand080')


def parse():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--stages', default=ALL)
    ap.add_argument('--shots', default='body')
    ap.add_argument('--no-save', action='store_true')
    ap.add_argument('--res', type=int, default=1100)
    ap.add_argument('--pmx', default='', help='export the finished model to this .pmx (textures are copied next to it)')
    ap.add_argument('--variant', default='', choices=('', 'gen1'))
    return ap.parse_args(argv)


GEN1_STAGES = {'legs': 'gen1_legs', 'torso': 'gen1_torso', 'arms': 'gen1_arms', 'weapons': 'gen1_weapons'}
NAMES = {  # variant -> (prefix of the new parts, model name, English name)
    '': ('v13_', '花木兰_水晶猎龙者_仿制v13', 'Hua Mulan - Crystal Dragon Hunter (replica v13)'),
    'gen1': ('v14_', '花木兰_水晶猎龙者_初代_仿制v14', 'Hua Mulan - Crystal Dragon Hunter, first edition (replica v14)'),
}


def add_head_parts(parts, materials, arm, bone, angles=None):
    for name, (mesh, mat_key, angle) in parts.items():
        angle = (angles or {}).get(name, angle)
        ob = mesh.to_object(name, smooth=True, auto_angle=angle)
        mats.assign(ob, materials[mat_key])
        S.bind_rigid(ob, arm, bone)
        print('PART %-22s verts %6d faces %6d' % (name, len(mesh.v), len(mesh.f)), flush=True)


def add_parts(parts, materials, body):
    for part in parts:
        nv, nf = part.count()
        if not nv:
            continue
        A.make_object(part, body, materials[part.material])
        print('PART %-22s verts %6d faces %6d  %s' % (part.name, nv, nf, part.material), flush=True)


def torso_surface(body):
    def keep(bone, loc):
        return abs(loc.x) < 2.05 and not any(k in bone for k in ARM_BONES)

    return body.cylinder((0, 0.2, 0), (0, 0, 1), (0, -1, 0), 11.4, 18.7, far=2.7, keep=keep, n_h=74, n_theta=144)


def main():
    args = parse()
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    mats.TEX_DIR = os.path.join(out, 'textures')
    os.makedirs(mats.TEX_DIR, exist_ok=True)
    gen1 = args.variant == 'gen1'
    if gen1:
        mats.HAIR = 'blue'
        mats.GLOSS = True            # glossy armour + MMD sphere map (user 11-28: "盔甲再修得有光泽一点")
        mats.CRYSTAL = 'facets'      # crystals: faceted shards + facet texture ("v14_arm_crystal 类似这种做的不像")
        mats.HAIR_DETAIL = True      # natural hair: strand texture, sheen, band sphere ("头发再自然一点"); locks: gen1_hair
        A.CRYSTAL_SHAPE = 'shard'
    P, model_name, model_name_e = NAMES[args.variant]
    t0 = time.time()
    S.reset_scene()
    root, arm, body_ob = S.load_base(physics=True)
    tmpl_rb, tmpl_j = finish.drop_old_hair_physics(root)
    S.strip_materials(body_ob)
    S.principled_base(body_ob)
    bvh = S.body_bvh(body_ob)
    print('BASE loaded %.1fs' % (time.time() - t0), flush=True)
    stages = [s for s in args.stages.split(',') if s]

    if 'head' in stages:
        sph = head.head_surface(bvh)
        # 初代: the crystal blades keep their ridge as a hard facet line
        angles = {'v13_helm_blades': 8, 'v13_helm_pale': 8} if gen1 else None
        head_parts = head.build(sph)
        if gen1:                     # natural hair: more, thinner locks, uneven lengths, loose strands, wisps
            import gen1_hair
            head_parts.update(gen1_hair.parts(sph))
        add_head_parts(head_parts, mats.build_head_materials(), arm, '頭', angles)
        print('STAGE head %.1fs' % (time.time() - t0), flush=True)

    body_stages = [s for s in stages if s != 'head']
    if body_stages:
        body = A.Body(arm, body_ob)
        materials = mats_body.build()
        torso = torso_surface(body)
        print('body data %.1fs' % (time.time() - t0), flush=True)
        for st in body_stages:
            mod = importlib.import_module(GEN1_STAGES.get(st, st) if gen1 else st)
            add_parts(mod.build(body, torso), materials, body)
            print('STAGE %s %.1fs' % (st, time.time() - t0), flush=True)

    if body_stages:
        print('skin faces under garments removed:', A.strip_covered(body), flush=True)
    finish.violet_eyes(body_ob, mats.TEX_DIR)
    if P != 'v13_':
        print('renamed to %s*:' % P, finish.rename_prefix('v13_', P), flush=True)
    tail = bpy.data.objects.get(P + 'hair_ponytail')
    if tail is not None:
        finish.rig_ponytail(root, arm, tail, tmpl_rb, tmpl_j)
        finish.display_frames(root)
    if gen1:
        import gen1_weapons
        if gen1_weapons.SWORD_BONE in arm.data.bones:
            finish.weapon_frame(root, [gen1_weapons.SWORD_BONE])
    if bpy.data.materials.get(P + 'gs_blade') is not None:
        hide_name = '大剣非表示' if gen1 else '大剑非表示'      # v13 keeps its delivered name (see gen1_weapons: Shift-JIS)
        finish.hide_morph(root, hide_name, (P + 'gs_blade', P + 'gs_guard', P + 'gs_crystal'))
    if args.pmx:
        finish.export(root, arm, body_ob, os.path.abspath(args.pmx), name=model_name, name_e=model_name_e)

    if not args.no_save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, P + 'wip.blend'))

    shots = [s for s in args.shots.split(',') if s]
    if shots:
        S.setup_render(res=(args.res, args.res))
        S.add_lights()
        r = os.path.join(out, 'r')
        os.makedirs(r, exist_ok=True)
        if 'head' in shots:
            c = (0, 0.6, 21.3)
            for name, az, el, orth in (('front', 0, 0, 8.4), ('side', 90, 0, 8.4), ('back', 180, 0, 8.4),
                                       ('q', 40, 8, 8.4), ('qb', 140, 10, 8.4)):
                S.shot(os.path.join(r, 'head_%s.png' % name), c, azim=az, elev=el, dist=40, ortho=orth)
            S.shot(os.path.join(r, 'head_face.png'), (0, -0.3, 20.3), azim=-25, elev=5, dist=40, ortho=4.2)
            # the same windows as the design sheet's head views (compare_head.py puts them side by side)
            S.shot(os.path.join(r, 'match_front.png'), (0, 0, 21.65), azim=0, elev=0, dist=40, ortho=7.6)
            S.shot(os.path.join(r, 'match_side.png'), (0, 0.87, 21.25), azim=90, elev=0, dist=40, ortho=7.33)
        if 'show' in shots:
            # the statue photos' angles: head close-up from her left, bust from her front-left, back
            S.shot(os.path.join(r, 'show_left.png'), (0, 0.35, 20.75), azim=76, elev=2, dist=24, lens=110, res=(1300, 1100))
            S.shot(os.path.join(r, 'show_front34.png'), (0, 0.3, 21.0), azim=32, elev=-4, dist=30, lens=100, res=(1100, 1400))
            S.shot(os.path.join(r, 'show_back34.png'), (0, 0.8, 20.6), azim=150, elev=6, dist=30, lens=100, res=(1100, 1400))
            S.shot(os.path.join(r, 'show_face.png'), (0, -0.4, 20.35), azim=-18, elev=0, dist=20, lens=120, res=(1100, 1100))
        if 'body' in shots:
            c = (0, 0.3, 12.3)
            for name, az in (('front', 0), ('q', 35), ('side', 90), ('qb', 145), ('back', 180)):
                S.shot(os.path.join(r, 'body_%s.png' % name), c, azim=az, elev=0, dist=60, ortho=26.0, res=(1000, 1300))
        if 'deliver' in shots:
            # previews for the delivery folder + the views that go next to the statue photos
            c = (0, 0.3, 12.4)
            for name, az in (('正面', 0), ('左前', 35), ('侧面', 90), ('左后', 145), ('背面', 180)):
                S.shot(os.path.join(r, 'pv_%s.png' % name), c, azim=az, elev=0, dist=60, ortho=26.0, res=(1000, 1300))
            S.shot(os.path.join(r, 'pv_上身.png'), (0, 0.2, 18.4), azim=22, elev=2, dist=40, lens=90, res=(1100, 1300))
            S.shot(os.path.join(r, 'pv_脸.png'), (0, -0.4, 20.3), azim=-16, elev=0, dist=20, lens=120, res=(1000, 1000))
            S.shot(os.path.join(r, 'cmp_front.png'), (0, 0.3, 12.9), azim=24, elev=-6, dist=47, lens=90, res=(900, 1300))
            S.shot(os.path.join(r, 'cmp_side.png'), (0, 0.3, 12.6), azim=-78, elev=-3, dist=48, lens=90, res=(900, 1300))
            S.shot(os.path.join(r, 'cmp_head.png'), (0, 0.35, 20.75), azim=76, elev=2, dist=24, lens=110, res=(1300, 1100))
            for ob in bpy.data.objects:                      # the statue carries the greatsword: show the back without it
                if ob.name.startswith(P + 'greatsword'):
                    ob.hide_render = True
            S.shot(os.path.join(r, 'cmp_back.png'), (0, 0.3, 12.6), azim=176, elev=-4, dist=48, lens=90, res=(900, 1300))
            S.shot(os.path.join(r, 'pv_背面_无大剑.png'), c, azim=180, elev=0, dist=60, ortho=26.0, res=(1000, 1300))
            for ob in bpy.data.objects:
                if ob.name.startswith(P + 'greatsword'):
                    ob.hide_render = False
        if 'gen1' in shots:
            # the 初代 pieces: upper body as the posters frame it, the chest, the hips front / back, the side
            S.shot(os.path.join(r, 'g1_上身_右前.png'), (0, -0.2, 16.6), azim=-26, elev=4, dist=40, lens=90, res=(1100, 1300))
            S.shot(os.path.join(r, 'g1_上身_左前.png'), (0, -0.2, 16.6), azim=30, elev=4, dist=40, lens=90, res=(1100, 1300))
            S.shot(os.path.join(r, 'g1_胸.png'), (0, -1.0, 16.4), azim=-10, elev=5, dist=16, lens=100, res=(1100, 900))
            S.shot(os.path.join(r, 'g1_胯_正面.png'), (0, -0.4, 12.4), azim=-14, elev=4, dist=30, lens=100, res=(1100, 1000))
            S.shot(os.path.join(r, 'g1_侧面.png'), (0, 0.2, 14.4), azim=-90, elev=0, dist=50, lens=90, res=(1000, 1300))
            gs = [ob for ob in bpy.data.objects if ob.name.startswith(P + 'greatsword')]
            for ob in gs:                                     # the back without the greatsword
                ob.hide_render = True
            S.shot(os.path.join(r, 'g1_胯_背面.png'), (0, 0.6, 12.4), azim=165, elev=4, dist=30, lens=100, res=(1100, 1000))
            S.shot(os.path.join(r, 'g1_背面.png'), (0, 0.4, 14.6), azim=180, elev=2, dist=50, lens=90, res=(1000, 1300))
            S.shot(os.path.join(r, 'g1_背面_左后.png'), (0, 0.4, 15.4), azim=140, elev=4, dist=40, lens=90, res=(1100, 1300))
            for ob in gs:
                ob.hide_render = False
        if 'crystal' in shots:
            S.shot(os.path.join(r, 'cr_小臂.png'), (5.0, 0.2, 15.3), azim=20, elev=25, dist=14, lens=100, res=(1000, 1000))
            S.shot(os.path.join(r, 'cr_手.png'), (6.5, -0.1, 14.0), azim=10, elev=35, dist=10, lens=100, res=(1000, 1000))
            S.shot(os.path.join(r, 'cr_膝.png'), (1.0, -0.6, 7.2), azim=-15, elev=5, dist=12, lens=100, res=(1000, 1000))
            S.shot(os.path.join(r, 'cr_肩.png'), (2.3, 0.2, 18.2), azim=35, elev=10, dist=11, lens=100, res=(1000, 1000))
        if 'shoulder' in shots:
            c = (2.25, 0.30, 17.25)                          # her left shoulder
            for name, az, el in (('front', 10, 6), ('q', 45, 12), ('side', 88, 6), ('back', 150, 10), ('top', 60, 58)):
                S.shot(os.path.join(r, 'sh_%s.png' % name), c, azim=az, elev=el, dist=14, lens=100, res=(1000, 1000))
            S.shot(os.path.join(r, 'sh_neck.png'), (1.5, 0.4, 18.1), azim=25, elev=25, dist=10, lens=100, res=(1000, 1000))
        if 'legs' in shots:
            for name, az in (('front', 0), ('q', -40), ('side', -90), ('back', 180)):
                S.shot(os.path.join(r, 'legs_%s.png' % name), (0, 0.2, 6.4), azim=az, elev=0, dist=60, ortho=14.5, res=(900, 1200))
        if 'torso' in shots:
            for name, az in (('front', 0), ('q', 35), ('side', 90), ('back', 180)):
                S.shot(os.path.join(r, 'torso_%s.png' % name), (0, 0.1, 16.0), azim=az, elev=0, dist=60, ortho=9.5, res=(1000, 1100))
        if 'arms' in shots:
            for name, az, el in (('front', 0, 0), ('top', 0, 55), ('back', 180, 0), ('side', 90, 0)):
                S.shot(os.path.join(r, 'arm_%s.png' % name), (4.3, 0.3, 15.9), azim=az, elev=el, dist=60, ortho=8.5, res=(1100, 1000))
    print('DONE %.1fs' % (time.time() - t0), flush=True)


main()
