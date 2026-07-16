"""
Bleach Bankai Voice Reveal
==========================

Say a Bankai's name out loud and it activates on screen: particles
converge, flash, and burst outward to reveal the Bankai alongside its
wielder. The description appears bottom-left, the full Bankai roster
top-right.

Controls:
    ESC         quit
    F           toggle fullscreen (borderless, screen-recorder friendly) / windowed
    Say "reset" / "go back" / "idle"   return to the listening screen

Run:
    python main.py
"""

import math
import os
import queue
import sys

import pygame

from bankai_data import BANKAI_LIST, BANKAI_BY_ID
from bankai_renderer import draw_bankai_visual
from particles import ExplosionEffect
from voice_listener import VoiceListener

WIDTH, HEIGHT = 1280, 720  # fallback size; actual size is set from the desktop at launch
BG_COLOR = (8, 8, 12)
FPS = 60

STATE_LISTENING = "listening"
STATE_TRANSITION = "transition"
STATE_DISPLAY = "display"


def wrap_text(text, font, max_width):
    words = text.split(" ")
    lines, current = [], ""
    for word in words:
        test = f"{current} {word}".strip()
        if font.size(test)[0] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class App:
    def __init__(self):
        global WIDTH, HEIGHT
        os.environ["SDL_VIDEO_WINDOW_POS"] = "0,0"
        pygame.init()
        pygame.display.set_caption("Bleach - Bankai Voice Reveal")

        info = pygame.display.Info()
        if info.current_w > 0 and info.current_h > 0:
            WIDTH, HEIGHT = info.current_w, info.current_h
        self.fullscreen = True
        # NOFRAME (borderless window sized to the desktop) instead of
        # exclusive pygame.FULLSCREEN: exclusive fullscreen is what many
        # screen recorders can't capture, and it force-minimizes the app
        # whenever another window (a recorder's overlay, alt-tab, etc.)
        # tries to take focus. A borderless window behaves like a normal
        # window for capture/alt-tab purposes while still filling the screen.
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.NOFRAME)
        self.clock = pygame.time.Clock()

        self.font_title = pygame.font.SysFont("georgia", 46, bold=True)
        self.font_user = pygame.font.SysFont("georgia", 26, italic=True)
        self.font_desc_header = pygame.font.SysFont("arial", 20, bold=True)
        self.font_desc = pygame.font.SysFont("arial", 18)
        self.font_list_header = pygame.font.SysFont("arial", 18, bold=True)
        self.font_list = pygame.font.SysFont("arial", 16)
        self.font_hint = pygame.font.SysFont("arial", 20)
        self.font_status = pygame.font.SysFont("consolas", 14)

        self.state = STATE_LISTENING
        self.t = 0.0
        self.current_bankai = None
        self.effect = None
        self.last_heard = ""
        self.last_error = ""

        self.event_queue = queue.Queue()
        self.listener = None
        self._start_listener()

    def _start_listener(self):
        try:
            self.listener = VoiceListener(BANKAI_LIST, self.event_queue)
            self.listener.start()
        except Exception as exc:
            self.last_error = f"Could not start microphone: {exc}"
            self.listener = None

    # ------------------------------------------------------------ events --
    def handle_pygame_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.quit()
                elif event.key == pygame.K_f:
                    self.toggle_fullscreen()

    def handle_voice_events(self):
        try:
            while True:
                kind, payload = self.event_queue.get_nowait()
                if kind == "heard":
                    self.last_heard = payload
                elif kind == "error":
                    self.last_error = payload
                elif kind == "reset":
                    self.go_to_listening()
                elif kind == "bankai":
                    self.activate_bankai(payload)
        except queue.Empty:
            pass

    def toggle_fullscreen(self):
        global WIDTH, HEIGHT
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            info = pygame.display.Info()
            WIDTH, HEIGHT = info.current_w, info.current_h
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.NOFRAME)
        else:
            WIDTH, HEIGHT = 1280, 720
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT), 0)

    # ------------------------------------------------------------- state --
    def activate_bankai(self, bankai_id):
        bankai = BANKAI_BY_ID.get(bankai_id)
        if not bankai:
            return
        self.current_bankai = bankai
        palette = [bankai["primary_color"], bankai["secondary_color"], bankai["glow_color"]]
        self.effect = ExplosionEffect(WIDTH, HEIGHT, palette, particle_count=10000)
        self.state = STATE_TRANSITION

    def go_to_listening(self):
        self.state = STATE_LISTENING
        self.current_bankai = None
        self.effect = None

    def quit(self):
        if self.listener:
            self.listener.stop()
        pygame.quit()
        sys.exit(0)

    # ------------------------------------------------------------ update --
    def update(self, dt):
        self.t += dt
        if self.state == STATE_TRANSITION and self.effect:
            self.effect.update(dt)
            if self.effect.done:
                self.state = STATE_DISPLAY

    # -------------------------------------------------------------- draw --
    def draw(self):
        self.screen.fill(BG_COLOR)

        if self.state == STATE_LISTENING:
            self.draw_listening_screen()
        elif self.state == STATE_TRANSITION:
            self.draw_display_screen(dim=True)
            self.effect.draw(self.screen)
        elif self.state == STATE_DISPLAY:
            self.draw_display_screen(dim=False)

        self.draw_bankai_list()
        self.draw_status_bar()
        pygame.display.flip()

    def draw_listening_screen(self):
        cx, cy = WIDTH // 2, HEIGHT // 2 - 40
        pulse = 60 + int(15 * math.sin(self.t * 3))
        pygame.draw.circle(self.screen, (60, 30, 30), (cx, cy), pulse + 20, 3)
        pygame.draw.circle(self.screen, (200, 60, 60), (cx, cy), pulse)

        # simple mic glyph
        pygame.draw.rect(self.screen, (20, 20, 20), (cx - 14, cy - 30, 28, 46), border_radius=14)
        pygame.draw.arc(self.screen, (20, 20, 20), (cx - 26, cy - 20, 52, 60), math.pi, math.tau, 4)
        pygame.draw.line(self.screen, (20, 20, 20), (cx, cy + 38), (cx, cy + 55), 4)

        hint = self.font_hint.render("Say a Bankai's name...", True, (230, 230, 230))
        self.screen.blit(hint, (cx - hint.get_width() // 2, cy + 90))

        title = self.font_title.render("BANKAI", True, (200, 40, 40))
        self.screen.blit(title, (cx - title.get_width() // 2, 60))

    def draw_display_screen(self, dim):
        bankai = self.current_bankai
        if not bankai:
            return

        # centerpiece visual - full screen so patterns can spread out
        vis_rect = pygame.Rect(0, 0, WIDTH, HEIGHT)
        draw_bankai_visual(self.screen, bankai, vis_rect, self.t)

        if dim:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            self.screen.blit(overlay, (0, 0))
            return

        # bottom-left description box: bankai name in its own color,
        # wielder + description text in white
        box_rect = pygame.Rect(20, HEIGHT - 210, 420, 190)
        box = pygame.Surface(box_rect.size, pygame.SRCALPHA)
        box.fill((15, 15, 20, 190))
        self.screen.blit(box, box_rect.topleft)
        pygame.draw.rect(self.screen, bankai["glow_color"], box_rect, 2)

        name_surf = self.font_desc_header.render(bankai["name"], True, bankai["glow_color"])
        self.screen.blit(name_surf, (box_rect.x + 14, box_rect.y + 12))

        user_surf = self.font_desc.render(f"Wielded by {bankai['user']}", True, (255, 255, 255))
        self.screen.blit(user_surf, (box_rect.x + 14, box_rect.y + 36))

        lines = wrap_text(bankai["description"], self.font_desc, box_rect.width - 28)
        for i, line in enumerate(lines):
            surf = self.font_desc.render(line, True, (255, 255, 255))
            self.screen.blit(surf, (box_rect.x + 14, box_rect.y + 68 + i * 22))

    def draw_bankai_list(self):
        box_w = 480
        pad = 12
        line_h = 18
        entry_gap = 6
        max_text_w = box_w - pad * 2 - 14  # leave room for the "> " prefix

        entries = []
        for bankai in BANKAI_LIST:
            label = f"{bankai['name']} - {bankai['name_en']}"
            lines = wrap_text(label, self.font_list, max_text_w)
            entries.append((bankai, lines))

        total_lines = sum(len(lines) for _, lines in entries)
        header_h = 30
        box_h = header_h + total_lines * line_h + (len(entries) - 1) * entry_gap + pad

        box_rect = pygame.Rect(WIDTH - box_w - 20, 20, box_w, box_h)
        box = pygame.Surface(box_rect.size, pygame.SRCALPHA)
        box.fill((15, 15, 20, 175))
        self.screen.blit(box, box_rect.topleft)
        pygame.draw.rect(self.screen, (90, 90, 100), box_rect, 1)

        header = self.font_list_header.render("BANKAI (Japanese - English)", True, (220, 220, 220))
        self.screen.blit(header, (box_rect.x + pad, box_rect.y + 4))

        active_id = self.current_bankai["id"] if self.current_bankai else None
        y = box_rect.y + header_h
        for bankai, lines in entries:
            is_active = bankai["id"] == active_id
            color = bankai["glow_color"] if is_active else (170, 170, 175)
            for j, line in enumerate(lines):
                prefix = "> " if (is_active and j == 0) else "  "
                surf = self.font_list.render(prefix + line, True, color)
                self.screen.blit(surf, (box_rect.x + pad, y))
                y += line_h
            y += entry_gap

    def draw_status_bar(self):
        parts = []
        if self.last_heard:
            parts.append(f'heard: "{self.last_heard}"')
        if self.last_error:
            parts.append(f"! {self.last_error}")
        if not parts:
            return
        text = "   |   ".join(parts)
        surf = self.font_status.render(text, True, (120, 120, 130))
        self.screen.blit(surf, (10, HEIGHT - 18))

    # ------------------------------------------------------------- loop --
    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_pygame_events()
            self.handle_voice_events()
            self.update(dt)
            self.draw()


if __name__ == "__main__":
    App().run()
