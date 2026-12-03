"""
tools/blender/generate_parasaurolophus_pbr_textures.py
Generates high-resolution 1024x1024 / 512x512 / 384x384 / 256x256 PBR textures
for the Parasaurolophus walkeri GLB model in assets/textures/fighters/, uniting:
  - Paleontological integument & ROM 768 holotype skin impressions (William Parks 1922):
    uniform non-overlapping polygonal tubercular pebble scales across flanks, limbs,
    and tail, finer cranial pebble scales, and natural flexion folds on neck & shoulders.
  - Modern paleoart coloration & display signaling (Mark Witton / Prehistoric Planet /
    Saurian Dinosaur Park Formation reconstructions) harmonized with
    assets/portraits/parasaurolophus.png:
      * Deep forest teal-olive & verdigris-moss green dorsal/flank hide with bold
        disruptive dark obsidian-pine tiger stripes/saddles and warm golden-ochre
        accent striping along the flanks.
      * Warm sandstone-parchment ventral underbelly, throat, and tail underside.
      * Striking burnt crimson-terracotta to fiery burnt-orange/amber cranial crest
        with dark longitudinal resonance stripes and golden-ochre dorsal highlight ridge.
      * Dark basalt-charcoal fibrous keratin duck-bill rhamphotheca & broad pes/manus
        hooves (unguals), plus luminous molten golden-amber eyes.

Pure numpy + stdlib zlib PNG writer so it runs seamlessly inside Blender's bundled
Python (no external PIL dependency) as well as standalone Python.
"""

import math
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
    raw[:, 0] = 1  # Filter type 1 (Sub)
    raw[:, 1:] = sub.reshape(h, w * 3)
    compressed = zlib.compress(raw.tobytes(), level=9)

    def _chunk(tag, data):
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", compressed) + _chunk(b"IEND", b"")
    with open(filepath, "wb") as f:
        f.write(png)


def _hex_to_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float32)


def _gradient_1d(coords, stops):
    """Evaluate multi-stop RGB gradient at coords in [0, 1]; returns (..., 3) float32 in [0, 255]."""
    pos = np.array([s[0] for s in stops], dtype=np.float32)
    cols = np.stack([_hex_to_rgb(s[1]) for s in stops], axis=0)
    out = np.empty(coords.shape + (3,), dtype=np.float32)
    for ch in range(3):
        out[..., ch] = np.interp(coords, pos, cols[:, ch])
    return out


def _tileable_value_noise(size, freq, seed=42):
    """Smooth tileable 2D value noise in [0, 1] at resolution size x size."""
    rng = np.random.default_rng(seed)
    grid = rng.random((freq, freq), dtype=np.float32)
    ys = np.linspace(0.0, freq, size, endpoint=False, dtype=np.float32)
    xs = np.linspace(0.0, freq, size, endpoint=False, dtype=np.float32)
    iy = np.floor(ys).astype(np.int32)
    ix = np.floor(xs).astype(np.int32)
    fy = ys - iy
    fx = xs - ix
    sy = fy * fy * fy * (fy * (fy * 6.0 - 15.0) + 10.0)
    sx = fx * fx * fx * (fx * (fx * 6.0 - 15.0) + 10.0)
    iy1 = (iy + 1) % freq
    ix1 = (ix + 1) % freq
    c00 = grid[iy[:, None], ix[None, :]]
    c10 = grid[iy[:, None], ix1[None, :]]
    c01 = grid[iy1[:, None], ix[None, :]]
    c11 = grid[iy1[:, None], ix1[None, :]]
    top = c00 + (c10 - c00) * sx[None, :]
    bot = c01 + (c11 - c01) * sx[None, :]
    return top + (bot - top) * sy[:, None]


def _tileable_fbm(size, base_freq=4, octaves=4, seed=101):
    """Multi-octave tileable fBm noise normalized to [0, 1]."""
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 1.0
    total = 0.0
    freq = base_freq
    for oct_i in range(octaves):
        acc += amp * _tileable_value_noise(size, freq, seed=seed + oct_i * 73)
        total += amp
        amp *= 0.5
        freq *= 2
    return acc / total


def _voronoi_scales(size, nx, ny, seed=7, jitter=0.70, warp_u=None, warp_v=None):
    """Tileable cellular Voronoi generator for uniform polygonal hadrosaurian tubercle scales."""
    rng = np.random.default_rng(seed)
    off_x = 0.5 + (rng.random((ny, nx)).astype(np.float32) - 0.5) * jitter
    off_y = 0.5 + (rng.random((ny, nx)).astype(np.float32) - 0.5) * jitter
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


def _height_to_normal_top_down(height_01, strength=3.8):
    """Convert top-down [0, 1] heightmap (row 0 = UV v=1.0) to OpenGL/glTF tangent normal map."""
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
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx *= inv_len
    ny *= inv_len
    nz *= inv_len

    rgb = np.empty(h.shape + (3,), dtype=np.uint8)
    rgb[..., 0] = np.clip((nx * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
    rgb[..., 1] = np.clip((ny * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
    rgb[..., 2] = np.clip((nz * 0.5 + 0.5) * 255.0, 0.0, 255.0).astype(np.uint8)
    return rgb


def generate_body_hide_maps():
    """
    1024x1024 Parasaurolophus walkeri hide albedo, grayscale bump, and tangent normal map.
    UV u=0/1 -> dorsal midline (deep forest obsidian-pine & dark moss),
    u=0.22/0.78 -> muscular flanks (forest teal-olive with bold disruptive dark tiger bands
                   and warm ochre-gold flank striping/speckling),
    u=0.5 -> ventral belly, throat & tail underside (warm sandstone-parchment countershading).
    """
    size = 1024
    u_row = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)
    v_col = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)  # row 0 = v=1.0
    uu, vv = np.meshgrid(u_row, v_col)

    stops = [
        (0.00, "#1c2d25"),  # Dorsal midline deep forest charcoal-pine
        (0.11, "#2a4438"),  # Upper back rich boreal teal-pine
        (0.24, "#436552"),  # Mid-upper flank forest verdigris-olive (portrait!)
        (0.35, "#597960"),  # Lower flank sunlit moss-sage
        (0.43, "#9c8357"),  # Lateral-ventral warm ochre transition
        (0.50, "#c2995f"),  # Ventral belly & throat rich warm golden-ochre sandstone (portrait!)
        (0.57, "#9c8357"),
        (0.65, "#597960"),
        (0.76, "#436552"),
        (0.89, "#2a4438"),
        (1.00, "#1c2d25"),
    ]
    base_rgb = _gradient_1d(uu, stops)

    fbm_macro = _tileable_fbm(size, base_freq=4, octaves=4, seed=409)
    fbm_mid = _tileable_fbm(size, base_freq=8, octaves=3, seed=613)
    fbm_fine = _tileable_fbm(size, base_freq=22, octaves=3, seed=857)

    # Dorsal/flank mask fading smoothly into pale ventral countershading
    dist_ventral = np.abs(uu - 0.5)
    dorsal_mask = np.clip((dist_ventral - 0.12) / 0.20, 0.0, 1.0)
    flank_band_mask = np.exp(-(((dist_ventral - 0.25) / 0.11) ** 2))

    # Bold disruptive dark pine-charcoal tiger stripes descending down the back & flanks
    stripe_wave = np.sin((vv * 6.0 + fbm_macro * 1.65 + (0.5 - dist_ventral) * 1.1) * math.pi * 2.0)
    dark_stripe = np.clip((stripe_wave - 0.14) * 1.55 + (fbm_mid - 0.48) * 0.65, 0.0, 1.0) * dorsal_mask
    dark_stripe = np.clip(dark_stripe ** 1.15, 0.0, 1.0)

    # Complementary warm burnt-ochre / amber-gold flank counter-stripes between dark saddles
    warm_wave = np.sin((vv * 6.0 + 0.5 + fbm_macro * 1.65 + (0.5 - dist_ventral) * 1.1) * math.pi * 2.0)
    ochre_stripe = np.clip((warm_wave - 0.18) * 1.45, 0.0, 1.0) * flank_band_mask * (1.0 - dark_stripe * 0.75)

    dark_pine_col = np.array([22.0, 32.0, 28.0], dtype=np.float32)
    ochre_gold_col = np.array([186.0, 134.0, 68.0], dtype=np.float32)
    terracotta_speck = np.array([164.0, 82.0, 44.0], dtype=np.float32)

    col = base_rgb * (1.0 - 0.66 * dark_stripe[..., None]) + dark_pine_col * (0.66 * dark_stripe[..., None])
    col = col * (1.0 - 0.56 * ochre_stripe[..., None]) + ochre_gold_col * (0.56 * ochre_stripe[..., None])

    # Subtle warm amber-terracotta mottling flecks along upper flanks
    fleck = np.clip((fbm_mid - 0.60) * 3.0, 0.0, 1.0) * flank_band_mask * (1.0 - dark_stripe * 0.5)
    col = col * (1.0 - 0.28 * fleck[..., None]) + terracotta_speck * (0.28 * fleck[..., None])

    # Uniform ROM 768 non-overlapping polygonal hadrosaurian tubercle scales
    warp_u = (fbm_mid - 0.5) * 0.015
    warp_v = (_tileable_fbm(size, base_freq=8, octaves=3, seed=977) - 0.5) * 0.015
    edge_main, d1_main, cv_main = _voronoi_scales(size, 86, 86, seed=1423, jitter=0.68, warp_u=warp_u, warp_v=warp_v)
    edge_fine, d1_fine, cv_fine = _voronoi_scales(size, 136, 136, seed=2531, jitter=0.68, warp_u=warp_u * 0.6, warp_v=warp_v * 0.6)

    ventral_blend = np.exp(-((uu - 0.5) / 0.16) ** 2)
    dome_main = np.clip(edge_main / 0.18, 0.0, 1.0) ** 0.48 * (1.0 - 0.22 * np.clip(d1_main, 0.0, 1.0) ** 2)
    dome_fine = np.clip(edge_fine / 0.20, 0.0, 1.0) ** 0.52 * (1.0 - 0.18 * np.clip(d1_fine, 0.0, 1.0) ** 2)

    scale_height = dome_main * (1.0 - 0.60 * ventral_blend) + dome_fine * (0.40 + 0.60 * ventral_blend)
    mortar_main = 1.0 - np.clip(edge_main / 0.105, 0.0, 1.0)
    mortar_fine = 1.0 - np.clip(edge_fine / 0.115, 0.0, 1.0)
    mortar = mortar_main * (1.0 - 0.55 * ventral_blend) + mortar_fine * (0.45 + 0.55 * ventral_blend)
    cell_var = cv_main * (1.0 - ventral_blend) + cv_fine * ventral_blend

    # Naturalistic organic flexion folds (throat, shoulders, hindquarter creases)
    fold_wave = 0.5 + 0.5 * np.cos((vv * 18.0 + fbm_macro * 3.1 + dist_ventral * 1.4) * math.pi * 2.0)
    fold_groove = (np.clip((0.22 - fold_wave) / 0.22, 0.0, 1.0) ** 1.8) * (0.28 + 0.72 * fbm_mid) * (0.30 + 0.70 * dorsal_mask)

    # Per-tubercle tonal depth + dark mortar crevices + subtle sunlit pebble highlights
    scale_tint = (cell_var - 0.5) * 28.0
    col = col + scale_tint[..., None] * np.array([0.92, 1.0, 0.88], dtype=np.float32)

    mortar_col = np.array([15.0, 21.0, 18.0], dtype=np.float32)
    col = col * (1.0 - 0.56 * mortar[..., None]) + mortar_col * (0.56 * mortar[..., None])

    crown_hi = np.clip((scale_height - 0.58) / 0.42, 0.0, 1.0) * 0.22
    hi_col = np.array([186.0, 190.0, 162.0], dtype=np.float32)
    col = col * (1.0 - crown_hi[..., None]) + hi_col * crown_hi[..., None]

    col = col * (1.0 - 0.20 * fold_groove[..., None])

    height = (
        0.40
        + 0.44 * scale_height
        - 0.22 * mortar
        - 0.14 * fold_groove
        + (fbm_fine - 0.5) * 0.06
    )
    height = np.clip(height, 0.0, 1.0)

    albedo_u8 = np.clip(col, 0.0, 255.0).astype(np.uint8)
    bump_gray = np.clip(height * 255.0, 0.0, 255.0).astype(np.uint8)
    bump_rgb = np.stack([bump_gray, bump_gray, bump_gray], axis=-1)
    normal_rgb = _height_to_normal_top_down(height, strength=4.2)

    _save_png_rgb(os.path.join(TEX_DIR, "parasaurolophus_albedo.png"), albedo_u8)
    _save_png_rgb(os.path.join(TEX_DIR, "parasaurolophus_bump.png"), bump_rgb)
    _save_png_rgb(os.path.join(TEX_DIR, "parasaurolophus_normal.png"), normal_rgb)
    print("[TEX OK] parasaurolophus_albedo/bump/normal.png")


def generate_cranium_maps():
    """
    512x512 Parasaurolophus cranial hide: fine polygonal pebble scales transitioning
    from deep pine-slate crown & orbital brow to forest teal-olive snout/cheeks
    with warm ochre cheek-line highlights and sandstone-parchment chin/throat.
    """
    size = 512
    u_row = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)
    v_col = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)
    uu, vv = np.meshgrid(u_row, v_col)

    stops = [
        (0.00, "#23362e"),  # Dorsal nasal bridge & brow deep pine-slate
        (0.16, "#345245"),  # Supraorbital brow & upper snout forest teal
        (0.32, "#4c6d59"),  # Mid-cheek & facial hide rich olive-verdigris
        (0.43, "#96855d"),  # Lower cheek & lip margin warm sage-ochre
        (0.50, "#bd975f"),  # Ventral chin & throat warm golden-ochre (portrait!)
        (0.57, "#96855d"),
        (0.68, "#4c6d59"),
        (0.84, "#345245"),
        (1.00, "#23362e"),
    ]
    col = _gradient_1d(uu, stops)
    fbm = _tileable_fbm(size, base_freq=6, octaves=4, seed=6491)

    dist_v = np.abs(uu - 0.5)
    # Subtle warm burnt-ochre orbital/temple display accent fading cleanly into snout
    eye_accent = np.exp(-(((dist_v - 0.30) / 0.10) ** 2)) * np.exp(-(((vv - 0.38) / 0.22) ** 2))
    col = col * (1.0 - 0.34 * eye_accent[..., None]) + np.array([186.0, 128.0, 62.0], dtype=np.float32) * (0.34 * eye_accent[..., None])

    # Dark pine orbital mask & subtle facial banding
    face_band = np.clip(np.sin((vv * 7.5 + fbm * 1.4) * math.pi * 2.0) - 0.25, 0.0, 1.0) * np.clip((dist_v - 0.16) / 0.22, 0.0, 1.0)
    col = col * (1.0 - 0.36 * face_band[..., None]) + np.array([24.0, 36.0, 31.0], dtype=np.float32) * (0.36 * face_band[..., None])

    warp_u = (fbm - 0.5) * 0.013
    warp_v = (_tileable_fbm(size, base_freq=6, octaves=3, seed=6619) - 0.5) * 0.013
    edge_c, d1_c, cv_c = _voronoi_scales(size, 48, 52, seed=7247, jitter=0.66, warp_u=warp_u, warp_v=warp_v)
    edge_k, d1_k, cv_k = _voronoi_scales(size, 88, 94, seed=7489, jitter=0.65, warp_u=warp_u * 0.6, warp_v=warp_v * 0.6)

    crown_mask = np.clip((dist_v - 0.18) / 0.20, 0.0, 1.0)
    dome_c = np.clip(edge_c / 0.19, 0.0, 1.0) ** 0.46 * (1.0 - 0.22 * np.clip(d1_c, 0.0, 1.0) ** 2)
    dome_k = np.clip(edge_k / 0.21, 0.0, 1.0) ** 0.50 * (1.0 - 0.18 * np.clip(d1_k, 0.0, 1.0) ** 2)

    scale_h = dome_c * crown_mask + dome_k * (1.0 - crown_mask)
    mortar_c = 1.0 - np.clip(edge_c / 0.105, 0.0, 1.0)
    mortar_k = 1.0 - np.clip(edge_k / 0.115, 0.0, 1.0)
    mortar = mortar_c * crown_mask + mortar_k * (1.0 - crown_mask)
    cval = cv_c * crown_mask + cv_k * (1.0 - crown_mask)

    col = col + ((cval - 0.5) * 26.0)[..., None] * np.array([0.94, 1.0, 0.90], dtype=np.float32)
    mortar_col = np.array([16.0, 22.0, 19.0], dtype=np.float32)
    col = col * (1.0 - 0.60 * mortar[..., None]) + mortar_col * (0.60 * mortar[..., None])

    crown_hi = np.clip((scale_h - 0.56) / 0.44, 0.0, 1.0) * 0.24
    col = col * (1.0 - crown_hi[..., None]) + np.array([190.0, 192.0, 168.0], dtype=np.float32) * crown_hi[..., None]

    height = np.clip(0.38 + 0.50 * scale_h - 0.24 * mortar + (fbm - 0.5) * 0.06, 0.0, 1.0)

    _save_png_rgb(os.path.join(TEX_DIR, "parasaurolophus_cranium_albedo.png"), np.clip(col, 0.0, 255.0).astype(np.uint8))
    _save_png_rgb(os.path.join(TEX_DIR, "parasaurolophus_cranium_normal.png"), _height_to_normal_top_down(height, strength=4.4))
    print("[TEX OK] parasaurolophus_cranium_albedo/normal.png")


def generate_crest_maps():
    """
    512x512 Iconic Parasaurolophus walkeri tubular cranial display & acoustic resonator crest!
    UV v=0 (anterior nasal bridge root) -> v=1 (swept-back distal crest apex);
    UV u=0/1 -> dorsal crest ridge, u=0.25/0.75 -> lateral acoustic-tube flanks, u=0.5 -> ventral underside.
    Coloration: seamless nasal-olive base transitioning into vivid burnt crimson-terracotta,
    fiery burnt-orange flanks, warm golden-amber dorsal keel highlight, and dark obsidian-maroon
    longitudinal resonance stripes + subtle vascular keratinous fluting.
    """
    size = 512
    u_row = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)
    v_col = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)  # row 0 = v=1.0 (distal tip)
    uu, vv = np.meshgrid(u_row, v_col)

    # Lengthwise display color transition from nasal root (v=0) to swept-back apex (v=1)
    stops_v = [
        (0.00, "#354b3e"),  # Seamless forest-olive nasal bridge root
        (0.14, "#6c3626"),  # Dusky terracotta transition over forehead
        (0.34, "#b23b22"),  # Deep vivid burnt crimson-terracotta
        (0.62, "#d45e27"),  # Fiery burnt orange-rust display mid-shaft
        (0.84, "#e38c34"),  # Luminous warm amber-ochre distal glow
        (0.95, "#8f2c1c"),  # Weathered crimson-rust tip collar
        (1.00, "#461812"),  # Darkened keratinized distal apex
    ]
    col = _gradient_1d(vv, stops_v)

    fbm = _tileable_fbm(size, base_freq=8, octaves=4, seed=8123)
    fbm_fine = _tileable_fbm(size, base_freq=22, octaves=3, seed=8273)

    # Circumferential anatomy: dorsal crest keel (u near 0 or 1),
    # TWIN dark charcoal longitudinal acoustic stripes on each side (portrait-faithful!),
    # and shadowed ventral crest underside (u ~ 0.5)
    dorsal_keel = np.exp(-((np.minimum(uu, 1.0 - uu) / 0.12) ** 2))
    ventral_under = np.exp(-(((uu - 0.5) / 0.17) ** 2))

    # Twin parallel dark longitudinal acoustic tube grooves/stripes per lateral face
    v_fade = np.clip((vv - 0.10) / 0.18, 0.0, 1.0) * np.clip((0.97 - vv) / 0.10, 0.0, 1.0)
    warp_s = (fbm - 0.5) * 0.018
    u_w = (uu + warp_s) % 1.0
    s1_dist = np.minimum(np.abs(u_w - 0.185), np.abs(u_w - 0.815))
    s2_dist = np.minimum(np.abs(u_w - 0.315), np.abs(u_w - 0.685))
    lat_stripe_upper = np.exp(-((s1_dist / 0.032) ** 2)) * v_fade
    lat_stripe_lower = np.exp(-((s2_dist / 0.034) ** 2)) * v_fade
    lat_stripe = np.clip(lat_stripe_upper + lat_stripe_lower * 0.92, 0.0, 1.0)

    # Warm amber-gold highlight band sandwiched between the twin dark acoustic stripes
    mid_ridge_dist = np.minimum(np.abs(u_w - 0.250), np.abs(u_w - 0.750))
    mid_ridge = np.exp(-((mid_ridge_dist / 0.036) ** 2)) * v_fade

    # Apply golden-amber highlight along dorsal crestline & inter-stripe acoustic tube ridge
    gold_keel = np.array([234.0, 152.0, 58.0], dtype=np.float32)
    keel_env = dorsal_keel * np.clip((vv - 0.16) / 0.24, 0.0, 1.0) * np.clip((0.96 - vv) / 0.10, 0.0, 1.0)
    col = col * (1.0 - 0.42 * keel_env[..., None]) + gold_keel * (0.42 * keel_env[..., None])
    col = col * (1.0 - 0.34 * mid_ridge[..., None]) + gold_keel * (0.34 * mid_ridge[..., None])

    # Apply crisp twin dark charcoal-maroon longitudinal acoustic stripes
    dark_maroon = np.array([30.0, 14.0, 10.0], dtype=np.float32)
    col = col * (1.0 - 0.80 * lat_stripe[..., None]) + dark_maroon * (0.80 * lat_stripe[..., None])

    # Shade ventral crest underside darker terracotta-umber for rich 3D volume
    under_col = np.array([62.0, 24.0, 14.0], dtype=np.float32)
    col = col * (1.0 - 0.56 * ventral_under[..., None]) + under_col * (0.56 * ventral_under[..., None])

    # Longitudinal fibrous keratinous / vascular grooves along crest length + fine base scales
    flutes = 0.5 + 0.5 * np.sin((uu * 42.0 + (fbm - 0.5) * 1.4) * math.pi * 2.0)
    fine_grain = 0.5 + 0.5 * np.sin((uu * 96.0 + (fbm_fine - 0.5) * 1.6) * math.pi * 2.0)

    # Small transitional epidermal scales near nasal base (v < 0.35) matching portrait!
    edge_b, _, _ = _voronoi_scales(size, 62, 62, seed=8443, jitter=0.65)
    base_scale = np.clip(edge_b / 0.18, 0.0, 1.0) ** 0.5 * np.clip(1.0 - vv / 0.38, 0.0, 1.0)

    col = col + ((flutes - 0.5) * 18.0 + (fine_grain - 0.5) * 9.0)[..., None] * np.array([1.0, 0.86, 0.68], dtype=np.float32)
    height = (
        0.48
        + (flutes - 0.5) * 0.20
        + (fine_grain - 0.5) * 0.10
        - 0.24 * lat_stripe
        + 0.14 * mid_ridge
        + 0.24 * base_scale
        + (fbm_fine - 0.5) * 0.06
    )
    height = np.clip(height, 0.0, 1.0)

    _save_png_rgb(os.path.join(TEX_DIR, "parasaurolophus_crest_albedo.png"), np.clip(col, 0.0, 255.0).astype(np.uint8))
    _save_png_rgb(os.path.join(TEX_DIR, "parasaurolophus_crest_normal.png"), _height_to_normal_top_down(height, strength=2.6))
    print("[TEX OK] parasaurolophus_crest_albedo/normal.png")


def generate_beak_maps():
    """
    384x384 dark keratinous duck-bill rhamphotheca (upper & lower cropping beak).
    UV v=0 (proximal snout collar) -> v=1 (worn dark charcoal-horn cropping rim).
    """
    size = 384
    u_row = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)
    v_col = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)
    uu, vv = np.meshgrid(u_row, v_col)

    stops = [
        (0.00, "#242824"),  # Snout-beak transition dark slate-olive
        (0.22, "#2f2c29"),  # Deep charcoal-horn proximal beak
        (0.62, "#3f3a34"),  # Weathered warm basalt-umber mid-bill
        (0.88, "#564f45"),  # Worn pale horn-taupe cropping rim sheen
        (1.00, "#221f1c"),  # Sharp dark keratinous tomium edge
    ]
    col = _gradient_1d(vv, stops)
    fbm = _tileable_fbm(size, base_freq=8, octaves=4, seed=9109)
    fbm_f = _tileable_fbm(size, base_freq=18, octaves=3, seed=9221)

    # Longitudinal fibrous keratin flutes & fine vertical wear grooves along the broad duck bill
    # (fine organic matte-keratin grain matching assets/portraits/parasaurolophus.png — zero shiny ribs!)
    flute_a = 0.5 + 0.5 * np.sin((uu * 72.0 + (fbm - 0.5) * 1.1) * math.pi * 2.0)
    flute_b = 0.5 + 0.5 * np.sin((uu * 144.0 + (fbm_f - 0.5) * 1.4) * math.pi * 2.0)
    wear_band = (0.5 + 0.5 * np.sin((vv * 12.0 + fbm * 1.5) * math.pi * 2.0)) * np.clip(vv / 0.75, 0.0, 1.0)

    col = col + ((flute_a - 0.5) * 14.0 + (flute_b - 0.5) * 8.0 - wear_band * 10.0)[..., None] * np.array([1.0, 0.96, 0.90], dtype=np.float32)
    height = np.clip(0.50 + (flute_a - 0.5) * 0.16 + (flute_b - 0.5) * 0.09 - wear_band * 0.10 + (fbm_f - 0.5) * 0.07, 0.0, 1.0)

    _save_png_rgb(os.path.join(TEX_DIR, "parasaurolophus_beak_albedo.png"), np.clip(col, 0.0, 255.0).astype(np.uint8))
    _save_png_rgb(os.path.join(TEX_DIR, "parasaurolophus_beak_normal.png"), _height_to_normal_top_down(height, strength=2.4))
    print("[TEX OK] parasaurolophus_beak_albedo/normal.png")


def generate_hoof_maps():
    """
    384x384 weathered dark keratinous hooves (broad spade-shaped pes & manus unguals)
    and dorsal dermal ridge scutes.
    """
    size = 384
    u_row = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)
    v_col = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)
    uu, vv = np.meshgrid(u_row, v_col)

    stops = [
        (0.00, "#232520"),  # Dermal cuticle junction
        (0.24, "#3b3630"),  # Dark umber-slate hoof wall
        (0.62, "#595044"),  # Weathered horn-brown mid-hoof
        (0.88, "#3e372e"),  # Ground-scuffed distal horn
        (1.00, "#221e1a"),  # Dark worn hoof edge
    ]
    col = _gradient_1d(vv, stops)
    fbm = _tileable_fbm(size, base_freq=8, octaves=4, seed=9539)
    fbm_u = _tileable_fbm(size, base_freq=16, octaves=3, seed=9643)

    flute_a = 0.5 + 0.5 * np.sin((uu * 40.0 + (fbm - 0.5) * 1.4) * math.pi * 2.0)
    rings = (0.5 + 0.5 * np.sin((vv * 20.0 + fbm * 1.8) * math.pi * 2.0)) * np.clip(1.0 - vv / 0.72, 0.0, 1.0)

    col = col + ((flute_a - 0.5) * 24.0 - rings * 16.0)[..., None] * np.array([1.0, 0.94, 0.84], dtype=np.float32)
    height = np.clip(0.50 + (flute_a - 0.5) * 0.28 - rings * 0.18 + (fbm_u - 0.5) * 0.08, 0.0, 1.0)

    _save_png_rgb(os.path.join(TEX_DIR, "parasaurolophus_hoof_albedo.png"), np.clip(col, 0.0, 255.0).astype(np.uint8))
    _save_png_rgb(os.path.join(TEX_DIR, "parasaurolophus_hoof_normal.png"), _height_to_normal_top_down(height, strength=3.6))
    print("[TEX OK] parasaurolophus_hoof_albedo/normal.png")


def generate_eye_iris_map():
    """
    256x256 warm luminous molten golden-amber hadrosaur eye iris.
    """
    size = 256
    coords = np.linspace(-1.0, 1.0, size, dtype=np.float32)
    xx, yy = np.meshgrid(coords, coords)
    r = np.sqrt(xx * xx + yy * yy)
    ang = np.arctan2(yy, xx)
    r_norm = np.clip((r - 0.14) / 0.82, 0.0, 1.0)

    stops = [
        (0.00, "#fef3a6"),  # Bright warm golden halo around pupil
        (0.26, "#fbbf24"),  # Radiant molten amber-gold
        (0.56, "#d97706"),  # Rich fiery honey-amber
        (0.80, "#92400e"),  # Deep copper-sienna outer iris
        (0.92, "#3b1706"),  # Dark umber limbal ring
        (1.00, "#140702"),  # Outer sclera shadow
    ]
    col = _gradient_1d(r_norm, stops)

    fibers = 0.5 + 0.5 * np.sin(ang * 44.0 + np.sin(r * 14.0) * 1.1)
    fibers2 = 0.5 + 0.5 * np.cos(ang * 88.0 - r * 9.0)
    fiber_mask = np.clip(1.0 - np.abs(r_norm - 0.44) * 1.85, 0.0, 1.0)
    col = col + ((fibers - 0.5) * 44.0 + (fibers2 - 0.5) * 20.0)[..., None] * fiber_mask[..., None] * np.array([1.0, 0.78, 0.28], dtype=np.float32)

    _save_png_rgb(os.path.join(TEX_DIR, "parasaurolophus_iris_albedo.png"), np.clip(col, 0.0, 255.0).astype(np.uint8))
    print("[TEX OK] parasaurolophus_iris_albedo.png")


def main():
    generate_body_hide_maps()
    generate_cranium_maps()
    generate_crest_maps()
    generate_beak_maps()
    generate_hoof_maps()
    generate_eye_iris_map()


if __name__ == "__main__":
    main()
