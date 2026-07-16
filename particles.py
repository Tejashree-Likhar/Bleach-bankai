"""
Particle system that plays the Bankai activation transition:

    1. CONVERGE - thousands of tiny particles fly in from random points
                  around the screen edge toward the center.
    2. FLASH    - a quick white flash marks the moment of activation.
    3. BURST    - the particles explode back outward from the center
                  and fade out, revealing the Bankai screen underneath.

All particles are drawn in a single reusable alpha overlay each frame
(instead of one pygame.Surface per particle) so 5000+ fine particles
stay smooth.

Usage:
    effect = ExplosionEffect(width, height, [primary, secondary, glow])
    ...
    effect.update(dt)
    effect.draw(surface)
    if effect.done:
        # move on to the DISPLAY state
"""

import math
import random
import pygame

CONVERGE_TIME = 1.1   # seconds
FLASH_TIME = 0.18     # seconds
BURST_TIME = 0.9      # seconds


class _Particle:
    __slots__ = ("x", "y", "start_x", "start_y", "target_x", "target_y",
                 "vx", "vy", "color", "radius", "delay")

    def __init__(self, start_x, start_y, target_x, target_y, color, radius, delay):
        self.x = start_x
        self.y = start_y
        self.start_x = start_x
        self.start_y = start_y
        self.target_x = target_x
        self.target_y = target_y
        self.vx = 0.0
        self.vy = 0.0
        self.color = color
        self.radius = radius
        self.delay = delay  # slight stagger so it doesn't look robotic


class ExplosionEffect:
    def __init__(self, width, height, colors, particle_count=5000):
        self.width = width
        self.height = height
        # colors can be a single (r,g,b) or a list/palette of them, so
        # particles pick up a mix of the bankai's own color tones
        if isinstance(colors[0], int):
            colors = [colors]
        self.palette = list(colors)
        self.phase = "converge"
        self.t = 0.0
        self.cx, self.cy = width / 2, height / 2
        self._overlay = pygame.Surface((width, height), pygame.SRCALPHA)

        self.particles = []
        for _ in range(particle_count):
            edge_x, edge_y = self._random_edge_point()
            # each particle converges on its OWN point near the center
            # (not the exact same shared point) - otherwise every particle
            # travels a straight line toward one pixel and the whole swarm
            # keeps its original ring/rectangle arrangement while just
            # shrinking, which reads as a hollow donut instead of a
            # gathering ball of light.
            target_x = self.cx + random.uniform(-32, 32)
            target_y = self.cy + random.uniform(-32, 32)
            col = self._jitter_color(random.choice(self.palette))
            radius = random.uniform(0.5, 1.3)  # very fine, small particles
            delay = random.uniform(0, 0.35)
            self.particles.append(
                _Particle(edge_x, edge_y, target_x, target_y, col, radius, delay)
            )

        self.flash_alpha = 0

    def _random_edge_point(self):
        side = random.choice(["top", "bottom", "left", "right"])
        if side == "top":
            return random.uniform(0, self.width), -20
        if side == "bottom":
            return random.uniform(0, self.width), self.height + 20
        if side == "left":
            return -20, random.uniform(0, self.height)
        return self.width + 20, random.uniform(0, self.height)

    def _jitter_color(self, color):
        r, g, b = color
        f = lambda v: max(0, min(255, v + random.randint(-20, 20)))
        return (f(r), f(g), f(b))

    @property
    def done(self):
        return self.phase == "finished"

    def update(self, dt):
        self.t += dt

        if self.phase == "converge":
            progress = min(1.0, self.t / CONVERGE_TIME)
            for p in self.particles:
                local = max(0.0, min(1.0, (self.t - p.delay) / CONVERGE_TIME))
                eased = 1 - (1 - local) ** 3  # ease-out cubic
                p.x = p.start_x + (p.target_x - p.start_x) * eased
                p.y = p.start_y + (p.target_y - p.start_y) * eased
            if progress >= 1.0:
                self.phase = "flash"
                self.t = 0.0

        elif self.phase == "flash":
            progress = min(1.0, self.t / FLASH_TIME)
            self.flash_alpha = int(255 * math.sin(progress * math.pi))
            if progress >= 1.0:
                self.phase = "burst"
                self.t = 0.0
                for p in self.particles:
                    angle = random.uniform(0, math.tau)
                    speed = random.uniform(250, 950)
                    p.vx = math.cos(angle) * speed
                    p.vy = math.sin(angle) * speed
                    p.x, p.y = p.target_x, p.target_y

        elif self.phase == "burst":
            progress = min(1.0, self.t / BURST_TIME)
            for p in self.particles:
                p.x += p.vx * dt
                p.y += p.vy * dt
                p.vx *= 0.94
                p.vy *= 0.94
            if progress >= 1.0:
                self.phase = "finished"

    def draw(self, surface):
        overlay = self._overlay
        overlay.fill((0, 0, 0, 0))

        if self.phase == "converge":
            for p in self.particles:
                pygame.draw.circle(overlay, (*p.color, 235), (int(p.x), int(p.y)),
                                    max(1, round(p.radius)))
            surface.blit(overlay, (0, 0))

        elif self.phase == "flash":
            flash = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            flash.fill((255, 255, 255, self.flash_alpha))
            surface.blit(flash, (0, 0))

        elif self.phase == "burst":
            fade = max(0.0, 1.0 - self.t / BURST_TIME)
            alpha = int(255 * fade)
            if alpha > 0:
                for p in self.particles:
                    pygame.draw.circle(overlay, (*p.color, alpha), (int(p.x), int(p.y)),
                                        max(1, round(p.radius)))
                surface.blit(overlay, (0, 0))
            flash = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            flash.fill((255, 255, 255, int(255 * fade * fade)))
            surface.blit(flash, (0, 0))
