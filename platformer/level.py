import pygame

from platformer.background import Background
from platformer.entities import Coin, Enemy, Platform, ShootingEnemy, SpiderBoss
from platformer.level_data import LevelSpec


class Level:
    def __init__(self, spec: LevelSpec) -> None:
        self.spec = spec
        self.platforms = [Platform(rect) for rect in spec.platforms]
        self.coins = [Coin(x, y) for x, y in spec.coins]
        self.enemies = [Enemy(x, y, left, right) for x, y, left, right in spec.enemies]
        self.shooters = [ShootingEnemy(x, y) for x, y in spec.shooters]
        self.boss = SpiderBoss(*spec.boss, world_width=spec.width) if spec.boss is not None else None
        self.background = Background(spec)
        self.goal = pygame.Rect(spec.goal_x, 371, 18, 95)
        self.flag_y = self.goal.y + 13

    def reset_enemies(self) -> None:
        for enemy in self.enemies:
            enemy.x = enemy.start_x
            enemy.direction = 1
            enemy.alive = True
        for shooter in self.shooters:
            shooter.reset()
        if self.boss is not None:
            self.boss.reset()

    def draw_goal(self, surface: pygame.Surface, camera_x: float, unlocked: bool = True) -> None:
        x = self.goal.x - round(camera_x)
        pygame.draw.rect(surface, (244, 242, 221), (x + 7, self.goal.y, 5, self.goal.height), border_radius=2)
        pygame.draw.circle(surface, (255, 216, 91), (x + 9, self.goal.y), 7)
        flag_color = (255, 112, 99) if unlocked else (131, 136, 159)
        pygame.draw.polygon(surface, flag_color, ((x + 12, self.flag_y), (x + 52, self.flag_y + 12), (x + 12, self.flag_y + 25)))
