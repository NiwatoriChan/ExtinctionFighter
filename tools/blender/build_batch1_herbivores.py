"""
tools/blender/build_batch1_herbivores.py
Batch 1 Blender sculpts & GLB exports:
1. ankylo (Ankylosaurus magniventris)
2. stegosaurus (Stegosaurus stenops)
3. parasaurolophus (Parasaurolophus walkeri)
4. apato (Apatosaurus ajax)
"""

import os
import sys
import math
import bpy
import bmesh

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from blender_rig_utils import (
    clear_scene,
    make_pbr_material,
    create_bone_node,
    build_organic_tube,
    build_curved_claw_or_horn,
    build_osteoderm_plate,
    build_anatomical_eye,
    attach_mesh_obj,
    export_fighter_glb,
)

ROOT = os.path.abspath(os.path.join(THIS_DIR, "..", ".."))
TEX_DIR = os.path.join(ROOT, "assets", "textures", "fighters")
OUT_DIR = os.path.join(ROOT, "assets", "models", "fighters")


def tex_paths(fid):
    return (
        os.path.join(TEX_DIR, f"{fid}_albedo.png"),
        os.path.join(TEX_DIR, f"{fid}_bump.png"),
    )


def build_quadruped_leg(name, hip_pos, knee_offset, ankle_offset, foot_offset, r_thigh, r_shin, mat_body, mat_claw, parent):
    """Creates a Bone_LegN pivot at hip_pos with sculpted thigh, shin, ankle, grounded footpad & embedded claws."""
    leg_node = create_bone_node(name, hip_pos, parent=parent)
    p0 = (0.0, 0.0, 0.0)
    p1 = knee_offset
    p2 = ankle_offset
    p3 = foot_offset

    # Smooth continuous limb from rounded shoulder/hip socket tucked seamlessly into torso
    build_organic_tube(
        f"{name}_Limb",
        [
            (p0[0], p0[1], p0[2] + 0.14, r_thigh * 0.82, r_thigh * 0.88),
            (p0[0] + (p1[0] - p0[0]) * 0.45, p0[1] + (p1[1] - p0[1]) * 0.45, p0[2] + (p1[2] - p0[2]) * 0.45, r_thigh * 0.96, r_thigh * 1.02),
            (p1[0], p1[1], p1[2], r_shin * 1.10, r_shin * 1.10),
            (p1[0] + (p2[0] - p1[0]) * 0.5, p1[1] + (p2[1] - p1[1]) * 0.5, p1[2] + (p2[2] - p1[2]) * 0.5, r_shin * 0.94, r_shin * 0.94),
            (p2[0], p2[1], p2[2], r_shin * 0.88, r_shin * 0.88),
            (p3[0], p3[1], p3[2] + 0.04, r_shin * 0.92, r_shin * 0.85),
        ],
        segs_u=16,
        segs_v=22,
        mat=mat_body,
        parent=leg_node,
        taper_start=True,
        taper_end=False,
        subdiv=1,
    )

    # Planted footpad overlapping ankle cleanly on floor
    build_organic_tube(
        f"{name}_FootPad",
        [
            (p3[0] - r_shin * 0.35, p3[1], p3[2] + 0.06, r_shin * 0.98, r_shin * 0.55),
            (p3[0] + r_shin * 0.30, p3[1], p3[2] + 0.04, r_shin * 1.12, r_shin * 0.48),
            (p3[0] + r_shin * 0.85, p3[1], p3[2] + 0.02, r_shin * 0.92, r_shin * 0.34),
        ],
        segs_u=14,
        segs_v=10,
        mat=mat_body,
        parent=leg_node,
        belly_flat=0.28,
        subdiv=1,
    )

    for c_idx, dy in enumerate((-r_shin * 0.58, 0.0, r_shin * 0.58)):
        build_curved_claw_or_horn(
            f"{name}_Claw{c_idx}",
            length=r_shin * 0.72,
            base_r=r_shin * 0.22,
            curve_bend=0.10,
            direction=(1.0, 0.0, -0.18),
            mat=mat_claw,
            parent=leg_node,
            local_pos=(p3[0] + r_shin * 0.62, p3[1] + dy, p3[2] + 0.04),
        )
    return leg_node


def build_ankylo():
    from ankylo_sculptor import build_ankylo_high_definition
    return build_ankylo_high_definition()


def build_stegosaurus():
    from stegosaurus_sculptor import build_stegosaurus_high_definition
    return build_stegosaurus_high_definition()


def build_parasaurolophus():
    from parasaurolophus_sculptor import build_parasaurolophus_high_definition
    return build_parasaurolophus_high_definition()


def build_apato():
    from apato_sculptor import build_apato_high_definition
    return build_apato_high_definition()


def run_all():
    build_ankylo()
    build_stegosaurus()
    build_parasaurolophus()
    build_apato()


if __name__ == "__main__":
    run_all()
