# Render a PMX in a fixed pose (bones turned about model axes, legs without IK) - to put the model next to a reference
# picture in the SAME pose.
#   blender -b --factory-startup --python render_pose.py -- --pmx P --out DIR --pose ref_front
#           --views name[@x_m]:yaw:pitch:centre_m:size_m ... [--res 1000x1100] [--dark] [--persp 35]
# yaw 0 = front, 90 = the model's left side, 180 = back; pitch > 0 looks down.
# A pose is a list of (bone, axis, degrees) applied in order, parents first.  Axes are the MODEL's: x = her left,
# y = up, z = her back (MMD); a rotation is right-handed about that axis in Blender's frame (X, Z, -Y).
import argparse
import math
import os
import sys

import addon_utils
import bpy
from mathutils import Matrix, Vector

POSES = {
    # the stance of the MS移植 #44 front / back previews: weight on her right leg, left leg out to the side and turned
    # out, toes down (she floats), left hand raised to the head, right arm down and out with the sword
    "ref_front": [
        ("左足", "y", 20), ("左足", "z", -12), ("右足", "y", -4), ("右足", "z", -5),
        ("左足首", "x", 42), ("右足首", "x", 42),
        ("左腕", "z", -92), ("左ひじ", "z", -105), ("右腕", "z", -23),
    ],
    "legs": [("左足", "y", 20), ("左足", "z", -12), ("右足", "y", -4), ("右足", "z", -5)],
    "rest": [],
}
AXES = {"x": Vector((1, 0, 0)), "y": Vector((0, 0, 1)), "z": Vector((0, 1, 0))}      # model axis -> Blender vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--pmx", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--pose", default="ref_front")
ap.add_argument("--views", nargs="+", default=["front:0:0:1.05:2.3"])
ap.add_argument("--res", default="1000x1100")
ap.add_argument("--dark", action="store_true")
ap.add_argument("--persp", type=float, default=0.0, help="perspective camera with this focal length (mm, 36 mm sensor)")
ap.add_argument("--dist", type=float, default=6.0, help="camera distance in m (perspective)")
args = ap.parse_args(argv)
args.out = os.path.abspath(args.out)
os.makedirs(args.out, exist_ok=True)

bpy.ops.wm.read_homefile(use_empty=True)
addon_utils.enable("mmd_tools", default_set=True)
try:
    bpy.context.preferences.addons["mmd_tools"].preferences.shared_toon_folder = r"E:\tools\MikuMikuDanceE_v932x64\Data"
except Exception as e:
    print("toon folder:", e)
bpy.ops.mmd_tools.import_model(filepath=os.path.abspath(args.pmx), scale=0.08, types={"MESH", "ARMATURE"})
scene = bpy.context.scene
for o in list(scene.objects):
    if o.type in ("CAMERA", "LIGHT"):
        bpy.data.objects.remove(o, do_unlink=True)
arm = next(o for o in scene.objects if o.type == "ARMATURE")
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
by_name = {}                                    # mmd_tools renames 左足 to 足.L: look bones up by their PMX name
for pb in arm.pose.bones:
    try:
        by_name[pb.mmd_bone.name_j or pb.name] = pb
    except Exception:
        by_name[pb.name] = pb
# The legs stay on IK (with the IK constraints muted the knees of this rig fold): a thigh rotation is given to the
# foot's IK bone as well, about the hip joint, so the solver has nothing to change; a foot rotation goes to the IK
# bone alone (the toe IK target hangs on it).
LEG_IK = {"左足": "左足ＩＫ", "右足": "右足ＩＫ"}
FOOT_IK = {"左足首": "左足ＩＫ", "右足首": "右足ＩＫ"}
missing = []
for name, axis, deg in POSES[args.pose]:
    pb = by_name.get(name)
    if pb is None:
        missing.append(name)
        continue
    targets = [pb]
    if name in LEG_IK and LEG_IK[name] in by_name:
        targets.append(by_name[LEG_IK[name]])
    if name in FOOT_IK and FOOT_IK[name] in by_name:
        targets = [by_name[FOOT_IK[name]]]
    head = targets[0].matrix.to_translation()
    R = Matrix.Rotation(math.radians(deg), 4, AXES[axis])
    for q in targets:
        q.matrix = Matrix.Translation(head) @ R @ Matrix.Translation(-head) @ q.matrix.copy()
        bpy.context.view_layer.update()
bpy.ops.object.mode_set(mode="OBJECT")
print("pose", args.pose, "missing bones:", missing)

w, h = (int(x) for x in args.res.split("x"))
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = w, h
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
scene.eevee.taa_render_samples = 32
scene.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w")
world.use_nodes = True
bg = (0.045, 0.045, 0.05, 1) if args.dark else (0.6, 0.6, 0.62, 1)
world.node_tree.nodes["Background"].inputs[0].default_value = bg
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
scene.world = world
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3.0
scene.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
for spec in args.views:
    name, yaw, pitch, centre, size = spec.split(":")
    yaw, pitch, centre, size = math.radians(float(yaw)), math.radians(float(pitch)), float(centre), float(size)
    cx = 0.0
    if "@" in name:
        name, cxs = name.split("@")
        cx = float(cxs)
    c = Vector((cx, 0.0, centre))
    d = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
    if args.persp > 0:
        cam.data.type = "PERSP"
        cam.data.lens = args.persp
        cam.data.sensor_fit = "VERTICAL"
        cam.data.sensor_height = 24.0
        dist = size * args.persp / 24.0                 # the plane through the look-at point shows `size` m of height
        cam.location = c + d * dist
    else:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = size
        cam.data.sensor_fit = "VERTICAL"
        cam.location = c + d * 4.0
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    sun.rotation_euler = (math.radians(52), 0, yaw + math.radians(24))
    scene.render.filepath = os.path.join(args.out, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", scene.render.filepath, flush=True)
print("RENDER_POSE_DONE")
