"""
tools/blender/terabird_sculptor.py
Museum-grade paleontological & portrait-faithful Blender 5.2 builder for the
redesigned Terror Bird (Phorusrhacos longissimus) GLB model
(assets/models/fighters/terabird.glb).

Anatomical & visual synthesis:
  - Paleontological silhouette, proportions & biomechanics of Phorusrhacos
    longissimus (Early-Middle Miocene Argentina, ~2.5 m tall, ~130-150 kg apex
    cursorial phorusrhacid; phylogenetic bracketing with Cariama cristata
    seriema, Sagittarius serpentarius secretary bird, and raptors):
      * Athletic, semi-horizontal predatory avian torso (~18 deg incline) with
        deep pectoral sternal keel (carina) and lush feathered breast contour,
        balanced squarely over powerful cursorial hindlimbs.
      * Thick, heavily muscled S-curved cervical column across 3 articulated
        neck bones (Bone_Neck -> Special_NeckSeg0 -> Special_NeckSeg1) enabling
        authentic avian head-stabilized bobbing and explosive vertical hatchet
        strikes without seam breaks.
      * Disproportionately massive, akinetic, laterally compressed "hatchet"
        skull & arched hooked upper beak (rhamphotheca) with recessed elongate-
        oval external nares, razor tomial cutting blade, deep sturdy articulated
        lower mandible (Bone_Jaw) with fleshy commissure, crimson avian palate
        & pointed tongue, and piercing golden-amber eyes recessed under heavy
        feathered supraorbital raptor brow ridges.
      * Dramatic 3-tier fan of 18 individually sculpted 3D lanceolate vane
        feathers forming the swept occipital crown crest plus layered nape and
        breast hackles, matched directly to assets/portraits/terabird.png.
      * Reduced, clawed, feathered phorusrhacid wings (Bone_Arm0..1) folded
        neatly against the flanks with layered 3D coverts, remiges, and exposed
        dark obsidian carpal/alular wing claw spurs.
      * Compact, strictly avian pygostyle rump (Bone_Tail0) & 9-feather broad
        layered rectrix rudder fan (Bone_Tail1) acting as a high-speed turn
        stabilizer (zero reptilian tail!).
      * Powerful cursorial avian hindlimbs (Bone_Leg0..1) honoring true avian
        joint anatomy: massive feathered thigh & tibiotarsus ("raptor breeches")
        ending in a 3D feathered leg cuff -> backward-angled intertarsal hock ->
        lean anterior-scutellate / lateral-reticulate scaled tarsometatarsus ->
        grounded pes at world Z = 0.000 with enlarged poised sickle pinning
        claw on inner Digit II (authentic Rionegrina/seriema adaptation!),
        robust weight-bearing Digit III, outrigger Digit IV, and rear hallux I.

Canonical Extinction Kombat 3D rig contract (preserved 100%):
  Bone_Root -> Bone_Hips (Z=2.25)
    -> Bone_Torso
      -> Bone_Neck -> Special_NeckSeg0 -> Special_NeckSeg1 -> Bone_Head -> Bone_Jaw
      -> Bone_Arm0 (Left Wing,  +Y in Blender / -Z in Three.js)
      -> Bone_Arm1 (Right Wing, -Y in Blender / +Z in Three.js)
      -> Bone_Tail0 -> Bone_Tail1
    -> Bone_Leg0 (Left Hindlimb,  +Y, planted at Z=0.000)
    -> Bone_Leg1 (Right Hindlimb, -Y, planted at Z=0.000)
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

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
    _build_grid_bmesh_seamless,
)
from pachyrhino_sculptor import (
    _build_conical_horn,
)


def _tex(name):
    p = os.path.join(TEX_DIR, name)
    return p if os.path.exists(p) else None


def _sstep(e0, e1, x):
    s = max(0.0, min(1.0, (x - e0) / max(1e-6, e1 - e0)))
    return s * s * (3.0 - 2.0 * s)


# ------------------------------------------------------------------------------
# 1. SCULPTED 3D AVIAN VANE-FEATHER BUILDER (RACHIS + CAMBERED AIRFOIL VANE)
# ------------------------------------------------------------------------------

def _build_sculpted_feather_vane(
    name,
    length=0.55,
    max_width=0.11,
    thickness=0.014,
    direction=(-1.0, 0.0, 0.25),
    up_hint=(0.0, 0.0, 1.0),
    curve_up=-0.10,
    curve_lat=0.0,
    camber=0.016,
    twist_tip=0.0,
    mat=None,
    parent=None,
    local_pos=(0.0, 0.0, 0.0),
    segs_v=14,
    segs_u=12,
    tip_sharpness=0.72,
):
    """
    Sculpts a closed, solid 3D avian feather vane with a raised dorsal central
    rachis ridge, gracefully arched lanceolate contour width, subtle transverse
    camber, and clean UV mapping (u=0.5 at central rachis, v=0 root -> v=1 tip)
    directly onto terabird_feather_albedo.png / terabird_feather_normal.png.
    """
    d = Vector(direction).normalized()
    uh = Vector(up_hint).normalized()
    if abs(d.dot(uh)) > 0.94:
        uh = Vector((1.0, 0.0, 0.0)) if abs(d.x) < 0.85 else Vector((0.0, 1.0, 0.0))
    lat0 = d.cross(uh).normalized()
    up0 = lat0.cross(d).normalized()

    rings_v = []
    rings_uv = []
    # segs_u points around closed airfoil ring:
    # 0 -> left edge (u=0.0) -> top center rachis (u=0.5) -> right edge (u=1.0) -> bottom center -> left edge
    half_u = segs_u // 2
    n_ring = half_u * 2

    for iv in range(segs_v + 1):
        v = iv / segs_v
        # Curved feather spine in local space
        c = (
            d * (length * v)
            + up0 * (curve_up * length * (v ** 1.75))
            + lat0 * (curve_lat * length * (v ** 1.65))
        )

        # Twist feather vane smoothly along length if requested
        tw = twist_tip * v
        ctw, stw = math.cos(tw), math.sin(tw)
        lat = lat0 * ctw + up0 * stw
        up = up0 * ctw - lat0 * stw

        # Lanceolate avian contour feather width profile
        if iv == 0:
            half_w = max_width * 0.10
            th = thickness * 0.55
        elif iv == segs_v:
            half_w = 0.002
            th = 0.0015
        else:
            env = math.sin((v ** tip_sharpness) * math.pi)
            shoulder = 0.76 + 0.24 * (1.0 - v * 0.45)
            half_w = max(0.0025, max_width * 0.5 * env * shoulder)
            th = max(0.0015, thickness * (1.0 - 0.72 * (v ** 1.1)) * (0.45 + 0.55 * env))

        row_v = []
        row_uv = []
        for j in range(n_ring):
            if j <= half_u:
                # Top surface: w_frac in [-1, +1] -> UV u in [0, 1]
                u_norm = j / half_u
                w_frac = u_norm * 2.0 - 1.0
                is_top = True
            else:
                # Bottom surface returning +1 -> -1
                u_norm = 1.0 - (j - half_u) / half_u
                w_frac = u_norm * 2.0 - 1.0
                is_top = False

            abs_w = abs(w_frac)
            # Transverse avian feather arch (edges curve gently downward/inward)
            arch_z = camber * (1.0 - abs_w * abs_w) * math.sin(max(0.05, v) * math.pi)
            # Raised dorsal central rachis shaft + thin beveled feather margins
            rachis_bump = math.exp(-((abs_w / 0.16) ** 2)) * th * (1.15 if is_top else 0.55)
            vane_thick = th * 0.42 * math.sqrt(max(0.0, 1.0 - abs_w * abs_w))
            z_off = arch_z + (vane_thick + rachis_bump if is_top else -(vane_thick * 0.75 + rachis_bump * 0.35))

            pt = c + lat * (w_frac * half_w) + up * z_off
            row_v.append(pt)
            row_uv.append((u_norm, v))
        rings_v.append(row_v)
        rings_uv.append(row_uv)

    bm = _build_grid_bmesh_seamless(rings_v, rings_uv, close_u=True, cap_start=True, cap_end=True, wrap_uv_seam=False)
    return attach_mesh_obj(bm, name, mat=mat, parent=parent, local_pos=local_pos, subdiv=0)


# ------------------------------------------------------------------------------
# 2. CONTINUOUS C1 MASTER SPINE SURFACE (PYGOSTYLE -> BARREL TORSO -> S-NECK)
# ------------------------------------------------------------------------------

def _eval_terabird_spine_surface(master_spline, t, theta, cap_scale=1.0):
    """
    Evaluates the athletic cursorial Phorusrhacos body cross-section at t in [0, 1]
    (0 = pygostyle tail cap, 1 = internal occiput cap) and circumferential angle theta
    (0 = dorsal spine/nape, +/-pi/2 = lateral flanks, pi = pectoral breast keel / throat).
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

    torso_w = _sstep(0.18, 0.30, t) * (1.0 - _sstep(0.56, 0.66, t))
    neck_w = _sstep(0.56, 0.66, t) * (1.0 - _sstep(0.93, 0.99, t))

    # Streamlined teardrop avian cross-section: broader upper ribcage/shoulders, tapered breast keel!
    lat_exp = 0.92 - 0.04 * torso_w
    y_lat = sign_s * (abs_sin ** lat_exp) * ry

    if cos_t >= 0.0:
        z_vert = (cos_t ** 0.90) * rz
    else:
        v_exp = 0.88 - 0.06 * torso_w
        z_vert = -((-cos_t) ** v_exp) * rz

    # 1. Proud Falcon/Phorusrhacid Pectoral Chest & Sternal Keel (carina) around t = 0.42..0.60
    chest_env = math.exp(-(((t - 0.48) / 0.115) ** 2))
    if cos_t < -0.10:
        keel_arch = ((-cos_t - 0.10) / 0.90) ** 1.25
        z_vert -= 0.165 * rz * chest_env * keel_arch * cap_scale
        # Slightly narrower keeled breast ridge at very bottom
        y_lat *= (1.0 - 0.10 * keel_arch * chest_env)
    # Full muscular upper pectoral & wing-shoulder mantle
    if -0.15 < cos_t < 0.65 and abs_sin > 0.38:
        sh_arch = math.sin(((cos_t + 0.15) / 0.80) * math.pi)
        y_lat += sign_s * 0.085 * ry * chest_env * sh_arch * cap_scale

    # 2. Muscular pelvic ilium saddle over powerful cursorial thighs (t ~ 0.34)
    hip_env = math.exp(-(((t - 0.35) / 0.095) ** 2))
    if -0.20 < cos_t < 0.70 and abs_sin > 0.34:
        hip_arch = math.sin(((cos_t + 0.20) / 0.90) * math.pi)
        y_lat += sign_s * 0.095 * ry * hip_env * hip_arch * cap_scale
    # Sleek dorsal synsacrum contour along back
    if 0.20 < t < 0.58 and cos_t > 0.55 and abs_sin < 0.34:
        dorsal_env = math.sin(((t - 0.20) / 0.38) * math.pi)
        arch = (1.0 - abs_sin / 0.34) ** 1.4
        z_vert += 0.045 * rz * arch * dorsal_env * cap_scale

    # 3. Thick, muscular S-curved avian cervical column with feathered hackle fullness!
    if neck_w > 0.001:
        # Dorsal nuchal hackle ridge along back of neck (like portrait!)
        if cos_t > 0.28:
            nape_arch = ((cos_t - 0.28) / 0.72) ** 1.15
            hackle_wave = 1.0 + 0.032 * math.sin(t * math.pi * 30.0)
            z_vert += 0.105 * rz * nape_arch * neck_w * hackle_wave * cap_scale
        # Muscular lateral cervical contour & ruffled throat hackles
        if cos_t < -0.20:
            throat_arch = ((-cos_t - 0.20) / 0.80) ** 1.10
            throat_ruff = 1.0 + 0.028 * math.sin(t * math.pi * 28.0)
            z_vert -= 0.090 * rz * throat_arch * neck_w * throat_ruff * cap_scale

    # 4. Subtle feathered contour undulation (breaks sterile geometric perfection!)
    plume_env = _sstep(0.08, 0.22, t) * (1.0 - _sstep(0.92, 0.99, t)) * cap_scale
    plume_wave = (
        0.015 * math.sin(theta * 12.0 + t * 22.0)
        + 0.009 * math.cos(theta * 18.0 - t * 34.0)
    ) * plume_env
    y_lat *= (1.0 + plume_wave)
    z_vert *= (1.0 + plume_wave * 0.90)

    return c_world + lat_axis * y_lat + up_axis * z_vert


def _build_seamless_spine_segment(
    name,
    master_spline,
    t_start,
    t_end,
    t_joint_back,
    t_joint_front,
    bone_world_pos,
    parent_bone,
    mat,
    segs_u=48,
    segs_v_mid=22,
    cap_rings=6,
):
    """
    Lofts a C1-continuous slice [t_start, t_end] of the master Terror Bird spine with
    EXACT ring placement at joint parameters and tangent-matched internal ball-joint
    caps (zero shading crease across Torso/Neck/NeckSeg0/NeckSeg1/Tail junctions!).
    """
    t_samples = []
    if t_joint_back is not None and t_joint_back > t_start:
        for i in range(cap_rings):
            frac = i / cap_rings
            t_samples.append(t_start + frac * (t_joint_back - t_start))
        t_mid_a = t_joint_back
    else:
        t_mid_a = t_start

    t_mid_b = t_joint_front if (t_joint_front is not None and t_joint_front < t_end) else t_end

    for i in range(segs_v_mid + 1):
        frac = i / segs_v_mid
        t_samples.append(t_mid_a + frac * (t_mid_b - t_mid_a))

    if t_joint_front is not None and t_end > t_joint_front:
        for i in range(1, cap_rings + 1):
            frac = i / cap_rings
            t_samples.append(t_joint_front + frac * (t_end - t_joint_front))

    origin = Vector(bone_world_pos)
    rings_verts = []
    rings_uvs = []

    for t in t_samples:
        cap_scale = 1.0
        if t_joint_back is not None and t < t_joint_back:
            span = max(1e-5, t_joint_back - t_start)
            s = min(1.0, (t_joint_back - t) / span)
            # C1-continuous roll-off (zero derivative at s=0 -> zero shading crease across joint!)
            cap_scale = max(0.004, (1.0 - 0.012 * (s * s)) * math.cos((s ** 1.85) * math.pi * 0.5))
        elif t_joint_front is not None and t > t_joint_front:
            span = max(1e-5, t_end - t_joint_front)
            s = min(1.0, (t - t_joint_front) / span)
            cap_scale = max(0.004, (1.0 - 0.012 * (s * s)) * math.cos((s ** 1.85) * math.pi * 0.5))

        row_v = []
        row_uv = []
        for iu in range(segs_u):
            u = iu / segs_u
            theta = u * math.pi * 2.0
            world_pt = _eval_terabird_spine_surface(master_spline, t, theta, cap_scale)
            row_v.append(world_pt - origin)
            row_uv.append((u, t))
        rings_verts.append(row_v)
        rings_uvs.append(row_uv)

    bm = _build_grid_bmesh(rings_verts, rings_uvs, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    return attach_mesh_obj(bm, name, mat=mat, parent=parent_bone, local_pos=(0.0, 0.0, 0.0), subdiv=0)


# ------------------------------------------------------------------------------
# 3. PORTRAIT-FAITHFUL HATCHET SKULL, HOOKED BEAK, CREST, RAPTOR EYES & JAW
# ------------------------------------------------------------------------------

def _build_curved_eyelid_arc(name, radius_x, radius_z, y_out, thickness, is_upper, side, mat, parent):
    """Sculpts a tight fleshy wrinkled raptor eyelid wrapping closely around the eye."""
    segs_v = 16
    segs_u = 10
    rings_v = []
    rings_uv = []
    sign_z = 1.0 if is_upper else -1.0

    for iv in range(segs_v + 1):
        frac = iv / segs_v
        ang = (frac - 0.5) * math.pi * 0.98
        lx = math.sin(ang) * radius_x
        # Fierce slight forward downward tilt on upper raptor eyelid (portrait glare!)
        glare_dip = (-0.008 * max(0.0, math.sin(ang))) if is_upper else 0.0
        arch_z = sign_z * (math.cos(ang) ** 0.78) * radius_z + glare_dip
        ly = side * (y_out * (0.42 + 0.58 * math.cos(ang)))
        r_th = thickness * (0.38 + 0.62 * math.sin(frac * math.pi))

        row_v = []
        row_uv = []
        for iu in range(segs_u):
            u = iu / segs_u
            a = u * math.pi * 2.0
            px = lx + math.cos(a) * r_th * 0.55
            py = ly + side * math.sin(a) * r_th * 0.95
            pz = arch_z + math.cos(a) * r_th * 0.85
            row_v.append(Vector((px, py, pz)))
            row_uv.append((0.76 + (frac - 0.5) * 0.08, 0.76 + (u - 0.5) * 0.06))
        rings_v.append(row_v)
        rings_uv.append(row_uv)

    bm = _build_grid_bmesh_seamless(rings_v, rings_uv, close_u=True, cap_start=True, cap_end=True, wrap_uv_seam=False)
    return attach_mesh_obj(bm, name, mat=mat, parent=parent)


def _build_terabird_skull_and_jaw(head_bone, jaw_bone, neck_seg1_bone, mats):
    """
    Sculpts the massive, akinetic, portrait-faithful Phorusrhacos hatchet head:
      1. Feathered cranium with menacing overhanging supraorbital raptor brow ridges,
         recessed orbits, full cheeks & wrinkled lore junction.
      2. Colossal laterally compressed arched hatchet upper beak (rhamphotheca)
         with elongate-oval external nares, razor tomial cutting blade, and lethal
         obsidian downward hook.
      3. Blazing golden-amber raptor eyes with dark wrinkled eyelids & catchlights.
      4. Dramatic 3-tier swept-back occipital crown crest (18 sculpted 3D vane plumes)
         plus cascading nape hackle feathers matching assets/portraits/terabird.png!
      5. Deep articulated lower mandible (Bone_Jaw) with fleshy commissure fold,
         crimson avian palate, pointed tongue, and jaw-adductor membranes.
    """
    # Subtle predatory forward head pitch (~2 deg)
    head_q = Euler((0.0, 0.035, 0.0), "XYZ").to_matrix().to_4x4()

    # 1. Sculpted Feathered Raptor Cranium (x = -0.28..0.38)
    # Tuples: (x, top_z, bot_z, half_width)
    c_slices = [
        (-0.28,  0.040, -0.060, 0.003),  # Closed feathered occiput back
        (-0.20,  0.172, -0.145, 0.168),  # Broad muscular occipital-nape cap
        (-0.06,  0.232, -0.168, 0.212),  # Full feathered parietal/temporal skull
        ( 0.08,  0.240, -0.158, 0.208),  # Heavy orbital & supraorbital brow zone
        ( 0.20,  0.232, -0.128, 0.184),  # Smooth high forehead flowing flush into culmen!
        ( 0.30,  0.214, -0.092, 0.150),  # Lore-to-cere feathered junction (flush with beak root!)
        ( 0.38,  0.156, -0.060, 0.003),  # Closed anterior cranial core inside beak sheath
    ]
    c_top_sp = CatmullRomSpline3D([(s[0], s[3], s[1]) for s in c_slices])
    c_bot_sp = CatmullRomSpline3D([(s[0], s[3], s[2]) for s in c_slices])

    cu, cv = 48, 40
    c_rings_v, c_rings_uv = [], []
    for iv in range(cv + 1):
        v = iv / cv
        pt_t, _ = c_top_sp.eval_at(v)
        pt_b, _ = c_bot_sp.eval_at(v)
        fx = pt_t.x
        hw = max(0.002, pt_t.y)
        top_z, bot_z = pt_t.z, pt_b.z

        # Heavy eagle/harpy overhanging supraorbital brow & recessed orbital socket!
        brow_prof = math.exp(-(((v - 0.56) / 0.16) ** 2))
        orbit_prof = math.exp(-(((v - 0.58) / 0.11) ** 2))
        cheek_prof = math.exp(-(((v - 0.44) / 0.18) ** 2))

        row_v, row_uv = [], []
        for iu in range(cu):
            u = iu / cu
            ang = u * math.pi * 2.0
            sa, ca = math.sin(ang), math.cos(ang)
            abs_s = abs(sa)
            sign_s = 1.0 if sa >= 0.0 else -1.0

            ly = sign_s * (abs_s ** 0.86) * hw
            mid_z = 0.5 * (top_z + bot_z)
            hh = max(0.008, 0.5 * (top_z - bot_z))
            if ca >= 0.0:
                lz = mid_z + hh * (ca ** 0.82)
                # Fierce overhanging feathered supraorbital raptor brow shelf!
                if brow_prof > 0.01 and 0.22 < ca < 0.84:
                    arch = math.sin(((ca - 0.22) / 0.62) * math.pi)
                    lz += brow_prof * arch * 0.036
                    ly += sign_s * brow_prof * arch * 0.044
            else:
                lz = mid_z - hh * ((-ca) ** 0.86)

            # Deep recessed orbital cavity underneath the brow shelf
            if orbit_prof > 0.01 and -0.14 < ca < 0.42:
                orb_d = math.sin(((ca + 0.14) / 0.56) * math.pi)
                ly *= (1.0 - 0.26 * orbit_prof * orb_d)

            # Full feathered malar cheek & jaw-adductor fullness (portrait!)
            if cheek_prof > 0.01 and -0.68 < ca < 0.04:
                c_arch = math.sin(((ca + 0.68) / 0.72) * math.pi)
                ly += sign_s * cheek_prof * c_arch * 0.032

            row_v.append(head_q @ Vector((fx, ly, lz)))
            row_uv.append((u, v))
        c_rings_v.append(row_v)
        c_rings_uv.append(row_uv)

    bm_cran = _build_grid_bmesh(c_rings_v, c_rings_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    attach_mesh_obj(bm_cran, "Terabird_Cranium", mat=mats["face"], parent=head_bone)

    # 2. Colossal Akinetic Hatchet Upper Beak (Rhamphotheca, x = 0.20..1.14)
    # Portrait-faithful: smooth forehead-to-culmen arch, organic curved cere featherline,
    # deeply recessed elongate-oval external nares, substantial obsidian raptor hook!
    # Tuples: (x, top_culmen_z, bot_tomium_z, half_width)
    b_slices = [
        (0.20,  0.180, -0.072, 0.003),  # Closed posterior sheath tucked inside cranium
        (0.28,  0.220, -0.092, 0.158),  # Broad cere collar merging flush with forehead!
        (0.42,  0.232, -0.082, 0.144),  # Sweeping high dorsal culmen & narial bar zone
        (0.60,  0.222, -0.072, 0.120),  # Deep laterally compressed hatchet mid-blade
        (0.78,  0.174, -0.066, 0.092),  # Powerful sweeping anterior arch
        (0.94,  0.084, -0.074, 0.064),  # Thick sturdy pre-hook blade
        (1.05, -0.036, -0.128, 0.038),  # Substantial downward-curving obsidian hook blade
        (1.10, -0.152, -0.202, 0.020),  # Wicked curved raptor hook
        (1.105, -0.224, -0.240, 0.008),  # Clean razor hawk point (zero spline overshoot!)
        (1.100, -0.248, -0.252, 0.002),  # Closed terminal tip
    ]
    b_top_sp = CatmullRomSpline3D([(s[0], s[3], s[1]) for s in b_slices])
    b_bot_sp = CatmullRomSpline3D([(s[0], s[3], s[2]) for s in b_slices])

    bu, bv = 52, 56
    b_rings_v, b_rings_uv = [], []
    for iv in range(bv + 1):
        v = iv / bv
        pt_t, _ = b_top_sp.eval_at(v)
        pt_b, _ = b_bot_sp.eval_at(v)
        bx_base = pt_t.x
        hw = max(0.0015, pt_t.y)
        top_z, bot_z = pt_t.z, pt_b.z

        row_v, row_uv = [], []
        for iu in range(bu):
            u = iu / bu
            ang = u * math.pi * 2.0
            sa, ca = math.sin(ang), math.cos(ang)
            abs_s = abs(sa)
            sign_s = 1.0 if sa >= 0.0 else -1.0

            # Organic curved cere featherline (sweeps slightly forward at brow & back at gape!)
            cere_curve = math.exp(-((v / 0.22) ** 2)) * (0.036 * max(0.0, ca) - 0.032 * max(0.0, -ca) + 0.018 * abs_s)
            bx = bx_base + cere_curve

            # Laterally compressed tall phorusrhacid hatchet blade cross-section!
            dorsal_narrow = 1.0 - 0.34 * (max(0.0, ca) ** 1.45) * (0.45 + 0.55 * v)
            ly = sign_s * (abs_s ** 0.90) * hw * dorsal_narrow

            if ca >= 0.0:
                lz = bot_z + (top_z - bot_z) * (ca ** 0.74)
                if ca > 0.68 and abs_s < 0.32 and v > 0.08:
                    keel = (1.0 - abs_s / 0.32) ** 1.5
                    lz += 0.016 * keel * math.sin(min(1.0, v) * math.pi)
            else:
                rim = abs_s ** 1.55
                vault_h = 0.056 * (1.0 - v * 0.72) * math.sin(min(1.0, v * 1.15) * math.pi)
                lz = bot_z * rim + (bot_z + vault_h) * (1.0 - rim)
                festoon = 0.014 * math.exp(-(((v - 0.58) / 0.14) ** 2)) * rim
                lz -= festoon

            # Deeply recessed elongate-oval external nares (nostrils) high near the cere!
            nar_v = (v - 0.195) / 0.058
            nar_a = (ca - 0.45) / 0.22
            nar_d2 = nar_v * nar_v + nar_a * nar_a
            if nar_d2 < 1.0 and abs_s > 0.34:
                n_depth = (1.0 - nar_d2) ** 1.25
                ly *= (1.0 - 0.56 * n_depth)
            elif 1.0 <= nar_d2 < 1.60 and abs_s > 0.34 and nar_a > -0.30:
                rim_bump = math.sin(((nar_d2 - 1.0) / 0.60) * math.pi)
                ly += sign_s * 0.009 * rim_bump
                lz += 0.006 * rim_bump * max(0.0, nar_a)

            row_v.append(head_q @ Vector((bx, ly, lz)))
            row_uv.append((u, v))
        b_rings_v.append(row_v)
        b_rings_uv.append(row_uv)

    bm_beak = _build_grid_bmesh(b_rings_v, b_rings_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    attach_mesh_obj(bm_beak, "Terabird_UpperBeak", mat=mats["beak"], parent=head_bone)

    # Deeply recessed dark internal nostril core seated cleanly inside narial fossa!
    for side, s_tag in ((1, "L"), (-1, "R")):
        bm_nc = bmesh.new()
        bmesh.ops.create_uvsphere(bm_nc, u_segments=12, v_segments=10, radius=0.019)
        nc_obj = attach_mesh_obj(
            bm_nc, f"Terabird_NostrilCavity_{s_tag}", mat=mats["pupil"], parent=head_bone,
            local_pos=head_q @ Vector((0.39, side * 0.079, 0.124)),
        )
        nc_obj.scale = (1.65, 0.36, 0.56)
        nc_obj.rotation_euler = (0.0, -0.24, -side * 0.14)

    # Sculpted vaulted upper palate mucosa tucked neatly inside upper beak
    ug_u, ug_v = 14, 18
    ug_rings_v, ug_rings_uv = [], []
    for iv in range(ug_v + 1):
        v = iv / ug_v
        tv = 0.06 + v * 0.68
        pt_t, _ = b_top_sp.eval_at(tv)
        pt_b, _ = b_bot_sp.eval_at(tv)
        hw = pt_t.y * 0.58 * math.sin(max(0.05, v) * math.pi * 0.92)
        row_v, row_uv = [], []
        for iu in range(ug_u):
            u = iu / ug_u
            ang = u * math.pi * 2.0
            row_v.append(head_q @ Vector((pt_t.x, math.sin(ang) * hw, pt_b.z + 0.036 + math.cos(ang) * 0.016)))
            row_uv.append((u, v))
        ug_rings_v.append(row_v)
        ug_rings_uv.append(row_uv)
    bm_ugum = _build_grid_bmesh(ug_rings_v, ug_rings_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    attach_mesh_obj(bm_ugum, "Terabird_UpperPalate", mat=mats["mucosa"], parent=head_bone)

    # 3. Fierce Blazing Golden-Amber Raptor Eyes with CRISP VISIBLE BLACK PUPIL (Portrait-Faithful!)
    for side, s_tag in ((1, "L"), (-1, "R")):
        eye_center = head_q @ Vector((0.12, side * 0.168, 0.072))
        eye_grp = create_bone_node(f"Terabird_EyeSocket_{s_tag}", eye_center, parent=head_bone)
        eye_grp.rotation_euler = (-side * 0.04, 0.04, -side * 0.24)

        bm_sh = bmesh.new()
        bmesh.ops.create_uvsphere(bm_sh, u_segments=14, v_segments=10, radius=0.055)
        sh_obj = attach_mesh_obj(
            bm_sh, f"Terabird_OrbitShadow_{s_tag}", mat=mats["pupil"], parent=eye_grp,
            local_pos=(0.0, -side * 0.014, 0.0),
        )
        sh_obj.scale = (1.06, 0.62, 0.92)

        # Glowing golden-amber radial raptor iris eyeball (outer surface at side * 0.056)
        bm_ir = bmesh.new()
        uv_ir = bm_ir.loops.layers.uv.new("UVMap")
        bmesh.ops.create_uvsphere(bm_ir, u_segments=20, v_segments=16, radius=0.048)
        for f in bm_ir.faces:
            for loop in f.loops:
                co = loop.vert.co / 0.048
                loop[uv_ir].uv = (0.5 + co.x * 0.46, 0.5 + co.z * 0.46)
        bmesh.ops.recalc_face_normals(bm_ir, faces=bm_ir.faces)
        attach_mesh_obj(
            bm_ir, f"Terabird_Eye_{s_tag}", mat=mats["iris"], parent=eye_grp,
            local_pos=(0.0, side * 0.008, 0.0),
        )

        # Crisp round raptor black pupil seated cleanly ON TOP of cornea surface (side * 0.052 + 0.010 = 0.062!)
        bm_pu = bmesh.new()
        bmesh.ops.create_uvsphere(bm_pu, u_segments=16, v_segments=12, radius=0.023)
        pu_obj = attach_mesh_obj(
            bm_pu, f"Terabird_Eye_{s_tag}_Pupil", mat=mats["pupil"], parent=eye_grp,
            local_pos=(0.004, side * 0.052, 0.0),
        )
        pu_obj.scale = (0.96, 0.40, 0.96)

        # Crisp glossy white specular catchlight gleaming cleanly on upper-front iris/pupil border!
        bm_cl = bmesh.new()
        bmesh.ops.create_uvsphere(bm_cl, u_segments=10, v_segments=8, radius=0.0075)
        attach_mesh_obj(
            bm_cl, f"Terabird_EyeCatchlight_{s_tag}", mat=mats["catchlight"], parent=eye_grp,
            local_pos=(0.013, side * 0.060, 0.013),
        )

        # Tight sculpted dark wrinkled fleshy upper & lower raptor eyelids (fierce hooded eagle glare!)
        _build_curved_eyelid_arc(
            f"Terabird_UpperEyelid_{s_tag}",
            radius_x=0.058, radius_z=0.040, y_out=0.036, thickness=0.016,
            is_upper=True, side=side, mat=mats["face"], parent=eye_grp,
        )
        _build_curved_eyelid_arc(
            f"Terabird_LowerEyelid_{s_tag}",
            radius_x=0.054, radius_z=0.038, y_out=0.034, thickness=0.013,
            is_upper=False, side=side, mat=mats["face"], parent=eye_grp,
        )

    # 4. Lush, Densely Layered Swept-Back Occipital Crown Crest (28 Broad Overlapping Vane Plumes!)
    # Directly matched to assets/portraits/terabird.png (dense aerodynamic Harpy-Eagle / raptor crest!)
    crest_specs = [
        # Row 0: Anterior crown feathers rising seamlessly from forehead into crest!
        (( 0.08,  0.000, 0.214), (-0.86,  0.00, 0.51), 0.36, 0.135, -0.05,  0.00),
        (( 0.06,  0.052, 0.208), (-0.88,  0.10, 0.46), 0.34, 0.125, -0.05,  0.12),
        (( 0.06, -0.052, 0.208), (-0.88, -0.10, 0.46), 0.34, 0.125, -0.05, -0.12),
        (( 0.02,  0.095, 0.194), (-0.90,  0.18, 0.40), 0.33, 0.118, -0.06,  0.22),
        (( 0.02, -0.095, 0.194), (-0.90, -0.18, 0.40), 0.33, 0.118, -0.06, -0.22),
        # Row 1: Primary tall sweeping hero crown plumes (broad overlapping fan!)
        ((-0.01,  0.000, 0.218), (-0.80,  0.00, 0.60), 0.56, 0.165, -0.06,  0.00),
        ((-0.03,  0.044, 0.212), (-0.82,  0.10, 0.56), 0.55, 0.155, -0.06,  0.14),
        ((-0.03, -0.044, 0.212), (-0.82, -0.10, 0.56), 0.55, 0.155, -0.06, -0.14),
        ((-0.06,  0.086, 0.198), (-0.84,  0.20, 0.50), 0.52, 0.145, -0.07,  0.24),
        ((-0.06, -0.086, 0.198), (-0.84, -0.20, 0.50), 0.52, 0.145, -0.07, -0.24),
        ((-0.09,  0.124, 0.178), (-0.86,  0.28, 0.42), 0.46, 0.132, -0.08,  0.34),
        ((-0.09, -0.124, 0.178), (-0.86, -0.28, 0.42), 0.46, 0.132, -0.08, -0.34),
        # Row 2: Dense mid-occipital fan tier filling silhouette smoothly!
        ((-0.09,  0.000, 0.192), (-0.87,  0.00, 0.48), 0.54, 0.160, -0.07,  0.00),
        ((-0.11,  0.048, 0.184), (-0.88,  0.14, 0.43), 0.52, 0.150, -0.08,  0.18),
        ((-0.11, -0.048, 0.184), (-0.88, -0.14, 0.43), 0.52, 0.150, -0.08, -0.18),
        ((-0.13,  0.094, 0.168), (-0.90,  0.24, 0.35), 0.48, 0.138, -0.09,  0.30),
        ((-0.13, -0.094, 0.168), (-0.90, -0.24, 0.35), 0.48, 0.138, -0.09, -0.30),
        ((-0.15,  0.136, 0.144), (-0.91,  0.32, 0.24), 0.42, 0.125, -0.10,  0.40),
        ((-0.15, -0.136, 0.144), (-0.91, -0.32, 0.24), 0.42, 0.125, -0.10, -0.40),
        # Row 3: Lower occipital / temporal ruff bridging seamlessly into nape hackles!
        ((-0.16,  0.000, 0.150), (-0.93,  0.00, 0.30), 0.46, 0.152, -0.10,  0.00),
        ((-0.17,  0.056, 0.140), (-0.93,  0.18, 0.22), 0.44, 0.142, -0.10,  0.22),
        ((-0.17, -0.056, 0.140), (-0.93, -0.18, 0.22), 0.44, 0.142, -0.10, -0.22),
        ((-0.18,  0.108, 0.118), (-0.92,  0.28, 0.12), 0.40, 0.130, -0.11,  0.34),
        ((-0.18, -0.108, 0.118), (-0.92, -0.28, 0.12), 0.40, 0.130, -0.11, -0.34),
        ((-0.17,  0.152, 0.082), (-0.90,  0.34, 0.00), 0.34, 0.118, -0.11,  0.44),
        ((-0.17, -0.152, 0.082), (-0.90, -0.34, 0.00), 0.34, 0.118, -0.11, -0.44),
        # Cheek/malar feather flare plumes softening skull-to-neck junction!
        ((-0.10,  0.165, -0.055), (-0.82,  0.34, -0.44), 0.32, 0.112, -0.06,  0.42),
        ((-0.10, -0.165, -0.055), (-0.82, -0.34, -0.44), 0.32, 0.112, -0.06, -0.42),
    ]
    for ci, (pos, dir_v, flen, fw, cup, tw) in enumerate(crest_specs):
        _build_sculpted_feather_vane(
            f"Terabird_CrestPlume_{ci:02d}",
            length=flen,
            max_width=fw,
            thickness=0.013,
            direction=dir_v,
            up_hint=(0.0, 0.0, 1.0),
            curve_up=cup,
            camber=0.016,
            twist_tip=tw,
            mat=mats["feathers"],
            parent=head_bone,
            local_pos=head_q @ Vector(pos),
            segs_v=12,
            segs_u=10,
            tip_sharpness=0.66,
        )

    # Lush Cascading Nape & Upper-Neck Hackle Plumes (on Bone_Head back + Special_NeckSeg1 back)
    nape_head_specs = [
        ((-0.19,  0.000,  0.075), (-0.86,  0.00, -0.26), 0.38, 0.128),
        ((-0.18,  0.074,  0.062), (-0.82,  0.24, -0.30), 0.36, 0.120),
        ((-0.18, -0.074,  0.062), (-0.82, -0.24, -0.30), 0.36, 0.120),
        ((-0.16,  0.138,  0.010), (-0.78,  0.32, -0.38), 0.33, 0.110),
        ((-0.16, -0.138,  0.010), (-0.78, -0.32, -0.38), 0.33, 0.110),
        ((-0.19,  0.000, -0.015), (-0.76,  0.00, -0.58), 0.36, 0.125),
        ((-0.17,  0.088, -0.032), (-0.72,  0.26, -0.58), 0.34, 0.115),
        ((-0.17, -0.088, -0.032), (-0.72, -0.26, -0.58), 0.34, 0.115),
    ]
    for ni, (pos, dir_v, flen, fw) in enumerate(nape_head_specs):
        _build_sculpted_feather_vane(
            f"Terabird_NapeHackleHead_{ni}",
            length=flen,
            max_width=fw,
            thickness=0.012,
            direction=dir_v,
            up_hint=(0.0, 0.0, 1.0),
            curve_up=-0.05,
            camber=0.014,
            mat=mats["feathers"],
            parent=head_bone,
            local_pos=head_q @ Vector(pos),
            segs_v=10,
            segs_u=8,
        )

    # Nape hackles rooted along posterior crest of Special_NeckSeg1
    nape_neck_specs = [
        ((-0.02,  0.000,  0.20), (-0.58,  0.00, -0.80), 0.36, 0.122),
        ((-0.02,  0.085,  0.18), (-0.54,  0.22, -0.80), 0.34, 0.112),
        ((-0.02, -0.085,  0.18), (-0.54, -0.22, -0.80), 0.34, 0.112),
        ((-0.10,  0.000,  0.04), (-0.48,  0.00, -0.86), 0.36, 0.122),
        ((-0.09,  0.095,  0.03), (-0.44,  0.24, -0.86), 0.33, 0.112),
        ((-0.09, -0.095,  0.03), (-0.44, -0.24, -0.86), 0.33, 0.112),
    ]
    for ni, (pos, dir_v, flen, fw) in enumerate(nape_neck_specs):
        _build_sculpted_feather_vane(
            f"Terabird_NapeHackleNeck_{ni}",
            length=flen,
            max_width=fw,
            thickness=0.012,
            direction=dir_v,
            up_hint=(-1.0, 0.0, 0.0),
            curve_up=0.08,
            camber=0.012,
            mat=mats["feathers"],
            parent=neck_seg1_bone,
            local_pos=pos,
            segs_v=10,
            segs_u=8,
        )

    # 5. Deep Articulated Lower Mandible (Bone_Jaw, pivoted at (0.06, 0.0, -0.10) inside Head)
    jaw_q = Euler((0.0, 0.030, 0.0), "XYZ").to_matrix().to_4x4()

    # 5a. Feathered Mandibular Cheek Ramus Hinge (x = -0.14..0.28)
    mr_slices = [
        (-0.14,  0.025, -0.045, 0.003),
        (-0.04,  0.048, -0.096, 0.148),
        ( 0.10,  0.044, -0.098, 0.138),
        ( 0.20,  0.036, -0.086, 0.112),
        ( 0.28,  0.024, -0.064, 0.003),
    ]
    mr_top_sp = CatmullRomSpline3D([(s[0], s[3], s[1]) for s in mr_slices])
    mr_bot_sp = CatmullRomSpline3D([(s[0], s[3], s[2]) for s in mr_slices])
    mru, mrv = 34, 24
    mr_v, mr_uv = [], []
    for iv in range(mrv + 1):
        v = iv / mrv
        pt_t, _ = mr_top_sp.eval_at(v)
        pt_b, _ = mr_bot_sp.eval_at(v)
        hw = max(0.002, pt_t.y)
        row_v, row_uv = [], []
        for iu in range(mru):
            u = iu / mru
            ang = u * math.pi * 2.0
            sa, ca = math.sin(ang), math.cos(ang)
            ly = math.copysign(1.0, sa) * (abs(sa) ** 0.82) * hw
            if ca <= 0.0:
                lz = pt_b.z * (abs(ca) ** 0.78)
            else:
                rim = abs(sa) ** 1.45
                lz = pt_t.z * rim + (pt_t.z - 0.028 * math.sin(v * math.pi)) * (1.0 - rim)
            row_v.append(jaw_q @ Vector((pt_t.x, ly, lz)))
            row_uv.append((u, 0.22 + v * 0.45))
        mr_v.append(row_v)
        mr_uv.append(row_uv)
    bm_ramus = _build_grid_bmesh(mr_v, mr_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    attach_mesh_obj(bm_ramus, "Terabird_MandibleRamus", mat=mats["face"], parent=jaw_bone)

    # 5b. Heavy Keratinous Lower Beak (nestling snugly INSIDE upper tomial overhang & hook!)
    # Jaw pivot is at head x = 0.06, z = -0.10 -> jaw local x = 0.90 corresponds to head x = 0.96 (right behind hook!)
    lb_slices = [
        (0.16,  0.032, -0.072, 0.003),  # Closed root inside ramus
        (0.24,  0.046, -0.094, 0.114),  # Deep sturdy mandibular base
        (0.42,  0.044, -0.088, 0.096),  # Heavy deep dentary mid-blade
        (0.62,  0.040, -0.074, 0.072),  # Slightly tapering strong anterior blade
        (0.78,  0.032, -0.048, 0.044),  # Gently upturned tip tucking beneath upper hook!
        (0.88,  0.022, -0.018, 0.020),  # Sharp lower beak point
        (0.92,  0.012, -0.006, 0.003),  # Closed tip
    ]
    lb_top_sp = CatmullRomSpline3D([(s[0], s[3], s[1]) for s in lb_slices])
    lb_bot_sp = CatmullRomSpline3D([(s[0], s[3], s[2]) for s in lb_slices])
    lbu, lbv = 38, 40
    lb_v, lb_uv = [], []
    for iv in range(lbv + 1):
        v = iv / lbv
        pt_t, _ = lb_top_sp.eval_at(v)
        pt_b, _ = lb_bot_sp.eval_at(v)
        hw = max(0.0015, pt_t.y)
        row_v, row_uv = [], []
        for iu in range(lbu):
            u = iu / lbu
            ang = u * math.pi * 2.0
            sa, ca = math.sin(ang), math.cos(ang)
            abs_s = abs(sa)
            ly = math.copysign(1.0, sa) * (abs_s ** 0.88) * hw
            if ca <= 0.0:
                lz = pt_b.z * (abs(ca) ** 0.80)
                # Subtle ventral mandibular keel
                if ca < -0.68 and abs_s < 0.34:
                    lz -= 0.012 * (1.0 - abs_s / 0.34) * (1.0 - v * 0.4)
            else:
                rim = abs_s ** 1.55
                lz = pt_t.z * rim + (pt_t.z - 0.028 * (1.0 - v * 0.5)) * (1.0 - rim)
            row_v.append(jaw_q @ Vector((pt_t.x, ly, lz)))
            # Map lower beak v=0..1 onto beak keratin gradient (weathered horn base -> dark obsidian tip!)
            row_uv.append((u, 0.14 + v * 0.82))
        lb_v.append(row_v)
        lb_uv.append(row_uv)
    bm_lbeak = _build_grid_bmesh(lb_v, lb_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    attach_mesh_obj(bm_lbeak, "Terabird_LowerBeak", mat=mats["beak"], parent=jaw_bone)

    # 5c. Fleshy Commissure / Gape Lip Fold (signature dark curving mouth corner in portrait!)
    for side, s_tag in ((1, "L"), (-1, "R")):
        _build_muscular_limb_segment(
            f"Terabird_CommissureFold_{s_tag}",
            jaw_q @ Vector((0.00, side * 0.132, 0.038)),
            jaw_q @ Vector((0.30, side * 0.118, 0.044)),
            lambda t, a: (0.018 * (0.65 + 0.35 * math.sin(t * math.pi)), 0.016, 0.0, 0.0),
            mats["face"],
            jaw_bone,
            prox_overlap=0.14, dist_overlap=0.14, radial_segs=10, height_segs=10,
        )

    # 5d. Interior Avian Oral Floor, Pointed Fleshy Tongue & Jaw-Adductor Membranes
    t_u, t_v = 18, 22
    t_rings_v, t_rings_uv = [], []
    for iv in range(t_v + 1):
        v = iv / t_v
        tx = 0.08 + v * 0.68
        arch_z = 0.008 + math.sin(v * math.pi * 0.88) * 0.026 - (max(0.0, v - 0.65) ** 1.4) * 0.018
        tip_r = ((1.0 - (v ** 2.4)) ** 0.45) if iv < t_v else 0.002
        base_c = 0.002 if iv == 0 else 1.0
        w = 0.056 * tip_r * base_c * (0.78 + 0.22 * math.sin(v * math.pi))
        h = 0.022 * tip_r * base_c * math.sin(min(1.0, v * 1.15) * math.pi * 0.88)
        row_v, row_uv = [], []
        for iu in range(t_u):
            u = iu / t_u
            ang = u * math.pi * 2.0
            sa, ca = math.sin(ang), math.cos(ang)
            sulcus = -0.008 * math.exp(-((sa / 0.26) ** 2)) * max(0.0, ca) * math.sin(v * math.pi)
            row_v.append(jaw_q @ Vector((tx, sa * w, arch_z + ca * h + sulcus)))
            row_uv.append((u, v))
        t_rings_v.append(row_v)
        t_rings_uv.append(row_uv)
    bm_tongue = _build_grid_bmesh(t_rings_v, t_rings_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    attach_mesh_obj(bm_tongue, "Terabird_Tongue", mat=mats["mucosa"], parent=jaw_bone)

    for side, s_tag in ((1, "L"), (-1, "R")):
        _build_muscular_limb_segment(
            f"Terabird_JawAdductor_{s_tag}",
            jaw_q @ Vector((0.06, side * 0.086, -0.010)),
            Vector((0.02, side * 0.092, 0.085)),
            lambda t, a: (0.022 * (0.85 + 0.25 * math.sin(t * math.pi)), 0.036 * (0.85 + 0.25 * math.sin(t * math.pi)), 0.0, 0.0),
            mats["mucosa"],
            jaw_bone,
            prox_overlap=0.18, dist_overlap=0.18, radial_segs=10, height_segs=8,
        )


# ------------------------------------------------------------------------------
# 4. REDUCED FEATHERED & CLAWED PHORUSRHACID WINGS (Bone_Arm0..1)
# ------------------------------------------------------------------------------

def _build_vestigial_wing(torso_bone, idx, side, mats):
    """
    Sculpts a sleek, authentic folded phorusrhacid wing (Bone_Arm0 Left +Y, Bone_Arm1 Right -Y):
      - Flat sculpted feathered humerus/forearm tucked neatly against the ribcage (dark dorsal UVs!).
      - Three cohesive overlapping tiers of broad 3D avian covert & remex feathers hugging the flank.
      - Sharp curved obsidian carpal/alular wing claw spur peeking from the anterior wing bend.
    """
    s_tag = "L" if side > 0 else "R"
    wing = create_bone_node(f"Bone_Arm{idx}", (0.26, side * 0.41, 0.14), parent=torso_bone)

    # 1. Sleek flat feathered wing-arm core tucked tightly along flank (mapped to dark dorsal plumage UVs!)
    arm_ctrl = [
        ( 0.04, -side * 0.10,  0.04, 0.068, 0.105),  # Shoulder buried cleanly into torso
        (-0.14,  side * 0.02, -0.06, 0.062, 0.095),  # Compact humerus
        (-0.26,  side * 0.04, -0.14, 0.054, 0.082),  # Folded elbow bend
        (-0.08,  side * 0.05, -0.14, 0.048, 0.072),  # Forearm radius/ulna
        ( 0.05,  side * 0.06, -0.09, 0.040, 0.056),  # Rigid carpal bend
        (-0.08,  side * 0.04, -0.16, 0.028, 0.038),  # Reduced carpometacarpus tip
    ]
    arm_sp = CatmullRomSpline3D(arm_ctrl)
    au, av = 20, 22
    a_v, a_uv = [], []
    prev_tan, lat_ax = None, None
    for iv in range(av + 1):
        v = iv / av
        cap = 1.0
        if v < 0.07:
            cap = max(0.04, math.sin((v / 0.07) * math.pi * 0.5))
        elif v > 0.93:
            cap = max(0.04, math.sin(((1.0 - v) / 0.07) * math.pi * 0.5))
        pt, vals = arm_sp.eval_at(v)
        tan = arm_sp.tangent_at(v)
        if prev_tan is None:
            init_lat = Vector((0.0, 1.0, 0.0))
            if abs(tan.dot(init_lat)) > 0.92:
                init_lat = Vector((0.0, 0.0, 1.0))
            lat_ax = (init_lat - tan * init_lat.dot(tan)).normalized()
        else:
            q = prev_tan.rotation_difference(tan)
            lat_ax = (q @ lat_ax)
            lat_ax = (lat_ax - tan * lat_ax.dot(tan)).normalized()
        up_ax = tan.cross(lat_ax).normalized()
        prev_tan = tan.copy()

        row_v, row_uv = [], []
        for iu in range(au):
            u = iu / au
            ang = u * math.pi * 2.0
            p = pt + lat_ax * (math.sin(ang) * vals[0] * cap) + up_ax * (math.cos(ang) * vals[1] * cap)
            row_v.append(p)
            # Strictly sample dark umber flank/dorsal plumage band (u in [0.02..0.28], NEVER pale throat!)
            u_dark = 0.04 + 0.22 * (0.5 + 0.5 * math.sin(ang))
            row_uv.append((u_dark, 0.28 + v * 0.26))
        a_v.append(row_v)
        a_uv.append(row_uv)
    bm_arm = _build_grid_bmesh_seamless(a_v, a_uv, close_u=True, cap_start=True, cap_end=True, wrap_uv_seam=False)
    attach_mesh_obj(bm_arm, f"Terabird_WingCore_{s_tag}", mat=mats["body"], parent=wing)

    # 2. Upper Scapular / Shoulder Coverts (7 densely overlapping broad feathers hugging wing bend!)
    for ci in range(7):
        frac = ci / 6.0
        lx = 0.06 - frac * 0.30
        lz = 0.01 - frac * 0.14
        ly = side * (0.068 + 0.018 * math.sin(frac * math.pi))
        _build_sculpted_feather_vane(
            f"Terabird_WingShoulderCovert_{s_tag}_{ci}",
            length=0.46 - frac * 0.06,
            max_width=0.145,
            thickness=0.013,
            direction=(-0.95, side * 0.04, -0.18 - frac * 0.05),
            up_hint=(0.0, side * 1.0, 0.30),
            curve_up=-0.10,
            camber=0.018,
            mat=mats["feathers"],
            parent=wing,
            local_pos=(lx, ly, lz),
            segs_v=10,
            segs_u=10,
        )

    # 3. Mid Tier: 8 Secondary Coverts cleanly shingling down the wing body
    for ci in range(8):
        frac = ci / 7.0
        lx = 0.04 - frac * 0.32
        lz = -0.05 - frac * 0.15
        ly = side * (0.058 + 0.016 * math.sin(frac * math.pi))
        _build_sculpted_feather_vane(
            f"Terabird_WingMidCovert_{s_tag}_{ci}",
            length=0.58 - frac * 0.08,
            max_width=0.148,
            thickness=0.013,
            direction=(-0.96, side * 0.03, -0.22 - frac * 0.04),
            up_hint=(0.0, side * 1.0, 0.22),
            curve_up=-0.11,
            camber=0.018,
            mat=mats["feathers"],
            parent=wing,
            local_pos=(lx, ly, lz),
            segs_v=11,
            segs_u=10,
        )

    # 4. Lower Tier: 9 Long Reduced Primary/Secondary Remiges fanning smoothly back along flank!
    for ri in range(9):
        frac = ri / 8.0
        lx = 0.02 - frac * 0.30
        lz = -0.11 - frac * 0.15
        ly = side * (0.042 + 0.014 * math.sin(frac * math.pi))
        _build_sculpted_feather_vane(
            f"Terabird_WingRemex_{s_tag}_{ri}",
            length=0.78 - frac * 0.16,
            max_width=0.145,
            thickness=0.014,
            direction=(-0.96, side * 0.02, -0.24 + frac * 0.05),
            up_hint=(0.0, side * 1.0, 0.18),
            curve_up=-0.12,
            camber=0.018,
            mat=mats["feathers"],
            parent=wing,
            local_pos=(lx, ly, lz),
            segs_v=12,
            segs_u=10,
        )

    # 5. Subtle Exposed Curved Obsidian Alular/Carpal Wing Claw Spur
    _build_conical_horn(
        f"Terabird_WingSpur_{s_tag}",
        length=0.105,
        base_r=0.018,
        direction=(0.76, side * 0.32, -0.44),
        curve_offset=(0.014, side * 0.008, -0.024),
        mat=mats["claw"],
        parent=wing,
        local_pos=(0.05, side * 0.082, -0.09),
        segs_u=10,
        segs_v=8,
        flute_amp=0.03,
    )


# ------------------------------------------------------------------------------
# 5. COMPACT AVIAN PYGOSTYLE RUMP & LAYERED RECTRIX TAIL FAN (Bone_Tail0..1)
# ------------------------------------------------------------------------------

def _build_avian_tail_fan(tail0_bone, tail1_bone, mats):
    """
    Sculpts a lush, strictly avian compact tail rudder (NO reptilian tail!):
      - Upper & under tail coverts rooted cleanly into the feathered pygostyle rump (Bone_Tail0).
      - 9 broad overlapping sculpted 3D rectrix feathers fanned gently backward & upward (~14 deg)
        on Bone_Tail1, giving rich silhouette volume from side, 3/4, and top views.
    """
    # Upper tail coverts (7 layered feathers arching smoothly off the rump)
    for ci, ang in enumerate((-0.42, -0.26, -0.12, 0.0, 0.12, 0.26, 0.42)):
        sa, ca = math.sin(ang), math.cos(ang)
        _build_sculpted_feather_vane(
            f"Terabird_TailUpperCovert_{ci}",
            length=0.52 - abs(ang) * 0.18,
            max_width=0.145,
            thickness=0.015,
            direction=(-0.94 * ca, sa * 0.56, 0.26 - abs(ang) * 0.06),
            up_hint=(0.0, 0.0, 1.0),
            curve_up=-0.08,
            camber=0.018,
            twist_tip=sa * 0.22,
            mat=mats["feathers"],
            parent=tail0_bone,
            local_pos=(-0.05, sa * 0.14, 0.095 - abs(ang) * 0.04),
            segs_v=10,
            segs_u=10,
        )

    # Under tail coverts (5 layered plumes adding full avian silhouette volume underneath!)
    for ci, ang in enumerate((-0.30, -0.14, 0.0, 0.14, 0.30)):
        sa, ca = math.sin(ang), math.cos(ang)
        _build_sculpted_feather_vane(
            f"Terabird_TailUnderCovert_{ci}",
            length=0.46 - abs(ang) * 0.14,
            max_width=0.135,
            thickness=0.014,
            direction=(-0.96 * ca, sa * 0.46, 0.04),
            up_hint=(0.0, 0.0, -1.0),
            curve_up=-0.05,
            camber=0.014,
            mat=mats["feathers"],
            parent=tail0_bone,
            local_pos=(-0.06, sa * 0.11, -0.070 + abs(ang) * 0.02),
            segs_v=9,
            segs_u=8,
        )

    # 9 Broad Layered Rectrix Tail Rudder Feathers (on Bone_Tail1)
    for ri, ang in enumerate((-0.46, -0.34, -0.22, -0.11, 0.0, 0.11, 0.22, 0.34, 0.46)):
        sa, ca = math.sin(ang), math.cos(ang)
        dist_center = abs(ang) / 0.46
        flen = 0.84 - dist_center * 0.15
        _build_sculpted_feather_vane(
            f"Terabird_TailRectrix_{ri}",
            length=flen,
            max_width=0.155,
            thickness=0.016,
            direction=(-0.94 * ca, sa * 0.54, 0.24 - dist_center * 0.05),
            up_hint=(0.0, 0.0, 1.0),
            curve_up=-0.10,
            camber=0.018,
            twist_tip=sa * 0.20,
            mat=mats["feathers"],
            parent=tail1_bone,
            local_pos=(0.05, sa * 0.13, 0.042 - dist_center * 0.036),
            segs_v=14,
            segs_u=10,
        )


# ------------------------------------------------------------------------------
# 6. CURSORIAL AVIAN HINDLIMBS: RAPTOR BREECHES, SCUTED TARSUS & KILLER TALONS
# ------------------------------------------------------------------------------

def _build_raptor_talon(
    name,
    length,
    base_rx,
    base_rz,
    yaw_rad,
    pitch_start,
    curve_down,
    mat,
    parent,
    local_pos,
    floor_z,
    segs_u=14,
    segs_v=14,
):
    """
    Sculpts a sleek, laterally compressed, razor-curved avian raptor talon with
    a sharp dorsal keel, concave flexor underside, and exact floor clamping so
    no talon tip ever pierces Z = 0.000!
    """
    dx, dy = math.cos(yaw_rad), math.sin(yaw_rad)
    fwd_xy = Vector((dx, dy, 0.0))
    lat_xy = Vector((-dy, dx, 0.0))
    origin = Vector(local_pos)

    pts = []
    for i in range(6):
        t = i / 5.0
        # Smooth eagle/cassowary sickle arc curving downward
        along = length * (t - 0.10 * (t ** 2.6))
        drop = pitch_start * length * t - curve_down * length * (t ** 2.1)
        p = origin + fwd_xy * along + Vector((0.0, 0.0, drop))
        # Clamp centerline above floor so outer radius never clips below Z = 0.000!
        r_here = base_rz * max(0.03, (1.0 - (t ** 1.18)))
        min_center_z = floor_z + r_here * 0.85 + 0.003
        if p.z < min_center_z:
            p.z = min_center_z
        pts.append((p.x, p.y, p.z))

    sp = CatmullRomSpline3D(pts)
    rings_v, rings_uv = [], []
    for iv in range(segs_v + 1):
        v = iv / segs_v
        c_pt, _ = sp.eval_at(v)
        tan = sp.tangent_at(v)
        up_ax = lat_xy.cross(tan)
        if up_ax.length < 1e-5:
            up_ax = Vector((0.0, 0.0, 1.0))
        else:
            up_ax.normalize()
        if up_ax.z < 0.0:
            up_ax = -up_ax

        taper = 0.002 if iv == segs_v else max(0.015, (1.0 - (v ** 1.18)))
        # Slight ungual sheath collar right at toe-tip join (v < 0.16)
        collar = 1.0 + 0.06 * math.sin(min(1.0, v / 0.16) * math.pi) if v < 0.16 else 1.0
        ry = base_rx * taper * collar
        rz = base_rz * taper * collar

        row_v, row_uv = [], []
        for iu in range(segs_u):
            u = iu / segs_u
            ang = u * math.pi * 2.0
            sa, ca = math.sin(ang), math.cos(ang)
            # Laterally compressed avian sickle cross-section with dorsal ridge & grooved underside
            dorsal_k = 1.0 + 0.18 * (max(0.0, ca) ** 3)
            ventral_c = 1.0 - 0.14 * (max(0.0, -ca) ** 2)
            p = c_pt + lat_xy * (sa * ry) + up_ax * (ca * rz * dorsal_k * ventral_c)
            if p.z < floor_z:
                p.z = floor_z
            row_v.append(p - origin)
            row_uv.append((u, v))
        rings_v.append(row_v)
        rings_uv.append(row_uv)

    bm = _build_grid_bmesh(rings_v, rings_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    return attach_mesh_obj(bm, name, mat=mat, parent=parent, local_pos=local_pos, subdiv=0)

def _build_cursorial_hindlimb(hips_bone, idx, side, local_ground_z, mats):
    """
    Sculpts a hyper-realistic cursorial avian hindlimb (Phorusrhacos / Cassowary /
    Seriema / Secretary Bird osteology & myology), grounded dead-flush at Z = 0.000:
      1. Broad muscular feathered thigh & teardrop tibiotarsus ("drumstick") merged
         organically into the pelvic flank, tapering cleanly to a taut distal tendon
         collar with two tight, downward-hugging rings of short overlapping tibial cuff
         feathers (zero spiky skirt!).
      2. ONE continuous sculpted bony-and-tendon lower leg:
           - Crisp exposed intertarsal hock joint (medial/lateral bony condyles,
             posterior hypotarsus heel boss, taut Achilles flexor tendon cord).
           - Lean fluted tarsometatarsus with lateral longitudinal tendon sulci,
             arched weathered anterior scutellate shields, and posterior tendon track.
           - Flared tri-lobed distal trochlea bridge sweeping continuously down into
             the roots of Digits II, III, IV (zero separate cylinder-on-sausage seam!).
      3. Sculpted granular plantar sole & segmented phalangeal pulvini pads (Mat_Plantar)
         resting flush on Z = 0.000, distinct dorsal joint knuckles, overlapping scaled
         ungual cuticle sheaths, matte-satin curved obsidian raptor talons (with huge
         poised inner Digit II killer sickle claw), and an anatomically grafted
         posteromedial hallux (Digit I) with basal metatarsal pad.
    """
    s_tag = "L" if side > 0 else "R"
    # Naturally nested hip socket (narrow-track cursorial stance under center of gravity!)
    leg = create_bone_node(f"Bone_Leg{idx}", (-0.10, side * 0.30, -0.04), parent=hips_bone)

    # ------------------------------------------------------------------
    # 1. BROAD FEATHERED THIGH & MUSCULAR TEARDROP TIBIOTARSUS DRUMSTICK
    # ------------------------------------------------------------------
    thigh_ctrl = [
        (-0.04, -side * 0.18,  0.22, 0.255, 0.350),  # Broad hip/femur deeply merged into pelvic flank!
        ( 0.07, -side * 0.08, -0.06, 0.236, 0.312),  # Powerful iliotibialis / femoral muscle belly
        ( 0.19, -side * 0.01, -0.34, 0.196, 0.248),  # True forward-angled knee tucked under flank plumage
        ( 0.02, -side * 0.01, -0.66, 0.152, 0.188),  # Bulging teardrop gastrocnemius drumstick calf!
        (-0.13, -side * 0.02, -0.92, 0.104, 0.118),  # Taut muscular taper into distal tibiotarsus tendon
        (-0.21, -side * 0.02, -1.07, 0.078, 0.088),  # Sleek distal tibial feather margin above bare hock
        (-0.22, -side * 0.02, -1.12, 0.004, 0.004),  # Closed internal cap tucked inside hock socket
    ]
    th_sp = CatmullRomSpline3D(thigh_ctrl)
    tu, tv = 36, 38
    t_v, t_uv = [], []
    prev_tan, lat_ax = None, None
    for iv in range(tv + 1):
        v = iv / tv
        cap = max(0.02, math.sin((v / 0.06) * math.pi * 0.5)) if v < 0.06 else 1.0
        pt, vals = th_sp.eval_at(v)
        tan = th_sp.tangent_at(v)
        if prev_tan is None:
            init_lat = Vector((0.0, 1.0, 0.0))
            lat_ax = (init_lat - tan * init_lat.dot(tan)).normalized()
        else:
            q = prev_tan.rotation_difference(tan)
            lat_ax = (q @ lat_ax)
            lat_ax = (lat_ax - tan * lat_ax.dot(tan)).normalized()
        up_ax = tan.cross(lat_ax).normalized()
        prev_tan = tan.copy()

        # Anatomical muscle contours along drumstick:
        # Anterior tibialis crest (mid-lower front) + bulging posterior gastrocnemius calf!
        calf_env = math.exp(-(((v - 0.56) / 0.18) ** 2))
        quad_env = math.exp(-(((v - 0.34) / 0.16) ** 2))
        row_v, row_uv = [], []
        for iu in range(tu):
            u = iu / tu
            ang = u * math.pi * 2.0
            sa, ca = math.sin(ang), math.cos(ang)  # ca=+1 anterior (+X), ca=-1 posterior (-X)
            r_lat = vals[0] * cap
            r_sag = vals[1] * cap
            # Bulging posterior gastrocnemius calf & anterior quadriceps contour
            if ca < -0.15:
                r_sag *= (1.0 + 0.14 * calf_env * ((-ca - 0.15) / 0.85))
            if ca > 0.20:
                r_sag *= (1.0 + 0.09 * quad_env * ((ca - 0.20) / 0.80))
            # Slightly flatter inner (medial) thigh hugging body cleanly
            if sa * side < -0.25 and v < 0.45:
                r_lat *= (1.0 - 0.14 * (1.0 - v / 0.45) * abs(sa))
            p = pt + lat_ax * (sa * r_lat) + up_ax * (ca * r_sag)
            row_v.append(p)
            # Continuous seamless dark-umber flank UVs (0.02..0.27 -> exact torso feather scale, zero seam!)
            t_wave = 1.0 - abs(2.0 * u - 1.0)
            row_uv.append((0.02 + 0.25 * t_wave, 0.72 - v * 0.52))
        t_v.append(row_v)
        t_uv.append(row_uv)
    bm_thigh = _build_grid_bmesh_seamless(t_v, t_uv, close_u=True, cap_start=True, cap_end=True, wrap_uv_seam=False)
    attach_mesh_obj(bm_thigh, f"Terabird_ThighDrumstick_{s_tag}", mat=mats["body"], parent=leg)

    # Two tight, sleekly downward-hugging rings of short tibial cuff feathers (natural eagle/secretary breeches!)
    for tier, (z_off, x_off, r_ring, n_f, flen, fw) in enumerate((
        (-0.98, -0.175, 0.080, 10, 0.150, 0.070),
        (-1.05, -0.205, 0.070, 10, 0.122, 0.062),
    )):
        for fi in range(n_f):
            ang = ((fi + tier * 0.5) / n_f) * math.pi * 2.0
            ca, sa = math.cos(ang), math.sin(ang)
            _build_sculpted_feather_vane(
                f"Terabird_TibialCuff_{s_tag}_{tier}_{fi}",
                length=flen,
                max_width=fw,
                thickness=0.006,
                # Hug closely downward along the sloping distal tibiotarsus (NEVER flaring out like spikes!)
                direction=(ca * 0.03 - 0.08, sa * 0.03, -0.99),
                up_hint=(ca, sa, 0.0),
                curve_up=-0.04,
                camber=0.009,
                mat=mats["feathers"],
                parent=leg,
                local_pos=(x_off + ca * (r_ring * 1.06), -side * 0.02 + sa * (r_ring * 0.92), z_off),
                segs_v=7,
                segs_u=8,
            )

    # ------------------------------------------------------------------
    # 2. CONTINUOUS BONY HOCK -> FLUTED TARSOMETATARSUS -> FLARED TROCHLEA BRIDGE
    #    (ONE organic bone-and-tendon mesh — ZERO cylinder-on-sausage seam!)
    # ------------------------------------------------------------------
    ankle_y = -side * 0.03  # Subtle cursorial convergence under body center of mass
    tarsus_ctrl = [
        (-0.18, ankle_y, -0.96, 0.004, 0.004),  # 0: Internal proximal cap tucked inside feathered cuff
        (-0.19, ankle_y, -1.04, 0.070, 0.078),  # 1: Bare distal tibiotarsus above hock condyles
        (-0.21, ankle_y, -1.13, 0.078, 0.088),  # 2: Crisp bony intertarsal hock joint (condyles + heel!)
        (-0.17, ankle_y, -1.29, 0.058, 0.074),  # 3: Proximal hypotarsus taper into tarsometatarsus
        (-0.11, ankle_y, -1.52, 0.049, 0.067),  # 4: Lean sinewy upper mid-shaft (subtle natural bow!)
        (-0.04, ankle_y, -1.78, 0.048, 0.065),  # 5: Leanest lower-mid shank with taut flexor tendon
        ( 0.01, ankle_y, -1.96, 0.064, 0.072),  # 6: Distal supratrochlear flare above ankle knuckles
        ( 0.06, ankle_y, -2.07, 0.094, 0.078),  # 7: Broad tri-lobed metatarsal trochlea bridge!
        ( 0.11, ankle_y, local_ground_z + 0.072, 0.108, 0.064),  # 8: Sloping anterior foot arch into toe roots!
        ( 0.15, ankle_y, local_ground_z + 0.048, 0.072, 0.040),  # 9: Merged cleanly inside central toe roots
        ( 0.16, ankle_y, local_ground_z + 0.040, 0.004, 0.004),  # 10: Closed anterior cap inside foot core
    ]
    ts_sp = CatmullRomSpline3D(tarsus_ctrl)
    su, sv = 36, 48
    s_v, s_uv = [], []
    for iv in range(sv + 1):
        v = iv / sv
        pt, vals = ts_sp.eval_at(v)
        tan = ts_sp.tangent_at(v)
        lat_ax = Vector((0.0, 1.0, 0.0))
        fwd_ax = lat_ax.cross(tan)
        if fwd_ax.length < 1e-5:
            fwd_ax = Vector((1.0, 0.0, 0.0))
        else:
            fwd_ax.normalize()
        if fwd_ax.x < 0.0:
            fwd_ax = -fwd_ax
        lat_ax = tan.cross(fwd_ax).normalized()

        # Key osteological & tendon landmarks along the lower leg:
        hock_env   = math.exp(-(((v - 0.21) / 0.070) ** 2))  # Intertarsal hock bony condyles & hypotarsus
        shaft_env  = _sstep(0.24, 0.36, v) * (1.0 - _sstep(0.68, 0.80, v))  # Mid-shaft tendon flutes
        troch_env  = math.exp(-(((v - 0.78) / 0.090) ** 2))  # Tri-lobed distal trochlea knuckle flare
        heel_env   = math.exp(-(((v - 0.74) / 0.085) ** 2))  # Rear ankle tendon & plantar heel sweep

        row_v, row_uv = [], []
        for iu in range(su):
            u = iu / su
            ang = u * math.pi * 2.0
            ca, sa = math.cos(ang), math.sin(ang)  # ca=+1 anterior (+X), ca=-1 posterior (-X)
            abs_s = abs(sa)
            r_lat = vals[0]
            r_fwd = vals[1]

            # 1. Bony medial & lateral malleoli / condyles widening the hock joint!
            if abs_s > 0.45 and -0.45 < ca < 0.45:
                condyle = math.sin(((abs_s - 0.45) / 0.55) * math.pi * 0.5)
                r_lat *= (1.0 + 0.18 * hock_env * condyle)
            # Crisp taut bony hypotarsus (heel prominence) at back of hock (athletic, non-bulbous!)
            if ca < -0.35:
                heel_ridge = ((-ca - 0.35) / 0.65) ** 1.35
                r_fwd *= (1.0 + 0.18 * hock_env * heel_ridge)

            # 2. Prominent taut posterior digital flexor / Achilles tendon cord down back of shin!
            if ca < -0.58 and abs_s < 0.52:
                tendon_arch = (1.0 - abs_s / 0.52) ** 1.4
                r_fwd *= (1.0 + (0.18 * shaft_env + 0.14 * hock_env + 0.12 * heel_env) * tendon_arch)

            # 3. Concave lateral & medial longitudinal tendon sulci (carves authentic avian shin silhouette!)
            if abs_s > 0.65 and -0.45 < ca < 0.20:
                groove_arch = math.sin(((ca + 0.45) / 0.65) * math.pi)
                r_lat *= (1.0 - 0.18 * shaft_env * groove_arch * abs_s)

            # 4. Gently flattened armored anterior tibial crest (where arched scute shields sit!)
            if ca > 0.40:
                r_fwd *= (1.0 - 0.07 * shaft_env * ((ca - 0.40) / 0.60))

            # 5. Tri-lobed distal trochlea bony knuckle ridges (for Digits II, III, IV!)
            if troch_env > 0.02 and ca > -0.25:
                # 3 subtle lobes: central Digit III (sa~0) + medial/lateral Digits II & IV (|sa|~0.72)
                lobe_c = math.exp(-((sa / 0.32) ** 2)) * 0.14
                lobe_s = math.exp(-(((abs_s - 0.74) / 0.24) ** 2)) * 0.16
                r_fwd *= (1.0 + troch_env * (lobe_c + lobe_s) * max(0.0, ca + 0.25))
                r_lat *= (1.0 + troch_env * lobe_s * 0.85)

            p = pt + fwd_ax * (ca * r_fwd) + lat_ax * (sa * r_lat)
            if p.z < local_ground_z + 0.012:
                p.z = local_ground_z + 0.012
            row_v.append(p)
            # Map v cleanly [0.98 at hock -> 0.02 at ankle] so joint reticulate scales align right at hock & ankle!
            row_uv.append((u, max(0.01, min(0.99, 1.0 - v * 0.96))))
        s_v.append(row_v)
        s_uv.append(row_uv)
    bm_tarsus = _build_grid_bmesh(s_v, s_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
    attach_mesh_obj(bm_tarsus, f"Terabird_Tarsometatarsus_{s_tag}", mat=mats["tarsus"], parent=leg)

    # Visible taut Achilles tendon cord descending from lower gastrocnemius across rear hock into shin!
    _build_muscular_limb_segment(
        f"Terabird_AchillesTendon_{s_tag}",
        (-0.17, ankle_y, -0.88),
        (-0.232, ankle_y, -1.14),
        lambda t, a: (0.022 * (1.0 - 0.18 * t), 0.024 * (1.0 - 0.15 * t), 0.0, 0.0),
        mats["tarsus"],
        leg,
        prox_overlap=0.18, dist_overlap=0.22, radial_segs=12, height_segs=10,
        v_uv_range=(0.82, 0.96),
    )

    # ------------------------------------------------------------------
    # 3. GRANULAR CENTRAL METATARSAL PLANTAR CUSHION PAD (FLUSH AT Z = 0.000!)
    # ------------------------------------------------------------------
    heel_z = local_ground_z + 0.032
    _build_muscular_limb_segment(
        f"Terabird_CentralPlantarPad_{s_tag}",
        (0.03, ankle_y, heel_z),
        (0.16, ankle_y, heel_z),
        lambda t, ang: (
            0.084 * (0.76 + 0.26 * math.sin(t * math.pi)),
            0.032 * (0.85 if math.cos(ang) < 0 else 1.08),
            0.0,
            0.0,
        ),
        mats["plantar"],
        leg,
        prox_overlap=0.14, dist_overlap=0.14, radial_segs=18, height_segs=12,
    )

    # ------------------------------------------------------------------
    # 4. SEGMENTED PHALANGEAL TOES, BULGING PLANTAR PULVINI PADS,
    #    SCALED UNGUAL CUTICLE SHEATHS & MATTE-SATIN RAPTOR TALONS!
    # ------------------------------------------------------------------
    # Subtle natural cursorial toe-out angle (~4.5 deg outward)
    foot_yaw_bias = side * 0.08
    toe_specs = [
        # (tag, rel_yaw, root_x, root_y, toe_len, base_r, n_pads, claw_len, claw_rx, claw_rz, pitch_s, curve_d, is_killer)
        ("InnerD2",  -side * 0.44, 0.09, -side * 0.068, 0.31, 0.042, 2, 0.260, 0.020, 0.036,  0.16, 0.50, True),
        ("CenterD3",  0.00,        0.12,  0.000,        0.44, 0.048, 3, 0.215, 0.021, 0.033, -0.03, 0.23, False),
        ("OuterD4",   side * 0.46, 0.09,  side * 0.068, 0.35, 0.040, 3, 0.180, 0.018, 0.028, -0.03, 0.23, False),
    ]
    for tag, rel_yaw, rx0, ry0, toe_len, base_r, n_pads, claw_len, claw_rx, claw_rz, pitch_s, curve_d, is_killer in toe_specs:
        yaw = rel_yaw + foot_yaw_bias
        dx, dy = math.cos(yaw), math.sin(yaw)

        # Toe originates directly from the flared metatarsal trochlea bridge!
        t_root = Vector((rx0, ankle_y + ry0, local_ground_z + 0.072))
        if is_killer:
            # Authentic Rionegrina / Seriema / Cassowary hyperextended inner Digit II:
            # High arched proximal knuckle -> flexed mid phalanx -> poised killer sickle talon!
            p1 = Vector((t_root.x + dx * (toe_len * 0.36), t_root.y + dy * (toe_len * 0.36), local_ground_z + 0.102))
            p2 = Vector((t_root.x + dx * (toe_len * 0.72), t_root.y + dy * (toe_len * 0.72), local_ground_z + 0.114))
            t_end = Vector((t_root.x + dx * toe_len, t_root.y + dy * toe_len, local_ground_z + 0.094))
        else:
            # Grounded arched cursorial weight-bearing toe with subtle phalangeal step-down!
            p1 = Vector((t_root.x + dx * (toe_len * 0.34), t_root.y + dy * (toe_len * 0.34), local_ground_z + 0.046))
            p2 = Vector((t_root.x + dx * (toe_len * 0.70), t_root.y + dy * (toe_len * 0.70), local_ground_z + 0.038))
            t_end = Vector((t_root.x + dx * toe_len, t_root.y + dy * toe_len, local_ground_z + 0.034))

        # Sculpt segmented dorsal-scutellate toe shaft with crisp bony phalangeal knuckles & ungual cuticle sheath!
        toe_sp = CatmullRomSpline3D([
            (t_root.x - dx * 0.06, t_root.y - dy * 0.06, t_root.z + 0.018, base_r * 0.96, base_r * 0.92),  # Deep root inside trochlea
            (t_root.x, t_root.y, t_root.z, base_r * 1.12, base_r * 1.06),                                   # Proximal trochlear knuckle!
            (p1.x, p1.y, p1.z, base_r * 0.92, base_r * 0.90),                                               # Phalanx 1
            (p2.x, p2.y, p2.z, base_r * 0.78, base_r * 0.78),                                               # Phalanx 2
            (t_end.x, t_end.y, t_end.z, base_r * (0.70 if is_killer else 0.64), base_r * (0.80 if is_killer else 0.70)),  # Overlapping ungual cuticle collar!
            (t_end.x + dx * 0.028, t_end.y + dy * 0.028, t_end.z - 0.002, 0.004, 0.004),                    # Tucked cleanly inside talon root
        ])
        du, dv = 22, 24
        d_v, d_uv = [], []
        for iv in range(dv + 1):
            v = iv / dv
            pt, vals = toe_sp.eval_at(v)
            tan = toe_sp.tangent_at(v)
            up_ax = Vector((0.0, 0.0, 1.0))
            lat_ax = tan.cross(up_ax).normalized()
            up_ax = lat_ax.cross(tan).normalized()

            # Distinct dorsal bony phalangeal knuckle bulges (at each interphalangeal joint!)
            knuckle_phase = math.sin(v * math.pi * (n_pads + 1.0))
            dorsal_knuckle = max(0.0, knuckle_phase) * 0.14 * math.sin(v * math.pi)
            # Slight pinched waist between joints for authentic skeletal avian toe read!
            waist_pinch = 1.0 - 0.07 * max(0.0, -knuckle_phase) * math.sin(v * math.pi)
            # Overlapping dorsal keratinous cuticle hood right at the distal tip (v ~ 0.86..0.95)!
            cuticle_hood = math.exp(-(((v - 0.88) / 0.07) ** 2)) * 0.12

            row_v, row_uv = [], []
            for iu in range(du):
                u = iu / du
                ang = u * math.pi * 2.0
                ca, sa = math.cos(ang), math.sin(ang)  # ca=+1 dorsal top, ca=-1 plantar underside
                r_l = vals[0] * waist_pinch
                r_z = vals[1] * waist_pinch
                if ca > 0.15:
                    r_z *= (1.0 + (dorsal_knuckle + cuticle_hood) * ((ca - 0.15) / 0.85))
                elif ca < 0.0 and not is_killer:
                    r_z *= 0.82
                p = pt + lat_ax * (sa * r_l) + up_ax * (ca * r_z)
                if p.z < local_ground_z + 0.004:
                    p.z = local_ground_z + 0.004
                row_v.append(p)
                # Map dorsal top (u=0/1) cleanly onto arched scutes in mid-texture band [0.22..0.78]!
                row_uv.append((u, 0.78 - v * 0.56))
            d_v.append(row_v)
            d_uv.append(row_uv)
        bm_toe = _build_grid_bmesh(d_v, d_uv, close_u=True, cap_start=True, cap_end=True, u_wrap_axis=0)
        attach_mesh_obj(bm_toe, f"Terabird_Toe_{s_tag}_{tag}", mat=mats["tarsus"], parent=leg)

        # Sculpt distinct bulging granular plantar toe pads (pulvini) merged seamlessly under each phalanx!
        for pi in range(n_pads):
            frac = (pi + 0.56) / (n_pads + 0.36)
            pad_pt, pad_vals = toe_sp.eval_at(0.18 + frac * 0.66)
            pad_r_lat = pad_vals[0] * 0.94
            pad_r_len = (toe_len / n_pads) * 0.44
            pad_r_z = pad_vals[1] * 0.60
            pad_z = (pad_pt.z - pad_vals[1] * 0.38) if is_killer else (local_ground_z + pad_r_z * 0.92)
            bm_pad = bmesh.new()
            uv_p = bm_pad.loops.layers.uv.new("UVMap")
            bmesh.ops.create_uvsphere(bm_pad, u_segments=14, v_segments=10, radius=1.0)
            for vert in bm_pad.verts:
                vx, vy, vz = vert.co.x * pad_r_len, vert.co.y * pad_r_lat, vert.co.z * pad_r_z
                if not is_killer and vz < -pad_r_z * 0.68:
                    vz = -pad_r_z * 0.68
                wx = pad_pt.x + vx * dx - vy * dy
                wy = pad_pt.y + vx * dy + vy * dx
                wz = max(local_ground_z, pad_z + vz)
                vert.co = Vector((wx, wy, wz))
            for f in bm_pad.faces:
                for loop in f.loops:
                    co = loop.vert.co
                    loop[uv_p].uv = ((co.x * 4.5) % 1.0, (co.y * 4.5) % 1.0)
            bmesh.ops.recalc_face_normals(bm_pad, faces=bm_pad.faces)
            attach_mesh_obj(bm_pad, f"Terabird_ToePad_{s_tag}_{tag}_{pi}", mat=mats["plantar"], parent=leg)

        # Sleek laterally compressed matte-satin obsidian talon emerging cleanly FROM INSIDE ungual sheath!
        talon_rz = min(claw_rz * 0.92, base_r * 0.74) if is_killer else claw_rz * 0.94
        talon_inset = 0.026 if is_killer else 0.032
        talon_z_off = 0.000 if is_killer else -0.004
        _build_raptor_talon(
            f"Terabird_Talon_{s_tag}_{tag}",
            length=claw_len,
            base_rx=claw_rx * 0.94,
            base_rz=talon_rz,
            yaw_rad=yaw,
            pitch_start=pitch_s,
            curve_down=curve_d,
            mat=mats["claw"],
            parent=leg,
            # Recessed cleanly inside distal toe ungual cuticle collar so sheath wraps flush over talon root!
            local_pos=t_end + Vector((-dx * talon_inset, -dy * talon_inset, talon_z_off)),
            floor_z=local_ground_z + (0.018 if is_killer else 0.000),
        )

    # ------------------------------------------------------------------
    # 5. ANATOMICAL POSTEROMEDIAL HALLUX (DIGIT I) WITH BASAL METATARSAL BULB
    # ------------------------------------------------------------------
    # Grafted organically onto the inner-rear (posteromedial) ankle instead of a toothpick peg!
    h_yaw = math.pi - side * 0.36 + foot_yaw_bias
    hdx, hdy = math.cos(h_yaw), math.sin(h_yaw)
    h_bulb = Vector((0.02, ankle_y - side * 0.036, local_ground_z + 0.175))
    h_mid  = Vector((h_bulb.x + hdx * 0.065, h_bulb.y + hdy * 0.065, local_ground_z + 0.152))
    h_tip  = Vector((h_bulb.x + hdx * 0.125, h_bulb.y + hdy * 0.125, local_ground_z + 0.128))

    h_sp = CatmullRomSpline3D([
        (h_bulb.x - hdx * 0.04, h_bulb.y - hdy * 0.04, h_bulb.z + 0.025, 0.042, 0.046),  # Swollen basal metatarsal I pad merged into shin!
        (h_bulb.x, h_bulb.y, h_bulb.z, 0.038, 0.040),
        (h_mid.x, h_mid.y, h_mid.z, 0.030, 0.032),
        (h_tip.x, h_tip.y, h_tip.z, 0.022, 0.024),
        (h_tip.x + hdx * 0.015, h_tip.y + hdy * 0.015, h_tip.z - 0.004, 0.003, 0.003),
    ])
    hu, hv = 16, 14
    h_v, h_uv = [], []
    for iv in range(hv + 1):
        v = iv / hv
        pt, vals = h_sp.eval_at(v)
        tan = h_sp.tangent_at(v)
        up_ax = Vector((0.0, 0.0, 1.0))
        lat_ax = tan.cross(up_ax).normalized()
        up_ax = lat_ax.cross(tan).normalized()
        row_v, row_uv = [], []
        for iu in range(hu):
            u = iu / hu
            ang = u * math.pi * 2.0
            row_v.append(pt + lat_ax * (math.sin(ang) * vals[0]) + up_ax * (math.cos(ang) * vals[1]))
            row_uv.append((0.35 + 0.30 * u, 0.18 + v * 0.32))  # Reticulate joint scale texture!
        h_v.append(row_v)
        h_uv.append(row_uv)
    bm_hallux = _build_grid_bmesh_seamless(h_v, h_uv, close_u=True, cap_start=True, cap_end=True, wrap_uv_seam=False)
    attach_mesh_obj(bm_hallux, f"Terabird_Hallux_{s_tag}", mat=mats["tarsus"], parent=leg)

    _build_raptor_talon(
        f"Terabird_HalluxClaw_{s_tag}",
        length=0.115,
        base_rx=0.013,
        base_rz=0.021,
        yaw_rad=h_yaw,
        pitch_start=-0.12,
        curve_down=0.46,
        mat=mats["claw"],
        parent=leg,
        local_pos=h_tip + Vector((-hdx * 0.018, -hdy * 0.018, 0.0)),
        floor_z=local_ground_z + 0.022,
        segs_u=10,
        segs_v=10,
    )


# ------------------------------------------------------------------------------
# 7. CHEST / THROAT HACKLE PLUMAGE ACCENTS
# ------------------------------------------------------------------------------

def _add_chest_hackle_plumes(torso_bone, neck_bone, mats):
    """Adds subtle 3D sculpted contour hackle tufts at the lower throat/pectoral curve."""
    chest_tufts = [
        ((0.52,  0.00, 0.10), (0.36,  0.00, -0.92), 0.24, 0.085),
        ((0.48,  0.14, 0.06), (0.28,  0.24, -0.92), 0.23, 0.082),
        ((0.48, -0.14, 0.06), (0.28, -0.24, -0.92), 0.23, 0.082),
        ((0.40,  0.22, -0.04), (0.14,  0.28, -0.94), 0.22, 0.078),
        ((0.40, -0.22, -0.04), (0.14, -0.28, -0.94), 0.22, 0.078),
    ]
    for idx, (pos, dir_v, flen, fw) in enumerate(chest_tufts):
        _build_sculpted_feather_vane(
            f"Terabird_ChestHackle_{idx}",
            length=flen,
            max_width=fw,
            thickness=0.010,
            direction=dir_v,
            up_hint=(1.0, 0.0, 0.0),
            curve_up=-0.06,
            camber=0.012,
            mat=mats["body"],
            parent=torso_bone,
            local_pos=pos,
            segs_v=8,
            segs_u=8,
        )

    # Dorsal shoulder-nape transition feathers on Bone_Neck
    neck_tufts = [
        ((-0.08,  0.00, 0.16), (-0.72,  0.00, -0.68), 0.30, 0.095),
        ((-0.06,  0.12, 0.14), (-0.68,  0.26, -0.68), 0.28, 0.088),
        ((-0.06, -0.12, 0.14), (-0.68, -0.26, -0.68), 0.28, 0.088),
    ]
    for idx, (pos, dir_v, flen, fw) in enumerate(neck_tufts):
        _build_sculpted_feather_vane(
            f"Terabird_ShoulderHackle_{idx}",
            length=flen,
            max_width=fw,
            thickness=0.011,
            direction=dir_v,
            up_hint=(0.0, 0.0, 1.0),
            curve_up=-0.06,
            camber=0.012,
            mat=mats["feathers"],
            parent=neck_bone,
            local_pos=pos,
            segs_v=8,
            segs_u=8,
        )


# ------------------------------------------------------------------------------
# 8. MASTER BUILDER & STUDIO VERIFICATION RENDERER
# ------------------------------------------------------------------------------

def build_terabird_high_definition():
    clear_scene()

    # Materials carefully aligned with model-loader.js skin tinting rules:
    # - Mat_BodyPrimary* -> tinted by skin.primary on alternate skin (Ashland Harpy)
    # - Mat_Secondary*   -> tinted by skin.secondary on alternate skin
    # - Mat_Accent*      -> tinted by skin.accent on alternate skin
    mats = {
        "body": make_pbr_normal_mat(
            "Mat_BodyPrimary",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.78,
            metallic=0.01,
            albedo_path=_tex("terabird_albedo.png"),
            normal_path=_tex("terabird_normal.png"),
            normal_strength=0.62,
        ),
        "face": make_pbr_normal_mat(
            "Mat_BodyPrimary_Face",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.72,
            metallic=0.01,
            albedo_path=_tex("terabird_face_albedo.png"),
            normal_path=_tex("terabird_face_normal.png"),
            normal_strength=0.58,
        ),
        "feathers": make_pbr_normal_mat(
            "Mat_BodyPrimary_Feathers",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.74,
            metallic=0.02,
            albedo_path=_tex("terabird_feather_albedo.png"),
            normal_path=_tex("terabird_feather_normal.png"),
            normal_strength=0.66,
        ),
        "beak": make_pbr_normal_mat(
            "Mat_Accent_Beak",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.34,
            metallic=0.04,
            albedo_path=_tex("terabird_beak_albedo.png"),
            normal_path=_tex("terabird_beak_normal.png"),
            normal_strength=0.54,
        ),
        "tarsus": make_pbr_normal_mat(
            "Mat_Tarsus",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.72,
            metallic=0.01,
            albedo_path=_tex("terabird_tarsus_albedo.png"),
            normal_path=_tex("terabird_tarsus_normal.png"),
            normal_strength=0.76,
        ),
        "plantar": make_pbr_normal_mat(
            "Mat_Plantar",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.86,
            metallic=0.01,
            albedo_path=_tex("terabird_plantar_albedo.png"),
            normal_path=_tex("terabird_plantar_normal.png"),
            normal_strength=0.78,
        ),
        "claw": make_pbr_normal_mat(
            "Mat_Claw",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.40,
            metallic=0.03,
            albedo_path=_tex("terabird_claw_albedo.png"),
            normal_path=_tex("terabird_claw_normal.png"),
            normal_strength=0.52,
        ),
        "mucosa": make_pbr_normal_mat(
            "Mat_OralMucosa",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.22,
            metallic=0.02,
            albedo_path=_tex("terabird_mucosa_albedo.png"),
            normal_path=_tex("terabird_mucosa_normal.png"),
            normal_strength=0.30,
        ),
        "iris": make_pbr_material(
            "Mat_Eye",
            base_color=(1.0, 0.92, 0.72, 1.0),
            roughness=0.06,
            emissive=(0.82, 0.48, 0.06, 1.0),
            emissive_strength=0.28,
            albedo_path=_tex("terabird_iris_albedo.png"),
        ),
        "pupil": make_pbr_material(
            "Mat_Pupil",
            base_color=(0.012, 0.012, 0.014, 1.0),
            roughness=0.05,
        ),
        "catchlight": make_pbr_material(
            "Mat_Catchlight",
            base_color=(1.0, 1.0, 1.0, 1.0),
            roughness=0.02,
            emissive=(1.0, 1.0, 1.0, 1.0),
            emissive_strength=0.92,
        ),
    }

    # Exact Canonical Terror Bird Rig (Bone_Hips at Z = 2.25 matching terror-bird.js!)
    root  = create_bone_node("Bone_Root",        (0.00, 0.0, 0.00))
    hips  = create_bone_node("Bone_Hips",        (0.00, 0.0, 2.25), parent=root)
    torso = create_bone_node("Bone_Torso",       (0.00, 0.0, 0.00), parent=hips)

    # Articulated 3-segment S-curved avian cervical column (authentic coiled raptor S-poise!)
    neck      = create_bone_node("Bone_Neck",        (0.54, 0.0, 0.30), parent=torso)       # World (0.54, 0, 2.55)
    neck_seg0 = create_bone_node("Special_NeckSeg0", (0.12, 0.0, 0.34), parent=neck)        # World (0.66, 0, 2.89)
    neck_seg1 = create_bone_node("Special_NeckSeg1", (-0.02, 0.0, 0.34), parent=neck_seg0)  # World (0.64, 0, 3.23)
    head      = create_bone_node("Bone_Head",        (0.28, 0.0, 0.28), parent=neck_seg1)   # World (0.92, 0, 3.51)
    jaw       = create_bone_node("Bone_Jaw",         (0.06, 0.0, -0.10), parent=head)       # World (0.98, 0, 3.41)

    # Compact avian pygostyle rump + articulated rudder rectrix tail fan
    tail0 = create_bone_node("Bone_Tail0", (-0.80, 0.0, -0.08), parent=torso)   # World (-0.80, 0, 2.17)
    tail1 = create_bone_node("Bone_Tail1", (-0.24, 0.0, -0.02), parent=tail0)   # World (-1.04, 0, 2.15)

    # Unified Master Spine Spline (Pygostyle -> Barrel Torso & Breast Keel -> Coiled S-Curved Avian Neck -> Occiput)
    spine_ctrl = [
        (-1.12, 0.0, 2.13, 0.004, 0.004),  # 0: Internal pygostyle cap
        (-0.96, 0.0, 2.15, 0.145, 0.138),  # 1: Pygostyle rump base
        (-0.80, 0.0, 2.17, 0.248, 0.240),  # 2: Bone_Tail0 junction
        (-0.50, 0.0, 2.22, 0.378, 0.372),  # 3: Muscular ilium / hip saddle
        (-0.12, 0.0, 2.28, 0.455, 0.482),  # 4: Deep athletic torso core above hips
        ( 0.24, 0.0, 2.38, 0.468, 0.515),  # 5: Proud raptor pectoral chest & sternum keel
        ( 0.54, 0.0, 2.55, 0.324, 0.356),  # 6: Bone_Neck / shoulder-chest collar
        ( 0.66, 0.0, 2.89, 0.236, 0.256),  # 7: Special_NeckSeg0 (lower S-neck sweeping forward)
        ( 0.64, 0.0, 3.23, 0.204, 0.220),  # 8: Special_NeckSeg1 (mid S-neck coiled proudly back!)
        ( 0.92, 0.0, 3.51, 0.194, 0.210),  # 9: Bone_Head occiput thrusting powerfully forward!
        ( 1.08, 0.0, 3.54, 0.004, 0.004),  # 10: Internal cranial socket cap
    ]
    master_spine = CatmullRomSpline3D(spine_ctrl)

    t_j_tail0 = 2.0 / 10.0
    t_j_neck  = 6.0 / 10.0
    t_j_nseg0 = 7.0 / 10.0
    t_j_nseg1 = 8.0 / 10.0
    overlap   = 0.068

    # Seamless exact-ring-matched spine slices (wider 0.068 ball-joint overlap prevents gaps at extreme bends!)
    _build_seamless_spine_segment(
        "Terabird_RumpPygostyle", master_spine,
        0.0, t_j_tail0 + 0.045, None, t_j_tail0,
        (-0.80, 0.0, 2.17), tail0, mats["body"], segs_u=44, segs_v_mid=14,
    )
    _build_seamless_spine_segment(
        "Terabird_Torso", master_spine,
        t_j_tail0 - 0.045, t_j_neck + overlap, t_j_tail0, t_j_neck,
        (0.00, 0.0, 2.25), torso, mats["body"], segs_u=48, segs_v_mid=34,
    )
    _build_seamless_spine_segment(
        "Terabird_NeckLower", master_spine,
        t_j_neck - overlap, t_j_nseg0 + overlap, t_j_neck, t_j_nseg0,
        (0.54, 0.0, 2.55), neck, mats["body"], segs_u=44, segs_v_mid=16,
    )
    _build_seamless_spine_segment(
        "Terabird_NeckMid", master_spine,
        t_j_nseg0 - overlap, t_j_nseg1 + overlap, t_j_nseg0, t_j_nseg1,
        (0.66, 0.0, 2.89), neck_seg0, mats["body"], segs_u=44, segs_v_mid=16,
    )
    _build_seamless_spine_segment(
        "Terabird_NeckUpper", master_spine,
        t_j_nseg1 - overlap, 1.0, t_j_nseg1, None,
        (0.64, 0.0, 3.23), neck_seg1, mats["body"], segs_u=44, segs_v_mid=18,
    )

    # Chest & shoulder transition hackles
    _add_chest_hackle_plumes(torso, neck, mats)

    # Portrait-faithful hatchet skull, hooked obsidian beak, crest plumes, eyes & jaw
    _build_terabird_skull_and_jaw(head, jaw, neck_seg1, mats)

    # Reduced feathered & clawed phorusrhacid wings (Bone_Arm0 Left +Y, Bone_Arm1 Right -Y)
    for idx, side in enumerate((1, -1)):
        _build_vestigial_wing(torso, idx, side, mats)

    # Compact avian pygostyle coverts & 9-feather rectrix rudder tail fan
    _build_avian_tail_fan(tail0, tail1, mats)

    # Cursorial avian hindlimbs planted cleanly at world Z = 0.000 (Bone_Leg0 Left +Y, Bone_Leg1 Right -Y)
    # Bone_Hips is at Z=2.25 and Bone_Leg is at local Z=-0.04 -> world Z=2.21 -> local_ground_z = -2.21!
    for idx, side in enumerate((1, -1)):
        _build_cursorial_hindlimb(hips, idx, side, local_ground_z=-2.21, mats=mats)

    out_path = os.path.join(OUT_DIR, "terabird.glb")
    export_fighter_glb(out_path)
    return out_path


def render_terabird_verification_views(
    prefix="terabird_final",
    shot_dir="/home/niwatorichan/Projects/ExtinctionFighter/.tmp_screenshots",
):
    """Renders 7 studio EEVEE views + 1 dynamic hatchet-shriek action pose verification view."""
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

    size = max_co - min_co
    print(
        f"[STATS:{prefix}] Polygons={total_polys}, "
        f"BBox min=({min_co.x:.3f}, {min_co.y:.3f}, {min_co.z:.3f}), "
        f"max=({max_co.x:.3f}, {max_co.y:.3f}, {max_co.z:.3f}), "
        f"size=({size.x:.2f} x {size.y:.2f} x {size.z:.2f})"
    )

    temp_objs = []
    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("TerabirdStudioWorld")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = next((n for n in world.node_tree.nodes if n.type == "BACKGROUND"), None)
    if bg:
        bg.inputs[0].default_value = (0.14, 0.16, 0.20, 1.0)
        bg.inputs[1].default_value = 1.18

    center = Vector((0.20, 0.0, 2.05))

    def add_sun(name, loc, target, energy, color=(1.0, 0.98, 0.94)):
        ldata = bpy.data.lights.new(name=name, type="SUN")
        ldata.energy = energy
        ldata.color = color
        lobj = bpy.data.objects.new(name, ldata)
        bpy.context.collection.objects.link(lobj)
        lobj.location = Vector(loc)
        lobj.rotation_euler = (Vector(target) - lobj.location).to_track_quat("-Z", "Y").to_euler()
        temp_objs.append(lobj)

    add_sun("_StudioKey", center + Vector((4.8, -5.8, 6.0)), center, 3.8, (1.0, 0.95, 0.88))
    add_sun("_StudioFill", center + Vector((-4.5, 5.5, 3.8)), center, 1.7, (0.78, 0.89, 1.0))
    add_sun("_StudioRim", center + Vector((-5.5, -2.5, 5.0)), center, 2.4, (1.0, 0.86, 0.68))

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=10.0, depth=0.05, location=(0.20, 0.0, -0.025))
    ground = bpy.context.active_object
    ground.name = "_StudioGround"
    gmat = make_pbr_material("_StudioGroundMat", base_color=(0.20, 0.21, 0.23, 1.0), roughness=0.88, metallic=0.02)
    ground.data.materials.append(gmat)
    temp_objs.append(ground)

    cam_data = bpy.data.cameras.new("_StudioCam")
    cam_obj = bpy.data.objects.new("_StudioCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    temp_objs.append(cam_obj)

    scene = bpy.context.scene
    scene.camera = cam_obj
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    scene.render.image_settings.file_format = "PNG"

    views = [
        ("side",         Vector((0.25, -7.8, 2.08)), Vector((0.25, 0.0, 2.02)), 48.0),
        ("hero_3q",      Vector((4.6,  -5.8, 2.75)), Vector((0.25, 0.0, 2.08)), 46.0),
        ("front_3q",     Vector((5.2,  -2.2, 2.65)), Vector((0.55, 0.0, 2.15)), 46.0),
        ("rear_3q",      Vector((-4.6, -5.2, 2.65)), Vector((-0.10, 0.0, 1.98)), 46.0),
        ("head_closeup", Vector((2.65, -2.05, 3.62)), Vector((1.28, 0.0, 3.56)), 64.0),
        ("leg_closeup",  Vector((1.35, -3.20, 1.15)), Vector((-0.02, 0.0, 1.08)), 50.0),
        ("feet_closeup", Vector((1.42, -1.85, 0.46)), Vector((0.12, 0.0, 0.28)), 56.0),
        ("top",          Vector((0.20, -0.01, 9.2)), Vector((0.20, 0.0, 2.05)), 46.0),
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

    # Dynamic Hatchet-Strike / Shriek Action Pose Verification (tests S-neck, jaw cavity, wings & talons!)
    jaw = bpy.data.objects.get("Bone_Jaw")
    neck = bpy.data.objects.get("Bone_Neck")
    nseg0 = bpy.data.objects.get("Special_NeckSeg0")
    nseg1 = bpy.data.objects.get("Special_NeckSeg1")
    arm0 = bpy.data.objects.get("Bone_Arm0")
    arm1 = bpy.data.objects.get("Bone_Arm1")
    leg0 = bpy.data.objects.get("Bone_Leg0")
    if jaw and neck and nseg0 and nseg1 and arm0 and arm1 and leg0:
        # In Blender Z-up: +Y rotation pitches +X downward (jaw open = +0.58 rad; neck strike = +0.35 rad)
        jaw.rotation_euler = (0.0, 0.58, 0.0)
        neck.rotation_euler = (0.0, 0.22, 0.0)
        nseg0.rotation_euler = (0.0, 0.16, 0.0)
        nseg1.rotation_euler = (0.0, -0.18, 0.0)
        arm0.rotation_euler = (0.85, -0.25, -0.45)
        arm1.rotation_euler = (-0.85, -0.25, 0.45)
        leg0.rotation_euler = (0.0, -0.55, 0.0)
        bpy.context.view_layer.update()

        cam_data.lens = 48.0
        cloc = Vector((4.8, -5.8, 2.85))
        target = Vector((0.40, 0.0, 2.25))
        cam_obj.location = cloc
        cam_obj.rotation_euler = (target - cloc).to_track_quat("-Z", "Y").to_euler()
        out_png = os.path.join(shot_dir, f"{prefix}_action_shriek.png")
        scene.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        paths.append(out_png)

        # Restore exact rest pose!
        for b in (jaw, neck, nseg0, nseg1, arm0, arm1, leg0):
            b.rotation_euler = (0.0, 0.0, 0.0)
        bpy.context.view_layer.update()

    for o in temp_objs:
        bpy.data.objects.remove(o, do_unlink=True)
    return paths


if __name__ == "__main__":
    build_terabird_high_definition()
