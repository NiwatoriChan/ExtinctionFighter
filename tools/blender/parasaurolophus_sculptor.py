"""
tools/blender/parasaurolophus_sculptor.py
Museum-grade paleontological & portrait-faithful Blender 5.2 builder for the
Parasaurolophus walkeri GLB model (assets/models/fighters/parasaurolophus.glb).

Anatomical & visual synthesis:
  - Silhouette & proportions based on the ROM 768 Parasaurolophus walkeri holotype
    (Parks, 1922), Scott Hartman's robust lambeosaurine skeletal reconstruction,
    and Mark Witton / Prehistoric Planet / Saurian life restorations:
      * Iconic long, hollow, backward-sweeping tubular cranial crest emerging smoothly
        from the nasal bridge over the forehead and arcing gracefully past the occiput
        above the neck with a clean open air gap (no fictional neck sail membrane!).
      * Broad, flattened, spatulate dark keratinous duck-bill beak (rhamphotheca),
        recessed elliptical external nares, muscular fleshy buccal cheek pouches,
        and sculpted brow ridges framing luminous golden-amber eyes.
      * Robust, athletic facultatively bipedal fighting posture: thick equine-like
        muscular S-curved neck, deep arched barrel ribcage, low rhythmic hadrosaurian
        dorsal midline dermal ridge scutes, and a tall laterally-compressed ribbon-like
        balancing tail across 4 articulated segments.
      * Hadrosaurian forelimbs (humerus longer than forearm) ending in the authentic
        fleshy padded "mitten" manus with broad dark keratinous hooves (digits II-IV)
        and small vestigial outer digit V.
      * Massive muscular digitigrade hindlimbs (thigh, gastrocnemius calf, hock,
        metatarsus) resting cleanly on Z = 0 with a broad tridactyl pes bearing
        spade-shaped blunt dark keratinous hooves (unguals).
  - Hide, markings & crest palette harmonized directly with
    assets/portraits/parasaurolophus.png:
      * Forest teal-olive & verdigris-moss uniform polygonal tubercle scales (ROM 768)
        with dark charcoal-pine dorsal tiger stripes and warm golden-ochre throat/belly.
      * Vivid burnt crimson-terracotta to fiery orange-amber display crest with twin
        dark charcoal longitudinal acoustic stripes along its hollow tube chambers.

Canonical Extinction Kombat 3D rig contract (preserved 100%):
  Bone_Root -> Bone_Hips (Z=1.95)
    -> Bone_Torso
      -> Bone_Neck -> Bone_Head
                      -> Special_SonicCrest
                      -> Bone_Jaw
      -> Bone_Arm0 (Left +Y), Bone_Arm1 (Right -Y)
    -> Bone_Tail0 -> Bone_Tail1 -> Bone_Tail2 -> Bone_Tail3
    -> Bone_Leg0 (Left +Y), Bone_Leg1 (Right -Y)
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Euler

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
    _build_curved_limb_tube,
    _make_trex_pbr_mat,
)
from stegosaurus_sculptor import (
    _build_curved_eyelid_arc,
)


def _tex(name):
    p = os.path.join(TEX_DIR, name)
    return p if os.path.exists(p) else None


# ---------------------------------------------------------------------------
# 1. CONTINUOUS MASTER SPINE SURFACE EVALUATOR (RIBBON TAIL -> TORSO -> NECK)
# ---------------------------------------------------------------------------

def _eval_spine_surface(master_spline, t, theta, cap_scale=1.0):
    """
    Evaluates the sculpted Parasaurolophus body cross-section at spline parameter t in [0, 1]
    (0 = laterally-compressed ribbon tail tip, 1 = internal skull occiput cap) and angle theta
    (0 = dorsal midline crest, +/-pi/2 = lateral flank, pi = ventral belly/throat).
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

    t_tail_end = 5.0 / 14.0    # ~0.357 (Pelvis rear / Bone_Tail0 junction)
    t_neck_start = 9.0 / 14.0  # ~0.643 (Pectoral / Bone_Neck junction)

    is_tail = t <= t_tail_end
    is_torso = t_tail_end < t < t_neck_start
    is_neck = t >= t_neck_start

    if is_torso:
        torso_u = (t - t_tail_end) / (t_neck_start - t_tail_end)
        torso_env = math.sin(torso_u * math.pi)
        # Deep hadrosaurian herbivore barrel ribcage with proud arched neural-spine ridge
        belly_flare = 1.0 + 0.09 * max(0.0, -cos_t) * torso_env
        dorsal_pinch = 1.0 - 0.16 * (max(0.0, cos_t) ** 1.7)
        y_lat = sign_s * (abs_sin ** 0.86) * ry * belly_flare * dorsal_pinch
    elif is_neck:
        # Robust non-shrink-wrapped equine/bovid-like muscular hadrosaur neck
        neck_u = min(1.0, (t - t_neck_start) / (1.0 - t_neck_start))
        neck_env = math.sin(min(1.0, neck_u * 1.06) * math.pi)
        dorsal_pinch = 1.0 - 0.18 * (max(0.0, cos_t) ** 1.6) * (0.5 + 0.5 * neck_env)
        ventral_full = 1.0 + 0.12 * math.exp(-(((cos_t + 0.35) / 0.44) ** 2)) * neck_env
        y_lat = sign_s * (abs_sin ** 0.88) * ry * dorsal_pinch * ventral_full
    else:
        # Signature tall laterally-compressed ribbon-like hadrosaur tail!
        tail_u = t / t_tail_end
        blade_pinch = 1.0 - 0.24 * (abs(cos_t) ** 1.6) * (1.0 - 0.45 * tail_u)
        y_lat = sign_s * (abs_sin ** 0.90) * ry * blade_pinch

    if cos_t >= 0.0:
        z_vert = (cos_t ** 0.88) * rz
    else:
        v_exp = 0.84 if is_torso else (0.88 if is_neck else 0.92)
        z_vert = -((-cos_t) ** v_exp) * rz

    # 1. Sculpted dorsal neural spine & nuchal ligament ridge (anchors midline dermal frill)
    if 0.08 < t < 0.94 and cos_t > 0.56 and abs_sin < 0.34:
        ridge_env = math.sin(((t - 0.08) / 0.86) * math.pi)
        arch = (1.0 - abs_sin / 0.34) ** 1.5
        z_vert += arch * 0.075 * rz * ridge_env * cap_scale

    # 2. Torso musculature: iliac hip shelf, subtle ribcage contour, scapular shoulder & chest brisket
    if is_torso:
        torso_u = (t - t_tail_end) / (t_neck_start - t_tail_end)
        torso_env = math.sin(torso_u * math.pi)
        if -0.25 < cos_t < 0.45 and abs_sin > 0.56:
            rib_wave = 0.5 + 0.5 * math.cos(t * math.pi * 44.0)
            y_lat += sign_s * 0.014 * ry * rib_wave * torso_env
        # Muscular pelvic iliac crest & gluteal shelf over hindlimbs (t ~ 0.43)
        hip_env = math.exp(-(((t - 0.43) / 0.058) ** 2))
        if -0.18 < cos_t < 0.72 and abs_sin > 0.34:
            y_lat += sign_s * 0.115 * ry * hip_env * math.sin(((cos_t + 0.18) / 0.90) * math.pi)
        # Scapular shoulder swell over forelimbs (t ~ 0.575)
        sh_env = math.exp(-(((t - 0.575) / 0.052) ** 2))
        if -0.25 < cos_t < 0.65 and abs_sin > 0.36:
            y_lat += sign_s * 0.085 * ry * sh_env * math.sin(((cos_t + 0.25) / 0.90) * math.pi)
        # Deep anterior sternal chest keel
        chest_env = math.exp(-(((t - 0.595) / 0.055) ** 2))
        if cos_t < -0.22:
            z_vert -= 0.085 * rz * chest_env * ((-cos_t - 0.22) / 0.78)

    # 3. Natural neck throat pleats & subtle muscular sternocleidomastoid ridges (portrait-faithful!)
    if 0.62 < t < 0.95:
        neck_u = (t - 0.62) / 0.33
        neck_env = math.sin(neck_u * math.pi)
        if cos_t < -0.35:
            fine_pleat = 0.015 * math.sin(t * math.pi * 62.0) * neck_env
            z_vert *= (1.0 + fine_pleat)
        if -0.45 < cos_t < 0.35 and abs_sin > 0.62:
            lat_crease = 0.014 * math.sin(t * math.pi * 52.0) * neck_env
            y_lat += sign_s * ry * lat_crease

    # 4. Powerful M. caudofemoralis locomotor muscle swell at proximal tail base
    if 0.18 < t < 0.42 and -0.52 < cos_t < 0.28 and abs_sin > 0.44:
        cf_env = math.sin(((t - 0.18) / 0.24) * math.pi)
        y_lat += sign_s * 0.125 * ry * cf_env

    return c_world + lat_axis * y_lat + up_axis * z_vert


def _eval_spine_point_and_normal(master_spline, t, theta):
    """Returns (world_pos, outward_unit_normal) on the continuous Parasaurolophus body surface."""
    p = _eval_spine_surface(master_spline, t, theta)
    p_t1 = _eval_spine_surface(master_spline, min(0.995, t + 0.006), theta)
    p_t0 = _eval_spine_surface(master_spline, max(0.005, t - 0.006), theta)
    p_u1 = _eval_spine_surface(master_spline, t, theta + 0.03)
    p_u0 = _eval_spine_surface(master_spline, t, theta - 0.03)

    tan_v = p_t1 - p_t0
    tan_u = p_u1 - p_u0
    nrm = tan_u.cross(tan_v)
    if nrm.length < 1e-6:
        nrm = Vector((0.0, 0.0, 1.0))
    else:
        nrm.normalize()
    c_world, _ = master_spline.eval_at(t)
    if (p - c_world).dot(nrm) < 0.0:
        nrm = -nrm
    return p, nrm


def _build_continuous_spine_segment(
    name,
    master_spline,
    t_start,
    t_end,
    t_joint_back,
    t_joint_front,
    bone_world_pos,
    parent_bone,
    mat,
    segs_u=44,
    segs_v=24,
    v_uv_scale=3.2,
):
    """Lofts a C1-continuous slice [t_start, t_end] of the master spine with internal ball-joints."""
    rings_verts = []
    rings_uvs = []
    origin = Vector(bone_world_pos)

    for iv in range(segs_v + 1):
        frac = iv / segs_v
        t = t_start + frac * (t_end - t_start)

        cap_scale = 1.0
        if t_joint_back is not None and t < t_joint_back:
            span = max(1e-5, t_joint_back - t_start)
            s = min(1.0, (t_joint_back - t) / span)
            cap_scale = max(0.004, math.cos(s * math.pi * 0.5))
        elif t_joint_front is not None and t > t_joint_front:
            span = max(1e-5, t_end - t_joint_front)
            s = min(1.0, (t - t_joint_front) / span)
            cap_scale = max(0.004, math.cos(s * math.pi * 0.5))

        row_verts = []
        row_uvs = []
        for iu in range(segs_u):
            u = iu / segs_u
            theta = u * math.pi * 2.0
            world_pt = _eval_spine_surface(master_spline, t, theta, cap_scale=cap_scale)
            row_verts.append(world_pt - origin)
            row_uvs.append((u, t * v_uv_scale))

        rings_verts.append(row_verts)
        rings_uvs.append(row_uvs)

    bm = _build_grid_bmesh(rings_verts, rings_uvs, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    return attach_mesh_obj(bm, name, mat=mat, parent=parent_bone, local_pos=(0.0, 0.0, 0.0), subdiv=0)


# ---------------------------------------------------------------------------
# 2. HADROSAUR DORSAL MIDLINE DERMAL FRILL (EDMONTOSAURUS / BRACHYLOPHOSAURUS)
# ---------------------------------------------------------------------------

def _build_hadrosaur_ridge_scute(name, length, height, thickness, mat, parent, local_pos, rot):
    """
    Sculpts a low, softly rounded, swept overlapping hadrosaurian midline dermal ridge scale
    (faithful to Edmontosaurus / Brachylophosaurus skin mummies — organic ridge, never blocky!).
    """
    segs_v = 8
    segs_u = 14
    rings_v, rings_uv = [], []
    for iv in range(segs_v + 1):
        v = iv / segs_v
        lz = -height * 0.32 + v * (height * 1.32)
        # Soft organic swept-back dorsal dermal ridge contour
        taper_x = (1.0 - 0.62 * (v ** 1.25)) if iv < segs_v else 0.04
        taper_y = (1.0 - 0.78 * (v ** 1.05)) if iv < segs_v else 0.04
        rx = max(0.003, length * 0.54 * taper_x)
        ry = max(0.002, thickness * 0.50 * taper_y)
        sweep = -length * 0.24 * (v ** 1.25)

        rv, ruv = [], []
        for iu in range(segs_u):
            u = iu / segs_u
            a = u * math.pi * 2.0
            lx = sweep + math.cos(a) * rx
            ly = math.sin(a) * ry
            rv.append(Vector((lx, ly, lz)))
            ruv.append((0.05 + 0.06 * math.sin(a), 0.12 + v * 0.60))
        rings_v.append(rv)
        rings_uv.append(ruv)

    bm = _build_grid_bmesh(rings_v, rings_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    obj = attach_mesh_obj(bm, name, mat=mat, parent=parent, local_pos=local_pos, subdiv=0)
    obj.rotation_euler = rot
    return obj


def _add_dorsal_dermal_ridge(master_spline, bone_map, mats):
    """Places a continuous, low, tightly-spaced organic hadrosaurian midline dermal ridge."""
    # Spine t from 0.10 (distal tail) to 0.78 (mid-neck — fading smoothly before occiput like portrait!)
    scute_ts = [0.10 + i * 0.0155 for i in range(44)]
    for idx, t in enumerate(scute_ts):
        owner_bone, owner_world = None, None
        for t0, t1, bone, wpos in bone_map:
            if t0 <= t <= t1:
                owner_bone, owner_world = bone, Vector(wpos)
                break
        if owner_bone is None:
            continue

        # Subtle organic ridge profile: low & continuous along arched back & tall tail crest
        if t < 0.36:
            s = (t - 0.10) / 0.26
            h = 0.018 + 0.024 * math.sin(max(0.0, min(1.0, s)) * math.pi * 0.85)
            l = 0.115 + 0.045 * s
            th = 0.032 + 0.018 * s
        elif t < 0.64:
            s = (t - 0.36) / 0.28
            h = 0.036 + 0.014 * math.sin(s * math.pi)
            l = 0.165
            th = 0.052
        else:
            s = (t - 0.64) / 0.15
            h = max(0.010, 0.034 * (1.0 - 0.82 * min(1.0, s)))
            l = 0.125 * (1.0 - 0.38 * min(1.0, s))
            th = 0.040 * (1.0 - 0.40 * min(1.0, s))

        p_w, nrm = _eval_spine_point_and_normal(master_spline, t, 0.0)
        tan = master_spline.tangent_at(t)
        # Align scute local +Z with outward dorsal normal & local +X with spine forward tangent
        up_v = nrm.normalized()
        side_v = up_v.cross(tan).normalized()
        fwd_v = side_v.cross(up_v).normalized()
        rot_mat = Euler((0.0, 0.0, 0.0)).to_matrix()
        rot_mat[0][0], rot_mat[1][0], rot_mat[2][0] = fwd_v.x, fwd_v.y, fwd_v.z
        rot_mat[0][1], rot_mat[1][1], rot_mat[2][1] = side_v.x, side_v.y, side_v.z
        rot_mat[0][2], rot_mat[1][2], rot_mat[2][2] = up_v.x, up_v.y, up_v.z
        rot_eul = rot_mat.to_euler("XYZ")

        _build_hadrosaur_ridge_scute(
            f"Para_DorsalScute_{idx}",
            length=l,
            height=h,
            thickness=th,
            mat=mats["hide"],
            parent=owner_bone,
            local_pos=(p_w - owner_world) - up_v * (h * 0.12),
            rot=rot_eul,
        )


# ---------------------------------------------------------------------------
# 3. ICONIC PARASAUROLOPHUS SKULL, TUBULAR CREST, DUCK-BILL BEAK & MANDIBLE
# ---------------------------------------------------------------------------

def _build_tubular_acoustic_crest(crest_bone, crest_origin_in_head, pitch_q, mats):
    """
    Sculpts the unmistakable Parasaurolophus walkeri backward-sweeping hollow tubular
    cranial crest (ROM 768 + portrait-faithful subtle distal curve & twin acoustic flutes),
    parented to Special_SonicCrest (which sits right at the frontal-nasal skull root!).
    """
    # Control points in Bone_Head pre-pitch space: (x, y, z, ry_half_width, rz_half_height)
    # Flows seamlessly from anterior nasal bridge (+0.68) up over brow (+0.20)
    # and sweeps grandly posterodorsally into a full, strong, rounded tubular dome tip (-1.34)!
    crest_head_ctrl = [
        ( 0.68, 0.0, -0.026, 0.046, 0.038),  # 0: Flush anterior nasal bridge root behind beak
        ( 0.46, 0.0,  0.092, 0.076, 0.078),  # 1: Rising premaxillary-nasal ridge along snout
        ( 0.20, 0.0,  0.206, 0.094, 0.114),  # 2: Broad forehead / supraorbital anchor vault
        (-0.08, 0.0,  0.332, 0.088, 0.136),  # 3: Deep proximal crest shaft leaving occiput
        (-0.38, 0.0,  0.452, 0.080, 0.132),  # 4: Mid-proximal sweeping acoustic resonator
        (-0.70, 0.0,  0.542, 0.075, 0.126),  # 5: Mid-distal sweeping resonator arch
        (-1.00, 0.0,  0.582, 0.072, 0.118),  # 6: Proud high arch before gentle terminal curve
        (-1.24, 0.0,  0.568, 0.068, 0.108),  # 7: Gentle graceful terminal arch (never pinched!)
        (-1.36, 0.0,  0.538, 0.064, 0.094),  # 8: Full rounded blunt tubular club dome
        (-1.41, 0.0,  0.522, 0.008, 0.008),  # 9: Closed smooth distal tip cap along tangent
    ]
    # Transform control points by pitch_q and shift into Special_SonicCrest local space
    origin = Vector(crest_origin_in_head)
    local_ctrl = []
    for x, y, z, ry, rz in crest_head_ctrl:
        p_head = pitch_q @ Vector((x, y, z))
        p_loc = p_head - origin
        local_ctrl.append((p_loc.x, p_loc.y, p_loc.z, ry, rz))

    spline = CatmullRomSpline3D(local_ctrl)
    segs_u = 44
    segs_v = 60
    rings_v, rings_uv = [], []

    for iv in range(segs_v + 1):
        v = iv / segs_v
        c_pt, vals = spline.eval_at(v)
        ry, rz = max(0.002, vals[0]), max(0.002, vals[1])

        # Smooth rounded hemispherical dome closure at anterior root & distal club tip
        cap_scale = 1.0
        if v < 0.05:
            cap_scale = max(0.04, math.sin((v / 0.05) * math.pi * 0.5))
        elif v > 0.93:
            cap_scale = max(0.05, math.sin(((1.0 - v) / 0.07) * math.pi * 0.5))

        ry *= cap_scale
        rz *= cap_scale

        # Tangent runs from anterior root (v=0) toward posterior tip (v=1), mostly -X / +Z
        tangent = spline.tangent_at(v)
        lat_axis = Vector((0.0, 1.0, 0.0))
        up_axis = lat_axis.cross(tangent).normalized()
        if up_axis.z < 0.0:
            up_axis = -up_axis
        lat_axis = tangent.cross(up_axis).normalized()
        if lat_axis.y < 0.0:
            lat_axis = -lat_axis

        # Subtle organic longitudinal acoustic tube flutes (aligned with twin dark stripes!)
        flute_env = math.sin(max(0.0, min(1.0, (v - 0.14) / 0.78)) * math.pi) if (0.14 < v < 0.92) else 0.0

        row_v, row_uv = [], []
        for iu in range(segs_u):
            u = iu / segs_u
            ang = u * math.pi * 2.0
            sa = math.sin(ang)
            ca = math.cos(ang)
            abs_s = abs(sa)
            sign_s = 1.0 if sa >= 0.0 else -1.0

            dorsal_full = 1.0 + 0.10 * max(0.0, ca)
            ventral_taper = 1.0 - 0.18 * (max(0.0, -ca) ** 1.4)
            y_lat = sign_s * (abs_s ** 0.86) * ry * dorsal_full * ventral_taper
            z_vert = (ca * rz) * (1.0 + 0.08 * max(0.0, ca) ** 2)

            # Gentle organic acoustic grooves (never churro-deep!) matching portrait twin stripes
            d1 = min(abs(u - 0.185), abs(u - 0.815))
            d2 = min(abs(u - 0.315), abs(u - 0.685))
            dm = min(abs(u - 0.250), abs(u - 0.750))
            groove = math.exp(-((d1 / 0.032) ** 2)) + 0.88 * math.exp(-((d2 / 0.034) ** 2))
            ridge = math.exp(-((dm / 0.036) ** 2))
            y_lat += sign_s * (-0.0055 * groove + 0.0050 * ridge) * flute_env * cap_scale

            # Broad organic root flare merging the crest seamlessly into the frontal/parietal skull
            if 0.06 < v < 0.36 and ca < -0.10:
                root_env = math.sin(((v - 0.06) / 0.30) * math.pi)
                y_lat *= (1.0 + 0.34 * root_env * ((-ca - 0.10) / 0.90))
                z_vert -= 0.042 * root_env * ((-ca - 0.10) / 0.90)

            pt = c_pt + lat_axis * y_lat + up_axis * z_vert
            row_v.append(pt)
            row_uv.append((u, v))

        rings_v.append(row_v)
        rings_uv.append(row_uv)

    bm = _build_grid_bmesh(rings_v, rings_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    return attach_mesh_obj(bm, "Para_TubularCrest", mat=mats["crest"], parent=crest_bone, local_pos=(0.0, 0.0, 0.0), subdiv=0)


def _build_sculpted_skull_and_jaw(head_bone, jaw_bone, crest_bone, crest_origin_in_head, mats):
    """
    Sculpts the museum-grade Parasaurolophus walkeri head:
      1. Elongated sloping hadrosaurian cranium (54x64) with supraorbital brow arches,
         recessed orbits, muscular buccal cheek pouches, and elliptical narial fossae.
      2. Iconic sweeping hollow tubular cranial crest on Special_SonicCrest.
      3. Broad, flared spatulate dark keratinous upper duck-bill beak (rhamphotheca).
      4. Luminous golden-amber eyes with round-oval herbivore pupils & double concentric eyelids.
      5. Articulated lower mandible (Bone_Jaw), tucked broad lower duck-bill beak, and grooved tongue.
    """
    pitch_q = Euler((0.0, 0.11, 0.0), "XYZ").to_matrix().to_4x4()

    # Cranium control slices in pre-pitch Bone_Head space: (x, top_z, bot_z, half_width)
    slices = [
        (-0.18,  0.120, -0.095, 0.004),  # 0: Closed occipital cap tucked cleanly inside neck atlas
        (-0.04,  0.220, -0.140, 0.185),  # 1: Muscular occiput & quadrate back of skull
        ( 0.10,  0.245, -0.152, 0.202),  # 2: Widest temporal / postorbital skull vault
        ( 0.24,  0.235, -0.145, 0.190),  # 3: Orbital / supraorbital brow region
        ( 0.40,  0.175, -0.132, 0.168),  # 4: Sloping preorbital snout & buccal cheek pouch
        ( 0.56,  0.108, -0.122, 0.158),  # 5: Narrowed mid-snout & narial intake zone
        ( 0.70,  0.045, -0.118, 0.185),  # 6: Flaring broad premaxillary duck-bill base!
        ( 0.80, -0.005, -0.112, 0.178),  # 7: Rostral core tucked cleanly inside keratin duck-bill
        ( 0.85, -0.048, -0.102, 0.004),  # 8: Closed internal core cap
    ]
    top_sp = CatmullRomSpline3D([(s[0], s[3], s[1]) for s in slices])
    bot_sp = CatmullRomSpline3D([(s[0], s[3], s[2]) for s in slices])

    radial_steps = 54
    length_steps = 64
    skull_v, skull_uv = [], []

    for iy in range(length_steps + 1):
        v = iy / length_steps
        p_t, _ = top_sp.eval_at(v)
        p_b, _ = bot_sp.eval_at(v)
        fx = p_t.x
        half_w = max(0.001, p_t.y)
        top_z = p_t.z
        bot_z = p_b.z

        # Subtle natural hadrosaurian buccal lip-line curve
        lip_curve = -0.014 * math.sin(((v - 0.34) / 0.52) * math.pi) if (0.34 < v < 0.86) else 0.0
        bot_z += lip_curve

        brow_prof = math.exp(-(((v - 0.37) / 0.105) ** 2))
        orbit_prof = math.exp(-(((v - 0.38) / 0.074) ** 2))
        cheek_prof = math.exp(-(((v - 0.50) / 0.15) ** 2))
        jugal_prof = math.exp(-(((v - 0.24) / 0.10) ** 2))

        row_v, row_uv = [], []
        for ix in range(radial_steps):
            u = ix / radial_steps
            ang = u * math.pi * 2.0
            s = math.sin(ang)
            c = math.cos(ang)
            abs_s = abs(s)
            sign_s = 1.0 if s >= 0.0 else -1.0

            ly = sign_s * (abs_s ** 0.78) * half_w
            mid_z = 0.5 * (top_z + bot_z)
            half_h = max(0.005, 0.5 * (top_z - bot_z))

            if c >= 0.0:
                lz = mid_z + half_h * (c ** 0.72)
                # Sculpted scaly supraorbital brow arch overhanging the eye
                if brow_prof > 0.01 and 0.16 < c < 0.82:
                    arch = math.sin(((c - 0.16) / 0.66) * math.pi)
                    lz += brow_prof * arch * 0.036
                    ly += sign_s * brow_prof * arch * 0.028
            else:
                lz = mid_z - half_h * ((-c) ** 0.82)

            # Deep recessed orbital socket
            if orbit_prof > 0.01 and -0.20 < c < 0.36:
                orb_d = math.sin(((c + 0.20) / 0.56) * math.pi)
                ly *= (1.0 - 0.32 * orbit_prof * orb_d)

            # Fleshy hadrosaur buccal cheek pouch & muscular jugal cheek swell (portrait!)
            if cheek_prof > 0.01 and -0.64 < c < 0.08:
                ch_arch = math.sin(((c + 0.64) / 0.72) * math.pi)
                ly += sign_s * cheek_prof * ch_arch * 0.028
            if jugal_prof > 0.01 and -0.68 < c < -0.05:
                j_arch = math.sin(((c + 0.68) / 0.63) * math.pi)
                ly += sign_s * jugal_prof * j_arch * 0.022
                lz -= jugal_prof * j_arch * 0.012

            # Deep recessed elliptical external naris (nostril) behind the duck-bill rim (v ~ 0.69)
            naris_u = (v - 0.69) / 0.038
            naris_v = (c - 0.22) / 0.18
            naris_d2 = naris_u * naris_u + naris_v * naris_v
            if naris_d2 < 1.0:
                n_dep = (1.0 - naris_d2) ** 1.3
                ly *= (1.0 - 0.44 * n_dep)
            elif 1.0 <= naris_d2 < 2.1:
                hood = math.sin(((naris_d2 - 1.0) / 1.1) * math.pi)
                ly += sign_s * 0.013 * hood
                lz += 0.006 * hood * (1.0 if naris_v > 0 else -0.3)

            row_v.append(pitch_q @ Vector((fx, ly, lz)))
            row_uv.append((u, v * 1.45))

        skull_v.append(row_v)
        skull_uv.append(row_uv)

    bm_skull = _build_grid_bmesh(skull_v, skull_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    attach_mesh_obj(bm_skull, "Para_UpperCranium", mat=mats["cranium"], parent=head_bone)

    # Dark recessed elliptical external nostril cavities seated inside narial fossae
    for side in (-1, 1):
        s_tag = "L" if side > 0 else "R"
        bm_n = bmesh.new()
        bmesh.ops.create_uvsphere(bm_n, u_segments=12, v_segments=10, radius=0.018)
        n_obj = attach_mesh_obj(
            bm_n, f"Para_Nostril_{s_tag}", mat=mats["pupil"], parent=head_bone,
            local_pos=pitch_q @ Vector((0.665, side * 0.128, -0.004)),
        )
        n_obj.scale = (1.65, 0.46, 0.72)
        n_obj.rotation_euler = (0.0, 0.34, -side * 0.22)

    # 2. Iconic Sweeping Tubular Acoustic Crest (Special_SonicCrest)
    _build_tubular_acoustic_crest(crest_bone, crest_origin_in_head, pitch_q, mats)

    # 3. Broad, Sleek, Flush-Fitting Dark Keratinous Duck-Bill Upper Beak (Rhamphotheca)
    # Wraps seamlessly over the flared premaxilla (x = 0.69 -> 0.98) — faithful to portrait!
    beak_slices = [
        (0.690,  0.036, -0.110, 0.168),  # 0: Flush embedded snout collar
        (0.750,  0.024, -0.118, 0.194),  # 1: Broad lateral premaxillary duck-bill flare
        (0.835, -0.004, -0.122, 0.204),  # 2: Maximum spatulate width of duck bill
        (0.918, -0.042, -0.126, 0.184),  # 3: Wide rounded anterior duck-bill lip
        (0.970, -0.082, -0.126, 0.118),  # 4: Rounded cropping tomium front margin
        (0.985, -0.106, -0.114, 0.004),  # 5: Closed blunt keratin rim
    ]
    b_top = CatmullRomSpline3D([(b[0], b[3], b[1]) for b in beak_slices])
    b_bot = CatmullRomSpline3D([(b[0], b[3], b[2]) for b in beak_slices])
    bu, bv = 34, 24
    br_v, br_uv = [], []
    for iv in range(bv + 1):
        v = iv / bv
        pt, _ = b_top.eval_at(v)
        pb, _ = b_bot.eval_at(v)
        bx = pt.x
        bhw = max(0.002, pt.y)
        bmz = 0.5 * (pt.z + pb.z)
        bhh = max(0.002, 0.5 * (pt.z - pb.z))
        rv, ruv = [], []
        for iu in range(bu):
            u = iu / bu
            a = u * math.pi * 2.0
            sa, ca = math.sin(a), math.cos(a)
            # Broad flattened spatulate cross-section with crisp downturned cropping rim!
            ly = math.copysign(1.0, sa) * (abs(sa) ** 0.74) * bhw
            if ca >= 0.0:
                lz = bmz + bhh * (ca ** 0.68)
                # Subtle median beak ridge
                if ca > 0.55 and abs(sa) < 0.35:
                    lz += 0.008 * (1.0 - abs(sa) / 0.35) * math.sin(v * math.pi)
            else:
                # Concave scooped underside behind the outer tomium cropping rim
                rim = abs(sa) ** 1.5
                lz = bmz - bhh * ((-ca) ** 0.78) * (0.55 + 0.45 * rim)
            rv.append(pitch_q @ Vector((bx, ly, lz)))
            ruv.append((u, v * 0.96))
        br_v.append(rv)
        br_uv.append(ruv)
    bm_beak = _build_grid_bmesh(br_v, br_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    attach_mesh_obj(bm_beak, "Para_UpperBeak", mat=mats["beak"], parent=head_bone)

    # 4. Luminous Golden-Amber Hadrosaur Eyes with Double Concentric Wrinkled Eyelids
    for side in (-1, 1):
        s_tag = "L" if side > 0 else "R"
        eye_center = pitch_q @ Vector((0.232, side * 0.154, 0.068))
        eye_grp = create_bone_node(f"Para_EyeSocket_{s_tag}", eye_center, parent=head_bone)
        eye_grp.rotation_euler = (-0.03, 0.06, -side * 0.16)

        bm_sh = bmesh.new()
        bmesh.ops.create_uvsphere(bm_sh, u_segments=14, v_segments=12, radius=0.044)
        sh_obj = attach_mesh_obj(
            bm_sh, f"Para_OrbitShadow_{s_tag}", mat=mats["pupil"], parent=eye_grp,
            local_pos=(0.0, -side * 0.015, 0.0),
        )
        sh_obj.scale = (0.98, 0.62, 0.92)

        bm_ir = bmesh.new()
        uv_ir = bm_ir.loops.layers.uv.new("UVMap")
        bmesh.ops.create_uvsphere(bm_ir, u_segments=22, v_segments=16, radius=0.041)
        for f in bm_ir.faces:
            for lp in f.loops:
                co = lp.vert.co / 0.041
                lp[uv_ir].uv = (0.5 + co.x * 0.46, 0.5 + co.z * 0.46)
        bmesh.ops.recalc_face_normals(bm_ir, faces=bm_ir.faces)
        ir_obj = attach_mesh_obj(
            bm_ir, f"Para_Eye_{s_tag}", mat=mats["iris"], parent=eye_grp,
            local_pos=(0.0, side * 0.008, 0.0),
        )
        ir_obj.scale = (1.02, 0.88, 1.0)

        # Authentic herbivore round-horizontal-oval dark pupil (matches portrait!)
        bm_pu = bmesh.new()
        bmesh.ops.create_uvsphere(bm_pu, u_segments=16, v_segments=12, radius=0.022)
        pu_obj = attach_mesh_obj(
            bm_pu, f"Para_Eye_{s_tag}_Pupil", mat=mats["pupil"], parent=eye_grp,
            local_pos=(0.001, side * 0.035, 0.0),
        )
        pu_obj.scale = (0.88, 0.48, 0.78)

        bm_cl = bmesh.new()
        bmesh.ops.create_uvsphere(bm_cl, u_segments=8, v_segments=8, radius=0.0052)
        attach_mesh_obj(
            bm_cl, f"Para_EyeCatchlight_{s_tag}", mat=mats["catchlight"], parent=eye_grp,
            local_pos=(0.010, side * 0.043, 0.010),
        )

        # Inner continuous almond eyelids + outer concentric orbital ring fold (portrait detail!)
        _build_curved_eyelid_arc(
            f"Para_UpperEyelid_{s_tag}",
            radius_x=0.050, radius_z=0.027, y_out=0.028, thickness=0.012,
            is_upper=True, side=side, mat=mats["cranium"], parent=eye_grp,
        )
        _build_curved_eyelid_arc(
            f"Para_LowerEyelid_{s_tag}",
            radius_x=0.048, radius_z=0.025, y_out=0.026, thickness=0.011,
            is_upper=False, side=side, mat=mats["cranium"], parent=eye_grp,
        )
        _build_curved_eyelid_arc(
            f"Para_OuterOrbitTop_{s_tag}",
            radius_x=0.064, radius_z=0.039, y_out=0.020, thickness=0.011,
            is_upper=True, side=side, mat=mats["cranium"], parent=eye_grp,
        )
        _build_curved_eyelid_arc(
            f"Para_OuterOrbitBot_{s_tag}",
            radius_x=0.062, radius_z=0.036, y_out=0.020, thickness=0.010,
            is_upper=False, side=side, mat=mats["cranium"], parent=eye_grp,
        )

    # 5. Articulated Lower Mandible (Bone_Jaw at (0.10, 0, -0.10) in Bone_Head space)
    jaw_q = Euler((0.0, 0.09, 0.0), "XYZ").to_matrix().to_4x4()
    m_slices = [
        (-0.14,  0.026, -0.070, 0.004),  # Closed posterior articular cap inside throat
        (-0.02,  0.062, -0.128, 0.168),  # Broad jaw hinge & muscular cheek ramus
        ( 0.18,  0.056, -0.132, 0.156),  # Deep rounded fleshy hadrosaur cheek jowl
        ( 0.38,  0.036, -0.112, 0.142),  # Stout dentary shaft
        ( 0.56,  0.024, -0.096, 0.152),  # Widening predentary duck-bill shelf
        ( 0.68,  0.014, -0.082, 0.135),  # Core tucked safely inside lower keratin beak
        ( 0.72,  0.002, -0.052, 0.004),  # Closed internal core cap
    ]
    m_bot = CatmullRomSpline3D([(s[0], s[3], s[2]) for s in m_slices])
    m_top = CatmullRomSpline3D([(s[0], s[3], s[1]) for s in m_slices])

    mr_u, mr_v = 36, 36
    m_rv, m_ruv = [], []
    for iy in range(mr_v + 1):
        v = iy / mr_v
        pb, _ = m_bot.eval_at(v)
        pt, _ = m_top.eval_at(v)
        hw = max(0.001, pb.y)
        rv, ruv = [], []
        for ix in range(mr_u):
            u = ix / mr_u
            ang = u * math.pi * 2.0
            sa, ca = math.sin(ang), math.cos(ang)
            abs_s = abs(sa)
            ly = math.copysign(1.0, sa) * (abs_s ** 0.78) * hw
            if ca <= 0.0:
                lz = pb.z * (abs(ca) ** 0.72)
            else:
                rim = abs_s ** 1.35
                lz = pt.z * rim + (pt.z - 0.035 * math.sin(v * math.pi)) * (1.0 - rim)
            rv.append(jaw_q @ Vector((pb.x, ly, lz)))
            u_jowl = 0.30 + 0.20 * (0.5 - 0.5 * ca)
            ruv.append((u_jowl, v * 0.70))
        m_rv.append(rv)
        m_ruv.append(ruv)

    bm_mand = bmesh.new()
    uv_m = bm_mand.loops.layers.uv.new("UVMap")
    bm_mr = [[bm_mand.verts.new(co) for co in m_rv[iv]] for iv in range(len(m_rv))]
    for iv in range(len(bm_mr) - 1):
        r0, r1 = bm_mr[iv], bm_mr[iv + 1]
        uv0, uv1 = m_ruv[iv], m_ruv[iv + 1]
        for iu in range(mr_u):
            iun = (iu + 1) % mr_u
            try:
                f = bm_mand.faces.new((r0[iu], r0[iun], r1[iun], r1[iu]))
                for lp, uvc in zip(f.loops, (uv0[iu], uv0[iun], uv1[iun], uv1[iu])):
                    lp[uv_m].uv = uvc
            except ValueError:
                pass
    try:
        bm_mand.faces.new(bm_mr[0][::-1])
        bm_mand.faces.new(bm_mr[-1])
    except ValueError:
        pass
    bmesh.ops.recalc_face_normals(bm_mand, faces=bm_mand.faces)
    attach_mesh_obj(bm_mand, "Para_Mandible", mat=mats["cranium"], parent=jaw_bone)

    # Broad dark keratinous lower predentary duck-bill nesting snugly beneath upper duck-bill!
    lb_slices = [
        (0.56,  0.016, -0.094, 0.156),
        (0.66,  0.022, -0.092, 0.184),
        (0.76,  0.018, -0.086, 0.178),
        (0.835, 0.006, -0.072, 0.124),
        (0.858,-0.016, -0.048, 0.004),
    ]
    lb_top = CatmullRomSpline3D([(s[0], s[3], s[1]) for s in lb_slices])
    lb_bot = CatmullRomSpline3D([(s[0], s[3], s[2]) for s in lb_slices])
    lbu, lbv = 26, 18
    lb_rv, lb_ruv = [], []
    for iv in range(lbv + 1):
        v = iv / lbv
        pt, _ = lb_top.eval_at(v)
        pb, _ = lb_bot.eval_at(v)
        hw = max(0.002, pt.y)
        mz = 0.5 * (pt.z + pb.z)
        hh = max(0.002, 0.5 * (pt.z - pb.z))
        rv, ruv = [], []
        for iu in range(lbu):
            u = iu / lbu
            a = u * math.pi * 2.0
            sa, ca = math.sin(a), math.cos(a)
            rv.append(jaw_q @ Vector((pt.x, math.copysign(1.0, sa) * (abs(sa) ** 0.78) * hw, mz + ca * hh)))
            ruv.append((u, v * 0.94))
        lb_rv.append(rv)
        lb_ruv.append(ruv)
    bm_lb = _build_grid_bmesh(lb_rv, lb_ruv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    attach_mesh_obj(bm_lb, "Para_LowerBeak", mat=mats["beak"], parent=jaw_bone)

    # Fleshy grooved herbivore tongue inside lower mandible
    t_u, t_v = 18, 20
    t_rv, t_ruv = [], []
    for iy in range(t_v + 1):
        v = iy / t_v
        tx = 0.08 + v * 0.58
        arch_z = -0.008 + math.sin(v * math.pi * 0.85) * 0.028
        tip_r = ((1.0 - (v ** 3.0)) ** 0.42) if iy < t_v else 0.002
        base_c = 0.002 if iy == 0 else 1.0
        w = 0.095 * tip_r * base_c * (0.76 + 0.24 * math.sin(v * math.pi))
        h = 0.026 * tip_r * base_c * math.sin(min(1.0, v * 1.15) * math.pi * 0.88)
        rv, ruv = [], []
        for ix in range(t_u):
            u = ix / t_u
            ang = u * math.pi * 2.0
            sa, ca = math.sin(ang), math.cos(ang)
            sulcus = -0.009 * math.exp(-((sa / 0.28) ** 2)) * max(0.0, ca) * math.sin(v * math.pi)
            rv.append(jaw_q @ Vector((tx, sa * w, arch_z + ca * h + sulcus)))
            ruv.append((u, v))
        t_rv.append(rv)
        t_ruv.append(ruv)
    bm_tongue = _build_grid_bmesh(t_rv, t_ruv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    attach_mesh_obj(bm_tongue, "Para_Tongue", mat=mats["mucosa"], parent=jaw_bone)


# ---------------------------------------------------------------------------
# 4. BROAD KERATINOUS HADROSAUR HOOF (UNGUAL) BUILDER
# ---------------------------------------------------------------------------

def _build_hadrosaur_hoof(name, width, length, height, mat, parent, local_pos, local_rot=(0.0, 0.0, 0.0)):
    """
    Sculpts a paleontological broad, blunt, spade-shaped hadrosaurian keratinous hoof
    (ungual) with domed dorsal horn wall, slightly bevelled ground-contact sole,
    and flush embedded cuticle root — authentic to Parasaurolophus pes & mitten manus!
    """
    segs_u = 20
    segs_v = 14
    rings_v, rings_uv = [], []

    for iv in range(segs_v + 1):
        v = iv / segs_v
        lx = -length * 0.20 + v * (length * 1.20)
        # Broad spade-shaped front arch (stays wide until v ~ 0.72, then rounds smoothly!)
        if v < 0.14:
            w_env = 0.86 + 0.14 * (v / 0.14)
        elif v < 0.74:
            w_env = 1.0 + 0.06 * math.sin(((v - 0.14) / 0.60) * math.pi)
        else:
            s = (v - 0.74) / 0.26
            w_env = max(0.04, math.cos(s * math.pi * 0.49) ** 0.65)

        # Sloping hoof wall from tall cuticle crown down to rounded distal hoof rim
        h_env = max(0.06, (1.0 - 0.72 * (v ** 1.35)) * (0.80 + 0.20 * math.sin(min(1.0, v * 1.8) * math.pi * 0.5)))
        if iv == segs_v:
            w_env = 0.02
            h_env = 0.02

        hw = width * 0.5 * w_env
        hh = height * h_env
        z_sole = -height * 0.25

        rv, ruv = [], []
        for iu in range(segs_u):
            u = iu / segs_u
            a = u * math.pi * 2.0
            sa, ca = math.sin(a), math.cos(a)
            ly = math.copysign(1.0, sa) * (abs(sa) ** 0.78) * hw
            if ca >= 0.0:
                lz = z_sole + hh * (ca ** 0.65)
            else:
                # Flat-to-slightly-bevelled plantar sole resting solidly on ground
                lz = z_sole - hh * 0.12 * ((-ca) ** 0.85)
            rv.append(Vector((lx, ly, lz)))
            ruv.append((u, v))
        rings_v.append(rv)
        rings_uv.append(ruv)

    bm = _build_grid_bmesh(rings_v, rings_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    obj = attach_mesh_obj(bm, name, mat=mat, parent=parent, local_pos=local_pos, subdiv=0)
    obj.rotation_euler = local_rot
    return obj


# ---------------------------------------------------------------------------
# 5. HADROSAUR FORELIMBS WITH AUTHENTIC MITTEN MANUS (Bone_Arm0..1)
# ---------------------------------------------------------------------------

def _build_forelimb(arm_bone, side, mats):
    """
    Sculpts a graceful yet robust Parasaurolophus walkeri forelimb (humerus slightly
    longer than forearm per Parks 1922) terminating in the iconic hadrosaurian fleshy
    padded 'mitten' manus (bundled digits II-IV wrapped in a unified weight-bearing
    pad with blunt flush hoof caps + vestigial digit V).
    """
    s_tag = "L" if side > 0 else "R"
    arm_ctrl = [
        (-0.04, -side * 0.16,  0.16, 0.185, 0.215,  0.00),  # 0: Deltoid shoulder socket tucked deeply inside torso
        (-0.06, -side * 0.02, -0.14, 0.152, 0.178, -0.01),  # 1: Muscular humerus / triceps belly
        (-0.14,  side * 0.02, -0.44, 0.112, 0.126, -0.02),  # 2: Sculpted elbow olecranon joint
        ( 0.02,  side * 0.02, -0.64, 0.094, 0.108,  0.01),  # 3: Radius / ulna forearm muscle
        ( 0.15,  side * 0.01, -0.82, 0.078, 0.084,  0.01),  # 4: Narrow hadrosaurian carpus / wrist
        ( 0.24,  side * 0.00, -0.97, 0.096, 0.066,  0.02),  # 5: Broad flattened fleshy 'mitten' manus pad!
        ( 0.29,  side * 0.00, -1.06, 0.084, 0.046,  0.01),  # 6: Rounded bundled distal mitten fingertip rim
    ]
    _build_curved_limb_tube(
        f"Para_Forelimb_{s_tag}",
        arm_ctrl,
        mats["hide"],
        arm_bone,
        radial_segs=22,
        height_segs=38,
        v_uv_range=(0.0, 1.35),
        taper_start=True,
        taper_end=True,
    )

    # Flush broad, short, blunt hoof caps wrapping cleanly over the bundled mitten tips (Digits II-IV)
    manus_hooves = [
        ("D2", (0.280, -side * 0.044, -1.045), 0.056, 0.058, 0.044, (0.0, 0.98, -side * 0.12)),
        ("D3", (0.298,  0.000,        -1.060), 0.066, 0.066, 0.050, (0.0, 1.02,  0.00)),
        ("D4", (0.275,  side * 0.044, -1.038), 0.052, 0.054, 0.042, (0.0, 0.98,  side * 0.14)),
    ]
    for tag, hpos, hw, hl, hh, hrot in manus_hooves:
        _build_hadrosaur_hoof(
            f"Para_ManusHoof_{s_tag}_{tag}",
            width=hw, length=hl, height=hh,
            mat=mats["hoof"], parent=arm_bone,
            local_pos=hpos, local_rot=hrot,
        )

    # Small vestigial outer pinky finger (Digit V) on lateral margin of wrist/hand
    _build_muscular_limb_segment(
        f"Para_ManusDigitV_{s_tag}",
        (0.19, side * 0.050, -0.89),
        (0.21, side * 0.082, -0.97),
        lambda t, ang: (0.024 * (1.0 - 0.35 * t), 0.022 * (1.0 - 0.35 * t), 0.0, 0.0),
        mats["hide"], arm_bone,
        prox_overlap=0.25, dist_overlap=0.10, radial_segs=10, height_segs=8,
    )


# ---------------------------------------------------------------------------
# 6. POWERFUL DIGITIGRADE HADROSAUR HINDLIMBS & TRIDACTYL HOOFED PES (Bone_Leg0..1)
# ---------------------------------------------------------------------------

def _build_hindlimb(leg_bone, side, local_ground_z, mats):
    """
    Sculpts a massive athletic continuous digitigrade Parasaurolophus hindlimb under Bone_Leg0/1:
      - Massive muscular thigh (quadriceps & hamstrings tucked cleanly into pelvis)
      - Defined knee patella & bulging M. gastrocnemius calf
      - Tapered Achilles tendon, hock ankle, stout metatarsus flowing SEAMLESSLY (zero pinch!)
        directly into the cushioned plantar footpad resting at world Z = 0.00
      - Grounded tridactyl pes (Digits II, III, IV) with broad spade-shaped dark keratinous
        hooves (unguals).
    """
    s_tag = "L" if side > 0 else "R"
    gz = local_ground_z  # -1.92 so world Z = 0.00!

    leg_ctrl = [
        (-0.05, -side * 0.15,  0.20,         0.315, 0.415,  0.00),  # 0: Broad hip socket tucked deeply inside pelvis
        ( 0.14,  0.00,        -0.24,         0.285, 0.390,  0.02),  # 1: Massive muscular hadrosaur thigh
        ( 0.30,  side * 0.02, -0.64,         0.195, 0.240,  0.02),  # 2: Rounded knee patella & cnemial crest
        ( 0.14,  side * 0.03, -0.96,         0.198, 0.255, -0.04),  # 3: Bulging M. gastrocnemius calf
        (-0.06,  side * 0.03, -1.24,         0.132, 0.158, -0.01),  # 4: Achilles tendon taper
        (-0.15,  side * 0.03, -1.44,         0.118, 0.132,  0.00),  # 5: Ankle hock / calcaneum
        (-0.02,  side * 0.03, -1.68,         0.120, 0.122,  0.01),  # 6: Stout scaly metatarsus shaft
        ( 0.04,  side * 0.03,  gz + 0.125,   0.132, 0.112,  0.01),  # 7: Seamless flared ankle-to-heel junction
        ( 0.08,  side * 0.03,  gz + 0.068,   0.128, 0.082,  0.01),  # 8: Tucked cleanly INSIDE plantar cushion (zero overhang!)
    ]
    _build_curved_limb_tube(
        f"Para_Hindlimb_{s_tag}",
        leg_ctrl,
        mats["hide"],
        leg_bone,
        radial_segs=28,
        height_segs=52,
        v_uv_range=(0.0, 2.15),
        taper_start=True,
        taper_end=False,
    )

    # Plantar shock-absorbing heel cushion overlapping the seamless flared ankle cleanly on Z = 0
    p_foot = Vector((0.10, side * 0.03, gz + 0.095))
    heel_ctrl = [
        (p_foot.x - 0.14, p_foot.y, gz + 0.086, 0.152, 0.086, 0.0),
        (p_foot.x + 0.04, p_foot.y, gz + 0.086, 0.180, 0.086, 0.0),
        (p_foot.x + 0.20, p_foot.y, gz + 0.074, 0.166, 0.074, 0.0),
    ]
    _build_curved_limb_tube(
        f"Para_PlantarPad_{s_tag}",
        heel_ctrl,
        mats["hide"],
        leg_bone,
        radial_segs=22,
        height_segs=14,
        v_uv_range=(0.20, 0.55),
        taper_start=True,
        taper_end=True,
    )

    # Grounded Tridactyl Hadrosaur Pes (Digits II, III, IV) with broad spade-shaped hooves!
    # (idx, yaw_angle, y_offset, toe_len, toe_rad, hoof_w, hoof_len, hoof_h)
    toe_specs = [
        (0,  0.34,  0.086, 0.27, 0.064, 0.128, 0.165, 0.086),  # Inner Toe II
        (1,  0.00,  0.000, 0.34, 0.076, 0.152, 0.195, 0.096),  # Central Toe III (broadest & longest)
        (2, -0.34, -0.086, 0.26, 0.062, 0.124, 0.160, 0.084),  # Outer Toe IV
    ]
    for t_idx, ang_yaw, y_off, t_len, t_rad, hw, hl, hh in toe_specs:
        t_start = Vector((p_foot.x + 0.02, p_foot.y + y_off * 0.85, gz + 0.076))
        dx = math.cos(ang_yaw) * t_len
        dy = math.sin(ang_yaw) * t_len
        t_end = Vector((t_start.x + dx, t_start.y + dy, gz + 0.052))

        _build_muscular_limb_segment(
            f"Para_Toe_{s_tag}_{t_idx}",
            t_start,
            t_end,
            lambda t, ang, tr=t_rad: (tr * (1.0 - 0.14 * t) * 1.15, tr * (1.0 - 0.14 * t) * 0.82, 0.0, 0.0),
            mats["hide"],
            leg_bone,
            prox_overlap=0.28, dist_overlap=0.06, radial_segs=16, height_segs=12,
        )
        # Broad blunt spade-shaped keratinous hoof resting squarely on gz (world Z = 0.00)
        hoof_pos = Vector((t_end.x - math.cos(ang_yaw) * 0.02, t_end.y - math.sin(ang_yaw) * 0.02, gz + hh * 0.36))
        _build_hadrosaur_hoof(
            f"Para_PesHoof_{s_tag}_{t_idx}",
            width=hw, length=hl, height=hh,
            mat=mats["hoof"], parent=leg_bone,
            local_pos=hoof_pos, local_rot=(0.0, 0.05, ang_yaw),
        )


# ---------------------------------------------------------------------------
# 7. MAIN HIGH-DEFINITION BUILDER & GLB EXPORT
# ---------------------------------------------------------------------------

def build_parasaurolophus_high_definition():
    clear_scene()

    mats = {
        "hide": _make_trex_pbr_mat(
            "Mat_BodyPrimary",
            base_color=(0.27, 0.40, 0.32, 1.0),
            roughness=0.72,
            metallic=0.01,
            albedo_path=_tex("parasaurolophus_albedo.png"),
            bump_path=_tex("parasaurolophus_normal.png"),
            bump_strength=0.52,
        ),
        "cranium": _make_trex_pbr_mat(
            "Mat_BodyPrimary_Skull",
            base_color=(0.27, 0.40, 0.32, 1.0),
            roughness=0.64,
            metallic=0.01,
            albedo_path=_tex("parasaurolophus_cranium_albedo.png"),
            bump_path=_tex("parasaurolophus_cranium_normal.png"),
            bump_strength=0.56,
        ),
        "crest": _make_trex_pbr_mat(
            "Mat_Accent",
            base_color=(0.76, 0.28, 0.14, 1.0),
            roughness=0.62,
            metallic=0.01,
            albedo_path=_tex("parasaurolophus_crest_albedo.png"),
            bump_path=_tex("parasaurolophus_crest_normal.png"),
            bump_strength=0.32,
        ),
        "beak": _make_trex_pbr_mat(
            "Mat_Secondary",
            base_color=(0.20, 0.19, 0.17, 1.0),
            roughness=0.72,
            metallic=0.01,
            albedo_path=_tex("parasaurolophus_beak_albedo.png"),
            bump_path=_tex("parasaurolophus_beak_normal.png"),
            bump_strength=0.26,
        ),
        "hoof": _make_trex_pbr_mat(
            "Mat_Secondary_Hoof",
            base_color=(0.24, 0.21, 0.18, 1.0),
            roughness=0.68,
            metallic=0.01,
            albedo_path=_tex("parasaurolophus_hoof_albedo.png"),
            bump_path=_tex("parasaurolophus_hoof_normal.png"),
            bump_strength=0.34,
        ),
        "mucosa": make_pbr_material(
            "Mat_OralMucosa",
            base_color=(0.56, 0.20, 0.22, 1.0),
            roughness=0.22,
            metallic=0.01,
        ),
        "iris": make_pbr_material(
            "Mat_Eye",
            base_color=(0.98, 0.66, 0.10, 1.0),
            roughness=0.08,
            emissive=(0.45, 0.28, 0.04, 1.0),
            emissive_strength=0.18,
            albedo_path=_tex("parasaurolophus_iris_albedo.png"),
        ),
        "pupil": make_pbr_material(
            "Mat_Pupil",
            base_color=(0.02, 0.02, 0.02, 1.0),
            roughness=0.06,
        ),
        "catchlight": make_pbr_material(
            "Mat_Catchlight",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.02,
            emissive=(1.0, 1.0, 1.0, 1.0),
            emissive_strength=0.85,
        ),
    }

    hips_z = 1.95
    root = create_bone_node("Bone_Root", (0.0, 0.0, 0.0))
    hips = create_bone_node("Bone_Hips", (0.0, 0.0, hips_z), parent=root)
    torso = create_bone_node("Bone_Torso", (0.26, 0.0, 0.06), parent=hips)
    neck = create_bone_node("Bone_Neck", (0.96, 0.0, 0.14), parent=torso)
    head = create_bone_node("Bone_Head", (0.62, 0.0, 0.80), parent=neck)
    jaw = create_bone_node("Bone_Jaw", (0.10, 0.0, -0.10), parent=head)
    crest_origin_in_head = (0.20, 0.0, 0.18)
    sonic_crest = create_bone_node("Special_SonicCrest", crest_origin_in_head, parent=head)

    tail0 = create_bone_node("Bone_Tail0", (-0.62, 0.0, 0.04), parent=hips)
    tail1 = create_bone_node("Bone_Tail1", (-0.84, 0.0, -0.01), parent=tail0)
    tail2 = create_bone_node("Bone_Tail2", (-0.84, 0.0, -0.01), parent=tail1)
    tail3 = create_bone_node("Bone_Tail3", (-0.80, 0.0, -0.01), parent=tail2)

    # World coordinates of each bone pivot along the spine
    w_hips = (0.0, 0.0, hips_z)
    w_torso = (0.26, 0.0, hips_z + 0.06)
    w_neck = (1.22, 0.0, hips_z + 0.20)
    w_tail0 = (-0.62, 0.0, hips_z + 0.04)
    w_tail1 = (-1.46, 0.0, hips_z + 0.03)
    w_tail2 = (-2.30, 0.0, hips_z + 0.02)
    w_tail3 = (-3.10, 0.0, hips_z + 0.01)

    # Unified Master Spine Spline (15 control points -> 14 segments)
    # (world_x, world_y, world_z, ry_lateral, rz_vertical)
    spine_ctrl = [
        (-3.98, 0.0, 1.98, 0.003, 0.003),  # 0: Ribbon tail tip
        (-3.55, 0.0, 1.97, 0.048, 0.115),  # 1: Distal caudal blade
        (-3.10, 0.0, 1.96, 0.082, 0.195),  # 2: Bone_Tail3 (tall laterally-compressed hadrosaur tail!)
        (-2.30, 0.0, 1.97, 0.132, 0.305),  # 3: Bone_Tail2
        (-1.46, 0.0, 1.98, 0.205, 0.410),  # 4: Bone_Tail1 (M. caudofemoralis transition)
        (-0.62, 0.0, 2.01, 0.315, 0.505),  # 5: Bone_Tail0 / Rear Sacrum
        (-0.10, 0.0, 2.08, 0.445, 0.585),  # 6: High-arched Pelvic Sacrum & Hips
        ( 0.42, 0.0, 2.04, 0.505, 0.635),  # 7: Deep Herbivore Barrel Ribcage
        ( 0.92, 0.0, 2.06, 0.405, 0.505),  # 8: Pectoral Girdle & Broad Shoulders
        ( 1.22, 0.0, 2.15, 0.300, 0.380),  # 9: Bone_Neck base (thick muscular cervical root)
        ( 1.44, 0.0, 2.38, 0.242, 0.310),  # 10: Lower S-curve neck
        ( 1.60, 0.0, 2.68, 0.205, 0.262),  # 11: Mid S-curve neck
        ( 1.75, 0.0, 2.90, 0.185, 0.212),  # 12: Upper neck / Atlas curving into occiput
        ( 1.88, 0.0, 2.94, 0.165, 0.175),  # 13: Occipital socket seamlessly inside Para_UpperCranium
        ( 2.02, 0.0, 2.94, 0.003, 0.003),  # 14: Internal closed skull cap
    ]
    master_spine = CatmullRomSpline3D(spine_ctrl)

    n_seg = len(spine_ctrl) - 1  # 14
    t_j_tail3 = 2.0 / n_seg
    t_j_tail2 = 3.0 / n_seg
    t_j_tail1 = 4.0 / n_seg
    t_j_tail0 = 5.0 / n_seg
    t_j_torso = 6.7 / n_seg
    t_j_neck = 9.0 / n_seg
    overlap = 0.042

    _build_continuous_spine_segment(
        "Para_TailSeg3", master_spine,
        0.0, t_j_tail3 + overlap, None, t_j_tail3,
        w_tail3, tail3, mats["hide"], segs_u=32, segs_v=22, v_uv_scale=3.4,
    )
    _build_continuous_spine_segment(
        "Para_TailSeg2", master_spine,
        t_j_tail3 - overlap, t_j_tail2 + overlap, t_j_tail3, t_j_tail2,
        w_tail2, tail2, mats["hide"], segs_u=34, segs_v=20, v_uv_scale=3.4,
    )
    _build_continuous_spine_segment(
        "Para_TailSeg1", master_spine,
        t_j_tail2 - overlap, t_j_tail1 + overlap, t_j_tail2, t_j_tail1,
        w_tail1, tail1, mats["hide"], segs_u=36, segs_v=20, v_uv_scale=3.4,
    )
    _build_continuous_spine_segment(
        "Para_TailSeg0", master_spine,
        t_j_tail1 - overlap, t_j_tail0 + overlap, t_j_tail1, t_j_tail0,
        w_tail0, tail0, mats["hide"], segs_u=40, segs_v=20, v_uv_scale=3.4,
    )
    _build_continuous_spine_segment(
        "Para_Pelvis", master_spine,
        t_j_tail0 - overlap, t_j_torso + overlap, t_j_tail0, t_j_torso,
        w_hips, hips, mats["hide"], segs_u=44, segs_v=24, v_uv_scale=3.4,
    )
    _build_continuous_spine_segment(
        "Para_Torso", master_spine,
        t_j_torso - overlap, t_j_neck + overlap, t_j_torso, t_j_neck,
        w_torso, torso, mats["hide"], segs_u=46, segs_v=28, v_uv_scale=3.4,
    )
    _build_continuous_spine_segment(
        "Para_Neck", master_spine,
        t_j_neck - overlap, 1.0, t_j_neck, None,
        w_neck, neck, mats["hide"], segs_u=42, segs_v=28, v_uv_scale=3.4,
    )

    bone_map = [
        (0.0,       t_j_tail3, tail3, w_tail3),
        (t_j_tail3, t_j_tail2, tail2, w_tail2),
        (t_j_tail2, t_j_tail1, tail1, w_tail1),
        (t_j_tail1, t_j_tail0, tail0, w_tail0),
        (t_j_tail0, t_j_torso, hips,  w_hips),
        (t_j_torso, t_j_neck,  torso, w_torso),
        (t_j_neck,  1.0,       neck,  w_neck),
    ]
    _add_dorsal_dermal_ridge(master_spine, bone_map, mats)

    _build_sculpted_skull_and_jaw(head, jaw, sonic_crest, crest_origin_in_head, mats)

    # Agile hadrosaurian forelimbs (Bone_Arm0 = Left +Y, Bone_Arm1 = Right -Y)
    for idx, side in enumerate((1.0, -1.0)):
        arm = create_bone_node(f"Bone_Arm{idx}", (0.76, side * 0.39, -0.14), parent=torso)
        _build_forelimb(arm, side, mats)

    # Powerful digitigrade hindlimbs (Bone_Leg0 = Left +Y, Bone_Leg1 = Right -Y)
    leg_z_off = -0.03
    local_ground_z = -(hips_z + leg_z_off)  # -1.92 so pes hooves & plantar pad rest at world Z = 0.00!
    for idx, side in enumerate((1.0, -1.0)):
        leg = create_bone_node(f"Bone_Leg{idx}", (-0.10, side * 0.34, leg_z_off), parent=hips)
        _build_hindlimb(leg, side, local_ground_z, mats)

    out_path = os.path.join(OUT_DIR, "parasaurolophus.glb")
    export_fighter_glb(out_path)
    return out_path


# ---------------------------------------------------------------------------
# 8. STUDIO MULTI-ANGLE VERIFICATION RENDERER
# ---------------------------------------------------------------------------

def render_parasaurolophus_verification_views(
    prefix="para_v1",
    shot_dir="/home/niwatorichan/Projects/ExtinctionFighter/.tmp_screenshots",
):
    """
    Renders 7 studio PBR verification views of the current Blender Parasaurolophus scene
    (side profile, hero 3/4, head & crest close-up, head front 3/4, rear 3/4,
    feet & mitten-hand close-up, and top view) for rigorous visual inspection.
    """
    os.makedirs(shot_dir, exist_ok=True)
    bpy.context.view_layer.update()

    min_co = Vector((1e9, 1e9, 1e9))
    max_co = Vector((-1e9, -1e9, -1e9))
    total_polys = 0
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            total_polys += len(obj.data.polygons)
            for corner in obj.bound_box:
                wc = obj.matrix_world @ Vector(corner)
                min_co.x = min(min_co.x, wc.x)
                min_co.y = min(min_co.y, wc.y)
                min_co.z = min(min_co.z, wc.z)
                max_co.x = max(max_co.x, wc.x)
                max_co.y = max(max_co.y, wc.y)
                max_co.z = max(max_co.z, wc.z)

    center = (min_co + max_co) * 0.5
    size = max_co - min_co
    print(
        f"[STATS] Polygons={total_polys}, "
        f"BBox min=({min_co.x:.3f}, {min_co.y:.3f}, {min_co.z:.3f}), "
        f"max=({max_co.x:.3f}, {max_co.y:.3f}, {max_co.z:.3f}), "
        f"size=({size.x:.2f} x {size.y:.2f} x {size.z:.2f})"
    )

    temp_objs = []
    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("ParaStudioWorld")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = (0.14, 0.16, 0.20, 1.0)
        bg.inputs[1].default_value = 1.25

    def add_sun(name, loc, target, energy, color=(1.0, 0.98, 0.94)):
        ldata = bpy.data.lights.new(name=name, type="SUN")
        ldata.energy = energy
        ldata.color = color
        lobj = bpy.data.objects.new(name, ldata)
        bpy.context.collection.objects.link(lobj)
        lobj.location = Vector(loc)
        lobj.rotation_euler = (Vector(target) - lobj.location).to_track_quat("-Z", "Y").to_euler()
        temp_objs.append(lobj)

    add_sun("_StudioKey", center + Vector((5.0, -7.5, 7.5)), center, 3.8, (1.0, 0.95, 0.88))
    add_sun("_StudioFill", center + Vector((-4.5, 6.0, 4.0)), center, 1.6, (0.76, 0.88, 1.0))
    add_sun("_StudioRim", center + Vector((-5.5, -2.5, 6.0)), center, 2.5, (1.0, 0.88, 0.72))

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=14.0, depth=0.05, location=(center.x, 0.0, -0.025))
    ground = bpy.context.active_object
    ground.name = "_StudioGround"
    gmat = make_pbr_material("_StudioGroundMat", base_color=(0.20, 0.21, 0.23, 1.0), roughness=0.88, metallic=0.02)
    ground.data.materials.append(gmat)
    temp_objs.append(ground)

    cam_data = bpy.data.cameras.new("_StudioCam")
    cam_data.lens = 48.0
    cam_obj = bpy.data.objects.new("_StudioCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    temp_objs.append(cam_obj)

    scene = bpy.context.scene
    scene.camera = cam_obj
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except TypeError:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    scene.render.image_settings.file_format = "PNG"

    views = [
        ("side",         Vector((-0.45, -10.8, 2.05)), Vector((-0.45, 0.0, 1.85)), 46.0),
        ("hero_3q",      Vector(( 5.40,  -8.2, 3.00)), Vector((-0.10, 0.0, 1.80)), 44.0),
        ("rear_3q",      Vector((-6.60,  -6.8, 2.85)), Vector((-0.70, 0.0, 1.75)), 44.0),
        ("head_closeup", Vector(( 2.45,  -2.35, 3.25)), Vector(( 1.70, 0.0, 3.10)), 50.0),
        ("head_front",   Vector(( 4.25,  -1.35, 3.15)), Vector(( 1.80, 0.0, 3.02)), 52.0),
        ("feet_closeup", Vector(( 1.95,  -2.85, 0.85)), Vector(( 0.45, -0.10, 0.65)), 48.0),
        ("top",          Vector((-0.40,  -0.01, 11.4)), Vector((-0.40, 0.0, 1.60)), 46.0),
    ]

    paths = []
    for tag, cloc, target, lens in views:
        cam_data.lens = lens
        cam_obj.location = cloc
        cam_obj.rotation_euler = (target - cloc).to_track_quat("-Z", "Y").to_euler()
        out_png = os.path.join(shot_dir, f"{prefix}_{tag}.png")
        scene.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        paths.append(out_png)

    for o in temp_objs:
        bpy.data.objects.remove(o, do_unlink=True)
    return paths


if __name__ == "__main__":
    build_parasaurolophus_high_definition()
