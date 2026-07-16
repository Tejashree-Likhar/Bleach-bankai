"""
Draws the centerpiece visual for a Bankai.

If a matching file exists in assets/images/ (see bankai['image_file'])
it is loaded, scaled and used directly. Otherwise a stylized procedural
graphic is drawn using pygame primitives, built to loosely echo the
described pattern for each Bankai (rows of swords, falling snow, a
seated figure with spreading shadow, a particle-formed princess with
an orbiting aura, etc). The visual now spans the full screen so these
patterns can spread out properly. Drop your own art into
assets/images/ with the exact filename from bankai_data.py to upgrade
any entry at any time.
"""

import math
import os
import random
import pygame

ASSET_DIR = os.path.join(os.path.dirname(__file__), "assets", "images")

_image_cache = {}
_shape_point_cache = {}


def _load_image(filename):
    if filename in _image_cache:
        return _image_cache[filename]
    path = os.path.join(ASSET_DIR, filename)
    img = None
    if os.path.isfile(path):
        try:
            img = pygame.image.load(path).convert_alpha()
        except pygame.error:
            img = None
    _image_cache[filename] = img
    return img


def draw_bankai_visual(surface, bankai, rect, t):
    """rect = pygame.Rect area the visual should fill (usually the full screen)."""
    img = _load_image(bankai["image_file"])
    if img is not None:
        _draw_image(surface, img, rect)
        return

    shape = bankai["shape"]
    handler = _SHAPE_HANDLERS.get(shape, _draw_fallback)
    handler(surface, bankai, rect, t)


def _draw_image(surface, img, rect):
    iw, ih = img.get_size()
    scale = min(rect.width / iw, rect.height / ih)
    new_size = (max(1, int(iw * scale)), max(1, int(ih * scale)))
    scaled = pygame.transform.smoothscale(img, new_size)
    pos = (rect.centerx - new_size[0] // 2, rect.centery - new_size[1] // 2)
    surface.blit(scaled, pos)


# --------------------------------------------------------------- helpers --
def _glow(surface, center, radius, color, alpha=90):
    s = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(s, (*color, alpha), (radius, radius), radius)
    surface.blit(s, (center[0] - radius, center[1] - radius))


def _draw_petal(surface, x, y, size, color, angle=0, alpha=235):
    """A proper 5-point petal shape (notch at the tip) instead of a plain diamond."""
    w, h = size * 2.4, size * 3.2
    pad = 4
    s = pygame.Surface((int(w + pad), int(h + pad)), pygame.SRCALPHA)
    cx, cy = s.get_width() / 2, s.get_height() / 2
    notch = h * 0.14
    pts = [
        (cx, cy - h / 2 + notch),
        (cx - w / 2, cy - h / 2 + notch * 2.2),
        (cx - w / 2 * 0.65, cy + h / 2 * 0.55),
        (cx, cy + h / 2),
        (cx + w / 2 * 0.65, cy + h / 2 * 0.55),
        (cx + w / 2, cy - h / 2 + notch * 2.2),
    ]
    pygame.draw.polygon(s, (*color, alpha), pts)
    highlight = tuple(min(255, c + 45) for c in color)
    pygame.draw.circle(s, (*highlight, int(alpha * 0.5)), (int(cx), int(cy)), max(2, int(size * 0.4)))
    rotated = pygame.transform.rotate(s, angle)
    surface.blit(rotated, (x - rotated.get_width() / 2, y - rotated.get_height() / 2))


def _draw_snowflake(surface, x, y, size, color):
    for ang in range(0, 360, 60):
        rad = math.radians(ang)
        ex, ey = x + math.cos(rad) * size, y + math.sin(rad) * size
        pygame.draw.line(surface, color, (x, y), (ex, ey), 1)


def _scatter_particles(surface, rect, count, colors, t, mode="sparkle",
                        speed=60, size_range=(1, 3), seed=1):
    rnd = random.Random(seed)
    cx, cy = rect.center
    max_dist = min(rect.width, rect.height) * 0.46
    for i in range(count):
        base_x = rnd.uniform(rect.left, rect.right)
        base_y = rnd.uniform(rect.top, rect.bottom)
        size = rnd.uniform(*size_range)
        color = colors[i % len(colors)]

        if mode == "fall":
            y = (base_y + t * speed) % rect.height + rect.top
            x = base_x + math.sin(t * 2 + i) * 8
            pygame.draw.circle(surface, color, (int(x), int(y)), max(1, int(size)))

        elif mode == "wind_left":
            x = (base_x - t * speed) % rect.width + rect.left
            y = base_y + math.sin(t * 1.5 + i) * 14
            _draw_petal(surface, x, y, size, color, angle=180 + math.sin(t + i) * 20)

        elif mode == "drift":
            # each particle drifts in its own fixed direction and wraps around,
            # giving an ambient field that continuously covers the whole screen
            ang = i * 2.399963  # golden angle -> evenly spread directions
            dx = math.cos(ang) * speed
            dy = math.sin(ang) * speed
            x = (base_x + dx * t) % rect.width + rect.left
            y = (base_y + dy * t) % rect.height + rect.top
            pygame.draw.circle(surface, color, (int(x), int(y)), max(1, int(size)))

        elif mode == "orbit":
            angle = t * 1.1 + i * 0.61
            dist = rnd.uniform(20, max_dist)
            x = cx + math.cos(angle) * dist
            y = cy + math.sin(angle) * dist * 0.6
            pygame.draw.circle(surface, color, (int(x), int(y)), max(1, int(size)))

        else:  # gentle in-place sparkle
            x = base_x + math.sin(t * 3 + i) * 3
            y = base_y + math.cos(t * 3 + i) * 3
            pygame.draw.circle(surface, color, (int(x), int(y)), max(1, int(size)))


def _draw_single_sword(surface, x, y, angle_deg, length, primary, secondary):
    rad = math.radians(angle_deg)
    dx, dy = math.cos(rad), math.sin(rad)
    blade_frac = 0.72
    tip = (x + dx * length * blade_frac, y + dy * length * blade_frac)
    guard = (x, y)
    hilt_end = (x - dx * length * (1 - blade_frac), y - dy * length * (1 - blade_frac))

    pygame.draw.line(surface, primary, guard, tip, 7)
    pygame.draw.line(surface, (35, 35, 35), guard, tip, 2)

    perp = (-dy, dx)
    g1 = (x + perp[0] * 13, y + perp[1] * 13)
    g2 = (x - perp[0] * 13, y - perp[1] * 13)
    pygame.draw.line(surface, secondary, g1, g2, 4)

    pygame.draw.line(surface, (15, 15, 15), guard, hilt_end, 9)
    steps = 5
    for s in range(steps):
        f0, f1 = s / steps, (s + 0.5) / steps
        p0 = (guard[0] + (hilt_end[0] - guard[0]) * f0, guard[1] + (hilt_end[1] - guard[1]) * f0)
        p1 = (guard[0] + (hilt_end[0] - guard[0]) * f1, guard[1] + (hilt_end[1] - guard[1]) * f1)
        pygame.draw.line(surface, secondary, p0, p1, 4)

    for i in range(4):
        cxp = hilt_end[0] - dx * i * 7
        cyp = hilt_end[1] - dy * i * 7
        pygame.draw.circle(surface, (15, 15, 15), (int(cxp), int(cyp)), 2)


def _draw_ice_flower(surface, cx, cy, size, primary, secondary, t):
    wob = math.sin(t * 1.5) * 4
    for angle in (90, 180, 270, 0):
        rad = math.radians(angle)
        tip = (cx + math.cos(rad) * (size + wob), cy + math.sin(rad) * (size + wob))
        perp = (-math.sin(rad), math.cos(rad))
        base_off = size * 0.28
        left = (cx + math.cos(rad) * base_off + perp[0] * size * 0.32,
                cy + math.sin(rad) * base_off + perp[1] * size * 0.32)
        right = (cx + math.cos(rad) * base_off - perp[0] * size * 0.32,
                 cy + math.sin(rad) * base_off - perp[1] * size * 0.32)
        center = (cx, cy)
        pygame.draw.polygon(surface, primary, [tip, left, center, right])
        pygame.draw.polygon(surface, secondary, [tip, left, center, right], 2)


def _get_mask_points(key, width, height, draw_fn, sample_count, step=2):
    """Renders draw_fn onto an offscreen mask once, samples opaque pixel
    positions (relative to center) and caches them so a shape can be
    re-rendered every frame as a stable cloud of particles."""
    if key in _shape_point_cache:
        return _shape_point_cache[key]
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    draw_fn(surf)
    mask = pygame.mask.from_surface(surf, threshold=10)
    pts = []
    for x in range(0, width, step):
        for y in range(0, height, step):
            if mask.get_at((x, y)):
                pts.append((x - width / 2, y - height / 2))
    random.Random(42).shuffle(pts)
    if len(pts) > sample_count:
        pts = pts[:sample_count]
    _shape_point_cache[key] = pts
    return pts


# ---------------------------------------------------------------- swords --
def _draw_sword_slim(surface, bankai, rect, t):
    """Tensa Zangetsu - a hero blade at center plus many more scattered wide across the screen."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]
    cx, cy = rect.center

    _scatter_particles(surface, rect, 220, [primary, secondary], t, size_range=(1, 2))

    _draw_single_sword(surface, cx, cy, -90, 300, primary, secondary)

    rnd = random.Random(11)
    for i in range(16):
        x = rnd.uniform(rect.left + 70, rect.right - 70)
        y = rnd.uniform(rect.top + 70, rect.bottom - 70)
        angle = rnd.uniform(0, 360)
        length = rnd.uniform(110, 230)
        sway = math.sin(t * 1.2 + i) * 2
        _draw_single_sword(surface, x, y, angle + sway, length, primary, secondary)


def _draw_needle_streak(surface, bankai, rect, t):
    """Kamishini no Yari - a wide, branching tree; a fast blade slices it and leaves fall."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]
    cx, cy = rect.center

    trunk_base_y = cy + 210
    trunk_top_y = cy - 10
    trunk_base_w = 90
    trunk_top_w = 46

    pygame.draw.ellipse(surface, (70, 130, 70), pygame.Rect(cx - 260, trunk_base_y - 16, 520, 80))

    # wide solid trunk (tapered trapezoid) with a little organic wobble on the edges
    left_pts, right_pts = [], []
    for s in range(9):
        frac = s / 8
        y = trunk_base_y - frac * (trunk_base_y - trunk_top_y)
        half_w = (trunk_base_w * (1 - frac) + trunk_top_w * frac) / 2
        wobble = math.sin(frac * 5) * 5
        left_pts.append((cx - half_w + wobble, y))
        right_pts.append((cx + half_w + wobble, y))
    pygame.draw.polygon(surface, (105, 78, 50), left_pts + right_pts[::-1])
    for k in range(3):
        bark_pts = [(x + (k - 1) * 14, y) for x, y in left_pts[1:-1]]
        pygame.draw.lines(surface, (85, 60, 38), False, bark_pts, 3)

    # several distinct branches spreading out from the top of the trunk,
    # each ending in its own leafy cluster
    rnd = random.Random(5)
    leaf_tones = [(70, 185, 165), (55, 160, 145), (95, 200, 180), (45, 140, 130), (110, 210, 190)]
    branch_defs = [(-150, -60, 46), (-70, -130, 58), (0, -155, 66), (75, -128, 58), (150, -55, 46)]
    for bi, (bx, by, bsize) in enumerate(branch_defs):
        end_x, end_y = cx + bx, trunk_top_y + by
        mid_x, mid_y = cx + bx * 0.5, trunk_top_y + by * 0.6
        pygame.draw.lines(surface, (95, 70, 45), False,
                           [(cx, trunk_top_y), (mid_x, mid_y), (end_x, end_y)], 10)
        for j in range(4):
            ang = rnd.uniform(0, math.tau)
            dist = rnd.uniform(0, bsize * 0.5)
            lx = end_x + math.cos(ang) * dist
            ly = end_y + math.sin(ang) * dist * 0.6
            r = rnd.uniform(bsize * 0.45, bsize * 0.75)
            pygame.draw.circle(surface, leaf_tones[(bi + j) % len(leaf_tones)], (int(lx), int(ly)), int(r))

    _glow(surface, (cx - 40, trunk_top_y - 160), 110, (210, 255, 245), 55)

    canopy_cx, canopy_cy = cx, trunk_top_y - 100

    phase = (t * 0.7) % 1.0
    if phase < 0.4:
        prog = phase / 0.4
        start = (rect.left + 60, rect.centery - 170)
        end = (rect.right - 60, rect.centery + 190)
        cur = (start[0] + (end[0] - start[0]) * prog, start[1] + (end[1] - start[1]) * prog)

        glow_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.line(glow_surf, (*secondary, 90),
                          (start[0] - rect.left, start[1] - rect.top),
                          (cur[0] - rect.left, cur[1] - rect.top), 16)
        surface.blit(glow_surf, rect.topleft)
        pygame.draw.line(surface, secondary, start, cur, 4)
        _glow(surface, cur, 30, secondary, 170)

        angle = math.degrees(math.atan2(end[1] - start[1], end[0] - start[0]))
        _draw_single_sword(surface, cur[0], cur[1], angle, 110, primary, secondary)
    elif phase < 0.5:
        s = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.line(s, (255, 255, 255, 200),
                          (30, rect.height * 0.28), (rect.width - 30, rect.height * 0.78), 6)
        surface.blit(s, rect.topleft)

    # a handful of leaves fall from the canopy after the slice and gather on the ground
    if phase >= 0.42:
        fall_prog = min(1.0, (phase - 0.42) / 0.5)
        ground_y = trunk_base_y - 6
        lrnd = random.Random(9)
        for i in range(14):
            start_x = canopy_cx + lrnd.uniform(-160, 160)
            start_y = canopy_cy + lrnd.uniform(-50, 50)
            ground_x = cx + lrnd.uniform(-100, 100)
            delay = i * 0.03
            p = max(0.0, min(1.0, (fall_prog - delay) / max(0.05, 1 - delay)))
            ease = p * p * (3 - 2 * p)  # smoothstep
            x = start_x + (ground_x - start_x) * ease + math.sin(t * 6 + i) * 6 * (1 - ease)
            y = start_y + (ground_y - start_y) * ease
            pygame.draw.circle(surface, leaf_tones[i % len(leaf_tones)], (int(x), int(y)), 5)


# ------------------------------------------------------------ petal cloud --
def _draw_blade_pillar(surface, x, base_y, height, width, primary, secondary):
    tip = (x, base_y - height)
    left = (x - width / 2, base_y)
    right = (x + width / 2, base_y)
    pygame.draw.polygon(surface, primary, [tip, left, right])
    pygame.draw.polygon(surface, secondary, [tip, left, right], 2)
    highlight = tuple(min(255, c + 40) for c in secondary)
    pygame.draw.line(surface, highlight, tip, (x, base_y - height * 0.12), 2)


def _draw_petal_cloud(surface, bankai, rect, t):
    """Senbonzakura Kageyoshi - a tight pathway of single blades, open down the middle."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]
    cx = rect.centerx

    n = 12
    front_left_x = rect.left + 24
    back_left_x = cx - 150
    front_right_x = rect.right - 24
    back_right_x = cx + 150

    for i in range(n):
        f = i / (n - 1)
        # first pillar spans the full screen height top to bottom, then shrinks a little each step
        height = rect.height * (1 - f * 0.70)
        width = 22 * (1 - f * 0.5)
        lx = front_left_x + (back_left_x - front_left_x) * f
        rx = front_right_x + (back_right_x - front_right_x) * f
        _draw_blade_pillar(surface, lx, rect.bottom, height, width, primary, secondary)
        _draw_blade_pillar(surface, rx, rect.bottom, height, width, primary, secondary)

    _scatter_particles(surface, rect, 240, [primary, secondary], t,
                        mode="wind_left", speed=100, size_range=(2, 4), seed=2)


# -------------------------------------------------------------- ice dragon -
def _draw_ice_dragon(surface, bankai, rect, t):
    """Daiguren Hyorinmaru - three four-petaled ice flowers, well spaced, snow filling the screen."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]
    cx, cy = rect.center

    _scatter_particles(surface, rect, 280, [secondary, primary], t,
                        mode="fall", speed=55, size_range=(1, 3), seed=3)

    spacing = rect.width * 0.30
    for i, ox in enumerate((-spacing, 0, spacing)):
        _glow(surface, (cx + ox, cy), 100, primary, 55)
        _draw_ice_flower(surface, cx + ox, cy, 78, primary, secondary, t + i)


# ----------------------------------------------------------- ice maiden ---
def _draw_ice_maiden(surface, bankai, rect, t):
    """Hakka no Togame - the whole screen is falling snow, nothing but the blizzard."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]

    _scatter_particles(surface, rect, 320, [secondary, primary], t,
                        mode="fall", speed=75, size_range=(2, 4), seed=5)

    rnd = random.Random(7)
    for i in range(34):
        bx = rnd.uniform(rect.left, rect.right)
        by = (rnd.uniform(0, rect.height) + t * 42) % rect.height + rect.top
        _draw_snowflake(surface, bx, by, 9, secondary)


# ------------------------------------------------------------ giant woman -
def _princess_silhouette(surf):
    """Offscreen-only silhouette used purely to sample particle positions from."""
    w, h = surf.get_size()
    cx, cy = w / 2, h / 2
    white = (255, 255, 255, 255)

    for i in range(26):
        ang = math.radians(-90 + (i - 13) * 12)
        length = h * 0.30 + (i % 4) * 14
        tip = (cx + math.cos(ang) * length, cy - h * 0.30 + math.sin(ang) * length * 0.6)
        base_l = (cx - 8, cy - h * 0.30)
        base_r = (cx + 8, cy - h * 0.30)
        pygame.draw.polygon(surf, white, [tip, base_l, base_r])

    pygame.draw.polygon(surf, white, [
        (cx, cy - h * 0.05), (cx - w * 0.30, cy + h * 0.44), (cx + w * 0.30, cy + h * 0.44)
    ])
    pygame.draw.polygon(surf, white, [
        (cx - w * 0.10, cy - h * 0.05), (cx + w * 0.10, cy - h * 0.05),
        (cx + w * 0.07, cy + h * 0.14), (cx - w * 0.07, cy + h * 0.14)
    ])
    pygame.draw.circle(surf, white, (int(cx), int(cy - h * 0.28)), int(h * 0.075))


def _draw_giant_woman(surface, bankai, rect, t):
    """Kannonbiraki Benihime Aratame - a particle-formed princess with a crimson aura orbiting her."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]
    glow_c = bankai["glow_color"]
    cx, cy = rect.center

    mask_w, mask_h = 320, 440
    pts = _get_mask_points("benihime_princess", mask_w, mask_h, _princess_silhouette, 1100)

    for i, (dx, dy) in enumerate(pts):
        jx = math.sin(t * 2 + i) * 1.4
        jy = math.cos(t * 2 + i * 0.7) * 1.4
        x = cx + dx + jx
        y = cy + dy + jy
        color = glow_c if i % 4 == 0 else primary
        pygame.draw.circle(surface, color, (int(x), int(y)), 2)

    _scatter_particles(surface, rect, 260, [glow_c, secondary], t, mode="orbit", size_range=(1, 3), seed=6)


def _draw_fallback(surface, bankai, rect, t):
    cx, cy = rect.center
    color = bankai.get("primary_color", (200, 200, 200))
    r = 60 + int(10 * math.sin(t * 2))
    pygame.draw.circle(surface, color, (cx, cy), r, 4)


_SHAPE_HANDLERS = {
    "sword_slim": _draw_sword_slim,
    "petal_cloud": _draw_petal_cloud,
    "ice_dragon": _draw_ice_dragon,
    "needle_streak": _draw_needle_streak,
    "ice_maiden": _draw_ice_maiden,
    "giant_woman": _draw_giant_woman,
}
