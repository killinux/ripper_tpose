# Procedural textures of the v12 parts that are NOT cut from the reference pictures (the plates grown from the skin on
# the arms and legs, the back of the vest).  Colours sampled from the MS移植 #44 previews: the armour there is a warm
# dark grey lacquer with red-brown seams - v11's near-black read as matte rubber.
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "v3"))
import textures as TX  # noqa: E402

ARMOR_DARK = np.array([0.105, 0.080, 0.086])
ARMOR_MID = np.array([0.235, 0.190, 0.200])
ARMOR_EDGE = np.array([0.560, 0.215, 0.130])        # the red-brown line along every plate edge


def plate(path, seed=3, size=256):
    """u = distance from the plate's outline (0 at the edge .. 1 at 4 cm inside), v = free: a red-brown edge line, a
    dark groove behind it, then the plate's body, lighter towards the middle"""
    rng = np.random.default_rng(seed)
    u = np.linspace(0, 1, size)[None, :]
    n = TX._noise(size, size, rng, 4)[..., None]
    rise = np.clip((u - 0.12) / 0.5, 0, 1)[..., None]              # lighter away from the edge
    body = ARMOR_DARK[None, None, :] + (ARMOR_MID - ARMOR_DARK)[None, None, :] * (0.35 * n + 0.65 * rise)
    edge = np.exp(-((u - 0.02) / 0.028) ** 2)
    groove = np.exp(-((u - 0.10) / 0.035) ** 2)
    col = body * (1 - 0.7 * groove[..., None])
    col = col + (ARMOR_EDGE[None, None, :] - col) * np.clip(edge, 0, 1)[..., None]
    return TX._save(col, path)


def boot(path, seed=9, size=128):
    """the boots: black lacquer with a cold tint (the reference's boots mirror a blue light)"""
    rng = np.random.default_rng(seed)
    n = TX._noise(size, size, rng, 6)[..., None]
    col = np.array([0.040, 0.042, 0.055])[None, None, :] + n * np.array([0.03, 0.035, 0.06])[None, None, :]
    return TX._save(col, path)
