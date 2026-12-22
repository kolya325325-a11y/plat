import pygame

from platformer.config import Color, SCREEN_HEIGHT, SCREEN_WIDTH
from platformer.level_data import LevelSpec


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
