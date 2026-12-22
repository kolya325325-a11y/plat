"""A small, asset-free 2D platform game built with Pygame."""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass

import pygame


SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540
FPS = 60
TILE = 32
GRAVITY = 0.62

Color = tuple[int, int, int]


@dataclass(frozen=True)
class LevelSpec:
    name: str
    width: int
    sky_top: Color
    sky_bottom: Color
    hill_far: Color
    hill_near: Color
    platforms: tuple[tuple[int, int, int, int], ...]
    coins: tuple[tuple[int, int], ...]
    enemies: tuple[tuple[int, int, int, int], ...]
    goal_x: int


LEVELS = (
    LevelSpec(
        "Sunny Hills",
        2240,
        (91, 190, 255),
        (202, 241, 255),
        (115, 195, 183),
        (66, 164, 128),
        (
            (0, 466, 520, 100), (620, 466, 500, 100),
            (1220, 466, 460, 100), (1780, 466, 460, 100),
            (210, 370, 145, 22), (425, 310, 130, 22),
            (690, 370, 150, 22), (920, 315, 145, 22),
            (1140, 365, 135, 22), (1395, 300, 145, 22),
            (1610, 365, 145, 22), (1850, 325, 150, 22),
        ),
        (
            (245, 327), (290, 327), (455, 268), (500, 268),
            (720, 326), (760, 326), (960, 270), (1005, 270),
            (1170, 320), (1425, 255), (1660, 320), (1895, 280),
            (1940, 280), (2040, 420),
        ),
        ((730, 430, 810, 450), (1450, 430, 1630, 450), (1870, 430, 2040, 450)),
        2145,
    ),
    LevelSpec(
        "Cloudtop Crossing",
        2520,
        (118, 151, 255),
        (230, 219, 255),
        (160, 172, 232),
        (111, 130, 204),
        (
            (0, 466, 430, 100), (520, 466, 440, 100),
            (1050, 466, 420, 100), (1560, 466, 430, 100),
            (2080, 466, 440, 100),
            (140, 365, 135, 22), (345, 300, 140, 22),
            (580, 365, 135, 22), (790, 300, 150, 22),
            (1085, 360, 145, 22), (1300, 290, 145, 22),
            (1580, 355, 145, 22), (1805, 290, 145, 22),
            (2110, 360, 145, 22), (2300, 300, 130, 22),
        ),
        (
            (165, 322), (205, 322), (370, 258), (615, 322),
            (825, 258), (870, 258), (1115, 317), (1330, 248),
            (1620, 312), (1845, 248), (2150, 317), (2335, 258),
            (2380, 258), (2010, 430),
        ),
        ((570, 430, 690, 450), (1100, 430, 1230, 450), (1620, 430, 1740, 450), (2120, 430, 2250, 450)),
        2440,
    ),
    LevelSpec(
        "The Ember Run",
        2700,
        (255, 133, 99),
        (255, 218, 151),
        (232, 142, 109),
        (190, 98, 76),
        (
            (0, 466, 420, 100), (510, 466, 430, 100),
            (1030, 466, 440, 100), (1560, 466, 430, 100),
            (2080, 466, 620, 100),
            (170, 365, 145, 22), (380, 300, 135, 22),
            (560, 355, 140, 22), (775, 285, 150, 22),
            (1060, 360, 150, 22), (1285, 290, 145, 22),
            (1590, 355, 145, 22), (1810, 285, 145, 22),
            (2115, 360, 150, 22), (2350, 295, 150, 22),
            (2540, 355, 120, 22),
        ),
        (
            (195, 322), (420, 258), (600, 312), (815, 243),
            (1100, 317), (1325, 248), (1630, 312), (1850, 243),
            (2155, 317), (2390, 253), (2580, 312), (2020, 420),
            (450, 430), (1480, 430),
        ),
        ((560, 430, 690, 450), (1090, 430, 1220, 450), (1620, 430, 1750, 450), (2150, 430, 2300, 450)),
        2615,
    ),
)


class Platform:
    def __init__(self, rect: tuple[int, int, int, int]) -> None:
        self.rect = pygame.Rect(rect)

    def draw(self, surface: pygame.Surface, camera_x: float) -> None:
        rect = self.rect.move(-round(camera_x), 0)
        if rect.right < 0 or rect.left > SCREEN_WIDTH:
            return
        pygame.draw.rect(surface, (116, 75, 53), rect, border_radius=5)
        pygame.draw.rect(surface, (100, 184, 93), (rect.x, rect.y, rect.w, 9), border_radius=5)
        pygame.draw.rect(surface, (68, 147, 87), (rect.x, rect.y + 6, rect.w, 5))
        for x in range(rect.x + 10, rect.right - 5, TILE):
            pygame.draw.circle(surface, (137, 94, 63), (x, rect.y + 22), 3)
            pygame.draw.line(surface, (91, 66, 58), (x + 8, rect.y + 34), (x + 16, rect.y + 34), 2)


class Coin:
    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
        self.collected = False
        self.phase = (x % 13) * 0.45

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x - 11, self.y - 15, 22, 30)

    def update(self, dt: float) -> None:
        self.phase += dt * 5

    def draw(self, surface: pygame.Surface, camera_x: float) -> None:
        if self.collected:
            return
        x = round(self.x - camera_x)
        if x < -30 or x > SCREEN_WIDTH + 30:
            return
        width = max(5, round(17 * abs(math.cos(self.phase))))
        y = self.y + round(math.sin(self.phase * 1.7) * 3)
        pygame.draw.ellipse(surface, (184, 110, 31), (x - width // 2, y - 15, width, 30))
        pygame.draw.ellipse(surface, (255, 208, 65), (x - width // 2 + 2, y - 13, max(2, width - 4), 25))
        pygame.draw.ellipse(surface, (255, 240, 164), (x - max(1, width // 5), y - 10, max(2, width // 4), 6))


class Enemy:
    def __init__(self, x: int, y: int, left: int, right: int) -> None:
        self.start_x = float(x)
        self.x = float(x)
        self.y = y
        self.left = left
        self.right = right
        self.direction = 1
        self.speed = 1.25
        self.alive = True
        self.bob = 0.0

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(round(self.x), self.y, 34, 30)

    def update(self, dt: float) -> None:
        if not self.alive:
            return
        self.x += self.direction * self.speed * dt * FPS
        if self.x < self.left or self.x + 34 > self.right:
            self.direction *= -1
            self.x = max(self.left, min(self.x, self.right - 34))
        self.bob += dt * 8

    def draw(self, surface: pygame.Surface, camera_x: float) -> None:
        if not self.alive:
            return
        x = round(self.x - camera_x)
        if x < -50 or x > SCREEN_WIDTH + 50:
            return
        y = self.y + round(abs(math.sin(self.bob)) * 2)
        pygame.draw.ellipse(surface, (112, 57, 80), (x, y + 3, 34, 26))
        pygame.draw.ellipse(surface, (207, 91, 106), (x + 2, y, 30, 24))
        eye_x = x + (22 if self.direction > 0 else 7)
        pygame.draw.ellipse(surface, (255, 248, 218), (eye_x, y + 7, 7, 9))
        pygame.draw.circle(surface, (42, 45, 67), (eye_x + (4 if self.direction > 0 else 2), y + 11), 2)
        pygame.draw.line(surface, (112, 57, 80), (x + 8, y + 27), (x + 5, y + 30), 3)
        pygame.draw.line(surface, (112, 57, 80), (x + 25, y + 27), (x + 29, y + 30), 3)


class Player:
    WIDTH = 34
    HEIGHT = 44

    def __init__(self, x: int, y: int) -> None:
        self.spawn = (x, y)
        self.x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.rect = pygame.Rect(x, y, self.WIDTH, self.HEIGHT)
        self.on_ground = False
        self.facing = 1
        self.anim_time = 0.0
        self.previous_bottom = self.rect.bottom

    def reset(self) -> None:
        self.x, self.y = map(float, self.spawn)
        self.vx = self.vy = 0.0
        self.rect.topleft = self.spawn
        self.on_ground = False

    def update(self, keys: pygame.key.ScancodeWrapper, platforms: list[Platform], dt: float) -> None:
        self.previous_bottom = self.rect.bottom
        horizontal = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(keys[pygame.K_LEFT] or keys[pygame.K_a])
        self.vx = horizontal * 4.2
        if horizontal:
            self.facing = horizontal
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground:
            self.vy = -13.4
            self.on_ground = False

        self.x += self.vx * dt * FPS
        self.rect.x = round(self.x)
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vx > 0:
                    self.rect.right = platform.rect.left
                elif self.vx < 0:
                    self.rect.left = platform.rect.right
                self.x = float(self.rect.x)

        self.vy = min(self.vy + GRAVITY * dt * FPS, 16)
        self.y += self.vy * dt * FPS
        self.rect.y = round(self.y)
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vy > 0:
                    self.rect.bottom = platform.rect.top
                    self.on_ground = True
                elif self.vy < 0:
                    self.rect.top = platform.rect.bottom
                self.y = float(self.rect.y)
                self.vy = 0.0

        if horizontal:
            self.anim_time += dt * 13

    def draw(self, surface: pygame.Surface, camera_x: float) -> None:
        x = self.rect.x - round(camera_x)
        y = self.rect.y
        step = round(math.sin(self.anim_time) * 3) if self.on_ground and abs(self.vx) > 0 else 0
        pygame.draw.ellipse(surface, (52, 65, 93), (x + 3, y + 38, 29, 7))
        pygame.draw.rect(surface, (48, 63, 105), (x + 5, y + 26 + step, 11, 15), border_radius=4)
        pygame.draw.rect(surface, (48, 63, 105), (x + 19, y + 26 - step, 11, 15), border_radius=4)
        pygame.draw.rect(surface, (48, 63, 105), (x + 3, y + 38 + step, 14, 6), border_radius=3)
        pygame.draw.rect(surface, (48, 63, 105), (x + 17, y + 38 - step, 14, 6), border_radius=3)
        pygame.draw.rect(surface, (240, 103, 76), (x + 3, y + 16, 29, 18), border_radius=7)
        pygame.draw.polygon(surface, (255, 192, 92), ((x + 5, y + 22), (x - self.facing * 13, y + 27), (x + 7, y + 29)))
        pygame.draw.circle(surface, (255, 218, 177), (x + 18, y + 12), 12)
        pygame.draw.arc(surface, (104, 64, 70), (x + 6, y, 24, 17), math.pi, math.tau, 5)
        eye_x = x + (23 if self.facing > 0 else 10)
        pygame.draw.ellipse(surface, (255, 255, 245), (eye_x, y + 8, 5, 7))
        pygame.draw.circle(surface, (44, 55, 82), (eye_x + (3 if self.facing > 0 else 2), y + 12), 2)


class Background:
    def __init__(self, spec: LevelSpec) -> None:
        self.spec = spec
        self.sky = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        for y in range(SCREEN_HEIGHT):
            amount = y / SCREEN_HEIGHT
            color = tuple(round(a + (b - a) * amount) for a, b in zip(spec.sky_top, spec.sky_bottom))
            pygame.draw.line(self.sky, color, (0, y), (SCREEN_WIDTH, y))

    def draw(self, surface: pygame.Surface, camera_x: float, time: float) -> None:
        surface.blit(self.sky, (0, 0))
        for i in range(4):
            cloud_x = (i * 290 - camera_x * 0.12 + time * (5 + i)) % (SCREEN_WIDTH + 180) - 90
            cloud_y = 65 + (i % 3) * 56
            pygame.draw.ellipse(surface, (255, 255, 255), (round(cloud_x), cloud_y, 82, 24))
            pygame.draw.circle(surface, (255, 255, 255), (round(cloud_x + 24), cloud_y + 1), 18)
            pygame.draw.circle(surface, (255, 255, 255), (round(cloud_x + 51), cloud_y - 2), 21)
        self._draw_hills(surface, camera_x, 0.18, self.spec.hill_far, 370, 175)
        self._draw_hills(surface, camera_x, 0.36, self.spec.hill_near, 430, 205)

    @staticmethod
    def _draw_hills(surface: pygame.Surface, camera_x: float, factor: float, color: Color, base_y: int, height: int) -> None:
        spacing = 360
        shift = (camera_x * factor) % spacing
        start = -spacing - round(shift)
        for x in range(start, SCREEN_WIDTH + spacing, spacing):
            points = ((x, base_y), (x + 74, base_y - height // 2), (x + 168, base_y - height), (x + 274, base_y - height // 2), (x + spacing, base_y))
            pygame.draw.polygon(surface, color, points)
        pygame.draw.rect(surface, color, (0, base_y, SCREEN_WIDTH, SCREEN_HEIGHT - base_y))


class Level:
    def __init__(self, spec: LevelSpec) -> None:
        self.spec = spec
        self.platforms = [Platform(rect) for rect in spec.platforms]
        self.coins = [Coin(x, y) for x, y in spec.coins]
        self.enemies = [Enemy(x, y, left, right) for x, y, left, right in spec.enemies]
        self.background = Background(spec)
        self.goal = pygame.Rect(spec.goal_x, 371, 18, 95)
        self.flag_y = self.goal.y + 13

    def reset_enemies(self) -> None:
        for enemy in self.enemies:
            enemy.x = enemy.start_x
            enemy.direction = 1
            enemy.alive = True

    def draw_goal(self, surface: pygame.Surface, camera_x: float) -> None:
        x = self.goal.x - round(camera_x)
        pygame.draw.rect(surface, (244, 242, 221), (x + 7, self.goal.y, 5, self.goal.height), border_radius=2)
        pygame.draw.circle(surface, (255, 216, 91), (x + 9, self.goal.y), 7)
        pygame.draw.polygon(surface, (255, 112, 99), ((x + 12, self.flag_y), (x + 52, self.flag_y + 12), (x + 12, self.flag_y + 25)))


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Little Star: A Pygame Platformer")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 30)
        self.title_font = pygame.font.Font(None, 78)
        self.small_font = pygame.font.Font(None, 23)
        self.level_index = 0
        self.level = Level(LEVELS[self.level_index])
        self.player = Player(70, 400)
        self.camera_x = 0.0
        self.elapsed = 0.0
        self.state = "menu"
        self.score = 0

    def start(self) -> None:
        self.level_index = 0
        self.level = Level(LEVELS[self.level_index])
        self.player.reset()
        self.camera_x = 0.0
        self.score = 0
        self.state = "playing"

    def _next_level(self) -> None:
        self.level_index += 1
        if self.level_index == len(LEVELS):
            self.state = "win"
            return
        self.level = Level(LEVELS[self.level_index])
        self.player = Player(70, 400)
        self.camera_x = 0.0

    def _update(self, dt: float) -> None:
        self.elapsed += dt
        if self.state != "playing":
            return
        keys = pygame.key.get_pressed()
        self.player.update(keys, self.level.platforms, dt)
        for coin in self.level.coins:
            coin.update(dt)
            if not coin.collected and self.player.rect.colliderect(coin.rect):
                coin.collected = True
                self.score += 1
        for enemy in self.level.enemies:
            enemy.update(dt)
            if enemy.alive and self.player.rect.colliderect(enemy.rect):
                if self.player.vy > 0 and self.player.previous_bottom <= enemy.rect.top + 12:
                    enemy.alive = False
                    self.player.vy = -8.5
                else:
                    self.player.reset()
                    self.level.reset_enemies()
                    self.camera_x = 0.0
                    break
        if self.player.rect.top > SCREEN_HEIGHT + 100:
            self.player.reset()
            self.level.reset_enemies()
            self.camera_x = 0.0
        if self.player.rect.colliderect(self.level.goal):
            self._next_level()
        target_camera = self.player.rect.centerx - SCREEN_WIDTH * 0.42
        self.camera_x = max(0.0, min(target_camera, self.level.spec.width - SCREEN_WIDTH))

    def _draw(self) -> None:
        self.level.background.draw(self.screen, self.camera_x, self.elapsed)
        for platform in self.level.platforms:
            platform.draw(self.screen, self.camera_x)
        self.level.draw_goal(self.screen, self.camera_x)
        for coin in self.level.coins:
            coin.draw(self.screen, self.camera_x)
        for enemy in self.level.enemies:
            enemy.draw(self.screen, self.camera_x)
        self.player.draw(self.screen, self.camera_x)
        self._draw_hud()
        if self.state == "menu":
            self._draw_overlay("LITTLE STAR", "A tiny adventure across three worlds", "Press ENTER to play")
            self._text("MOVE  A / D or arrows     JUMP  SPACE / W / UP", SCREEN_WIDTH // 2, 385, self.small_font, (240, 248, 255), centered=True)
        elif self.state == "win":
            self._draw_overlay("YOU DID IT!", f"All three worlds cleared  |  Coins: {self.score}", "Press ENTER to play again")
        pygame.display.flip()

    def _draw_hud(self) -> None:
        pygame.draw.rect(self.screen, (25, 44, 70, 190), (20, 18, 315, 62), border_radius=16)
        pygame.draw.rect(self.screen, (255, 255, 255), (20, 18, 315, 62), 2, border_radius=16)
        world_number = min(self.level_index + 1, len(LEVELS))
        label = f"WORLD {world_number}/{len(LEVELS)}   {self.level.spec.name}"
        self._text(label, 36, 28, self.small_font, (255, 255, 255))
        self._text(f"COINS  {self.score}", 36, 49, self.small_font, (255, 221, 108))

    def _draw_overlay(self, title: str, subtitle: str, prompt: str) -> None:
        veil = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        veil.fill((20, 34, 62, 105))
        self.screen.blit(veil, (0, 0))
        panel = pygame.Rect(160, 135, 640, 275)
        pygame.draw.rect(self.screen, (30, 54, 86), panel, border_radius=28)
        pygame.draw.rect(self.screen, (255, 255, 255), panel, 3, border_radius=28)
        self._text(title, SCREEN_WIDTH // 2, 176, self.title_font, (255, 220, 112), centered=True)
        self._text(subtitle, SCREEN_WIDTH // 2, 272, self.font, (245, 250, 255), centered=True)
        self._text(prompt, SCREEN_WIDTH // 2, 330, self.font, (148, 239, 198), centered=True)

    def _text(self, text: str, x: int, y: int, font: pygame.font.Font, color: Color, centered: bool = False) -> None:
        image = font.render(text, True, color)
        rect = image.get_rect()
        if centered:
            rect.midtop = (x, y)
        else:
            rect.topleft = (x, y)
        self.screen.blit(image, rect)

    def run(self) -> None:
        running = True
        while running:
            dt = min(self.clock.tick(FPS) / 1000, 1 / 30)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_RETURN and self.state in ("menu", "win"):
                        self.start()
                    elif event.key == pygame.K_r and self.state == "playing":
                        self.level.reset_enemies()
                        self.player.reset()
                        self.camera_x = 0.0
            self._update(dt)
            self._draw()
        pygame.quit()
        sys.exit()


def main() -> None:
    Game().run()


if __name__ == "__main__":
    main()
