"""
Draws the centerpiece visual for a Bankai.

If a matching file exists in assets/images/ (see bankai['image_file'])
it is loaded, scaled and used directly. Otherwise a stylized procedural
graphic is drawn using pygame primitives, built to loosely echo the
described pattern for each Bankai (rows of swords, falling snow, a
seated figure with spreading shadow, a princess in a crimson gown,
etc). Drop your own art into assets/images/ with the exact filename
from bankai_data.py to upgrade any entry at any time.
"""

import math
import os
import random
import pygame

ASSET_DIR = os.path.join(os.path.dirname(__file__), "assets", "images")

_image_cache = {}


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
    """rect = pygame.Rect area the visual should be centered/fit inside."""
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


def _draw_petal(surface, x, y, size, color, angle=0, alpha=225):
    s = pygame.Surface((int(size * 3), int(size * 3)), pygame.SRCALPHA)
    pts = [(size * 1.5, 0), (size * 3, size * 1.5), (size * 1.5, size * 3), (0, size * 1.5)]
    pygame.draw.polygon(s, (*color, alpha), pts)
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
    max_dist = min(rect.width, rect.height) * 0.42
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


# ---------------------------------------------------------------- swords --
def _draw_sword_slim(surface, bankai, rect, t):
    """Tensa Zangetsu - several black/red blades, some standing, some lying."""
    cx, cy = rect.center
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]

    _scatter_particles(surface, rect, 60, [primary, secondary], t, size_range=(1, 2))

    swords = [
        (0, 30, -90, 260),      # main standing blade, center
        (-160, 100, 12, 190),   # lying, lower-left
        (150, 80, -18, 200),    # lying, lower-right
        (-95, -130, -65, 170),  # angled, upper-left
        (115, -140, 60, 150),   # angled, upper-right
    ]
    for dx, dy, angle, length in swords:
        sway = math.sin(t + dx * 0.02) * 2
        _draw_single_sword(surface, cx + dx, cy + dy, angle + sway, length, primary, secondary)


def _draw_needle_streak(surface, bankai, rect, t):
    """Kamishini no Yari - a tree, sliced by a lightning-fast extending blade."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]
    cx, cy = rect.center

    trunk_top = (cx, cy - 30)
    trunk_bottom = (cx, rect.bottom - 20)
    pygame.draw.line(surface, (95, 65, 40), trunk_bottom, trunk_top, 14)
    for i in range(5):
        bx = cx + (i - 2) * 28
        by = cy - 30 - abs(i - 2) * 8
        pygame.draw.line(surface, (95, 65, 40), (cx, cy - 30), (bx, by - 30), 6)
        pygame.draw.circle(surface, (70, 125, 65), (int(bx), int(by - 42)), 32)

    phase = (t * 1.1) % 1.0
    if phase < 0.4:
        prog = phase / 0.4
        start = (rect.left + 30, rect.top + 50)
        end = (rect.right - 30, rect.bottom - 60)
        cur = (start[0] + (end[0] - start[0]) * prog, start[1] + (end[1] - start[1]) * prog)
        pygame.draw.line(surface, secondary, start, cur, 3)
        angle = math.degrees(math.atan2(end[1] - start[1], end[0] - start[0]))
        _draw_single_sword(surface, cur[0], cur[1], angle, 90, primary, secondary)
    elif phase < 0.5:
        s = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.line(s, (255, 255, 255, 190),
                          (30, rect.height * 0.28), (rect.width - 30, rect.height * 0.78), 5)
        surface.blit(s, rect.topleft)


# ------------------------------------------------------------ petal cloud --
def _draw_petal_cloud(surface, bankai, rect, t):
    """Senbonzakura Kageyoshi - katana rows on both sides, wind-blown petals through the gap."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]

    rows = 5
    spacing = rect.height / (rows + 1)
    for i in range(rows):
        y = rect.top + spacing * (i + 1)
        _draw_single_sword(surface, rect.left + 36, y, -90, 130, (45, 45, 50), secondary)
        _draw_single_sword(surface, rect.right - 36, y, -90, 130, (45, 45, 50), secondary)

    for i in range(6):
        x = rect.left + rect.width * (i + 0.5) / 6 + math.sin(t + i) * 16
        glow = pygame.Surface((5, rect.height), pygame.SRCALPHA)
        glow.fill((*secondary, 35))
        surface.blit(glow, (x, rect.top))

    _scatter_particles(surface, rect, 170, [primary, secondary], t,
                        mode="wind_left", speed=95, size_range=(3, 8), seed=2)


# -------------------------------------------------------------- ice dragon -
def _draw_ice_dragon(surface, bankai, rect, t):
    """Daiguren Hyorinmaru - three four-petaled ice flowers in a row."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]
    cx, cy = rect.center

    _scatter_particles(surface, rect, 130, [primary, secondary], t, size_range=(1, 3), seed=3)

    spacing = rect.width * 0.32
    for i, ox in enumerate((-spacing, 0, spacing)):
        _glow(surface, (cx + ox, cy), 90, primary, 55)
        _draw_ice_flower(surface, cx + ox, cy, 72, primary, secondary, t + i)


# --------------------------------------------------------- skeletal beast --
def _draw_skeletal_gauntlet(surface, bankai, rect, t):
    """Sou Zabimaru - a white baboon with a snake for a tail, red sparks around it."""
    secondary = bankai["secondary_color"]
    cx, cy = rect.center

    _scatter_particles(surface, rect, 110, [secondary, (255, 90, 90)], t,
                        mode="orbit", size_range=(2, 4), seed=4)

    pygame.draw.ellipse(surface, (250, 250, 245), pygame.Rect(cx - 60, cy - 40, 120, 120))
    pygame.draw.circle(surface, (250, 250, 245), (cx, cy - 90), 46)
    pygame.draw.circle(surface, (230, 190, 190), (cx, cy - 78), 26)
    pygame.draw.circle(surface, (20, 20, 20), (cx - 12, cy - 90), 4)
    pygame.draw.circle(surface, (20, 20, 20), (cx + 12, cy - 90), 4)
    pygame.draw.circle(surface, (250, 250, 245), (cx - 46, cy - 118), 15)
    pygame.draw.circle(surface, (250, 250, 245), (cx + 46, cy - 118), 15)

    pts = []
    for i in range(14):
        tx = cx + 70 + i * 10
        ty = cy + 40 + math.sin(t * 2 + i * 0.6) * 20 - i * 2
        pts.append((tx, ty))
    pygame.draw.lines(surface, secondary, False, pts, 8)
    hx, hy = pts[-1]
    pygame.draw.circle(surface, secondary, (int(hx), int(hy)), 12)
    pygame.draw.circle(surface, (255, 255, 255), (int(hx) + 4, int(hy) - 4), 3)
    pygame.draw.line(surface, (255, 255, 255), (hx + 8, hy + 2), (hx + 16, hy + 6), 2)


# ----------------------------------------------------------- ice maiden ---
def _draw_ice_maiden(surface, bankai, rect, t):
    """Hakka no Togame - a snowfall of pale blue snowflakes drifting down."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]
    cx = rect.centerx

    s = pygame.Surface(rect.size, pygame.SRCALPHA)
    body = [(rect.width / 2, 60), (rect.width / 2 - 70, rect.height - 40),
            (rect.width / 2 + 70, rect.height - 40)]
    pygame.draw.polygon(s, (*primary, 70), body)
    surface.blit(s, rect.topleft)

    _scatter_particles(surface, rect, 150, [secondary, primary], t,
                        mode="fall", speed=70, size_range=(2, 4), seed=5)

    rnd = random.Random(7)
    for i in range(18):
        bx = rnd.uniform(rect.left, rect.right)
        by = (rnd.uniform(0, rect.height) + t * 40) % rect.height + rect.top
        _draw_snowflake(surface, bx, by, 8, secondary)


# ----------------------------------------------------------- shadow stage -
def _draw_shadow_stage(surface, bankai, rect, t):
    """Katen Kyokotsu: Karamatsu Shinju - seated figure, shadow cracks spreading out."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]
    tendril_color = tuple(min(255, c + 55) for c in secondary)
    cx = rect.centerx
    base_y = rect.centery + 70

    _glow(surface, (cx, base_y - 40), 130, secondary, 70)

    rnd = random.Random(3)
    for i in range(11):
        angle = rnd.uniform(0, 360)
        length = rnd.uniform(90, rect.width * 0.46)
        ang_rad = math.radians(angle)
        pts = [(cx, base_y)]
        segs = 6
        for s in range(1, segs + 1):
            dist = length * s / segs
            jitter = math.sin(t * 2 + i + s) * 10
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
def _draw_giant_woman(surface, bankai, rect, t):
    """Kannonbiraki Benihime Aratame - a princess in a flowing crimson gown."""
    primary = bankai["primary_color"]
    secondary = bankai["secondary_color"]
    glow_c = bankai["glow_color"]
    cx, cy = rect.center

    _scatter_particles(surface, rect, 150, [primary, glow_c], t,
                        mode="orbit", size_range=(1, 3), seed=6)

    sway = math.sin(t * 1.2) * 10
    dress = [(cx, cy - 60), (cx - 90 + sway, cy + 140), (cx + 90 + sway, cy + 140)]
    pygame.draw.polygon(surface, primary, dress)
    pygame.draw.polygon(surface, secondary, dress, 3)

    pygame.draw.polygon(surface, primary, [
        (cx - 30, cy - 60), (cx + 30, cy - 60), (cx + 22, cy - 10), (cx - 22, cy - 10)
    ])

    pygame.draw.circle(surface, (230, 205, 195), (cx, cy - 100), 22)
    for i in range(8):
        ang = math.radians(-90 + (i - 4) * 20)
        hx = cx + math.cos(ang) * 40 + sway * 0.3
        hy = cy - 120 + math.sin(ang) * 30
        pygame.draw.line(surface, (90, 10, 15), (cx, cy - 110), (hx, hy), 3)

    pygame.draw.line(surface, (230, 205, 195), (cx - 22, cy - 40), (cx - 60, cy + 10), 6)
    pygame.draw.line(surface, (230, 205, 195), (cx + 22, cy - 40), (cx + 60, cy + 10), 6)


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
