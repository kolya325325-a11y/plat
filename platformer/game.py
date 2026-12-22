import sys

import pygame

from platformer.audio import AudioManager
from platformer.config import Color, FPS, SCREEN_HEIGHT, SCREEN_WIDTH
from platformer.entities import Player
from platformer.level import Level
from platformer.level_data import LEVELS


class Game:
    def __init__(self) -> None:
        pygame.mixer.pre_init(frequency=AudioManager.SAMPLE_RATE, size=-16, channels=2, buffer=512)
        pygame.init()
        self.audio = AudioManager()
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
            self.audio.play("victory")
            return
        self.audio.play("level")
        self.level = Level(LEVELS[self.level_index])
        self.player = Player(70, 400)
        self.camera_x = 0.0

    def _update(self, dt: float) -> None:
        self.elapsed += dt
        if self.state != "playing":
            return
        keys = pygame.key.get_pressed()
        was_on_ground = self.player.on_ground
        self.player.update(keys, self.level.platforms, dt)
        if was_on_ground and self.player.vy < 0:
            self.audio.play("jump")
        for coin in self.level.coins:
            coin.update(dt)
            if not coin.collected and self.player.rect.colliderect(coin.rect):
                coin.collected = True
                self.score += 1
                self.audio.play("coin")
        respawned = False
        for enemy in self.level.enemies:
            enemy.update(dt)
            if enemy.alive and self.player.rect.colliderect(enemy.rect):
                if self.player.vy > 0 and self.player.previous_bottom <= enemy.rect.top + 12:
                    enemy.alive = False
                    self.player.vy = -8.5
                    self.audio.play("stomp")
                else:
                    self._respawn_player()
                    respawned = True
                    break

        if not respawned:
            for shooter in self.level.shooters:
                if shooter.update(dt, self.player.rect.center, self.level.spec.width):
                    self.audio.play("shoot")
                if shooter.alive and self.player.rect.colliderect(shooter.rect):
                    if self.player.vy > 0 and self.player.previous_bottom <= shooter.rect.top + 12:
                        shooter.alive = False
                        shooter.projectiles.clear()
                        self.player.vy = -8.5
                        self.audio.play("stomp")
                    else:
                        self._respawn_player()
                        respawned = True
                        break
                if shooter.alive and any(
                    self.player.rect.colliderect(projectile.rect)
                    for projectile in shooter.projectiles
                ):
                    self._respawn_player()
                    respawned = True
                    break

        if not respawned and self.player.rect.top > SCREEN_HEIGHT + 100:
            self._respawn_player()
            respawned = True
        if not respawned and self.player.rect.colliderect(self.level.goal):
            self._next_level()
        target_camera = self.player.rect.centerx - SCREEN_WIDTH * 0.42
        self.camera_x = max(0.0, min(target_camera, self.level.spec.width - SCREEN_WIDTH))

    def _respawn_player(self) -> None:
        self.player.reset()
        self.level.reset_enemies()
        self.camera_x = 0.0
        self.audio.play("hurt")

    def _draw(self) -> None:
        self.level.background.draw(self.screen, self.camera_x, self.elapsed)
        for platform in self.level.platforms:
            platform.draw(self.screen, self.camera_x)
        self.level.draw_goal(self.screen, self.camera_x)
        for coin in self.level.coins:
            coin.draw(self.screen, self.camera_x)
        for enemy in self.level.enemies:
            enemy.draw(self.screen, self.camera_x)
        for shooter in self.level.shooters:
            shooter.draw(self.screen, self.camera_x)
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
                    elif event.key == pygame.K_m:
                        self.audio.toggle_mute()
                    elif event.key == pygame.K_RETURN and self.state in ("menu", "win"):
                        self.start()
                    elif event.key == pygame.K_r and self.state == "playing":
                        self.level.reset_enemies()
                        self.player.reset()
                        self.camera_x = 0.0
            self._update(dt)
            self._draw()
        self.audio.stop()
        pygame.quit()
        sys.exit()
