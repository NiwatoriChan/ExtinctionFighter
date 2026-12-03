"""
tools/blender/generate_postosuchus_pbr_textures.py
Generates museum-grade procedural PBR textures for the redesigned Postosuchus
kirkpatricki GLB model in assets/textures/fighters/:
  - Harmonized directly with assets/portraits/postosuchus.png and Late Triassic
    rauisuchid / pseudosuchian paleontological skin & osteoderm references:
      * Plump, deeply pillowed crocodilian-rauisuchian polygonal cobblestone scales
        with thick charred volcanic-espresso crevices (NO double-grid blend ghosting!)
      * Rich oxidized copper-terracotta / burnt sienna & weathered dark volcanic umber
        scale crowns, organic dark dorsal predator saddles & ringed caudal bands
      * Organic staggered crocodilian belly gastralia scutes & pleated warm sandstone-ochre
        ventral throat/underbelly countershading
      * Heavily sculpted, weathered, battle-scarred cranial armor plates with dark soot
        crevices, charred snout/brow/lip shadows, and warm ember-bronze highlights
      * Radially grooved, pitted volcanic-charcoal osteoderm scutes with weathered
        bronze-ochre keel ridges
      * Fluted aged bone-ivory ziphodont teeth, wet crimson-umber oral mucosa & tongue,
        striated dark horn claws, and molten golden-amber vertical-slit reptile iris

Pure numpy + stdlib zlib PNG writer (runs natively inside Blender 5.2 Python or standalone).
"""

import os
import struct
import zlib
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TEX_DIR = os.path.join(ROOT, "assets", "textures", "fighters")
os.makedirs(TEX_DIR, exist_ok=True)


def _save_png_rgb(filepath, rgb_top_down):
    """Write an (H, W, 3) uint8 RGB array (row 0 = top / UV v=1.0) using PNG Sub filter."""
    arr = np.ascontiguousarray(rgb_top_down, dtype=np.uint8)
    h, w, c = arr.shape
    assert c == 3
    sub = np.empty_like(arr)
    sub[:, 0, :] = arr[:, 0, :]
    sub[:, 1:, :] = (arr[:, 1:, :].astype(np.int16) - arr[:, :-1, :].astype(np.int16)) & 0xFF
    raw = np.empty((h, w * 3 + 1), dtype=np.uint8)
    raw[:, 0] = 1
    raw[:, 1:] = sub.reshape(h, w * 3)
    compressed = zlib.compress(raw.tobytes(), level=9)

    def _chunk(tag, data):
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", compressed) + _chunk(b"IEND", b"")
    with open(filepath, "wb") as f:
        f.write(png)


def _save_png_gray_as_rgb(filepath, gray_01):
    g = np.clip(gray_01 * 255.0, 0.0, 255.0).astype(np.uint8)
    _save_png_rgb(filepath, np.stack([g, g, g], axis=-1))


def _hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float32)


def _smoothstep(edge0, edge1, x):
    denom = edge1 - edge0
    if np.ndim(denom) == 0:
        if abs(float(denom)) < 1e-6:
            return np.where(x >= edge0, 1.0, 0.0).astype(np.float32)
        t = np.clip((x - edge0) / denom, 0.0, 1.0)
    else:
        safe_denom = np.where(np.abs(denom) < 1e-6, 1.0, denom)
        t = np.clip((x - edge0) / safe_denom, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _tileable_value_noise_rect(h, w, fy_freq, fx_freq, seed=42):
    rng = np.random.default_rng(seed)
    grid = rng.random((fy_freq, fx_freq), dtype=np.float32)
    ys = np.linspace(0.0, fy_freq, h, endpoint=False, dtype=np.float32)
    xs = np.linspace(0.0, fx_freq, w, endpoint=False, dtype=np.float32)
    iy = np.floor(ys).astype(np.int32)
    ix = np.floor(xs).astype(np.int32)
    fy = ys - iy
    fx = xs - ix
    sy = fy * fy * fy * (fy * (fy * 6.0 - 15.0) + 10.0)
    sx = fx * fx * fx * (fx * (fx * 6.0 - 15.0) + 10.0)
    iy1 = (iy + 1) % fy_freq
    ix1 = (ix + 1) % fx_freq
    c00 = grid[iy[:, None], ix[None, :]]
    c10 = grid[iy[:, None], ix1[None, :]]
    c01 = grid[iy1[:, None], ix[None, :]]
    c11 = grid[iy1[:, None], ix1[None, :]]
    top = c00 + (c10 - c00) * sx[None, :]
    bot = c01 + (c11 - c01) * sx[None, :]
    return top + (bot - top) * sy[:, None]


def _tileable_fbm(size, base_freq=4, octaves=4, seed=101):
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 1.0
    total = 0.0
    freq = base_freq
    for oct_i in range(octaves):
        acc += amp * _tileable_value_noise_rect(size, size, freq, freq, seed=seed + oct_i * 79)
        total += amp
        amp *= 0.5
        freq *= 2
    return acc / total


def _voronoi_scales(size, nx, ny, seed=7, jitter=0.66, warp_u=None, warp_v=None, stagger_rows=False):
    """
    Tileable cellular Voronoi for plump, chunky crocodilian cobblestone & scute scales.
    Returns (edge_dist, d1, cell_hash).
    """
    rng = np.random.default_rng(seed)
    off_x = 0.5 + (rng.random((ny, nx)).astype(np.float32) - 0.5) * jitter
    off_y = 0.5 + (rng.random((ny, nx)).astype(np.float32) - 0.5) * jitter
    if stagger_rows:
        # Stagger alternate rows slightly like real brick/crocodilian belly scutes
        row_shift = (np.arange(ny) % 2) * 0.35
        off_x = (off_x + row_shift[:, None]) % 1.0
    cell_hash = rng.random((ny, nx)).astype(np.float32)

    u = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)[None, :]
    v = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)[:, None]
    if warp_u is not None:
        u = (u + warp_u) % 1.0
    if warp_v is not None:
        v = (v + warp_v) % 1.0

    gx = u * nx
    gy = v * ny
    ix = np.floor(gx).astype(np.int32) % nx
    iy = np.floor(gy).astype(np.int32) % ny
    fx = gx - np.floor(gx)
    fy = gy - np.floor(gy)

    d1 = np.full((size, size), 1e6, dtype=np.float32)
    d2 = np.full((size, size), 1e6, dtype=np.float32)
    cval = np.zeros((size, size), dtype=np.float32)

    for dy in (-1, 0, 1):
        ny_idx = (iy + dy) % ny
        for dx in (-1, 0, 1):
            nx_idx = (ix + dx) % nx
            rx = (dx + off_x[ny_idx, nx_idx]) - fx
            ry = (dy + off_y[ny_idx, nx_idx]) - fy
            dist = np.sqrt(rx * rx + ry * ry)

            closer1 = dist < d1
            d2 = np.where(closer1, d1, np.minimum(d2, dist))
            d1 = np.where(closer1, dist, d1)
            cval = np.where(closer1, cell_hash[ny_idx, nx_idx], cval)

    edge_dist = d2 - d1
    return edge_dist, d1, cval


def _plump_scale_dome(edge_dist, d1, crevice_w=0.055, bevel_w=0.28):
    """
    Turns Voronoi distances into lush, thick-beveled, organically domed reptile scales
    (eliminating thin wireframe cracks and creating true 3D pebble relief!).
    """
    bevel = _smoothstep(crevice_w, bevel_w, edge_dist)
    pillow = np.sqrt(np.clip(bevel, 0.0, 1.0)) * (1.0 - 0.38 * np.clip(d1, 0.0, 0.90) ** 1.4)
    return np.clip(pillow, 0.0, 1.0)


def _height_to_normal_top_down(height_01, strength=4.0):
    """OpenGL/glTF 2.0 tangent-space RGB normal map from top-down [0, 1] heightmap."""
    h = height_01.astype(np.float32)
    dz_dx = (
        (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.50
        + (np.roll(np.roll(h, -1, axis=1), -1, axis=0) - np.roll(np.roll(h, 1, axis=1), -1, axis=0)) * 0.25
        + (np.roll(np.roll(h, -1, axis=1), 1, axis=0) - np.roll(np.roll(h, 1, axis=1), 1, axis=0)) * 0.25
    ) * strength
    dz_dy = (
        (np.roll(h, 1, axis=0) - np.roll(h, -1, axis=0)) * 0.50
        + (np.roll(np.roll(h, 1, axis=0), -1, axis=1) - np.roll(np.roll(h, -1, axis=0), -1, axis=1)) * 0.25
        + (np.roll(np.roll(h, 1, axis=0), 1, axis=1) - np.roll(np.roll(h, -1, axis=0), 1, axis=1)) * 0.25
    ) * strength

    nx = -dz_dx
    ny = -dz_dy
    nz = np.ones_like(h)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    nx *= inv_len
    ny *= inv_len
    nz *= inv_len

    rgb = np.empty(h.shape + (3,), dtype=np.uint8)
    rgb[..., 0] = np.clip((nx * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
    rgb[..., 1] = np.clip((ny * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
    rgb[..., 2] = np.clip((nz * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
    return rgb


def generate_body_hide_maps(size=1024):
    """
    Body UV layout (matching postosuchus_sculptor.py):
      u in [0, 1]: 0.0 & 1.0 = dorsal spine, 0.25 & 0.75 = lateral flanks, 0.5 = ventral belly/throat
      v in [0, 1]: 0.0 = tail tip -> 1.0 = skull occiput
    Zero ghosting: uses a clean unified primary cobblestone mosaic for back/flanks/limbs
    and clean staggered crocodilian belly scutes on the ventral strip with an organic
    beveled transition seam!
    """
    u = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)[:, None]

    # 0 = dorsal spine midline, 0.5 = mid-flank, 1.0 = ventral belly/throat
    ventral = 1.0 - np.abs(2.0 * u - 1.0)

    macro = _tileable_fbm(size, base_freq=4, octaves=4, seed=107)
    mottle = _tileable_fbm(size, base_freq=8, octaves=4, seed=211)
    detail = _tileable_fbm(size, base_freq=18, octaves=3, seed=283)
    micro = _tileable_fbm(size, base_freq=42, octaves=3, seed=317)

    warp_u = (macro - 0.5) * 0.026 + (detail - 0.5) * 0.008
    warp_v = (mottle - 0.5) * 0.026 + (detail - 0.5) * 0.008

    # 1. Unified chunky crocodilian-rauisuchian cobblestone scales (ZERO double-grid moire!)
    ed_body, d1_body, cv_body = _voronoi_scales(
        size, nx=38, ny=52, seed=41, jitter=0.64, warp_u=warp_u, warp_v=warp_v
    )
    dome_body = _plump_scale_dome(ed_body, d1_body, crevice_w=0.036, bevel_w=0.28)
    # Subtle micro-crackle inside each scale crown
    dome_body = np.clip(dome_body * (0.86 + 0.14 * detail) + (micro - 0.5) * 0.06, 0.0, 1.0)

    # 2. Organic staggered crocodilian ventral gastralia belly plates (low jitter rectangular Voronoi!)
    ed_belly, d1_belly, cv_belly = _voronoi_scales(
        size, nx=18, ny=44, seed=97, jitter=0.22, warp_u=warp_u * 0.45, warp_v=warp_v * 0.45, stagger_rows=False
    )
    dome_belly = _plump_scale_dome(ed_belly, d1_belly, crevice_w=0.032, bevel_w=0.22)
    dome_belly = np.clip(dome_belly * (0.88 + 0.12 * micro), 0.0, 1.0)

    # Organic wavy border between lateral flank cobbles and ventral belly scutes (sharp clean switch!)
    belly_edge = 0.68 + (macro - 0.5) * 0.07 + (mottle - 0.5) * 0.03
    is_belly = _smoothstep(belly_edge - 0.012, belly_edge + 0.012, ventral)
    # Subtle lateral skin fold groove right along the flank-belly junction
    seam_groove = np.exp(-(((ventral - belly_edge) / 0.014) ** 2)) * 0.55

    scale_h = dome_body * (1.0 - is_belly) + dome_belly * is_belly
    scale_h = np.clip(scale_h * (1.0 - seam_groove), 0.0, 1.0)
    scale_var = cv_body * (1.0 - is_belly) + cv_belly * is_belly

    # Deep anatomical neck throat folds & flank muscle creases
    fold_warp = (macro - 0.5) * 0.75 + (mottle - 0.5) * 0.45
    neck_fold_env = _smoothstep(0.68, 0.94, v) * _smoothstep(0.14, 0.78, ventral)
    neck_fold = 1.0 - _smoothstep(-0.55, 0.25, np.sin((v * 18.0 + fold_warp) * np.pi * 2.0))

    # 3. Portrait-matched Triassic palette (assets/portraits/postosuchus.png):
    #    Deep charred volcanic crevices, rich dark roasted umber-mahogany scales,
    #    warm oxidized copper-bronze crown highlights, bold carbonized saddles & tail rings!
    col_crevice   = _hex_rgb("#0b0403")  # Deep volcanic obsidian mortar crevices
    col_dark_band = _hex_rgb("#180b07")  # Carbonized dark basalt-espresso saddles & tail rings
    col_umber     = _hex_rgb("#3b1a0f")  # Deep roasted volcanic umber base scales
    col_copper    = _hex_rgb("#72361a")  # Rich burnt copper-mahogany primary scales
    col_ember_hi  = _hex_rgb("#b46736")  # Selective warm sunlit bronze-ochre scale crowns
    col_belly_hi  = _hex_rgb("#a8805c")  # Warm dusty sandstone-ochre ventral plates
    col_belly_lo  = _hex_rgb("#5c3b27")  # Shadowed belly/throat fold ochre
    col_scar      = _hex_rgb("#b08d72")  # Weathered healed Triassic battle scars

    # Rich per-scale tonal variation so individual armored scales pop organically!
    base_t = np.clip(0.22 + 0.42 * mottle + 0.48 * (scale_var - 0.5), 0.0, 1.0)
    rgb = col_umber[None, None, :] * (1.0 - base_t[..., None]) + col_copper[None, None, :] * base_t[..., None]

    # Sunlit warm bronze-ochre highlights selectively across raised scale domes
    crown_hi = _smoothstep(0.52, 0.90, scale_h) * (0.24 + 0.56 * _smoothstep(0.36, 0.80, macro)) * (1.0 - is_belly)
    rgb = rgb * (1.0 - crown_hi[..., None] * 0.62) + col_ember_hi[None, None, :] * (crown_hi[..., None] * 0.62)

    # Organic broken dorsal predator saddles, shoulder bands & distinctive ringed caudal tail bands!
    band_warp = (macro - 0.5) * 1.45 + (mottle - 0.5) * 0.70
    tail_mask = 1.0 - _smoothstep(0.30, 0.44, v)
    tail_rings = _smoothstep(0.10, 0.64, np.sin((v * 24.0 + band_warp * 0.45) * np.pi * 2.0))
    torso_saddles = _smoothstep(0.18, 0.72, np.sin((v * 11.0 + band_warp * 0.85) * np.pi * 2.0)) * _smoothstep(0.22, 0.68, mottle)
    dorsal_reach = _smoothstep(0.72, 0.06, ventral + (mottle - 0.5) * 0.24)
    dark_pattern = np.clip((tail_rings * tail_mask * 0.88 + torso_saddles * (1.0 - tail_mask) * 0.76) * dorsal_reach, 0.0, 0.88)
    # Deep charred dorsal spine strip under the paired osteoderm rows
    spine_strip = _smoothstep(0.26, 0.02, ventral) * 0.68
    dark_pattern = np.clip(np.maximum(dark_pattern, spine_strip), 0.0, 0.90)
    rgb = rgb * (1.0 - dark_pattern[..., None]) + col_dark_band[None, None, :] * dark_pattern[..., None]

    # Warm dusty sandstone-ochre ventral belly & pleated throat countershading
    belly_shade = np.clip(0.32 + 0.48 * dome_belly + 0.22 * (cv_belly - 0.5) - neck_fold * neck_fold_env * 0.40, 0.0, 1.0)
    belly_rgb = col_belly_lo[None, None, :] * (1.0 - belly_shade[..., None]) + col_belly_hi[None, None, :] * belly_shade[..., None]
    belly_col_blend = _smoothstep(belly_edge - 0.09, belly_edge + 0.03, ventral)
    rgb = rgb * (1.0 - belly_col_blend[..., None]) + belly_rgb * belly_col_blend[..., None]

    # Deep volcanic charcoal mortar crevices between plump scale domes (organic weathered finish!)
    crevice_mask = 1.0 - _smoothstep(0.06, 0.36, scale_h)
    rgb = rgb * (1.0 - crevice_mask[..., None] * 0.78) + col_crevice[None, None, :] * (crevice_mask[..., None] * 0.78)

    # Weathered healed Triassic battle scars across flanks & shoulders
    scar_coord = u * 16.0 + v * 8.0 + (macro - 0.5) * 2.4
    scar_line = np.exp(-(((scar_coord % 6.2) - 3.1) / 0.042) ** 2)
    scar_mask = scar_line * _smoothstep(0.66, 0.85, mottle) * _smoothstep(0.60, 0.20, ventral) * _smoothstep(0.34, 0.78, v) * 0.42
    rgb = rgb * (1.0 - scar_mask[..., None]) + col_scar[None, None, :] * scar_mask[..., None]

    # Darken neck pleats & micro-grain
    fold_ao = np.clip(neck_fold * neck_fold_env * 0.48 + seam_groove * 0.45, 0.0, 0.62)
    rgb = rgb * (1.0 - fold_ao[..., None] * 0.68)
    rgb = rgb * (0.90 + 0.18 * micro[..., None])

    height = np.clip(
        scale_h * 0.76
        + micro * 0.14
        - neck_fold * neck_fold_env * 0.24
        - scar_mask * 0.20,
        0.0,
        1.0,
    )

    albedo_u8 = np.clip(rgb, 0.0, 255.0).astype(np.uint8)
    normal_u8 = _height_to_normal_top_down(height, strength=4.6)

    _save_png_rgb(os.path.join(TEX_DIR, "postosuchus_albedo.png"), albedo_u8)
    _save_png_rgb(os.path.join(TEX_DIR, "postosuchus_normal.png"), normal_u8)
    _save_png_gray_as_rgb(os.path.join(TEX_DIR, "postosuchus_bump.png"), height)
    print("[TEX OK] postosuchus body albedo / normal / bump (1024x1024)")


def generate_cranium_maps(size=1024):
    """
    Cranium & Mandible UV layout (matching postosuchus_sculptor.py):
      tu (x) in [0, 1]: 0.0 = occiput rear -> 1.0 = snout/chin tip
      tv (y) in [0, 1]: 0.0 & 1.0 = dorsal snout bridge / upper ridge,
                        0.25 & 0.75 = lateral cheeks / orbits / maxillary sides,
                        0.5 = ventral palate / lower mandible underside
    Zero double-grid ghosting: uses crisp unified chunky polygonal cranial plates
    across the skull/snout/jaws with plump beveled domes, charred dark mortar fissures,
    portrait-faithful copper-bronze highlights, orbit & nostril darkening, and mid-snout scar!
    """
    tu = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)[None, :]
    tv = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)[:, None]

    # 0 = top snout bridge, 0.5 = side cheek/maxilla, 1.0 = ventral underside/chin
    ventral = 1.0 - np.abs(2.0 * tv - 1.0)

    macro = _tileable_fbm(size, base_freq=5, octaves=4, seed=401)
    mottle = _tileable_fbm(size, base_freq=10, octaves=4, seed=503)
    detail = _tileable_fbm(size, base_freq=22, octaves=3, seed=557)
    micro = _tileable_fbm(size, base_freq=44, octaves=3, seed=607)

    warp_u = (macro - 0.5) * 0.020 + (detail - 0.5) * 0.006
    warp_v = (mottle - 0.5) * 0.020 + (detail - 0.5) * 0.006

    # Clean unified chunky cranial cobblestone plates (bold, deeply beveled, portrait-faithful!)
    ed_main, d1_main, cv_main = _voronoi_scales(
        size, nx=32, ny=28, seed=211, jitter=0.62, warp_u=warp_u, warp_v=warp_v
    )
    scale_h = _plump_scale_dome(ed_main, d1_main, crevice_w=0.036, bevel_w=0.28)
    # Add fine secondary scale crackle texture inside each large bony cranial plate!
    ed_sub, d1_sub, _ = _voronoi_scales(size, nx=92, ny=84, seed=421, jitter=0.72, warp_u=warp_u * 0.5, warp_v=warp_v * 0.5)
    sub_crackle = _smoothstep(0.02, 0.14, ed_sub)
    # Stronger fine pebbled subdivision right around eye socket & jaw corner
    orbit_fine = np.exp(-(((tu - 0.39) / 0.085) ** 2 + ((ventral - 0.34) / 0.11) ** 2))
    hinge_fine = (1.0 - _smoothstep(0.14, 0.26, tu)) * _smoothstep(0.24, 0.68, ventral)
    sub_weight = np.clip(0.14 + orbit_fine * 0.52 + hinge_fine * 0.36, 0.0, 0.70)
    scale_h = np.clip(scale_h * (1.0 - sub_weight * (1.0 - sub_crackle)), 0.0, 1.0)
    scale_h = np.clip(scale_h * (0.88 + 0.12 * detail), 0.0, 1.0)

    # Portrait-matched facial palette (assets/portraits/postosuchus.png):
    col_crevice = _hex_rgb("#0a0402")  # Deep soot-black mortar fissures
    col_char    = _hex_rgb("#190b07")  # Charred volcanic snout ridge, orbit shadow & lip margin
    col_sienna  = _hex_rgb("#482011")  # Rich dark roasted umber-sienna cranial plates
    col_copper  = _hex_rgb("#82401f")  # Oxidized copper-terracotta cheek & maxilla
    col_ochre   = _hex_rgb("#c67840")  # Warm sunlit bronze-ochre scale crown highlight (portrait match!)
    col_chin    = _hex_rgb("#78543b")  # Dusty warm sandstone-tan lower chin/throat scales

    mix_t = np.clip(0.26 + 0.40 * mottle + 0.48 * (cv_main - 0.5), 0.0, 1.0)
    rgb = col_sienna[None, None, :] * (1.0 - mix_t[..., None]) + col_copper[None, None, :] * mix_t[..., None]

    # Warm ember-ochre highlights selectively across raised polygonal armor plates
    hi_mask = _smoothstep(0.48, 0.88, scale_h) * (0.30 + 0.52 * _smoothstep(0.32, 0.78, macro))
    rgb = rgb * (1.0 - hi_mask[..., None] * 0.58) + col_ochre[None, None, :] * (hi_mask[..., None] * 0.58)

    # Dark charred mask around eye orbit, nostril rim, dorsal brow ridge & lip margin
    orbit_dark = np.exp(-(((tu - 0.39) / 0.088) ** 2 + ((ventral - 0.34) / 0.115) ** 2)) * 0.78
    nostril_dark = np.exp(-(((tu - 0.86) / 0.068) ** 2 + ((ventral - 0.27) / 0.105) ** 2)) * 0.82
    dorsal_dark = _smoothstep(0.24, 0.02, ventral) * 0.54
    lip_dark = _smoothstep(0.50, 0.65, ventral) * (1.0 - _smoothstep(0.68, 0.80, ventral)) * 0.62
    dark_all = np.clip(
        np.maximum(np.maximum(orbit_dark, nostril_dark), np.maximum(dorsal_dark, lip_dark)),
        0.0,
        0.88,
    )
    rgb = rgb * (1.0 - dark_all[..., None]) + col_char[None, None, :] * dark_all[..., None]

    # Lighter dusty sandstone-tan under-chin scales
    chin_mask = _smoothstep(0.74, 0.94, ventral) * (1.0 - _smoothstep(0.84, 0.96, tu))
    rgb = rgb * (1.0 - chin_mask[..., None] * 0.60) + col_chin[None, None, :] * (chin_mask[..., None] * 0.60)

    # Iconic weathered battle crack/scar on upper maxilla (just like assets/portraits/postosuchus.png!)
    scar_d = np.abs((tu - 0.66) * 2.4 + (ventral - 0.34) * 1.1 + (macro - 0.5) * 0.08)
    snout_scar = np.exp(-((scar_d / 0.016) ** 2)) * np.exp(-(((ventral - 0.34) / 0.12) ** 2))
    rgb = rgb * (1.0 - snout_scar[..., None] * 0.78) + col_crevice[None, None, :] * (snout_scar[..., None] * 0.78)

    # Deep volcanic charcoal crevices framing every chunky scale plate!
    crevice_mask = 1.0 - _smoothstep(0.06, 0.36, scale_h)
    rgb = rgb * (1.0 - crevice_mask[..., None] * 0.80) + col_crevice[None, None, :] * (crevice_mask[..., None] * 0.80)
    rgb = rgb * (0.89 + 0.20 * micro[..., None])

    height = np.clip(scale_h * 0.78 + micro * 0.14 - snout_scar * 0.38, 0.0, 1.0)

    _save_png_rgb(os.path.join(TEX_DIR, "postosuchus_cranium_albedo.png"), np.clip(rgb, 0.0, 255.0).astype(np.uint8))
    _save_png_rgb(os.path.join(TEX_DIR, "postosuchus_cranium_normal.png"), _height_to_normal_top_down(height, strength=5.0))
    print("[TEX OK] postosuchus cranium albedo / normal (1024x1024)")


def generate_osteoderm_scute_maps(size=512):
    """
    Osteoderm scute UV layout:
      u in [0, 1]: radial around pyramidal keeled scute
      v in [0, 1]: 0.0 = embedded root base -> 1.0 = sharp weathered dorsal keel/apex
    Dark volcanic basalt-charcoal armor plates with pitted crocodilian bone pores,
    radial growth grooves, and warm weathered rust-bronze / bone-ochre keel ridges.
    """
    u = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)[:, None]

    macro = _tileable_fbm(size, base_freq=6, octaves=4, seed=701)
    micro = _tileable_fbm(size, base_freq=28, octaves=3, seed=719)
    ed_pit, d1_pit, _ = _voronoi_scales(size, nx=24, ny=24, seed=733, jitter=0.80)

    grooves = 0.5 + 0.5 * np.sin((u * 16.0 + (macro - 0.5) * 0.6) * np.pi * 2.0)
    pits = _smoothstep(0.18, 0.58, d1_pit) * (1.0 - _smoothstep(0.62, 0.92, v))
    growth_rings = 0.5 + 0.5 * np.sin((v * 11.0 + (macro - 0.5) * 0.4) * np.pi * 2.0)

    col_root   = _hex_rgb("#1c0f0a")  # Deep charred volcanic base
    col_body   = _hex_rgb("#381e14")  # Dark basalt-umber osteoderm shell
    col_bronze = _hex_rgb("#844a29")  # Weathered copper-rust worn shoulder
    col_tip    = _hex_rgb("#b08258")  # Battle-worn weathered bone-ochre keel ridge/tip

    rgb = col_root[None, None, :] * (1.0 - _smoothstep(0.05, 0.45, v)[..., None]) + col_body[None, None, :] * _smoothstep(0.05, 0.45, v)[..., None]
    bronze_m = _smoothstep(0.32, 0.78, v) * (0.35 + 0.55 * macro)
    rgb = rgb * (1.0 - bronze_m[..., None]) + col_bronze[None, None, :] * bronze_m[..., None]

    tip_m = _smoothstep(0.68, 0.96, v + (macro - 0.5) * 0.14)
    rgb = rgb * (1.0 - tip_m[..., None] * 0.72) + col_tip[None, None, :] * (tip_m[..., None] * 0.72)

    pit_dark = (1.0 - pits) * 0.42 + (1.0 - grooves) * 0.18
    rgb = rgb * (1.0 - pit_dark[..., None] * 0.65) * (0.90 + 0.18 * micro[..., None])

    height = np.clip(0.35 + 0.28 * grooves + 0.22 * pits + 0.08 * growth_rings + 0.12 * micro, 0.0, 1.0)

    _save_png_rgb(os.path.join(TEX_DIR, "postosuchus_scute_albedo.png"), np.clip(rgb, 0.0, 255.0).astype(np.uint8))
    _save_png_rgb(os.path.join(TEX_DIR, "postosuchus_scute_normal.png"), _height_to_normal_top_down(height, strength=3.8))
    print("[TEX OK] postosuchus scute albedo / normal (512x512)")


def generate_tooth_claw_mucosa_iris_maps():
    s = 512
    u = np.linspace(0.0, 1.0, s, endpoint=False, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, s, endpoint=False, dtype=np.float32)[:, None]
    fbm_t = _tileable_fbm(s, base_freq=8, octaves=3, seed=811)
    flutes = 0.5 + 0.5 * np.sin(u * 26.0 * np.pi * 2.0)

    c_root = _hex_rgb("#5a3f2b")
    c_mid  = _hex_rgb("#cbb998")
    c_tip  = _hex_rgb("#f0e8d4")
    t1 = _smoothstep(0.04, 0.36, v)
    t2 = _smoothstep(0.45, 0.92, v)
    rgb = c_root[None, None, :] * (1.0 - t1[..., None]) + c_mid[None, None, :] * t1[..., None]
    rgb = rgb * (1.0 - t2[..., None]) + c_tip[None, None, :] * t2[..., None]
    rgb = rgb * (0.90 + 0.14 * fbm_t[..., None] + 0.04 * flutes[..., None])
    h_tooth = np.clip(0.5 + 0.25 * flutes + 0.15 * fbm_t, 0.0, 1.0)
    _save_png_rgb(os.path.join(TEX_DIR, "postosuchus_tooth_albedo.png"), np.clip(rgb, 0.0, 255.0).astype(np.uint8))
    _save_png_rgb(os.path.join(TEX_DIR, "postosuchus_tooth_normal.png"), _height_to_normal_top_down(h_tooth, strength=1.8))

    fbm_c = _tileable_fbm(s, base_freq=6, octaves=4, seed=823)
    striations = 0.5 + 0.5 * np.sin((u * 22.0 + fbm_c * 0.4) * np.pi * 2.0)
    growth = 0.5 + 0.5 * np.sin((v * 14.0 + fbm_c * 0.3) * np.pi * 2.0)
    cc_base = _hex_rgb("#1c1512")
    cc_mid  = _hex_rgb("#3b2d24")
    cc_tip  = _hex_rgb("#685240")
    ct1 = _smoothstep(0.08, 0.55, v)
    ct2 = _smoothstep(0.65, 0.96, v)
    rgb_c = cc_base[None, None, :] * (1.0 - ct1[..., None]) + cc_mid[None, None, :] * ct1[..., None]
    rgb_c = rgb_c * (1.0 - ct2[..., None]) + cc_tip[None, None, :] * ct2[..., None]
    rgb_c = rgb_c * (0.85 + 0.20 * striations[..., None] + 0.08 * fbm_c[..., None])
    h_claw = np.clip(0.35 + 0.35 * striations + 0.16 * growth + 0.14 * fbm_c, 0.0, 1.0)
    _save_png_rgb(os.path.join(TEX_DIR, "postosuchus_claw_albedo.png"), np.clip(rgb_c, 0.0, 255.0).astype(np.uint8))
    _save_png_rgb(os.path.join(TEX_DIR, "postosuchus_claw_normal.png"), _height_to_normal_top_down(h_claw, strength=2.8))

    fbm_m = _tileable_fbm(s, base_freq=8, octaves=4, seed=839)
    papilla = _tileable_value_noise_rect(s, s, 64, 64, seed=853)
    cm_dk = _hex_rgb("#3e1214")
    cm_md = _hex_rgb("#7c2b2c")
    cm_hi = _hex_rgb("#a84d49")
    rgb_m = cm_dk[None, None, :] * (1.0 - fbm_m[..., None]) + cm_md[None, None, :] * fbm_m[..., None]
    hi_m = _smoothstep(0.55, 0.90, papilla) * 0.45
    rgb_m = rgb_m * (1.0 - hi_m[..., None]) + cm_hi[None, None, :] * hi_m[..., None]
    h_muc = np.clip(0.40 + 0.32 * papilla + 0.28 * fbm_m, 0.0, 1.0)
    _save_png_rgb(os.path.join(TEX_DIR, "postosuchus_mucosa_albedo.png"), np.clip(rgb_m, 0.0, 255.0).astype(np.uint8))
    _save_png_rgb(os.path.join(TEX_DIR, "postosuchus_mucosa_normal.png"), _height_to_normal_top_down(h_muc, strength=2.4))

    si = 256
    yy, xx = np.mgrid[0:si, 0:si].astype(np.float32)
    nx = (xx / (si - 1.0)) * 2.0 - 1.0
    ny = (yy / (si - 1.0)) * 2.0 - 1.0
    r = np.sqrt(nx * nx + ny * ny)
    ang = np.arctan2(ny, nx)

    fibers = 0.5 + 0.5 * np.sin(ang * 28.0 + np.sin(ang * 7.0) * 1.4 + r * 6.0)
    fibers2 = 0.5 + 0.5 * np.sin(ang * 54.0 - r * 10.0)
    radial_n = _tileable_fbm(si, base_freq=8, octaves=3, seed=907)

    c_inner = _hex_rgb("#fff07a")
    c_mid   = _hex_rgb("#f58d15")
    c_outer = _hex_rgb("#8c2407")
    c_rim   = _hex_rgb("#1c0703")

    it1 = _smoothstep(0.14, 0.58, r)
    it2 = _smoothstep(0.56, 0.86, r)
    it3 = _smoothstep(0.84, 0.98, r)
    rgb_i = c_inner[None, None, :] * (1.0 - it1[..., None]) + c_mid[None, None, :] * it1[..., None]
    rgb_i = rgb_i * (1.0 - it2[..., None]) + c_outer[None, None, :] * it2[..., None]
    rgb_i = rgb_i * (1.0 - it3[..., None]) + c_rim[None, None, :] * it3[..., None]
    rgb_i = rgb_i * (0.82 + 0.24 * fibers[..., None] + 0.10 * fibers2[..., None] + 0.08 * (radial_n[..., None] - 0.5))

    _save_png_rgb(os.path.join(TEX_DIR, "postosuchus_iris_albedo.png"), np.clip(rgb_i, 0.0, 255.0).astype(np.uint8))
    print("[TEX OK] postosuchus tooth / claw / mucosa / iris maps generated")


def generate_all():
    generate_body_hide_maps(1024)
    generate_cranium_maps(1024)
    generate_osteoderm_scute_maps(512)
    generate_tooth_claw_mucosa_iris_maps()


if __name__ == "__main__":
    generate_all()
