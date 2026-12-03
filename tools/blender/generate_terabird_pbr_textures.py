"""
tools/blender/generate_terabird_pbr_textures.py
Generates high-resolution 1024x1024 / 512x512 / 256x256 PBR textures for the
redesigned Terror Bird (Phorusrhacos longissimus) GLB model in
assets/textures/fighters/, uniting:
  - Paleontological integument & phylogenetic bracketing from Cariama cristata
    (seriema), Sagittarius serpentarius (secretary bird), and raptorial birds:
      * Layered imbricated lanceolate contour plumage with central rachis quills,
        chevron-angled barb striations, and warm pale-buff throat/anterior breast
        feathering.
      * Heavy akinetic hatchet-beak keratin rhamphotheca transitioning from
        weathered bone-taupe / smoked-ochre striated base to glossy obsidian-slate
        curved blade and razor hook with diagonal hunting scratches.
      * Individual 3D vane-feather maps (rachis + chevron barbs + banded tips)
        for occipital crown crest plumes, folded wing remiges, and tail rectrices.
      * Authentic cursorial avian lower-leg armor: broad overlapping anterior
        scutellate transverse plates + reticulate lateral/posterior pebble scales.
      * Fluted dark obsidian talons, wet crimson avian oral mucosa, and blazing
        golden-amber radial raptor iris.
  - Visual coloration harmonized directly with assets/portraits/terabird.png and
    js/fighters/terror-bird.js.

Pure numpy + stdlib zlib PNG writer so it runs natively inside Blender 5.2 Python
with zero external dependencies.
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


def _hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float32)


def _smoothstep(edge0, edge1, x):
    denom = edge1 - edge0
    safe_denom = np.where(np.abs(denom) < 1e-6, 1.0, denom)
    t = np.clip((x - edge0) / safe_denom, 0.0, 1.0)
    res = t * t * (3.0 - 2.0 * t)
    return np.where(np.abs(denom) < 1e-6, np.where(x >= edge0, 1.0, 0.0), res).astype(np.float32)


def _gradient_1d(coords, stops):
    pos = np.array([s[0] for s in stops], dtype=np.float32)
    cols = np.stack([_hex_rgb(s[1]) for s in stops], axis=0)
    out = np.empty(coords.shape + (3,), dtype=np.float32)
    for ch in range(3):
        out[..., ch] = np.interp(coords, pos, cols[:, ch])
    return out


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
        acc += amp * _tileable_value_noise_rect(size, size, freq, freq, seed=seed + oct_i * 73)
        total += amp
        amp *= 0.5
        freq *= 2
    return acc / total


def _height_to_normal_rgb(height, strength=3.2):
    """Converts tileable height field [0, 1] into OpenGL/glTF tangent-space RGB normal map."""
    gx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * 0.5 * strength
    gy = (np.roll(height, 1, axis=0) - np.roll(height, -1, axis=0)) * 0.5 * strength
    nx = -gx
    ny = -gy
    nz = np.ones_like(height)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-8)
    nx *= inv_len
    ny *= inv_len
    nz *= inv_len
    rgb = np.stack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, nz * 0.5 + 0.5], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def _voronoi_cells(size, nx, ny, seed=77, jitter=0.72):
    """Tileable Voronoi cellular distance for reticulate avian foot/leg scales."""
    rng = np.random.default_rng(seed)
    off_x = 0.5 + (rng.random((ny, nx)).astype(np.float32) - 0.5) * jitter
    off_y = 0.5 + (rng.random((ny, nx)).astype(np.float32) - 0.5) * jitter
    cell_hash = rng.random((ny, nx)).astype(np.float32)

    xs = np.linspace(0.0, nx, size, endpoint=False, dtype=np.float32)[None, :]
    ys = np.linspace(0.0, ny, size, endpoint=False, dtype=np.float32)[:, None]
    ix = np.floor(xs).astype(np.int32)
    iy = np.floor(ys).astype(np.int32)

    d1 = np.full((size, size), 1e9, dtype=np.float32)
    d2 = np.full((size, size), 1e9, dtype=np.float32)
    cval = np.zeros((size, size), dtype=np.float32)

    for dy in (-1, 0, 1):
        ny_i = (iy + dy) % ny
        for dx in (-1, 0, 1):
            nx_i = (ix + dx) % nx
            px = (ix + dx) + off_x[ny_i, nx_i]
            py = (iy + dy) + off_y[ny_i, nx_i]
            dist = np.sqrt((xs - px) ** 2 + (ys - py) ** 2)
            closer1 = dist < d1
            d2 = np.where(closer1, d1, np.minimum(d2, dist))
            d1 = np.where(closer1, dist, d1)
            cval = np.where(closer1, cell_hash[ny_i, nx_i], cval)

    edge_dist = np.clip(d2 - d1, 0.0, 1.0)
    return edge_dist, d1, cval


def _imbricated_feather_field(size, cols=28, rows=18, seed=401, warp_amp=0.014):
    """
    Generates a seamless tileable field of overlapping lanceolate/scalloped avian
    contour feathers pointing downward in UV v (from head/anterior v=1 -> tail/posterior v=0).
    Returns:
      - height: 3D relief height in [0, 1] (shingled feather overlap + rachis + chevron barbs)
      - tip_mask: highlight mask near feather margins & tips [0, 1]
      - rachis_mask: crisp central quill shaft mask [0, 1]
      - ao_mask: deep overlap shadow underneath each feather tip [0, 1]
      - cell_id: per-feather deterministic hash in [0, 1] for subtle natural plumage variation
    """
    u = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)[:, None]

    # Subtle organic domain warp so plumage rows flow naturally over muscle contours
    w1 = _tileable_fbm(size, base_freq=5, octaves=3, seed=seed + 3) - 0.5
    w2 = _tileable_fbm(size, base_freq=11, octaves=2, seed=seed + 11) - 0.5
    uw = (u + w1 * warp_amp + w2 * (warp_amp * 0.45)) % 1.0
    vw = (v + w1 * (warp_amp * 0.7)) % 1.0

    rng = np.random.default_rng(seed + 19)
    cell_hashes = rng.random((rows, cols)).astype(np.float32)
    cell_len_jit = (rng.random((rows, cols)).astype(np.float32) - 0.5) * 0.24
    cell_x_jit = (rng.random((rows, cols)).astype(np.float32) - 0.5) * 0.30
    cell_y_jit = (rng.random((rows, cols)).astype(np.float32) - 0.5) * 0.28

    gx_base = uw * cols
    gy_base = vw * rows

    best_z = np.full((size, size), -1e9, dtype=np.float32)
    best_h = np.zeros((size, size), dtype=np.float32)
    best_tip = np.zeros((size, size), dtype=np.float32)
    best_rachis = np.zeros((size, size), dtype=np.float32)
    best_ao = np.ones((size, size), dtype=np.float32)
    best_id = np.zeros((size, size), dtype=np.float32)

    # Evaluate staggered overlapping feather shingles across neighborhood
    # Higher v (anterior) feathers overlap LOWER v (posterior) feathers!
    for d_row in (-1, 0, 1, 2):
        # Candidate feather root row index
        iy = np.floor(gy_base).astype(np.int32) + d_row
        iy_mod = iy % rows
        stagger = (iy_mod & 1).astype(np.float32) * 0.5
        for d_col in (-1, 0, 1):
            ix = np.floor(gx_base - stagger).astype(np.int32) + d_col
            ix_mod = ix % cols

            # Feather root center in grid space (with organic X & Y stagger jitter!)
            fx_root = ix.astype(np.float32) + stagger + 0.5 + cell_x_jit[iy_mod, ix_mod]
            fy_root = iy.astype(np.float32) + 0.85 + cell_y_jit[iy_mod, ix_mod]

            # Local coordinates inside this feather:
            # s = distance from root toward tip (0 at root -> 1 at lanceolate tip)
            # q = signed lateral offset across feather half-width
            f_len = 1.62 + cell_len_jit[iy_mod, ix_mod]
            s = (fy_root - gy_base) / f_len
            q = (gx_base - fx_root) / 0.58

            # Lanceolate eagle/raptor contour feather half-width profile w(s)
            # Broad rounded shoulders tapering cleanly to a pointed hawk-hackle tip!
            s_clamped = np.clip(s, 0.0, 1.0)
            half_w = np.sin(np.power(s_clamped, 0.72) * math.pi) * (0.68 + 0.32 * (1.0 - s_clamped * 0.35))
            half_w = np.where((s > 0.0) & (s < 1.0), half_w, 0.0)

            abs_q = np.abs(q)
            inside = (s > 0.01) & (s < 0.995) & (abs_q < half_w)

            # Normalized lateral fraction across vane [0 at rachis -> 1 at outer vane edge]
            lat_frac = np.clip(abs_q / np.maximum(half_w, 1e-4), 0.0, 1.0)

            # Diagonal chevron barbs radiating outward & toward tip at ~34 degrees!
            barb_phase = (s * 20.0 - abs_q * 11.5) * (2.0 * math.pi)
            barb_wave = 0.5 + 0.5 * np.sin(barb_phase)
            fine_barb = 0.5 + 0.5 * np.sin(barb_phase * 2.3 + cell_hashes[iy_mod, ix_mod] * 6.28)
            barbs = 0.65 * barb_wave + 0.35 * fine_barb

            # Subtle natural barb splits/notches near outer vane edge
            notch = _smoothstep(0.68, 0.98, lat_frac) * _smoothstep(0.55, 0.85, np.sin(s * 34.0 + cell_hashes[iy_mod, ix_mod] * 12.0))

            # Central raised rachis quill shaft tapering cleanly to tip
            rachis_w = 0.095 * (1.0 - s_clamped * 0.65)
            rachis = _smoothstep(rachis_w, 0.0, abs_q) * _smoothstep(0.95, 0.72, s_clamped)

            # Feather dome profile (crowned at rachis, sloping smoothly to bevelled vane rim)
            dome = np.sqrt(np.clip(1.0 - (lat_frac ** 2.1), 0.0, 1.0))
            shingle_lift = 0.32 + 0.52 * s_clamped  # tip rides up over lower row!
            local_h = np.clip(
                shingle_lift * (0.62 + 0.38 * dome) + 0.14 * rachis + 0.11 * (barbs - 0.5) - 0.12 * notch,
                0.0,
                1.0,
            )

            # Layer ordering: anterior rows (higher iy) lie ON TOP of posterior rows!
            # Plus subtle tie-breaker for adjacent feathers on the same row.
            layer_z = iy.astype(np.float32) * 1.0 + 0.08 * cell_hashes[iy_mod, ix_mod] + 0.04 * dome

            # Soft under-shadow right below the feather edge cast onto underlying feathers
            # (computed implicitly when a higher layer wins vs when lower layer sits right past tip)
            tip_edge = _smoothstep(0.62, 0.96, s_clamped) * (0.45 + 0.55 * lat_frac)
            margin_rim = _smoothstep(0.64, 0.96, lat_frac) * _smoothstep(0.15, 0.55, s_clamped)
            tip_hl = np.clip(np.maximum(tip_edge, margin_rim * 0.72) * (0.65 + 0.35 * barbs), 0.0, 1.0)

            # Base of each feather is shadowed by the overlapping row above it
            root_ao = 0.36 + 0.64 * _smoothstep(0.06, 0.54, s_clamped)
            edge_ao = 1.0 - 0.30 * _smoothstep(0.84, 1.0, lat_frac)
            local_ao = np.clip(root_ao * edge_ao * (1.0 - 0.25 * notch), 0.22, 1.0)

            win = inside & (layer_z > best_z)
            best_z = np.where(win, layer_z, best_z)
            best_h = np.where(win, local_h, best_h)
            best_tip = np.where(win, tip_hl, best_tip)
            best_rachis = np.where(win, rachis, best_rachis)
            best_ao = np.where(win, local_ao, best_ao)
            best_id = np.where(win, cell_hashes[iy_mod, ix_mod], best_id)

    # Fine filamentous downy texture blended into any tiny inter-feather gaps
    down = _tileable_value_noise_rect(size, size, 160, 48, seed=seed + 99)
    unfilled = best_z < -1e8
    best_h = np.where(unfilled, 0.14 + 0.14 * down, best_h)
    best_ao = np.where(unfilled, 0.28, best_ao)
    return best_h, best_tip, best_rachis, best_ao, best_id


def generate_body_plumage_maps(size=1024):
    """
    Generates 1024x1024 layered pampas-raptor body & neck plumage PBR maps:
      - terabird_albedo.png
      - terabird_bump.png (grayscale heightmap kept for build_minions_glb.py)
      - terabird_normal.png (OpenGL tangent-space normal map for terabird_sculptor.py)
    UV layout:
      u = 0.0 & 1.0 -> dorsal spine & nape (dark espresso-umber mantle)
      u = 0.25 & 0.75 -> flanks & neck sides (rich layered umber-chestnut feathers)
      u = 0.50 -> ventral throat & anterior chest (portrait-faithful pale cream-buff patch!)
      v = 0.0 -> rump/tail base, v = 0.45 -> torso, v = 0.72 -> neck base, v = 1.0 -> occiput
    """
    u = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)[:, None]

    # 0 at dorsal spine (u=0/1), 1 at ventral midline (u=0.5)
    ventral = 1.0 - np.abs(2.0 * u - 1.0)

    # Combine dense fine overlapping contour feathers + longitudinal barb micro-detail
    f_h, f_tip, f_rachis, f_ao, f_id = _imbricated_feather_field(size, cols=50, rows=36, seed=501, warp_amp=0.014)
    fine_barbs = _tileable_value_noise_rect(size, size, 52, 260, seed=557)
    macro = _tileable_fbm(size, base_freq=5, octaves=4, seed=607)
    mottle = _tileable_fbm(size, base_freq=12, octaves=3, seed=653)

    # Palette directly sampled from assets/portraits/terabird.png!
    col_nape_dk   = _hex_rgb("#261b13")   # Deep espresso-umber dorsal/nape plumage
    col_umber     = _hex_rgb("#4f3a28")   # Rich pampas umber-brown body feather core
    col_bronze    = _hex_rgb("#74573e")   # Warm bronze-chestnut feather sheen
    col_tawny_tip = _hex_rgb("#a88b68")   # Pale tawny-ochre rachis & feather margins
    col_belly     = _hex_rgb("#836d54")   # Soft dusty fawn-taupe underbelly
    col_throat_dk = _hex_rgb("#8c7356")   # Shadowed warm sand-buff throat hackle base
    col_throat_hi = _hex_rgb("#cbb696")   # Signature soft cream-sand throat/chest patch!
    col_cryptic   = _hex_rgb("#2e2117")   # Subtle cryptic eagle/seriema dorsal barring

    # 1. Base dorsal-to-flank umber plumage with natural per-feather tonal variation
    dorsal_t = _smoothstep(0.04, 0.72, ventral)
    base_rgb = col_nape_dk[None, None, :] * (1.0 - dorsal_t[..., None]) + col_umber[None, None, :] * dorsal_t[..., None]

    # Per-feather bronze/warmth variation & macro mottling
    warm_var = np.clip(0.55 * f_id + 0.45 * macro, 0.0, 1.0)
    base_rgb = base_rgb * (1.0 - warm_var[..., None] * 0.44) + col_bronze[None, None, :] * (warm_var[..., None] * 0.44)

    # Subtle cryptic raptor/seriema chevron barring across back & upper flanks (dorsal u near 0/1)
    bar_wave = 0.5 + 0.5 * np.sin((v * 18.0 + ventral * 2.2 + (macro - 0.5) * 1.8) * math.pi * 2.0)
    bar_mask = _smoothstep(0.58, 0.14, ventral) * _smoothstep(0.56, 0.88, bar_wave) * _smoothstep(0.10, 0.65, v) * _smoothstep(0.95, 0.62, v)
    base_rgb = base_rgb * (1.0 - bar_mask[..., None] * 0.30) + col_cryptic[None, None, :] * (bar_mask[..., None] * 0.30)

    # Crisp warm tawny-ochre feather margins & pale central quill shaft-streaks (iconic portrait detail!)
    edge_mix = np.clip(f_tip * 0.52 + f_rachis * 0.66, 0.0, 1.0) * (0.65 + 0.35 * mottle)
    base_rgb = base_rgb * (1.0 - edge_mix[..., None] * 0.48) + col_tawny_tip[None, None, :] * (edge_mix[..., None] * 0.48)

    # 2. Warm dusty fawn underbelly (lower torso v < 0.52, ventral > 0.55)
    belly_edge = ventral + (f_id - 0.5) * 0.12 + (macro - 0.5) * 0.10
    belly_mask = _smoothstep(0.56, 0.88, belly_edge) * _smoothstep(0.68, 0.25, v)
    base_rgb = base_rgb * (1.0 - belly_mask[..., None] * 0.48) + col_belly[None, None, :] * (belly_mask[..., None] * 0.48)

    # 3. Signature Portrait Soft Cream-Sand Throat & Upper Chest Patch!
    # Concentrated neatly on anterior throat & upper chest (v in [0.50, 0.96], ventral > 0.58)
    throat_v = _smoothstep(0.42, 0.68, v) * (1.0 - 0.20 * _smoothstep(0.92, 1.00, v))
    throat_u = _smoothstep(0.56, 0.86, ventral + (f_id - 0.5) * 0.12 + (macro - 0.5) * 0.08)
    throat_mask = throat_v * throat_u
    throat_mix = np.clip(0.52 * f_h + 0.30 * f_tip + 0.18 * f_rachis, 0.0, 1.0)
    throat_col = col_throat_dk[None, None, :] * (1.0 - throat_mix[..., None]) + col_throat_hi[None, None, :] * throat_mix[..., None]
    streak = _smoothstep(0.52, 0.92, f_rachis) * (1.0 - _smoothstep(0.78, 0.96, ventral))
    throat_col = throat_col * (1.0 - streak[..., None] * 0.38) + col_umber[None, None, :] * (streak[..., None] * 0.38)
    base_rgb = base_rgb * (1.0 - throat_mask[..., None] * 0.82) + throat_col * (throat_mask[..., None] * 0.82)

    # 4. Crisp overlapping feather Ambient Occlusion + subtle barb micro-sheen
    ao = 0.58 + 0.42 * f_ao
    sheen = 0.94 + 0.12 * fine_barbs
    rgb = np.clip(base_rgb * ao[..., None] * sheen[..., None], 0.0, 255.0).astype(np.uint8)

    height = np.clip(0.84 * f_h + 0.16 * fine_barbs, 0.0, 1.0)
    bump_gray = np.clip(height * 255.0, 0, 255).astype(np.uint8)
    bump_rgb = np.stack([bump_gray, bump_gray, bump_gray], axis=-1)
    normal_rgb = _height_to_normal_rgb(height, strength=3.8)

    albedo_out = os.path.join(TEX_DIR, "terabird_albedo.png")
    bump_out = os.path.join(TEX_DIR, "terabird_bump.png")
    normal_out = os.path.join(TEX_DIR, "terabird_normal.png")
    _save_png_rgb(albedo_out, rgb)
    _save_png_rgb(bump_out, bump_rgb)
    _save_png_rgb(normal_out, normal_rgb)
    print(f"[TEX OK] {albedo_out}, {bump_out}, {normal_out}")


def generate_face_plumage_maps(size=1024):
    """
    Generates 1024x1024 fine cranial, supraorbital brow, cheek & wrinkled lore skin maps:
      - terabird_face_albedo.png
      - terabird_face_normal.png
    UV layout (skull cranium):
      u = 0.0 & 1.0 -> dorsal crown; u = 0.25/0.75 -> brow/orbit/cheek; u = 0.50 -> throat/chin
      v = 0.0 -> posterior occiput; v = 0.55 -> orbital/brow zone; v = 1.0 -> anterior lore/beak junction
    """
    u = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)[:, None]
    ventral = 1.0 - np.abs(2.0 * u - 1.0)

    # Tight fine head contour feathers harmonized directly with warm umber neck/body palette!
    f_h, f_tip, f_rachis, f_ao, f_id = _imbricated_feather_field(size, cols=56, rows=42, seed=719, warp_amp=0.010)
    macro = _tileable_fbm(size, base_freq=7, octaves=3, seed=733)

    # Wrinkled dark leathery lore & periocular skin right at anterior beak-to-eye junction (v > 0.74)
    wrinkle_u = _tileable_value_noise_rect(size, size, 96, 28, seed=761)
    pebble_e, pebble_d, _ = _voronoi_cells(size, 64, 64, seed=773, jitter=0.72)
    wrinkle_h = np.clip(0.55 * _smoothstep(0.03, 0.22, pebble_e) + 0.45 * wrinkle_u, 0.0, 1.0)

    col_crown_dk = _hex_rgb("#35261b")
    col_face_um  = _hex_rgb("#654b35")
    col_face_hi  = _hex_rgb("#a88c6a")
    col_lore_sk  = _hex_rgb("#483a2e")
    col_lore_cr  = _hex_rgb("#241b15")
    col_chin_bf  = _hex_rgb("#bfa788")

    # Base shingled crown & cheek feathers matching body/neck umber seamlessly!
    rgb = col_crown_dk[None, None, :] * (1.0 - (0.55 + 0.40 * f_id[..., None])) + col_face_um[None, None, :] * (0.55 + 0.40 * f_id[..., None])
    streak = np.clip(f_rachis * 0.74 + f_tip * 0.56, 0.0, 1.0)
    rgb = rgb * (1.0 - streak[..., None] * 0.52) + col_face_hi[None, None, :] * (streak[..., None] * 0.52)

    # Subtle brooding supraorbital brow depth (no stark helmet mask!)
    brow_mask = _smoothstep(0.42, 0.14, ventral) * _smoothstep(0.45, 0.78, v)
    rgb = rgb * (1.0 - brow_mask[..., None] * 0.18) + col_crown_dk[None, None, :] * (brow_mask[..., None] * 0.18)

    # Pale buff feathered chin/upper throat (u near 0.5, posterior half v < 0.65)
    chin_mask = _smoothstep(0.58, 0.88, ventral) * _smoothstep(0.68, 0.18, v)
    rgb = rgb * (1.0 - chin_mask[..., None] * 0.78) + col_chin_bf[None, None, :] * (chin_mask[..., None] * 0.78)

    # Wrinkled dusky lore skin strictly anterior between eye & cere (v > 0.74)
    lore_mask = _smoothstep(0.72, 0.92, v + (macro - 0.5) * 0.07) * _smoothstep(0.84, 0.25, ventral)
    lore_col = col_lore_cr[None, None, :] * (1.0 - wrinkle_h[..., None]) + col_lore_sk[None, None, :] * wrinkle_h[..., None]
    rgb = rgb * (1.0 - lore_mask[..., None] * 0.72) + lore_col * (lore_mask[..., None] * 0.72)

    ao = np.where(lore_mask > 0.5, 0.76 + 0.24 * wrinkle_h, 0.66 + 0.34 * f_ao)
    rgb = np.clip(rgb * ao[..., None], 0.0, 255.0).astype(np.uint8)

    height = f_h * (1.0 - lore_mask) + wrinkle_h * lore_mask
    normal_rgb = _height_to_normal_rgb(height, strength=3.4)

    albedo_out = os.path.join(TEX_DIR, "terabird_face_albedo.png")
    normal_out = os.path.join(TEX_DIR, "terabird_face_normal.png")
    _save_png_rgb(albedo_out, rgb)
    _save_png_rgb(normal_out, normal_rgb)
    print(f"[TEX OK] {albedo_out}, {normal_out}")


def generate_beak_keratin_maps(size=1024):
    """
    Generates 1024x1024 portrait-faithful hatchet-beak keratin rhamphotheca maps:
      - terabird_beak_albedo.png
      - terabird_beak_normal.png
    UV layout (v=0 at posterior cere/cranial root -> v=1.0 at razor obsidian hook tip!):
      PIL/array row 0 corresponds to UV v=1.0 (hook tip), row size-1 corresponds to UV v=0.0 (cere base).
    """
    u = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)[:, None]

    # Dorsal culmen ridge is at u=0.0 & 1.0; tomial cutting edge is around u=0.32 & 0.68
    dorsal = np.abs(2.0 * u - 1.0)  # 1 at dorsal culmen, 0 at ventral midline

    # 1. Portrait-faithful color transition along beak length v (0=base -> 1=hook tip):
    #    Weathered dark cere -> streaked warm smoked-horn/umber proximal blade -> dramatic dark obsidian anterior 45% & hook!
    stops = [
        (0.00, "#423428"),  # Posterior wrinkled cere junction
        (0.10, "#7f6850"),  # Weathered warm horn-taupe cere transition
        (0.24, "#947a5e"),  # Sun-weathered smoked-ochre proximal blade (portrait!)
        (0.40, "#685442"),  # Deepening striated umber-slate mid-beak
        (0.54, "#353232"),  # Dramatic transition into dark charcoal anterior arch
        (0.68, "#1e2024"),  # Glossy gunmetal-obsidian curved front blade
        (0.86, "#14161a"),  # Deep obsidian-black piercing hook
        (1.00, "#0c0d10"),  # Razor black needle apex
    ]
    base_rgb = _gradient_1d(v, stops)

    # 2. Longitudinal keratin growth fibers & flutes running from base (v=0) to hook (v=1)
    warp = (_tileable_fbm(size, base_freq=6, octaves=3, seed=811) - 0.5) * 0.025
    flute_coarse = _tileable_value_noise_rect(size, size, 12, 96, seed=823)
    flute_fine = _tileable_value_noise_rect(size, size, 24, 240, seed=839)
    # Subtle transverse keratin growth rings (stronger near proximal half)
    growth_rings = 0.5 + 0.5 * np.sin((v * 26.0 + warp * 8.0) * math.pi * 2.0)
    mottle = _tileable_fbm(size, base_freq=10, octaves=4, seed=857)

    # Weathered pale-horn streaks along mid-culmen & dark horn grain crevices
    col_horn_hi = _hex_rgb("#d4be9f")
    col_horn_dk = _hex_rgb("#261d17")
    col_slate_hi = _hex_rgb("#525864")

    streak_val = 0.55 * flute_coarse + 0.45 * flute_fine
    mid_zone = _smoothstep(0.04, 0.16, v) * _smoothstep(0.84, 0.48, v)
    hi_streak = _smoothstep(0.56, 0.88, streak_val) * mid_zone
    dk_streak = _smoothstep(0.44, 0.14, streak_val) * (0.55 + 0.45 * mid_zone)

    rgb = base_rgb * (1.0 - hi_streak[..., None] * 0.46) + col_horn_hi[None, None, :] * (hi_streak[..., None] * 0.46)
    rgb = rgb * (1.0 - dk_streak[..., None] * 0.50) + col_horn_dk[None, None, :] * (dk_streak[..., None] * 0.50)

    # Pale weathered dorsal culmen ridge wear (catches top specular light just like portrait!)
    culmen_wear = _smoothstep(0.76, 0.98, dorsal) * _smoothstep(0.10, 0.30, v) * _smoothstep(0.90, 0.55, v)
    rgb = rgb * (1.0 - culmen_wear[..., None] * 0.32) + col_horn_hi[None, None, :] * (culmen_wear[..., None] * 0.32)

    # Subtle polished slate-blue keratin sheen on the dark obsidian hook (v > 0.65)
    hook_sheen = _smoothstep(0.62, 0.88, v) * _smoothstep(0.50, 0.86, streak_val)
    rgb = rgb * (1.0 - hook_sheen[..., None] * 0.30) + col_slate_hi[None, None, :] * (hook_sheen[..., None] * 0.30)

    # Subtle weathered cere wrinkling at very base (v < 0.14)
    cere_mask = _smoothstep(0.16, 0.02, v)
    cere_wrinkles = _tileable_value_noise_rect(size, size, 64, 48, seed=877)

    # 3. Diagonal hunting battle scratches & prey-bone wear gouges across beak blade!
    rng = np.random.default_rng(883)
    scratch_depth = np.zeros((size, size), dtype=np.float32)
    scratch_rim = np.zeros((size, size), dtype=np.float32)
    for _ in range(28):
        u0 = rng.uniform(0.06, 0.94)
        v0 = rng.uniform(0.14, 0.86)
        ang = rng.uniform(-1.1, 1.1)
        length = rng.uniform(0.04, 0.14)
        width = rng.uniform(0.0018, 0.0042)
        dx = math.cos(ang)
        dy = math.sin(ang)
        # Signed distance to finite line segment in UV
        du = u - u0
        dv = v - v0
        proj = np.clip((du * dx + dv * dy) / length, 0.0, 1.0)
        perp = np.abs(du * (-dy) + dv * dx)
        along_env = np.sin(proj * math.pi)
        gouge = _smoothstep(width, width * 0.15, perp) * along_env
        rim = _smoothstep(width * 2.4, width * 0.9, perp) * along_env * (1.0 - gouge)
        scratch_depth = np.maximum(scratch_depth, gouge)
        scratch_rim = np.maximum(scratch_rim, rim)

    rgb = rgb * (1.0 - scratch_rim[..., None] * 0.36) + col_horn_hi[None, None, :] * (scratch_rim[..., None] * 0.36)
    rgb = rgb * (1.0 - scratch_depth[..., None] * 0.62) + col_horn_dk[None, None, :] * (scratch_depth[..., None] * 0.62)

    # Organic tonal mottling
    rgb = np.clip(rgb * (0.90 + 0.20 * mottle[..., None]), 0.0, 255.0).astype(np.uint8)

    height = np.clip(
        0.46
        + 0.24 * (streak_val - 0.5)
        + 0.12 * (growth_rings - 0.5) * (1.0 - v * 0.55)
        + 0.14 * (cere_wrinkles - 0.5) * cere_mask
        + 0.10 * scratch_rim
        - 0.34 * scratch_depth,
        0.0,
        1.0,
    )
    normal_rgb = _height_to_normal_rgb(height, strength=3.0)

    albedo_out = os.path.join(TEX_DIR, "terabird_beak_albedo.png")
    normal_out = os.path.join(TEX_DIR, "terabird_beak_normal.png")
    _save_png_rgb(albedo_out, rgb)
    _save_png_rgb(normal_out, normal_rgb)
    print(f"[TEX OK] {albedo_out}, {normal_out}")


def generate_vane_feather_maps(size=512):
    """
    Generates 512x512 dedicated individual 3D vane-feather PBR maps for sculpted
    occipital crown crest plumes, layered folded wing remiges, and rudder tail rectrices:
      - terabird_feather_albedo.png
      - terabird_feather_normal.png
    UV layout:
      u in [0, 1]: u = 0.5 is central raised rachis (quill shaft), u = 0/1 are outer vane edges.
      v in [0, 1]: v = 0.0 is feather quill root -> v = 1.0 is tapered lanceolate feather tip!
    """
    u = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)[:, None]

    dist_mid = np.abs(u - 0.5) * 2.0  # 0 at rachis -> 1 at outer vane edges

    # Central tapered rachis quill shaft
    rachis_w = 0.075 * (1.0 - v * 0.72)
    rachis_mask = _smoothstep(rachis_w, rachis_w * 0.12, dist_mid)

    # Diagonal parallel barbs sweeping outward & tipward at ~34 degrees from central shaft
    noise_w = (_tileable_fbm(size, base_freq=8, octaves=3, seed=911) - 0.5) * 0.04
    barb_coord = v * 46.0 - dist_mid * 24.0 + noise_w * 12.0
    barb_primary = 0.5 + 0.5 * np.sin(barb_coord * math.pi * 2.0)
    barb_fine = 0.5 + 0.5 * np.sin(barb_coord * math.pi * 4.7 + 1.3)
    barbs = 0.62 * barb_primary + 0.38 * barb_fine

    # Subtle realistic barb-aligned splits near outer vane edge
    split_coord = (v * 18.0 - dist_mid * 9.5) * (2.0 * math.pi)
    notch = _smoothstep(0.74, 0.98, dist_mid) * _smoothstep(0.92, 0.99, np.sin(split_coord))

    # Color palette matching portrait crest plumes + Cariama cristata banded rectrices!
    # Rich espresso-umber root -> warm bronze-chestnut mid vane -> dark subterminal band -> pale tawny tip!
    stops = [
        (0.00, "#241912"),  # Deep espresso feather root
        (0.24, "#4b3626"),  # Rich warm umber vane body
        (0.56, "#634934"),  # Warm bronze-brown mid-feather
        (0.76, "#281c14"),  # Bold dark subterminal raptor/seriema band
        (0.89, "#8e6e4e"),  # Warm ochre-tawny tip transition
        (1.00, "#bfa07a"),  # Pale sun-lit tawny feather tip edge (matches portrait crest!)
    ]
    rgb = _gradient_1d(v, stops)

    # Darker inner vane near shaft, subtly warmer outer vane rim
    col_rachis = _hex_rgb("#a88b68")
    col_barb_dk = _hex_rgb("#1c130d")
    col_barb_hi = _hex_rgb("#a68866")

    # Cryptic subtle dusky barring across mid-vane (v = 0.18..0.70)
    bar_env = _smoothstep(0.12, 0.28, v) * _smoothstep(0.74, 0.58, v)
    bars = _smoothstep(0.45, 0.85, 0.5 + 0.5 * np.sin(v * math.pi * 10.0)) * bar_env
    rgb = rgb * (1.0 - bars[..., None] * 0.28) + col_barb_dk[None, None, :] * (bars[..., None] * 0.28)

    # Crisp barb filament light/dark contrast
    rgb = rgb * (1.0 - (1.0 - barbs[..., None]) * 0.24) + col_barb_dk[None, None, :] * ((1.0 - barbs[..., None]) * 0.24)
    rim_hi = _smoothstep(0.64, 0.98, dist_mid) * barbs
    rgb = rgb * (1.0 - rim_hi[..., None] * 0.28) + col_barb_hi[None, None, :] * (rim_hi[..., None] * 0.28)

    # Central pale-ochre rachis shaft highlight + subtle groove shadow flanking it
    rachis_groove = _smoothstep(rachis_w * 2.1, rachis_w * 0.9, dist_mid) * (1.0 - rachis_mask)
    rgb = rgb * (1.0 - rachis_groove[..., None] * 0.35) + col_barb_dk[None, None, :] * (rachis_groove[..., None] * 0.35)
    rgb = rgb * (1.0 - rachis_mask[..., None] * 0.72) + col_rachis[None, None, :] * (rachis_mask[..., None] * 0.72)

    # Darken notched splits
    rgb = rgb * (1.0 - notch[..., None] * 0.55)
    rgb = np.clip(rgb, 0.0, 255.0).astype(np.uint8)

    height = np.clip(
        0.48
        + 0.36 * rachis_mask
        + 0.18 * (barbs - 0.5) * (1.0 - rachis_mask)
        - 0.10 * rachis_groove
        - 0.22 * notch,
        0.0,
        1.0,
    )
    normal_rgb = _height_to_normal_rgb(height, strength=3.4)

    albedo_out = os.path.join(TEX_DIR, "terabird_feather_albedo.png")
    normal_out = os.path.join(TEX_DIR, "terabird_feather_normal.png")
    _save_png_rgb(albedo_out, rgb)
    _save_png_rgb(normal_out, normal_rgb)
    print(f"[TEX OK] {albedo_out}, {normal_out}")


def generate_tarsus_scute_maps(size=1024):
    """
    Generates 1024x1024 photorealistic cursorial avian tarsometatarsus & toe podotheca maps:
      - terabird_tarsus_albedo.png
      - terabird_tarsus_normal.png
    Anatomical detail (cassowary / secretary bird / seriema / harpy eagle):
      - Anterior face (u near 0.0/1.0): organically varied, arched, shingle-overlapping
        scutellate armor shields with weathered keratin cracks, bevelled edges, and
        natural breakdown into fine pebbled reticulate joint scales at hock & ankle!
      - Lateral & posterior faces (u ~ 0.25..0.75): multi-scale polygonal reticulate
        scales with fine flexion wrinkles and dusty earthy weathering in interstitial grooves.
      - Weathered dark smoky-slate / warm bronze-umber avian leg tone (zero flat tan bands!).
    """
    u = np.linspace(0.0, 1.0, size, endpoint=False, dtype=np.float32)[None, :]
    v = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)[:, None]

    # 1 at anterior shin / dorsal toe centerline (u=0/1), 0 at posterior tendon face (u=0.5)
    anterior = np.abs(2.0 * u - 1.0)
    # Organic jagged transition border where anterior scutes meet lateral reticulate scales
    border_noise = (_tileable_fbm(size, base_freq=10, octaves=3, seed=947) - 0.5) * 0.09
    # Joint zones near proximal hock (v > 0.84) & distal trochlea (v < 0.14) break into reticulate pebbles!
    joint_break = _smoothstep(0.08, 0.20, v) * _smoothstep(0.94, 0.80, v)
    scute_band = _smoothstep(0.54, 0.72, anterior + border_noise) * (0.25 + 0.75 * joint_break)

    # 1. Organically varied, arched, overlapping anterior scutellate armor shields!
    # Slight non-uniform vertical plate spacing via smooth low-frequency warps
    v_warp = (_tileable_fbm(size, base_freq=4, octaves=3, seed=941) - 0.5) * 0.032
    # Each shield arches gently upward in the center and curves slightly down at its lateral corners
    lat_dist = np.clip((1.0 - anterior) / 0.44, 0.0, 1.0)
    shield_arch = -0.011 * (lat_dist ** 1.8)
    n_plates = 26.0
    pv = (v + v_warp + shield_arch) * n_plates
    p_idx = np.floor(pv).astype(np.int32)
    p_frac = pv - np.floor(pv)  # 0 at lower overhanging plate rim -> 1 at upper plate root

    # Deterministic per-plate subtle tonal & thickness variation
    rng_p = np.random.default_rng(953)
    plate_lut = rng_p.random(64).astype(np.float32)
    plate_var = plate_lut[p_idx % 64]

    # Realistic shingled roof-tile profile: thick rounded lip at bottom (p_frac ~ 0.12), tucking under upper plate at top!
    lip_bevel = _smoothstep(0.02, 0.16, p_frac) * _smoothstep(0.99, 0.84, p_frac)
    side_bevel = _smoothstep(1.0, 0.74, lat_dist)
    plate_dome = lip_bevel * (0.55 + 0.45 * side_bevel)
    # Shingle ramp: lower lip rides UP over the next plate down!
    plate_shingle = (0.30 + 0.70 * np.power(1.0 - p_frac, 0.75)) * plate_dome
    # Subtle longitudinal keratin micro-cracks & weathered grain across each scute plate
    scute_grain = _tileable_value_noise_rect(size, size, 18, 128, seed=961)
    plate_seam = 1.0 - lip_bevel
    # Shadow cast directly below each overhanging scute lip onto the upper edge of the plate beneath
    under_lip_shadow = _smoothstep(0.72, 0.98, p_frac)

    # 2. Multi-scale pebbled reticulate scales on lateral/posterior skin & joints!
    edge_coarse, _, cell_c = _voronoi_cells(size, 36, 48, seed=967, jitter=0.72)
    edge_fine, _, cell_f = _voronoi_cells(size, 68, 86, seed=977, jitter=0.74)
    # Finer granular pebbles right over the flexible posterior tendon & joint bends
    fine_zone = np.clip(_smoothstep(0.42, 0.14, anterior) + (1.0 - joint_break) * 0.75, 0.0, 1.0)
    retic_dome_c = _smoothstep(0.03, 0.22, edge_coarse)
    retic_dome_f = _smoothstep(0.03, 0.24, edge_fine)
    retic_dome = retic_dome_c * (1.0 - fine_zone * 0.65) + retic_dome_f * (fine_zone * 0.65)
    cell_var = cell_c * (1.0 - fine_zone * 0.5) + cell_f * (fine_zone * 0.5)

    # Subtle horizontal skin flexion creases around hock & distal ankle
    flex_crease = (0.5 + 0.5 * np.sin((v * 54.0 + v_warp * 10.0) * math.pi * 2.0)) * (1.0 - joint_break * 0.85)
    retic_h = np.clip(0.24 + 0.56 * retic_dome + 0.12 * cell_var - 0.10 * (1.0 - flex_crease), 0.0, 1.0)

    scute_h = np.clip(0.18 + 0.74 * plate_shingle + 0.08 * (scute_grain - 0.5) + 0.06 * plate_var, 0.0, 1.0)
    height = retic_h * (1.0 - scute_band) + scute_h * scute_band
    crevice = (1.0 - retic_dome) * (1.0 - scute_band) + np.clip(plate_seam * 0.85 + under_lip_shadow * 0.32, 0.0, 1.0) * scute_band

    macro = _tileable_fbm(size, base_freq=6, octaves=4, seed=991)
    dirt = _tileable_fbm(size, base_freq=14, octaves=3, seed=997)

    # Photorealistic weathered dark smoky-umber / slate-bronze raptor leg coloration (harmonizes with plumage!)
    col_groove   = _hex_rgb("#191410")   # Deep earthy grime inside interstitial scale crevices
    col_retic_dk = _hex_rgb("#342b22")   # Dark smoky-umber reticulate skin
    col_retic_hi = _hex_rgb("#544637")   # Weathered bronze-taupe pebble crowns
    col_scute_dk = _hex_rgb("#493d2f")   # Smoked horn-bronze anterior armor plate base
    col_scute_hi = _hex_rgb("#7c6a53")   # Worn dusty-ochre scute ridges & edges
    col_joint_dk = _hex_rgb("#2a221b")   # Slightly darker weathered skin over hock/ankle joints

    retic_rgb = col_retic_dk[None, None, :] * (1.0 - (0.55 * cell_var + 0.45 * macro)[..., None]) + col_retic_hi[None, None, :] * ((0.55 * cell_var + 0.45 * macro)[..., None])
    scute_t = np.clip(0.45 * plate_shingle + 0.30 * plate_var + 0.25 * scute_grain, 0.0, 1.0)
    scute_rgb = col_scute_dk[None, None, :] * (1.0 - scute_t[..., None]) + col_scute_hi[None, None, :] * scute_t[..., None]

    rgb = retic_rgb * (1.0 - scute_band[..., None]) + scute_rgb * scute_band[..., None]
    # Subtle darker joint weathering & earthy dust mottling near lower foot/ankle
    rgb = rgb * (1.0 - (1.0 - joint_break[..., None]) * 0.26) + col_joint_dk[None, None, :] * ((1.0 - joint_break[..., None]) * 0.26)
    rgb = rgb * (0.86 + 0.26 * dirt[..., None])
    # Natural interstitial occlusion (crisp beveled keratin shields, zero dark zebra stripes!)
    rgb = rgb * (1.0 - crevice[..., None] * 0.48) + col_groove[None, None, :] * (crevice[..., None] * 0.48)
    rgb = np.clip(rgb, 0.0, 255.0).astype(np.uint8)

    normal_rgb = _height_to_normal_rgb(height, strength=4.2)

    albedo_out = os.path.join(TEX_DIR, "terabird_tarsus_albedo.png")
    normal_out = os.path.join(TEX_DIR, "terabird_tarsus_normal.png")
    _save_png_rgb(albedo_out, rgb)
    _save_png_rgb(normal_out, normal_rgb)
    print(f"[TEX OK] {albedo_out}, {normal_out}")


def generate_plantar_pad_maps(size=512):
    """Generates 512x512 spiculate pebbled raptor plantar sole & toe cushion maps."""
    edge_d, _, cell_h = _voronoi_cells(size, 56, 56, seed=1013, jitter=0.76)
    papilla = _smoothstep(0.02, 0.26, edge_d)
    macro = _tileable_fbm(size, base_freq=8, octaves=3, seed=1019)

    col_deep = _hex_rgb("#1c1612")
    col_pad  = _hex_rgb("#3e342a")
    col_tip  = _hex_rgb("#685a49")

    t = np.clip(0.55 * papilla + 0.25 * cell_h + 0.20 * macro, 0.0, 1.0)
    rgb = col_pad[None, None, :] * (1.0 - t[..., None]) + col_tip[None, None, :] * t[..., None]
    rgb = rgb * (1.0 - (1.0 - papilla[..., None]) * 0.68) + col_deep[None, None, :] * ((1.0 - papilla[..., None]) * 0.68)
    rgb = np.clip(rgb, 0.0, 255.0).astype(np.uint8)

    height = np.clip(0.18 + 0.68 * papilla + 0.14 * cell_h, 0.0, 1.0)
    normal_rgb = _height_to_normal_rgb(height, strength=4.4)

    albedo_out = os.path.join(TEX_DIR, "terabird_plantar_albedo.png")
    normal_out = os.path.join(TEX_DIR, "terabird_plantar_normal.png")
    _save_png_rgb(albedo_out, rgb)
    _save_png_rgb(normal_out, normal_rgb)
    print(f"[TEX OK] {albedo_out}, {normal_out}")


def generate_claw_maps(size=512):
    """Generates 512x512 weathered dark horn-to-obsidian fluted keratin talon maps."""
    v = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)[:, None]
    stops = [
        (0.00, "#4c3e31"),  # Weathered horn cuticle root blending out of ungual sheath
        (0.22, "#2f2722"),  # Smoked dark horn transition
        (0.55, "#1b1a1c"),  # Dark slate-obsidian mid-talon
        (1.00, "#0f1012"),  # Razor dark obsidian needle apex
    ]
    rgb = _gradient_1d(v, stops)
    flutes = _tileable_value_noise_rect(size, size, 12, 112, seed=1031)
    rings = 0.5 + 0.5 * np.sin(v * math.pi * 28.0)
    wear = _tileable_fbm(size, base_freq=10, octaves=3, seed=1039)
    col_hi = _hex_rgb("#786a5a")
    rgb = rgb * (1.0 - flutes[..., None] * 0.26) + col_hi[None, None, :] * (flutes[..., None] * 0.26 * (1.0 - v[..., None] * 0.35))
    rgb = np.clip(rgb * (0.90 + 0.20 * wear[..., None]), 0.0, 255.0).astype(np.uint8)

    height = np.clip(0.5 + 0.28 * (flutes - 0.5) + 0.16 * (rings - 0.5) * (1.0 - v * 0.45), 0.0, 1.0)
    normal_rgb = _height_to_normal_rgb(height, strength=3.0)

    albedo_out = os.path.join(TEX_DIR, "terabird_claw_albedo.png")
    normal_out = os.path.join(TEX_DIR, "terabird_claw_normal.png")
    _save_png_rgb(albedo_out, rgb)
    _save_png_rgb(normal_out, normal_rgb)
    print(f"[TEX OK] {albedo_out}, {normal_out}")


def generate_oral_mucosa_maps(size=512):
    """Generates 512x512 wet crimson-rose avian palate & tongue mucosa maps."""
    v = np.linspace(1.0, 0.0, size, endpoint=False, dtype=np.float32)[:, None]
    stops = [
        (0.00, "#4d151b"),
        (0.48, "#7e252e"),
        (1.00, "#5c1820"),
    ]
    rgb = _gradient_1d(v, stops)
    pap = _tileable_value_noise_rect(size, size, 96, 96, seed=1087)
    vein = _tileable_fbm(size, base_freq=8, octaves=3, seed=1103)
    col_hi = _hex_rgb("#b84b56")
    rgb = rgb * (1.0 - pap[..., None] * 0.22) + col_hi[None, None, :] * (pap[..., None] * 0.22)
    rgb = np.clip(rgb * (0.88 + 0.24 * vein[..., None]), 0.0, 255.0).astype(np.uint8)
    height = np.clip(0.55 * pap + 0.45 * vein, 0.0, 1.0)
    normal_rgb = _height_to_normal_rgb(height, strength=2.4)

    albedo_out = os.path.join(TEX_DIR, "terabird_mucosa_albedo.png")
    normal_out = os.path.join(TEX_DIR, "terabird_mucosa_normal.png")
    _save_png_rgb(albedo_out, rgb)
    _save_png_rgb(normal_out, normal_rgb)
    print(f"[TEX OK] {albedo_out}, {normal_out}")


def generate_eye_iris_map(size=256):
    """Generates 256x256 blazing golden-amber radial raptor iris matched to terabird.png."""
    cx = cy = size * 0.5
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    dx = xx - cx
    dy = yy - cy
    dist = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    r_norm = np.clip((dist - size * 0.06) / (size * 0.44), 0.0, 1.0)

    stops = [
        (0.00, "#fef3c7"),  # Bright sunlit inner iris ring around pupil
        (0.22, "#fbbf24"),  # Piercing golden-amber raptor iris
        (0.54, "#d97706"),  # Rich burnt-amber mid-iris
        (0.80, "#92400e"),  # Deep tawny-amber outer band
        (0.92, "#2e1608"),  # Crisp dark limbal ring
        (1.00, "#100804"),  # Shadowed sclera border
    ]
    rgb = _gradient_1d(r_norm, stops)

    # Crisp radial raptor iris fibers
    fibers = 0.5 + 0.5 * np.sin(ang * 44.0 + r_norm * 5.0)
    fibers2 = 0.5 + 0.5 * np.sin(ang * 88.0 - r_norm * 8.0)
    radial_str = (0.62 * fibers + 0.38 * fibers2) * _smoothstep(0.08, 0.24, r_norm) * _smoothstep(0.92, 0.72, r_norm)
    col_gold = _hex_rgb("#fde68a")
    col_dark = _hex_rgb("#451a03")
    rgb = rgb * (1.0 - radial_str[..., None] * 0.24) + col_gold[None, None, :] * (radial_str[..., None] * 0.24)
    dark_ring = (1.0 - radial_str) * 0.16 * _smoothstep(0.25, 0.75, r_norm)
    rgb = rgb * (1.0 - dark_ring[..., None]) + col_dark[None, None, :] * dark_ring[..., None]
    rgb = np.clip(rgb, 0.0, 255.0).astype(np.uint8)

    out = os.path.join(TEX_DIR, "terabird_iris_albedo.png")
    _save_png_rgb(out, rgb)
    print(f"[TEX OK] {out}")


def main():
    generate_body_plumage_maps()
    generate_face_plumage_maps()
    generate_beak_keratin_maps()
    generate_vane_feather_maps()
    generate_tarsus_scute_maps()
    generate_plantar_pad_maps()
    generate_claw_maps()
    generate_oral_mucosa_maps()
    generate_eye_iris_map()


if __name__ == "__main__":
    main()
