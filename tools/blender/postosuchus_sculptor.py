"""
tools/blender/postosuchus_sculptor.py
Museum-grade paleontological & portrait-faithful Blender 5.2 builder for the
Postosuchus kirkpatricki GLB model (assets/models/fighters/postosuchus.glb).

Anatomical & visual synthesis:
  - Paleontological osteology & musculoskeletal reconstructions based on
    TTU-P 9000 / 9002 (Chatterjee 1985; Weinbaum 2011, 2013; Bishop et al. 2021):
      * Deep, narrow, heavily braced rauisuchid skull with arched premaxilla,
        subtle subnarial notch, antorbital fossa contour, overhanging rugose
        prefrontal/palpebral supraorbital brow ridges, and upturned mandibular
        chin symphysis bearing heterodont serrated ziphodont dentition.
      * Signature Late Triassic limb disparity & pillar-erect archosaur stance:
        towering, massively muscled hindlimbs with crurotarsal calcaneal ankle
        and broad 5-toed clawed pes, paired with authentically shorter yet sturdy
        load-bearing forelimbs on a lower pectoral girdle, and a strong S-arched
        muscular cervical neck (tall cervical neural spines) holding the huge skull aloft.
      * Athletic, gracile tapering crocodilian-rauisuchian balancing tail across
        4 articulated segments, held clear off the arena floor.
      * Paired paramedian rows of 3D sculpted keeled pyramidal-leaf osteoderms
        running continuously from occiput -> neck -> armored back -> tail,
        flanked by secondary lateral neck/shoulder armor bosses.
  - Palette, scale mosaic & facial ferocity harmonized directly with
    assets/portraits/postosuchus.png:
      * Oxidized copper-terracotta & burnt sienna polygonal cobblestone armor scales
        with deep volcanic charcoal-espresso crevices, dark dorsal saddles, ringed
        caudal bands, dusty sandstone-ochre transverse belly gastralia, weathered
        Triassic battle scars, and fiery molten amber-gold vertical-slit eyes.

Canonical Extinction Kombat 3D rig contract (preserved 100%):
  Bone_Root -> Bone_Hips (Z=1.48)
    -> Bone_Torso
      -> Bone_Neck -> Bone_Head -> Bone_Jaw
      -> Bone_Tail0 -> Bone_Tail1 -> Bone_Tail2 -> Bone_Tail3
    -> Bone_Leg0 (Front Left,  +Y, planted at Z=0)
    -> Bone_Leg1 (Front Right, -Y, planted at Z=0)
    -> Bone_Leg2 (Rear Left,   +Y, planted at Z=0)
    -> Bone_Leg3 (Rear Right,  -Y, planted at Z=0)
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from blender_rig_utils import (
    clear_scene,
    make_pbr_material,
    create_bone_node,
    attach_mesh_obj,
    export_fighter_glb,
    TEX_DIR,
    OUT_DIR,
)
from trex_sculptor import (
    CatmullRomSpline3D,
    _build_grid_bmesh,
    _build_muscular_limb_segment,
)
from gorgonopsia_sculptor import (
    make_pbr_normal_mat,
    build_quadruped_spine_segment,
    build_quadruped_limb_tube,
    build_saber_tooth_mesh,
    build_predator_eye_assembly,
    build_oral_cavity_and_tongue,
    build_clawed_paw,
    render_quadruped_verification_views,
)


def _tex(name):
    p = os.path.join(TEX_DIR, name)
    return p if os.path.exists(p) else None


def _smoothstep(edge0, edge1, x):
    s = max(0.0, min(1.0, (x - edge0) / max(1e-6, edge1 - edge0)))
    return s * s * (3.0 - 2.0 * s)


# ==============================================================================
# 1. CONTINUOUS MASTER SPINE SURFACE EVALUATOR (GRACILE TAIL -> TORSO -> NECK)
# ==============================================================================

def _eval_postosuchus_spine_surface(master_spline, t, theta, cap_scale=1.0):
    """
    Evaluates the sculpted Postosuchus kirkpatricki body cross-section at spline
    parameter t in [0, 1] (0 = gracile tail tip, 1 = internal occiput cap) and
    angle theta (0 = dorsal midline, +/-pi/2 = lateral flank, pi = ventral belly).
    """
    c_world, vals = master_spline.eval_at(t)
    ry, rz = vals[0] * cap_scale, vals[1] * cap_scale
    tangent = master_spline.tangent_at(t)

    lat_axis = Vector((0.0, 1.0, 0.0))
    up_axis = tangent.cross(lat_axis).normalized()
    lat_axis = up_axis.cross(tangent).normalized()

    cos_t = math.cos(theta)
    sin_t = math.sin(theta)
    abs_sin = abs(sin_t)
    sign_s = 1.0 if sin_t >= 0.0 else -1.0

    tail_w  = 1.0 - _smoothstep(0.32, 0.42, t)
    torso_w = _smoothstep(0.34, 0.44, t) * (1.0 - _smoothstep(0.68, 0.78, t))
    neck_w  = _smoothstep(0.70, 0.80, t) * (1.0 - _smoothstep(0.95, 1.00, t))

    # Cross-section shape:
    # - Tail: laterally compressed archosaurian/crocodilian keel
    # - Torso: broad armored dorsal deck + muscular flanks + flat-rounded gastralia belly
    # - Neck: tall cervical muscular crest + heavy armored throat pleats
    lat_exp = 0.90 - 0.06 * torso_w + 0.05 * tail_w
    dorsal_deck = 1.0 + 0.06 * torso_w * math.exp(-(((cos_t - 0.58) / 0.34) ** 2))
    tail_blade = 1.0 - 0.16 * tail_w * (abs(cos_t) ** 1.5)
    y_lat = sign_s * (abs_sin ** lat_exp) * ry * dorsal_deck * tail_blade

    if cos_t >= 0.0:
        # Slightly squared-arched armored back deck on torso, keeling sharply along tail
        d_exp = 0.82 + 0.14 * tail_w
        z_vert = (cos_t ** d_exp) * rz
    else:
        # Flattened gastralia belly on torso, clean ventral contour on tail & neck
        v_exp = 0.86 - 0.08 * torso_w
        belly_flat = 1.0 - 0.10 * torso_w * ((-cos_t) ** 2.2)
        z_vert = -((-cos_t) ** v_exp) * rz * belly_flat

    # 1. Subtle dorsal osteoderm platform & central spinal groove on torso/neck
    if 0.36 < t < 0.93 and cos_t > 0.62:
        plat_w = math.sin(((t - 0.36) / 0.57) * math.pi)
        # Raised twin paramedian shelves at |sin| ~ 0.25 with slight center dip
        shelf = math.exp(-(((abs_sin - 0.26) / 0.20) ** 2))
        groove = math.exp(-((abs_sin / 0.12) ** 2))
        z_vert += (0.045 * shelf - 0.025 * groove) * rz * plat_w * cap_scale

    # 2. Dorsal caudal keel ridge on tail (anchors caudal osteoderms cleanly)
    if tail_w > 0.01 and cos_t > 0.50 and abs_sin < 0.36:
        keel = (1.0 - abs_sin / 0.36) ** 1.4
        z_vert += 0.09 * rz * keel * tail_w * cap_scale

    # 3. Massive iliac pelvic shelf & gluteal hip musculature (signature Postosuchus power!)
    hip_env = math.exp(-(((t - 0.46) / 0.075) ** 2))
    if -0.15 < cos_t < 0.78 and abs_sin > 0.34:
        y_lat += sign_s * 0.115 * ry * hip_env * math.sin(((cos_t + 0.15) / 0.93) * math.pi) * cap_scale
    if cos_t > 0.30:
        z_vert += 0.055 * rz * hip_env * (cos_t ** 1.3) * cap_scale

    # 4. Athletic ribcage sweep & subtle costal contour (NOT bloated)
    if torso_w > 0.01 and -0.22 < cos_t < 0.48 and abs_sin > 0.58:
        rib_wave = 0.5 + 0.5 * math.cos(t * math.pi * 42.0)
        y_lat += sign_s * 0.015 * ry * rib_wave * torso_w * cap_scale

    # 5. Muscular scapular shoulder & sternal brisket over forelimbs (t ~ 0.68)
    scap_env = math.exp(-(((t - 0.68) / 0.075) ** 2))
    if -0.24 < cos_t < 0.65 and abs_sin > 0.36:
        y_lat += sign_s * 0.090 * ry * scap_env * math.sin(((cos_t + 0.24) / 0.89) * math.pi) * cap_scale
    if cos_t < -0.25:
        z_vert -= 0.065 * rz * scap_env * ((-cos_t - 0.25) / 0.75) * cap_scale

    # 6. Tall muscular cervical neural ridge & thick armored throat pleats (Weinbaum 2013 + portrait!)
    if neck_w > 0.005:
        if cos_t > 0.25:
            z_vert += 0.075 * rz * ((cos_t - 0.25) / 0.75) * neck_w * cap_scale
        if cos_t < 0.10:
            pleat = 0.036 * math.sin(t * math.pi * 34.0) * neck_w
            z_vert *= (1.0 + pleat * (1.2 if cos_t < -0.35 else 0.5))
            y_lat *= (1.0 + 0.025 * math.sin(t * math.pi * 34.0) * neck_w)

    # 7. Proximal M. caudofemoralis locomotor bulge at tail base (t ~ 0.28..0.44)
    if 0.24 < t < 0.44 and -0.48 < cos_t < 0.26 and abs_sin > 0.44:
        cf_env = math.sin(((t - 0.24) / 0.20) * math.pi)
        y_lat += sign_s * 0.105 * ry * cf_env * cap_scale

    return c_world + lat_axis * y_lat + up_axis * z_vert


def _eval_spine_point_normal_tangent(master_spline, t, theta):
    """Returns (world_pos, outward_normal, forward_tangent) on the continuous spine surface."""
    p = _eval_postosuchus_spine_surface(master_spline, t, theta)
    p_t1 = _eval_postosuchus_spine_surface(master_spline, min(0.994, t + 0.006), theta)
    p_t0 = _eval_postosuchus_spine_surface(master_spline, max(0.006, t - 0.006), theta)
    p_u1 = _eval_postosuchus_spine_surface(master_spline, t, theta + 0.035)
    p_u0 = _eval_postosuchus_spine_surface(master_spline, t, theta - 0.035)

    tan_v = (p_t1 - p_t0).normalized()
    tan_u = (p_u1 - p_u0).normalized()
    nrm = tan_u.cross(tan_v)
    if nrm.length < 1e-6:
        nrm = Vector((0.0, 0.0, 1.0))
    else:
        nrm.normalize()
    c_world, _ = master_spline.eval_at(t)
    if (p - c_world).dot(nrm) < 0.0:
        nrm = -nrm
    return p, nrm, tan_v


# ==============================================================================
# 2. SCULPTED 3D KEELED PYRAMIDAL-LEAF OSTEODERM SCUTES (CROCODILIAN/RAUISUCHID)
# ==============================================================================

def _build_keeled_osteoderm_mesh(
    name,
    length,
    width,
    height,
    sweep_back=0.34,
    mat=None,
    parent=None,
    local_pos=(0.0, 0.0, 0.0),
    rot_matrix=None,
    segs_u=14,
    segs_v=7,
):
    """
    Sculpts an authentic crocodilian/rauisuchian keeled pyramidal-leaf osteoderm
    matching both Postosuchus dermal armor and assets/portraits/postosuchus.png:
      - Embedded leaf-oval basal root collar (seated inside skin so ZERO gaps!)
      - Concave faceted sides rising sharply to an asymmetric backward-swept
        longitudinal blade keel & slightly blunted battle-worn apex.
    Local axes before orientation: +X = forward, +Y = lateral, +Z = outward normal.
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    hl = length * 0.5
    hw = width * 0.5
    rings = []

    for iv in range(segs_v + 1):
        v = iv / segs_v
        # Embed first ring deep inside skin (-0.28 * height), rise to keel peak (+height)
        if iv == 0:
            z = -height * 0.30
            sx, sy = 1.06, 1.06
            x_shift = 0.0
        else:
            # Concave pyramidal taper along sides while holding fore-aft keel length longer
            t_up = (v - 1.0 / segs_v) / (1.0 - 1.0 / segs_v) if segs_v > 1 else 1.0
            z = height * (-0.06 + 1.06 * (t_up ** 0.88))
            sx = max(0.06, (1.0 - (t_up ** 1.45)) * 0.96 + 0.06)
            sy = max(0.03, (1.0 - (t_up ** 0.80)) * 0.94 + 0.03)
            # Swept backward toward -X like the portrait's ferocious neck/back scutes!
            x_shift = -length * sweep_back * (t_up ** 1.35)

        row = []
        for iu in range(segs_u):
            u = iu / segs_u
            ang = u * math.pi * 2.0
            ca = math.cos(ang)
            sa = math.sin(ang)
            # Leaf-diamond pinching at front/back longitudinal keel (ca = +/-1)
            keel_pinch = 1.0 + 0.16 * (abs(ca) ** 3.0)
            # Slight concave side facet hollow
            side_hollow = 1.0 - 0.10 * (abs(sa) ** 1.8) * (v ** 0.7)
            lx = x_shift + ca * hl * sx * keel_pinch
            ly = sa * hw * sy * side_hollow
            row.append(bm.verts.new((lx, ly, z)))
        rings.append((row, v))

    apex = bm.verts.new((-length * sweep_back, 0.0, height * 1.03))
    base_c = bm.verts.new((0.0, 0.0, -height * 0.34))

    for ir in range(len(rings) - 1):
        r0, v0 = rings[ir]
        r1, v1 = rings[ir + 1]
        for iu in range(segs_u):
            iun = (iu + 1) % segs_u
            u0 = iu / segs_u
            u1 = (iu + 1) / segs_u
            f = bm.faces.new((r0[iu], r0[iun], r1[iun], r1[iu]))
            for lp, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                lp[uv_layer].uv = uv

    top_row, _ = rings[-1]
    bot_row, _ = rings[0]
    for iu in range(segs_u):
        iun = (iu + 1) % segs_u
        u0 = iu / segs_u
        u1 = (iu + 1) / segs_u
        ft = bm.faces.new((top_row[iu], top_row[iun], apex))
        for lp, uv in zip(ft.loops, ((u0, 0.94), (u1, 0.94), (0.5 * (u0 + u1), 1.0))):
            lp[uv_layer].uv = uv
        fb = bm.faces.new((bot_row[iun], bot_row[iu], base_c))
        for lp in fb.loops:
            lp[uv_layer].uv = (u0, 0.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = attach_mesh_obj(bm, name, mat=mat, parent=parent, local_pos=local_pos, subdiv=0)
    if rot_matrix is not None:
        obj.rotation_euler = rot_matrix.to_euler()
    return obj


def _place_osteoderms_along_segment(
    prefix,
    master_spline,
    specs,
    bone_world_pos,
    parent_bone,
    mat,
):
    """
    Places keeled 3D osteoderm scutes flush onto the continuous body surface.
    specs: list of (t, theta, length, width, height, sweep_back, embed_depth)
    """
    origin = Vector(bone_world_pos)
    for idx, (t, theta, length, width, height, sweep_back, embed_depth) in enumerate(specs):
        pos_w, nrm, tan_fwd = _eval_spine_point_normal_tangent(master_spline, t, theta)
        # Orthonormal local frame: X = forward along spine tangent, Z = outward normal
        z_ax = nrm.normalized()
        x_ax = (tan_fwd - z_ax * tan_fwd.dot(z_ax))
        if x_ax.length < 1e-5:
            x_ax = Vector((1.0, 0.0, 0.0))
        x_ax.normalize()
        y_ax = z_ax.cross(x_ax).normalized()
        rot_m = Matrix((
            (x_ax.x, y_ax.x, z_ax.x),
            (x_ax.y, y_ax.y, z_ax.y),
            (x_ax.z, y_ax.z, z_ax.z),
        ))
        local_p = (pos_w - z_ax * embed_depth) - origin
        _build_keeled_osteoderm_mesh(
            f"{prefix}_{idx}",
            length=length,
            width=width,
            height=height,
            sweep_back=sweep_back,
            mat=mat,
            parent=parent_bone,
            local_pos=local_p,
            rot_matrix=rot_m,
        )


# ==============================================================================
# 3. MUSEUM-GRADE SCULPTED RAUISUCHID SKULL, BROW AWNINGS, MANDIBLE & DENTITION
# ==============================================================================

def _build_postosuchus_skull_and_jaw(head_bone, jaw_bone, mats):
    """
    Sculpts a museum-grade, portrait-faithful Postosuchus kirkpatricki head:
      - Deep, laterally-compressed tyrannosaur-meets-crocodilian rauisuchid cranium
      - Prominent knobby prefrontal/palpebral supraorbital brow awnings + 3D brow scutes
      - Subtle antorbital fossa contour, stepped subnarial premaxilla-maxilla notch,
        and deep blunt armored snout with recessed oval external nares
      - Glowing molten amber-gold vertical-slit eyes under sculpted armored eyelids
      - Heavy upturned anterior mandibular chin symphysis (parted 0.22 rad combat snarl)
      - Devastating heterodont ziphodont dentition: premaxillary piercing teeth,
        enlarged recurved anterior maxillary fangs, interlocking upturned lower fangs,
        wet scalloped crimson gums, grooved reptilian tongue, and cheek adductors!
    """
    # Slight predatory downward alert pitch (-0.05 rad = level-aggressive glare)
    pitch_q = Euler((0.0, 0.05, 0.0), "XYZ").to_matrix().to_4x4()

    # Longitudinal upper cranium slices: (x, top_z, bot_z, half_w)
    slices = [
        (-0.34,  0.14, -0.08, 0.003),  # 0: Deep closed cap inside armored nape
        (-0.14,  0.30, -0.14, 0.275),  # 1: Seamless broad occipital junction matching neck
        ( 0.08,  0.33, -0.13, 0.285),  # 2: Massive temporal box & muscular jugal cheeks
        ( 0.28,  0.32, -0.11, 0.258),  # 3: Towering prefrontal/palpebral brow awning & orbit
        ( 0.48,  0.27, -0.11, 0.215),  # 4: Deep maxillary wall & subtle antorbital fossa
        ( 0.68,  0.24, -0.13, 0.188),  # 5: Powerful anterior maxillary fang socket bulge
        ( 0.82,  0.20, -0.10, 0.165),  # 6: Iconic rauisuchid subnarial notch / step
        ( 0.94,  0.17, -0.12, 0.150),  # 7: Blunt, deep arched premaxillary snout & nares
        ( 1.03,  0.10, -0.07, 0.105),  # 8: Rounded armored snout front face
        ( 1.08,  0.03, -0.01, 0.003),  # 9: Closed rostral snout tip
    ]
    top_spline = CatmullRomSpline3D([(s[0], s[3], s[1]) for s in slices])
    bot_spline = CatmullRomSpline3D([(s[0], s[3], s[2]) for s in slices])

    def get_lip_festoon(v):
        # Iconic Postosuchus gentle wavy crocodilian/rauisuchid maxillary festoon + subtle subnarial notch
        return (
            -0.018 * math.exp(-(((v - 0.62) / 0.11) ** 2))   # Downward maxillary fang festoon
            + 0.020 * math.exp(-(((v - 0.77) / 0.065) ** 2))  # Upward subnarial premax-max notch
            - 0.014 * math.exp(-(((v - 0.87) / 0.075) ** 2))  # Downward arched premaxilla hook
            + 0.018 * math.exp(-(((v - 0.28) / 0.10) ** 2))   # Mouth corner tuck
        )

    radial_steps = 64
    length_steps = 84
    skull_rings_v = []
    skull_rings_uv = []

    for iy in range(length_steps + 1):
        v = iy / length_steps
        p_top, _ = top_spline.eval_at(v)
        p_bot, _ = bot_spline.eval_at(v)
        fx = p_top.x
        half_w = max(0.001, p_top.y)
        top_z = p_top.z
        bot_z = p_bot.z + get_lip_festoon(v)

        brow_env     = math.exp(-(((v - 0.35) / 0.095) ** 2))
        orbit_env    = math.exp(-(((v - 0.38) / 0.055) ** 2))
        antorb_env   = math.exp(-(((v - 0.56) / 0.095) ** 2))
        cheek_env    = math.exp(-(((v - 0.21) / 0.10) ** 2))
        max_fang_env = math.exp(-(((v - 0.64) / 0.09) ** 2))
        nasal_env    = _smoothstep(0.32, 0.50, v) * (1.0 - _smoothstep(0.84, 0.95, v))

        row_v = []
        row_uv = []
        for ix in range(radial_steps):
            u = ix / radial_steps
            angle = u * math.pi * 2.0
            s = math.sin(angle)
            c = math.cos(angle)
            abs_s = abs(s)
            sign_s = 1.0 if s >= 0.0 else -1.0

            # Boxy-angular, tall, laterally compressed archosaur snout cross-section
            snout_t = _smoothstep(0.14, 0.38, v)
            # Flatter vertical maxillary flanks with slightly overhanging armored dorsal snout table
            ly = sign_s * (abs_s ** (0.86 - snout_t * 0.12)) * half_w
            mid_z = 0.5 * (top_z + bot_z)
            half_h = 0.5 * (top_z - bot_z)
            oval_z = mid_z + c * half_h

            if c >= 0.0:
                snout_z = bot_z + (top_z - bot_z) * (c ** 0.72)
                lz = oval_z * (1.0 - snout_t) + snout_z * snout_t

                # Prominent knobby prefrontal / palpebral brow awning overhanging the eye (portrait-faithful!)
                if brow_env > 0.01 and 0.14 < c < 0.88:
                    brow_arch = math.sin(((c - 0.14) / 0.74) * math.pi)
                    knob = 1.0 + 0.14 * math.sin(v * math.pi * 28.0)
                    lz += brow_env * brow_arch * 0.072 * knob
                    ly += sign_s * brow_env * brow_arch * 0.066 * knob

                # Twin rugose nasal bridge crests with recessed central skull midline furrow
                if nasal_env > 0.01 and c > 0.42:
                    ridge_s = math.exp(-(((abs_s - 0.48) / 0.24) ** 2))
                    mid_dip = math.exp(-((abs_s / 0.20) ** 2))
                    lz += nasal_env * (0.026 * ridge_s - 0.016 * mid_dip) * (c ** 0.9)
                    ly += sign_s * nasal_env * 0.015 * ridge_s
            else:
                # Vaulted inner bony palate cleanly recessed above upper teeth
                rim = abs_s ** 1.48
                palate_z = bot_z * rim + (bot_z + 0.052 * math.sin(v * math.pi)) * (1.0 - rim)
                lz = oval_z * (1.0 - snout_t) + palate_z * snout_t

            # Deeply recessed eye orbit tucked directly beneath the overhanging brow awning!
            if orbit_env > 0.01 and -0.05 < c < 0.44:
                orb_d = math.sin(((c + 0.05) / 0.49) * math.pi)
                ly *= (1.0 - 0.26 * orbit_env * orb_d)

            # Subtle anatomical antorbital fossa hollowing on upper snout flank (never shrink-wrapped!)
            if antorb_env > 0.01 and 0.02 < c < 0.56:
                af_d = math.sin(((c - 0.02) / 0.54) * math.pi)
                ly *= (1.0 - 0.10 * antorb_env * af_d)

            # Heavy jugal / quadrate muscle cheek flare behind orbit
            if cheek_env > 0.01 and -0.45 < c < 0.35:
                ch_d = math.sin(((c + 0.45) / 0.80) * math.pi)
                ly += sign_s * cheek_env * ch_d * 0.052 * snout_t

            # Robust alveolar root bulge above the enlarged maxillary fangs
            if max_fang_env > 0.01 and -0.35 < c < 0.22:
                mf_d = math.sin(((c + 0.35) / 0.57) * math.pi)
                ly += sign_s * max_fang_env * mf_d * 0.024

            # Crisp recessed oval external nares + subtle raised nostril rim near snout tip!
            l_fx = fx
            n_dist = math.sqrt(
                ((abs_s - 0.64) / 0.23) ** 2
                + ((c - 0.40) / 0.25) ** 2
                + ((v - 0.855) / 0.048) ** 2
            )
            if n_dist < 1.0:
                pit = (1.0 - n_dist) ** 1.35
                l_fx -= pit * 0.026
                ly *= (1.0 - pit * 0.42)
                lz -= pit * 0.018
            elif n_dist < 1.45:
                rim_b = math.sin(((n_dist - 1.0) / 0.45) * math.pi)
                ly += sign_s * rim_b * 0.014
                lz += rim_b * 0.010

            pt = pitch_q @ Vector((l_fx, ly, lz))
            row_v.append(pt)
            row_uv.append((v, u))

        skull_rings_v.append(row_v)
        skull_rings_uv.append(row_uv)

    bm_skull = _build_grid_bmesh(skull_rings_v, skull_rings_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=1)
    attach_mesh_obj(bm_skull, "Posto_UpperCranium", mat=mats["cranium"], parent=head_bone)

    # 1B. Deep Matte-Dark Recessed External Nares Cavities seated strictly INSIDE sculpted pit!
    for side in (-1, 1):
        bm_np = bmesh.new()
        bmesh.ops.create_uvsphere(bm_np, u_segments=14, v_segments=10, radius=0.028)
        np_obj = attach_mesh_obj(
            bm_np, f"Posto_NostrilPit_{side}", mat=mats["nostril"], parent=head_bone,
            local_pos=pitch_q @ Vector((0.972, side * 0.088, 0.072)),
        )
        np_obj.rotation_euler = (side * 0.20, 0.28, -side * 0.50)
        np_obj.scale = (1.30, 0.42, 0.65)

    # 1C. Posterior Occipital Transition Crown Scutes (starts dark osteoderm row cleanly behind brow!)
    for side in (-1, 1):
        for oi, (ox, oy, oz, ol, ow, oh) in enumerate((
            (-0.12, 0.105, 0.285, 0.155, 0.095, 0.072),
            ( 0.01, 0.100, 0.305, 0.135, 0.085, 0.050),
        )):
            rm = (pitch_q.to_3x3() @ Euler((side * 0.20, -0.14, 0.0), "XYZ").to_matrix())
            _build_keeled_osteoderm_mesh(
                f"Posto_CrownScute_{side}_{oi}",
                length=ol, width=ow, height=oh, sweep_back=0.38,
                mat=mats["scute"], parent=head_bone,
                local_pos=pitch_q @ Vector((ox, side * oy, oz)),
                rot_matrix=rm, segs_u=12, segs_v=6,
            )

    # 2. Wet Scalloped Upper Gingiva & Palate Vault (tucked cleanly inside lip margins!)
    gum_r_steps = 20
    gum_l_steps = 28
    gum_rings_v = []
    gum_rings_uv = []
    for iy in range(gum_l_steps + 1):
        v = iy / gum_l_steps
        tv = 0.34 + v * 0.56
        p_top, _ = top_spline.eval_at(tv)
        p_bot, _ = bot_spline.eval_at(tv)
        bz = p_bot.z + get_lip_festoon(tv)
        hw = p_top.y * 0.66
        scallop = 0.005 * abs(math.sin(v * math.pi * 12.0))
        row_v = []
        row_uv = []
        for ix in range(gum_r_steps):
            u = ix / gum_r_steps
            ang = u * math.pi * 2.0
            gy = math.sin(ang) * hw
            gz = bz + 0.032 + math.cos(ang) * (0.018 + scallop)
            row_v.append(pitch_q @ Vector((p_top.x, gy, gz)))
            row_uv.append((u, v))
        gum_rings_v.append(row_v)
        gum_rings_uv.append(row_uv)

    bm_ugum = _build_grid_bmesh(gum_rings_v, gum_rings_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    attach_mesh_obj(bm_ugum, "Posto_UpperGum", mat=mats["gingiva"], parent=head_bone)

    # 3. Upper Ziphodont Heterodont Dentition:
    #    - 4 premaxillary curved piercing teeth per side curving across snout tip
    premax_specs = [
        (0.985, 0.026, 0.098, 0.013, 0.12),
        (0.962, 0.068, 0.112, 0.014, 0.14),
        (0.924, 0.098, 0.120, 0.015, 0.15),
        (0.876, 0.108, 0.106, 0.014, 0.15),
    ]
    #    - 9 spaced maxillary serrated blade teeth per side (enlarged saber-like anterior fangs!)
    max_specs = [
        # (tv_along_skull, length, rx_blade, curve_back)
        (0.735, 0.154, 0.021, 0.18),  # Enlarged anterior maxillary fang #1!
        (0.684, 0.172, 0.023, 0.19),  # Colossal primary maxillary fang #2!
        (0.632, 0.156, 0.021, 0.18),  # Heavy maxillary fang #3
        (0.580, 0.134, 0.018, 0.16),
        (0.530, 0.118, 0.016, 0.15),
        (0.482, 0.105, 0.015, 0.15),
        (0.436, 0.092, 0.014, 0.14),
        (0.392, 0.080, 0.013, 0.13),
        (0.350, 0.068, 0.012, 0.12),
    ]
    for side in (-1, 1):
        for pi, (px, py, plen, prad, pcurve) in enumerate(premax_specs):
            pos = pitch_q @ Vector((px, side * py, -0.090 + pi * 0.004))
            build_saber_tooth_mesh(
                f"Posto_PremaxTooth_{side}_{pi}",
                rx_fore_aft=prad * 1.15, ry_lateral=prad * 0.68,
                length=plen, curve_back=pcurve, is_upper=True, serrated=True,
                mat=mats["tooth"], parent=head_bone,
                local_pos=pos, local_rot=(-side * 0.05, 0.08, 0.0),
                radial_segs=10, height_segs=10,
            )
        for mi, (tv, mlen, mrx, mcurve) in enumerate(max_specs):
            p_top, _ = top_spline.eval_at(tv)
            p_bot, _ = bot_spline.eval_at(tv)
            y_off = p_top.y * 0.70
            z_root = p_bot.z + get_lip_festoon(tv) + 0.022
            build_saber_tooth_mesh(
                f"Posto_MaxTooth_{side}_{mi}",
                rx_fore_aft=mrx, ry_lateral=mrx * 0.54,
                length=mlen, curve_back=mcurve, is_upper=True, serrated=True,
                mat=mats["tooth"], parent=head_bone,
                local_pos=pitch_q @ Vector((p_top.x, side * y_off, z_root)),
                local_rot=(-side * 0.04, 0.05, 0.0),
                radial_segs=12, height_segs=12,
            )

    # 4. Fiery Molten Amber-Gold Vertical-Slit Predator Eyes (deeply hooded beneath brow awning!)
    for side in (-1, 1):
        eye_center = pitch_q @ Vector((0.335, side * 0.198, 0.166))
        build_predator_eye_assembly(
            "Posto", side, eye_center, (-0.05, 0.05, -side * 0.22),
            radius=0.052, mats=mats, parent=head_bone, slit_pupil=True,
        )

    # 5. Heavy Upturned Rauisuchid Mandible (parted 0.30 rad fierce combat snarl — zero tooth clipping!)
    jaw_q = Euler((0.0, 0.30, 0.0), "XYZ").to_matrix().to_4x4()

    # (x, top_z, bot_z, half_w) — deep robust posterior surangular + upturned anterior chin symphysis!
    m_slices = [
        (-0.26,  0.04, -0.07, 0.003),  # 0: Seated deep inside throat (zero hinge gap!)
        (-0.08,  0.11, -0.17, 0.235),  # 1: Massive jaw hinge & angular muscle pocket
        ( 0.14,  0.09, -0.19, 0.225),  # 2: Deep surangular body
        ( 0.38,  0.04, -0.16, 0.178),  # 3: Mid-dentary
        ( 0.60,  0.03, -0.14, 0.146),  # 4: Anterior dentary tapering smoothly
        ( 0.78,  0.05, -0.14, 0.128),  # 5: Diagnostic UPWARD-CURVED mandibular chin symphysis!
        ( 0.90,  0.07, -0.10, 0.108),  # 6: Rugged armored upturned chin prow
        ( 0.96,  0.05, -0.04, 0.070),  # 7: Rounded chin front
        ( 1.00,  0.01, -0.01, 0.003),  # 8: Closed anterior tip
    ]
    m_bot_spline = CatmullRomSpline3D([(s[0], s[3], s[2]) for s in m_slices])
    m_top_spline = CatmullRomSpline3D([(s[0], s[3], s[1]) for s in m_slices])

    m_r_steps = 44
    m_l_steps = 52
    mand_rings_v = []
    mand_rings_uv = []
    for iy in range(m_l_steps + 1):
        v = iy / m_l_steps
        pt_bot, _ = m_bot_spline.eval_at(v)
        pt_top, _ = m_top_spline.eval_at(v)
        fx = pt_bot.x
        half_w = max(0.001, pt_bot.y)
        bot_z = pt_bot.z
        top_z = pt_top.z

        row_v = []
        row_uv = []
        for ix in range(m_r_steps):
            u = ix / m_r_steps
            angle = u * math.pi * 2.0
            s = math.sin(angle)
            c = math.cos(angle)
            abs_s = abs(s)
            sign_s = 1.0 if s >= 0.0 else -1.0

            # Angular armored reptilian chin & flat-sided dentary rami
            ly = sign_s * (abs_s ** 0.76) * half_w
            if c <= 0.0:
                lz = bot_z * (abs(c) ** 0.72)
            else:
                rim = abs_s ** 1.45
                lz = top_z * rim + (top_z - 0.050 * math.sin(v * math.pi)) * (1.0 - rim)

            row_v.append(jaw_q @ Vector((fx, ly, lz)))
            row_uv.append((v, u))
        mand_rings_v.append(row_v)
        mand_rings_uv.append(row_uv)

    bm_mand = _build_grid_bmesh(mand_rings_v, mand_rings_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=1)
    attach_mesh_obj(bm_mand, "Posto_Mandible", mat=mats["cranium"], parent=jaw_bone)

    # Lower scalloped wet crimson gingiva (cleanly seated inside dentary margins)
    lg_r_steps = 18
    lg_l_steps = 24
    lg_rings_v = []
    lg_rings_uv = []
    for iy in range(lg_l_steps + 1):
        v = iy / lg_l_steps
        tv = 0.30 + v * 0.56
        pt_top, _ = m_top_spline.eval_at(tv)
        hw = pt_top.y * 0.62
        scallop = 0.004 * abs(math.sin(v * math.pi * 10.0))
        row_v = []
        row_uv = []
        for ix in range(lg_r_steps):
            u = ix / lg_r_steps
            ang = u * math.pi * 2.0
            gy = math.sin(ang) * hw
            gz = pt_top.z - 0.022 + math.cos(ang) * (0.015 + scallop)
            row_v.append(jaw_q @ Vector((pt_top.x, gy, gz)))
            row_uv.append((u, v))
        lg_rings_v.append(row_v)
        lg_rings_uv.append(row_uv)

    bm_lgum = _build_grid_bmesh(lg_rings_v, lg_rings_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    attach_mesh_obj(bm_lgum, "Posto_LowerGum", mat=mats["gingiva"], parent=jaw_bone)

    # Interlocking Lower Dentary Ziphodont Teeth (spaced curved anterior tusks nested cleanly inside upper arch!)
    lower_specs = [
        # (tv_along_mandible, length, rx_blade, curve_back, y_ratio)
        (0.840, 0.115, 0.015, 0.12, 0.36),  # Anterior chin incisor-fang
        (0.782, 0.148, 0.019, 0.16, 0.58),  # Prominent lower piercing tusk (matches portrait!)
        (0.718, 0.124, 0.017, 0.15, 0.62),
        (0.656, 0.112, 0.016, 0.14, 0.62),
        (0.596, 0.102, 0.015, 0.14, 0.62),
        (0.538, 0.092, 0.014, 0.13, 0.62),
        (0.482, 0.084, 0.013, 0.13, 0.62),
        (0.428, 0.074, 0.012, 0.12, 0.62),
        (0.376, 0.064, 0.011, 0.11, 0.62),
    ]
    for side in (-1, 1):
        for li, (tv, llen, lrx, lcurve, yrat) in enumerate(lower_specs):
            pt_top, _ = m_top_spline.eval_at(tv)
            build_saber_tooth_mesh(
                f"Posto_LowerTooth_{side}_{li}",
                rx_fore_aft=lrx, ry_lateral=lrx * 0.56,
                length=llen, curve_back=lcurve, is_upper=False, serrated=True,
                mat=mats["tooth"], parent=jaw_bone,
                local_pos=jaw_q @ Vector((pt_top.x, side * pt_top.y * yrat, pt_top.z - 0.016)),
                local_rot=(side * 0.05, 0.30, 0.0),
                radial_segs=10, height_segs=10,
            )

    # Muscular grooved reptilian tongue & jaw adductor curtains
    build_oral_cavity_and_tongue(
        "Posto", jaw_bone, jaw_q, mats,
        tongue_x_range=(0.12, 0.78), tongue_width=0.092, tongue_height=0.036,
        adductor_lo=(0.18, 0.155, -0.01), adductor_hi=(0.14, 0.165, 0.11),
        saliva_specs=None,
    )


# ==============================================================================
# 4. PILLAR-ERECT ARCHOSAUR FORELIMBS & TOWERING MUSCULAR HINDLIMBS
# ==============================================================================

def _build_postosuchus_foot(
    prefix,
    leg_bone,
    paw_center_xy,
    local_ground_z,
    toe_specs,
    paw_rx=0.17,
    paw_ry=0.16,
    paw_h=0.095,
    paw_mat=None,
    claw_mat=None,
):
    """
    Sculpts a grounded reptilian manus/pes resting flush at local_ground_z with
    crisp scale UV density and curved grappling claws whose tips sit cleanly at
    Z = local_ground_z (NEVER clipping below the arena floor!).
    """
    from gorgonopsia_sculptor import _build_grid_bmesh_seamless

    px, py = paw_center_xy
    segs_u = 22
    segs_v = 14
    rings_v = []
    rings_uv = []
    u_lo, u_hi = (0.02, 0.28)
    for iv in range(segs_v + 1):
        v = iv / segs_v
        phi = (v - 0.5) * math.pi
        c_phi = math.cos(phi)
        s_phi = math.sin(phi)
        row_v = []
        row_uv = []
        for iu in range(segs_u):
            u = iu / segs_u
            ang = u * math.pi * 2.0
            lx = px + math.cos(ang) * paw_rx * c_phi
            ly = py + math.sin(ang) * paw_ry * c_phi
            if s_phi >= 0.0:
                lz = local_ground_z + paw_h * 0.24 + (s_phi ** 0.80) * (paw_h * 0.88)
            else:
                lz = local_ground_z + paw_h * 0.24 * (1.0 + s_phi * 0.96)
            row_v.append(Vector((lx, ly, lz)))
            u_tex = u_lo + (u_hi - u_lo) * (0.5 + 0.5 * math.cos(ang))
            row_uv.append((u_tex, 0.44 + 0.38 * v))
        rings_v.append(row_v)
        rings_uv.append(row_uv)

    bm_paw = _build_grid_bmesh_seamless(rings_v, rings_uv, close_u=True, cap_start=True, cap_end=True, wrap_uv_seam=False)
    attach_mesh_obj(bm_paw, f"{prefix}_PawPad", mat=paw_mat, parent=leg_bone)

    for ti, (ang_yaw, y_off, t_len, t_rad, c_len, c_rad) in enumerate(toe_specs):
        t_start = Vector((px + paw_rx * 0.40, py + y_off, local_ground_z + t_rad * 1.18))
        dx = math.cos(ang_yaw) * t_len
        dy = math.sin(ang_yaw) * t_len
        t_end = Vector((t_start.x + dx, t_start.y + dy, local_ground_z + t_rad * 1.05))

        _build_muscular_limb_segment(
            f"{prefix}_Toe_{ti}",
            t_start,
            t_end,
            lambda t, ang, tr=t_rad: (
                tr * (1.0 - 0.16 * t) * 1.08,
                tr * (1.0 - 0.16 * t) * 0.88,
                0.0,
                0.0,
            ),
            paw_mat,
            leg_bone,
            prox_overlap=0.35, dist_overlap=0.08, radial_segs=12, height_segs=10,
            v_uv_range=(0.48, 0.72),
        )
        # Angle claw gently above horizontal (-1.66 rad) so curved tip grazes local_ground_z cleanly (Z >= 0)!
        build_saber_tooth_mesh(
            f"{prefix}_Claw_{ti}",
            rx_fore_aft=c_rad * 1.10,
            ry_lateral=c_rad * 0.68,
            length=c_len,
            curve_back=0.14,
            is_upper=True,
            serrated=False,
            mat=claw_mat,
            parent=leg_bone,
            local_pos=Vector((t_end.x, t_end.y, local_ground_z + t_rad * 1.25)),
            local_rot=(0.0, -1.68, ang_yaw),
            radial_segs=10,
            height_segs=10,
        )


def _build_postosuchus_forelimb(leg_bone, side, local_ground_z, mats, idx):
    """
    Sculpts an authentically compact, muscular Postosuchus forelimb (Bone_Leg0/1)
    mounted on the lower pectoral girdle (world Z = 1.22 -> local_ground_z = -1.22):
      - True Late Triassic limb disparity (~66% of hindlimb height!), muscular upper
        arm & triceps tucked smoothly into the deep chest, athletic backward-bent
        elbow, sturdy armored forearm, and grounded 5-toed clawed manus at Z = 0!
    """
    leg_ctrl = [
        ( 0.04, -side * 0.22,  0.16, 0.205, 0.245,  0.00),  # 0: Shoulder seated deep inside pectoral ribcage
        (-0.04,  side * 0.02, -0.14, 0.195, 0.232, -0.02),  # 1: Heavy muscular deltoid & triceps
        (-0.18,  side * 0.08, -0.48, 0.145, 0.168, -0.03),  # 2: Clear athletic backward-angled elbow!
        (-0.04,  side * 0.07, -0.82, 0.122, 0.138,  0.02),  # 3: Sturdy armored forearm
        ( 0.06,  side * 0.06, -1.06, 0.102, 0.108,  0.01),  # 4: Compact load-bearing wrist
        ( 0.12,  side * 0.055, local_ground_z + 0.072, 0.112, 0.070, 0.00),  # 5: Grounded manus bridge
    ]
    build_quadruped_limb_tube(
        f"Posto_Foreleg_{idx}", leg_ctrl, mats["hide"], leg_bone,
        radial_segs=26, height_segs=38, v_uv_range=(0.24, 0.88),
        taper_start=True, taper_end=False, dorsal_uv_band=(0.02, 0.28),
    )

    # 3 subtle armored osteoderm bosses running down outer shoulder/elbow/forearm
    for si, (sx, sy, sz, sl, sw, sh) in enumerate((
        (-0.06, side * 0.180, -0.18, 0.12, 0.075, 0.032),
        (-0.16, side * 0.195, -0.45, 0.11, 0.070, 0.028),
        (-0.05, side * 0.160, -0.74, 0.10, 0.062, 0.024),
    )):
        rm = Euler((side * 1.48, 0.14, 0.0), "XYZ").to_matrix()
        _build_keeled_osteoderm_mesh(
            f"Posto_ForeScute_{idx}_{si}",
            length=sl, width=sw, height=sh, sweep_back=0.18,
            mat=mats["scute"], parent=leg_bone,
            local_pos=(sx, sy, sz), rot_matrix=rm, segs_u=8, segs_v=4,
        )

    # Compact 5-toed reptilian manus (stout curved grappling claws on I-IV, smaller outer digit V)
    toe_specs = [
        ( 0.46,  0.076, 0.132, 0.027, 0.085, 0.019),
        ( 0.22,  0.039, 0.165, 0.031, 0.104, 0.022),
        ( 0.00,  0.000, 0.178, 0.033, 0.112, 0.023),
        (-0.22, -0.039, 0.158, 0.030, 0.098, 0.021),
        (-0.48, -0.074, 0.112, 0.024, 0.066, 0.016),
    ]
    _build_postosuchus_foot(
        f"Posto_ForeFoot_{idx}", leg_bone, (0.16, side * 0.055), local_ground_z,
        toe_specs, paw_rx=0.142, paw_ry=0.132, paw_h=0.080,
        paw_mat=mats["hide"], claw_mat=mats["claw"],
    )


def _build_postosuchus_hindlimb(leg_bone, side, local_ground_z, mats, idx):
    """
    Sculpts a towering, massively muscled pillar-erect Postosuchus hindlimb
    (Bone_Leg2/3, mounted high at world Z = 1.56 -> local_ground_z = -1.56):
      - Huge Bishop et al. (2021) pelvic & thigh musculature (3x Nile croc scaling!)
      - Parasagittal pillar-erect alignment beneath the tall elevated ilium
      - Prominent forward knee, sculpted gastrocnemius calf, backward-projecting
        crurotarsal calcaneal heel tuber, steep athletic metatarsals, and broad
        5-toed clawed archosaur pes planted flat on Z = 0!
    """
    leg_ctrl = [
        (-0.02, -side * 0.22,  0.14, 0.250, 0.335,  0.00),  # 0: Deep pelvic socket inside tall ilium
        ( 0.11,  side * 0.03, -0.24, 0.262, 0.345,  0.02),  # 1: Massive muscular thigh belly!
        ( 0.24,  side * 0.07, -0.64, 0.188, 0.225,  0.02),  # 2: Prominent forward knee
        ( 0.02,  side * 0.07, -0.98, 0.168, 0.205, -0.02),  # 3: Heavy gastrocnemius calf
        (-0.15,  side * 0.065,-1.22, 0.130, 0.155, -0.02),  # 4: Crurotarsal calcaneal heel tuber!
        (-0.04,  side * 0.062,-1.40, 0.118, 0.128,  0.00),  # 5: Steep semi-digitigrade metatarsus
        ( 0.06,  side * 0.060, local_ground_z + 0.082, 0.135, 0.078, 0.00),  # 6: Grounded pes bridge
    ]
    build_quadruped_limb_tube(
        f"Posto_Hindleg_{idx}", leg_ctrl, mats["hide"], leg_bone,
        radial_segs=28, height_segs=44, v_uv_range=(0.20, 0.90),
        taper_start=True, taper_end=False, dorsal_uv_band=(0.02, 0.28),
    )

    # Subtle outer thigh & shin osteoderm armor bosses
    for si, (sx, sy, sz, sl, sw, sh) in enumerate((
        ( 0.06, side * 0.255, -0.22, 0.15, 0.090, 0.036),
        ( 0.15, side * 0.225, -0.54, 0.13, 0.080, 0.030),
        (-0.02, side * 0.195, -0.88, 0.11, 0.068, 0.026),
    )):
        rm = Euler((side * 1.48, 0.08, 0.0), "XYZ").to_matrix()
        _build_keeled_osteoderm_mesh(
            f"Posto_HindScute_{idx}_{si}",
            length=sl, width=sw, height=sh, sweep_back=0.18,
            mat=mats["scute"], parent=leg_bone,
            local_pos=(sx, sy, sz), rot_matrix=rm, segs_u=8, segs_v=4,
        )

    # Powerful broad 5-toed terrestrial pes with stout curved dark keratin claws
    toe_specs = [
        ( 0.40,  0.094, 0.192, 0.034, 0.112, 0.023),
        ( 0.19,  0.047, 0.235, 0.038, 0.132, 0.026),
        ( 0.00,  0.000, 0.255, 0.040, 0.142, 0.028),
        (-0.19, -0.047, 0.228, 0.037, 0.128, 0.025),
        (-0.42, -0.092, 0.148, 0.029, 0.080, 0.018),
    ]
    _build_postosuchus_foot(
        f"Posto_HindFoot_{idx}", leg_bone, (0.16, side * 0.060), local_ground_z,
        toe_specs, paw_rx=0.22, paw_ry=0.165, paw_h=0.100,
        paw_mat=mats["hide"], claw_mat=mats["claw"],
    )


# ==============================================================================
# 5. MAIN HIGH-DEFINITION POSTOSUCHUS KIRKPATRICKI BUILDER & GLB EXPORTER
# ==============================================================================

def build_postosuchus_high_definition(render_views=False):
    clear_scene()

    mats = {
        "hide": make_pbr_normal_mat(
            "Mat_BodyPrimary",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.62,
            metallic=0.02,
            albedo_path=_tex("postosuchus_albedo.png"),
            normal_path=_tex("postosuchus_normal.png"),
            normal_strength=0.78,
        ),
        "cranium": make_pbr_normal_mat(
            "Mat_BodyPrimary_Skull",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.56,
            metallic=0.02,
            albedo_path=_tex("postosuchus_cranium_albedo.png"),
            normal_path=_tex("postosuchus_cranium_normal.png"),
            normal_strength=0.84,
        ),
        "scute": make_pbr_normal_mat(
            "Mat_Secondary",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.52,
            metallic=0.04,
            albedo_path=_tex("postosuchus_scute_albedo.png"),
            normal_path=_tex("postosuchus_scute_normal.png"),
            normal_strength=0.76,
        ),
        "eyelid": make_pbr_normal_mat(
            "Mat_Eyelid",
            base_color=(0.30, 0.14, 0.08, 1.0),
            roughness=0.58,
            metallic=0.02,
            normal_path=_tex("postosuchus_cranium_normal.png"),
            normal_strength=0.50,
        ),
        "nostril": make_pbr_material(
            "Mat_NostrilInterior",
            base_color=(0.012, 0.008, 0.008, 1.0),
            roughness=0.95,
            metallic=0.0,
        ),
        "tooth": make_pbr_normal_mat(
            "Mat_Accent",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.18,
            metallic=0.02,
            albedo_path=_tex("postosuchus_tooth_albedo.png"),
            normal_path=_tex("postosuchus_tooth_normal.png"),
            normal_strength=0.28,
        ),
        "claw": make_pbr_normal_mat(
            "Mat_Claw",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.42,
            metallic=0.03,
            albedo_path=_tex("postosuchus_claw_albedo.png"),
            normal_path=_tex("postosuchus_claw_normal.png"),
            normal_strength=0.48,
        ),
        "gingiva": make_pbr_normal_mat(
            "Mat_JawMembrane",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.16,
            metallic=0.02,
            albedo_path=_tex("postosuchus_mucosa_albedo.png"),
            normal_path=_tex("postosuchus_mucosa_normal.png"),
            normal_strength=0.32,
        ),
        "mucosa": make_pbr_normal_mat(
            "Mat_OralMucosa",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.20,
            metallic=0.02,
            albedo_path=_tex("postosuchus_mucosa_albedo.png"),
            normal_path=_tex("postosuchus_mucosa_normal.png"),
            normal_strength=0.35,
        ),
        "iris": make_pbr_material(
            "Mat_Eye",
            base_color=(1.0, 0.92, 0.72, 1.0),
            roughness=0.06,
            emissive=(0.95, 0.52, 0.06, 1.0),
            emissive_strength=0.38,
            albedo_path=_tex("postosuchus_iris_albedo.png"),
        ),
        "pupil": make_pbr_material(
            "Mat_Pupil",
            base_color=(0.012, 0.012, 0.012, 1.0),
            roughness=0.05,
        ),
        "catchlight": make_pbr_material(
            "Mat_Catchlight",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.02,
            emissive=(1.0, 1.0, 1.0, 1.0),
            emissive_strength=0.95,
        ),
    }
    mats["secondary"] = mats["scute"]

    # Canonical Postosuchus Rig Hierarchy (Bone_Hips at Z = 1.48, matches animBaseHipsY!)
    root  = create_bone_node("Bone_Root",  (0.0, 0.0, 0.0))
    hips  = create_bone_node("Bone_Hips",  (0.0, 0.0, 1.48), parent=root)
    torso = create_bone_node("Bone_Torso", (0.0, 0.0, 0.00), parent=hips)
    neck  = create_bone_node("Bone_Neck",  (0.92, 0.0, -0.08), parent=torso) # World (0.92, 0, 1.40)
    head  = create_bone_node("Bone_Head",  (0.66, 0.0,  0.34), parent=neck)  # World (1.58, 0, 1.74)
    jaw   = create_bone_node("Bone_Jaw",   (0.08, 0.0, -0.14), parent=head)  # World (1.66, 0, 1.60)

    # 4 Articulated Caudal Segments (Bone_Tail0..3)
    tail0 = create_bone_node("Bone_Tail0", (-0.88, 0.0,  0.08), parent=torso) # World (-0.88, 0, 1.56)
    tail1 = create_bone_node("Bone_Tail1", (-0.74, 0.0, -0.13), parent=tail0) # World (-1.62, 0, 1.43)
    tail2 = create_bone_node("Bone_Tail2", (-0.74, 0.0, -0.14), parent=tail1) # World (-2.36, 0, 1.29)
    tail3 = create_bone_node("Bone_Tail3", (-0.70, 0.0, -0.06), parent=tail2) # World (-3.06, 0, 1.23)

    # Continuous Master Spine Spline (14 control points -> 13 spans):
    # Signature Postosuchus silhouette: proud elevated iliac pelvis -> gently sloping athletic ribcage ->
    # slightly lower pectoral girdle -> powerful rising S-curved armored cervical neck -> massive skull!
    spine_ctrl = [
        (-3.86, 0.0, 1.25, 0.004, 0.004),  # 0: Tapered tail tip (held gracefully off floor)
        (-3.46, 0.0, 1.22, 0.056, 0.072),  # 1: Distal tail blade
        (-3.06, 0.0, 1.23, 0.095, 0.120),  # 2: Bone_Tail3 pivot
        (-2.36, 0.0, 1.29, 0.145, 0.178),  # 3: Bone_Tail2 pivot
        (-1.62, 0.0, 1.43, 0.212, 0.246),  # 4: Bone_Tail1 pivot (caudofemoralis taper)
        (-0.88, 0.0, 1.56, 0.300, 0.332),  # 5: Bone_Tail0 pivot (tail root)
        (-0.56, 0.0, 1.61, 0.365, 0.395),  # 6: Elevated iliac pelvic crest (towering hindlimb power!)
        (-0.08, 0.0, 1.53, 0.376, 0.412),  # 7: Athletic tucked lumbar waist
        ( 0.42, 0.0, 1.43, 0.410, 0.448),  # 8: Deep arched thoracic ribcage sloping forward
        ( 0.82, 0.0, 1.38, 0.372, 0.408),  # 9: Lower pectoral shoulder girdle (authentic limb disparity!)
        ( 1.12, 0.0, 1.50, 0.320, 0.352),  # 10: Powerful upward-rising cervical neck base
        ( 1.40, 0.0, 1.67, 0.285, 0.315),  # 11: Thick armored mid-neck crest
        ( 1.64, 0.0, 1.76, 0.268, 0.282),  # 12: Seamless occipital junction inside rear skull
        ( 1.86, 0.0, 1.75, 0.004, 0.004),  # 13: Internal skull cap
    ]
    master_spine = CatmullRomSpline3D(spine_ctrl)

    n_sp = float(len(spine_ctrl) - 1)  # 13.0
    t_j_tail3 = 2.0 / n_sp
    t_j_tail2 = 3.0 / n_sp
    t_j_tail1 = 4.0 / n_sp
    t_j_tail0 = 5.0 / n_sp
    t_j_neck  = 9.35 / n_sp
    overlap = 0.042

    build_quadruped_spine_segment(
        "Posto_TailSeg3", master_spine, _eval_postosuchus_spine_surface,
        0.0, t_j_tail3 + overlap, None, t_j_tail3,
        (-3.06, 0.0, 1.23), tail3, mats["hide"], segs_u=30, segs_v=20,
    )
    build_quadruped_spine_segment(
        "Posto_TailSeg2", master_spine, _eval_postosuchus_spine_surface,
        t_j_tail3 - overlap, t_j_tail2 + overlap, t_j_tail3, t_j_tail2,
        (-2.36, 0.0, 1.29), tail2, mats["hide"], segs_u=32, segs_v=20,
    )
    build_quadruped_spine_segment(
        "Posto_TailSeg1", master_spine, _eval_postosuchus_spine_surface,
        t_j_tail2 - overlap, t_j_tail1 + overlap, t_j_tail2, t_j_tail1,
        (-1.62, 0.0, 1.43), tail1, mats["hide"], segs_u=34, segs_v=20,
    )
    build_quadruped_spine_segment(
        "Posto_TailSeg0", master_spine, _eval_postosuchus_spine_surface,
        t_j_tail1 - overlap, t_j_tail0 + overlap, t_j_tail1, t_j_tail0,
        (-0.88, 0.0, 1.56), tail0, mats["hide"], segs_u=36, segs_v=22,
    )
    build_quadruped_spine_segment(
        "Posto_Torso", master_spine, _eval_postosuchus_spine_surface,
        t_j_tail0 - overlap, t_j_neck + overlap, t_j_tail0, t_j_neck,
        (0.0, 0.0, 1.48), torso, mats["hide"], segs_u=48, segs_v=38,
    )
    build_quadruped_spine_segment(
        "Posto_Neck", master_spine, _eval_postosuchus_spine_surface,
        t_j_neck - overlap, 1.0, t_j_neck, None,
        (0.92, 0.0, 1.40), neck, mats["hide"], segs_u=44, segs_v=28,
    )

    # ------------------------------------------------------------------
    # 3D SCULPTED PAIRED PARAMEDIAN OSTEODERM ARMOR (NECK, BACK & TAIL!)
    # ------------------------------------------------------------------
    # A. Cervical Neck Osteoderms (Bone_Neck): fierce twin dorsal rows + bold staggered lateral neck spikes!
    neck_scutes = []
    for k in range(5):
        tk = 0.742 + k * 0.043  # 0.742 .. 0.914
        h_k = 0.112 + (1.0 - abs(k - 2.0) / 2.5) * 0.026
        for s in (-1.0, 1.0):
            # Primary paramedian cervical dorsal osteoderm spikes
            neck_scutes.append((tk, s * 0.23, 0.172, 0.118, h_k, 0.42, 0.022))
            # Secondary bold lateral cervical armor spikes (iconic layered armor cascade in portrait!)
            if k < 4:
                neck_scutes.append((tk + 0.018, s * 0.64, 0.145, 0.102, h_k * 0.80, 0.36, 0.020))
    _place_osteoderms_along_segment("Posto_NeckOsteo", master_spine, neck_scutes, (0.92, 0.0, 1.40), neck, mats["scute"])

    # B. Dorsal Torso Osteoderms (Bone_Torso): paired imbricated shield rows + shoulder flank bosses!
    torso_scutes = []
    for k in range(10):
        tk = 0.398 + k * 0.0342  # 0.398 .. 0.706
        arch_env = 0.88 + 0.22 * math.sin((k / 9.0) * math.pi)
        for s in (-1.0, 1.0):
            # Broad paramedian keeled dorsal armor plates
            torso_scutes.append((tk, s * 0.22, 0.198 * arch_env, 0.148 * arch_env, 0.100 * arch_env, 0.38, 0.024))
            # Secondary lateral paravertebral armor bosses along shoulders & upper ribs
            if 1 <= k <= 8 and (k % 2 == 0 or k >= 6):
                torso_scutes.append((tk + 0.012, s * 0.56, 0.148, 0.100, 0.068 * arch_env, 0.30, 0.020))
    _place_osteoderms_along_segment("Posto_BackOsteo", master_spine, torso_scutes, (0.0, 0.0, 1.48), torso, mats["scute"])

    # C. Articulated Caudal Osteoderms (Bone_Tail0..3): paired rows converging into serrated tail crest!
    tail0_scutes = []
    for k in range(3):
        tk = 0.318 + k * 0.026
        for s in (-1.0, 1.0):
            tail0_scutes.append((tk, s * 0.19, 0.160, 0.105, 0.084, 0.38, 0.020))
    _place_osteoderms_along_segment("Posto_Tail0Osteo", master_spine, tail0_scutes, (-0.88, 0.0, 1.56), tail0, mats["scute"])

    tail1_scutes = []
    for k in range(3):
        tk = 0.238 + k * 0.025
        for s in (-1.0, 1.0):
            tail1_scutes.append((tk, s * 0.15, 0.142, 0.088, 0.076, 0.42, 0.018))
    _place_osteoderms_along_segment("Posto_Tail1Osteo", master_spine, tail1_scutes, (-1.62, 0.0, 1.43), tail1, mats["scute"])

    tail2_scutes = []
    for k in range(4):
        tk = 0.160 + k * 0.019
        tail2_scutes.append((tk, 0.0, 0.128 - k * 0.004, 0.062, 0.078 - (3 - k) * 0.004, 0.46, 0.014))
    _place_osteoderms_along_segment("Posto_Tail2Osteo", master_spine, tail2_scutes, (-2.36, 0.0, 1.29), tail2, mats["scute"])

    tail3_scutes = []
    for k in range(4):
        tk = 0.045 + k * 0.028
        sc_f = 0.50 + 0.50 * (k / 3.0)
        tail3_scutes.append((tk, 0.0, 0.110 * sc_f, 0.046 * sc_f, 0.064 * sc_f, 0.48, 0.010))
    _place_osteoderms_along_segment("Posto_Tail3Osteo", master_spine, tail3_scutes, (-3.06, 0.0, 1.23), tail3, mats["scute"])

    # Sculpted Rauisuchid Skull, Brow Awnings, Upturned Mandible & Heterodont Ziphodont Teeth
    _build_postosuchus_skull_and_jaw(head, jaw, mats)

    # 4 Pillar-Erect Archosaur Limbs (exact canonical order: 0=FL, 1=FR, 2=RL, 3=RR)
    leg_specs = [
        (0, ( 0.74,  0.34, -0.26),  1.0, True),   # Front Left  (Blender +Y, compact muscular pectoral limb!)
        (1, ( 0.74, -0.34, -0.26), -1.0, True),   # Front Right (Blender -Y)
        (2, (-0.62,  0.34,  0.08),  1.0, False),  # Rear Left   (Blender +Y, towering pelvic pillar limb!)
        (3, (-0.62, -0.34,  0.08), -1.0, False),  # Rear Right  (Blender -Y)
    ]
    for idx, pos, side, is_front in leg_specs:
        lbone = create_bone_node(f"Bone_Leg{idx}", pos, parent=hips)
        local_ground_z = -(1.48 + pos[2])
        if is_front:
            _build_postosuchus_forelimb(lbone, side, local_ground_z, mats, idx)
        else:
            _build_postosuchus_hindlimb(lbone, side, local_ground_z, mats, idx)

    out_path = os.path.join(OUT_DIR, "postosuchus.glb")
    export_fighter_glb(out_path)

    if render_views:
        render_quadruped_verification_views(
            prefix="postosuchus_v3",
            head_target=(2.05, 0.0, 1.72),
            head_cam=(3.55, -1.65, 1.88),
            center_x=-0.35,
            center_z=1.18,
        )

    return out_path


if __name__ == "__main__":
    do_render = "--render" in sys.argv
    build_postosuchus_high_definition(render_views=do_render)
