# A .blend to LOOK at a built PMX: the model imported with mmd_tools (mesh, armature, morphs, physics), rigid bodies
# and joints hidden, a sun, a front camera, the Standard view transform, the 3D viewports set to material preview,
# texture paths relative to the .blend.  The PMX itself is made by scripts - this file is only for viewing / posing.
#   blender -b --factory-startup --python pmx_to_blend.py -- <model.pmx> <out.blend> [--no-morphs] [--no-physics]
import math
import os
import sys

import addon_utils
import bpy
from mathutils import Euler, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
pmx, out = os.path.abspath(argv[0]), os.path.abspath(argv[1])
types = {"MESH", "ARMATURE", "DISPLAY"}
if "--no-morphs" not in argv:
    types.add("MORPHS")
if "--no-physics" not in argv:
    types.add("PHYSICS")

bpy.ops.wm.read_homefile(use_empty=True)
addon_utils.enable("mmd_tools", default_set=True)
try:
    bpy.context.preferences.addons["mmd_tools"].preferences.shared_toon_folder = r"E:\tools\MikuMikuDanceE_v932x64\Data"
except Exception as e:
    print("toon folder:", e)
bpy.ops.mmd_tools.import_model(filepath=pmx, scale=0.08, types=types)
scene = bpy.context.scene
root = next((o for o in scene.objects if getattr(o, "mmd_type", "") == "ROOT"), None)
if root is not None:
    for prop in ("show_rigid_bodies", "show_joints", "show_temporary_objects", "show_names_of_rigid_bodies",
                 "show_names_of_joints"):
        try:
            setattr(root.mmd_root, prop, False)
        except Exception as e:
            print("root.%s: %s" % (prop, e))
meshes = [o for o in scene.objects if o.type == "MESH" and getattr(o, "mmd_type", "") not in ("RIGID_BODY", "JOINT")]
top = max((max((o.matrix_world @ Vector(c)).z for c in o.bound_box) for o in meshes), default=1.7)

scene.render.engine = "BLENDER_EEVEE"
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 1000, 1100
world = bpy.data.worlds.new("studio")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.045, 0.045, 0.05, 1)
scene.world = world
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3.0
sun.rotation_euler = (math.radians(52), 0, math.radians(24))
scene.collection.objects.link(sun)
cam = bpy.data.objects.new("front camera", bpy.data.cameras.new("front camera"))
cam.data.type = "ORTHO"
cam.data.ortho_scale = top * 1.13
cam.location = (0.0, -4.0, top / 2)
cam.rotation_euler = (math.radians(90), 0, 0)
scene.collection.objects.link(cam)
scene.camera = cam

n_view = 0
for screen in bpy.data.screens:                 # material preview, looking at the model from the front left
    for area in screen.areas:
        if area.type != "VIEW_3D":
            continue
        for space in area.spaces:
            if space.type != "VIEW_3D":
                continue
            space.shading.type = "MATERIAL"
            try:
                r3d = space.region_3d
                r3d.view_perspective = "PERSP"
                r3d.view_location = (0.0, 0.0, top / 2)
                r3d.view_distance = top * 2.2
                r3d.view_rotation = Euler((math.radians(82), 0, math.radians(-20))).to_quaternion()
            except Exception as e:
                print("view:", e)
            n_view += 1

os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0      # the second save below would leave a .blend1 copy otherwise
bpy.ops.wm.save_as_mainfile(filepath=out)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_mainfile()
missing = [im.filepath for im in bpy.data.images if im.source == "FILE" and im.filepath
           and not os.path.isfile(bpy.path.abspath(im.filepath))]
print("BLEND", out, "| meshes", len(meshes), "vertices", sum(len(o.data.vertices) for o in meshes), "| shape keys",
      sum(len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0 for o in meshes), "| viewports set", n_view,
      "| images", len(bpy.data.images), "missing", missing, "| %.0f MB" % (os.path.getsize(out) / 1e6))
