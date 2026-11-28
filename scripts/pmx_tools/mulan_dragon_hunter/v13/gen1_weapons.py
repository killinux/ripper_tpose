"""初代 (first-generation poster, 2016) weapons: only the dragon-horn greatsword on the back - the two short swords
behind the waist first appear on the 四代 poster.

The greatsword hangs on its own bone 大剣 (parent 上半身2, head at the middle of the grip): at rest it is on the back
as before; a motion (make_move.py, e.g. the 绽放刀锋 draw-and-sweep) keys the bone into the hand.
"""
from mathutils import Vector

import armor as A
import finish
import weapons as W

# 剣 (Japanese form), not 剑: VMD files store bone / morph names in Shift-JIS and 剑 has no Shift-JIS code - it was
# written as '大?' and MMD would never find the bone.
SWORD_BONE = '大剣'
HIDE_MORPH = '大剣非表示'
GRIP_Z = 2.8          # middle of the grip in the sword's local frame (weapons.greatsword: grip z 1.15 .. 4.45)


def back_frame(torso):
    """The greatsword's placement matrix on the back (same numbers as weapons.greatsword_on_back)."""
    back = torso.point(180, 17.3, 0.0)
    guard = Vector((-1.75, back.y + 0.62, 18.75))
    return W.frame(guard, Vector((0.36, 0.035, -0.93)), (0, 1, 0))


def build(body, torso):
    m = back_frame(torso)
    finish.add_weapon_bone(body.arm, SWORD_BONE, 'greatsword', m @ Vector((0, 0, GRIP_Z)), m @ Vector((0, 0, 0.0)), '上半身2')
    gs = W.greatsword_on_back(torso)
    parts = []
    for k, name in (('sword', 'v13_greatsword_blade'), ('iron', 'v13_greatsword_guard'), ('crystal', 'v13_greatsword_crystal')):
        parts.append(A.Part(name, 'gs_' + k, 30 if k != 'crystal' else 5).add(gs[k], ('bone', SWORD_BONE)))
    return parts
