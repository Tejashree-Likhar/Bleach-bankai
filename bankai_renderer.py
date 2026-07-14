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
    """Kamishini no Yari - a big wide tree, sliced by a lightning-fast extending blade."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]
    cx, cy = rect.center

    trunk_top = (cx, cy - 60)
    trunk_bottom = (cx, cy + 200)
    pygame.draw.line(surface, (95, 65, 40), trunk_bottom, trunk_top, 22)
    for i in range(7):
        bx = cx + (i - 3) * 50
        by = cy - 60 - abs(i - 3) * 16
        pygame.draw.line(surface, (95, 65, 40), (cx, cy - 60), (bx, by - 20), 9)
        pygame.draw.circle(surface, (70, 125, 65), (int(bx), int(by - 56)), 58)

    phase = (t * 1.0) % 1.0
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


# ------------------------------------------------------------ petal cloud --
def _draw_petal_cloud(surface, bankai, rect, t):
    """Senbonzakura Kageyoshi - katana rows on both edges, wind-blown petals through the gap."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]

    rows = 7
    spacing = rect.height / (rows + 1)
    for i in range(rows):
        y = rect.top + spacing * (i + 1)
        _draw_single_sword(surface, rect.left + 40, y, -90, 150, (45, 45, 50), secondary)
        _draw_single_sword(surface, rect.right - 40, y, -90, 150, (45, 45, 50), secondary)

    for i in range(8):
        x = rect.left + rect.width * (i + 0.5) / 8 + math.sin(t + i) * 18
        glow = pygame.Surface((5, rect.height), pygame.SRCALPHA)
        glow.fill((*secondary, 35))
        surface.blit(glow, (x, rect.top))

    _scatter_particles(surface, rect, 220, [primary, secondary], t,
                        mode="wind_left", speed=100, size_range=(6, 13), seed=2)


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


# --------------------------------------------------------- skeletal beast --
def _draw_skeletal_gauntlet(surface, bankai, rect, t):
    """Sou Zabimaru - one white baboon+snake body; fine red sparks swirl both behind and in front of it."""
    secondary = bankai["secondary_color"]
    body_color = (250, 250, 245)
    cx, cy = rect.center

    spark_colors = [secondary, (255, 110, 110)]
    _scatter_particles(surface, rect, 260, spark_colors, t, mode="orbit", size_range=(1, 2), seed=4)
    _scatter_particles(surface, rect, 160, spark_colors, t, mode="sparkle", size_range=(1, 2), seed=14)

    pygame.draw.ellipse(surface, body_color, pygame.Rect(cx - 60, cy - 40, 120, 120))
    pygame.draw.circle(surface, body_color, (cx, cy - 90), 46)
    pygame.draw.circle(surface, (230, 190, 190), (cx, cy - 78), 26)
    pygame.draw.circle(surface, (20, 20, 20), (cx - 12, cy - 90), 4)
    pygame.draw.circle(surface, (20, 20, 20), (cx + 12, cy - 90), 4)
    pygame.draw.circle(surface, body_color, (cx - 46, cy - 118), 15)
    pygame.draw.circle(surface, body_color, (cx + 46, cy - 118), 15)

    # the snake tail is the same white/cream - one joined body, not two colors
    pts = []
    for i in range(16):
        tx = cx + 70 + i * 11
        ty = cy + 40 + math.sin(t * 2 + i * 0.6) * 20 - i * 2
        pts.append((tx, ty))
    pygame.draw.lines(surface, body_color, False, pts, 9)
    hx, hy = pts[-1]
    pygame.draw.circle(surface, body_color, (int(hx), int(hy)), 13)
    pygame.draw.circle(surface, (20, 20, 20), (int(hx) + 4, int(hy) - 4), 2)
    pygame.draw.line(surface, secondary, (hx + 8, hy + 3), (hx + 18, hy + 8), 2)

    # foreground sparks - drawn in front of the body for depth
    _scatter_particles(surface, rect, 120, spark_colors, t, mode="orbit", size_range=(1, 2), seed=21)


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


# ----------------------------------------------------------- shadow stage -
def _draw_shadow_stage(surface, bankai, rect, t):
    """Katen Kyokotsu: Karamatsu Shinju - seated figure whose shadow keeps crawling outward."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]
    tendril_color = tuple(min(255, c + 55) for c in secondary)
    cx = rect.centerx
    base_y = rect.centery + 70

    _glow(surface, (cx, base_y - 40), 170, secondary, 65)

    rnd = random.Random(3)
    n = 16
    cycle = 3.2
    growth_time = 2.0
    for i in range(n):
        angle = rnd.uniform(-65, 65) if i % 2 == 0 else rnd.uniform(115, 245)
        length = rnd.uniform(160, rect.width * 0.46)
        delay = (i / n) * cycle * 0.75
        elapsed = (t - delay) % cycle
        prog = max(0.0, min(1.0, elapsed / growth_time))
        if prog <= 0.01:
            continue
        ang_rad = math.radians(angle)
        segs = 7
        cur_len = length * prog
        pts = [(cx, base_y)]
        for s in range(1, segs + 1):
            frac = s / segs
            dist = cur_len * frac
            jitter = math.sin(i * 3 + s * 2) * 10 + math.sin(t * 1.4 + i) * 2
            x = cx + math.cos(ang_rad) * dist + jitter
            y = base_y + math.sin(ang_rad) * dist * 0.32
            pts.append((x, y))
        pygame.draw.lines(surface, tendril_color, False, pts, 5)

    pygame.draw.polygon(surface, (240, 240, 240), [
        (cx - 44, base_y), (cx + 44, base_y), (cx + 28, base_y - 78), (cx - 28, base_y - 78)
    ])
    pygame.draw.polygon(surface, primary, [
        (cx - 28, base_y - 78), (cx + 28, base_y - 78), (cx + 20, base_y - 112), (cx - 20, base_y - 112)
    ])
    pygame.draw.circle(surface, (230, 200, 190), (cx, base_y - 128), 20)
    pygame.draw.line(surface, (190, 25, 35), (cx - 44, base_y - 22), (cx + 44, base_y - 34), 5)

    for i in range(6):
        sy = base_y - 155 - i * 10 - math.sin(t * 3 + i) * 4
        pygame.draw.circle(surface, (170, 15, 15), (cx + (i % 3 - 1) * 6, int(sy)), 2)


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
    "skeletal_gauntlet": _draw_skeletal_gauntlet,
    "ice_maiden": _draw_ice_maiden,
    "shadow_stage": _draw_shadow_stage,
    "giant_woman": _draw_giant_woman,
}
