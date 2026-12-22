import math

import pygame

from platformer.config import COYOTE_TIME, FPS, GRAVITY, SCREEN_HEIGHT, SCREEN_WIDTH, TILE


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


class Projectile:
    SPEED = 4.8

    def __init__(
        self,
        x: float,
        y: float,
        target: tuple[int, int],
        speed: float = SPEED,
        color: tuple[int, int, int] = (255, 129, 76),
    ) -> None:
        self.x = x
        self.y = y
        self.color = color
        dx = target[0] - x
        dy = target[1] - y
        distance = max(1.0, math.hypot(dx, dy))
        self.vx = dx / distance * speed
        self.vy = dy / distance * speed

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(round(self.x - 6), round(self.y - 5), 12, 10)

    def update(self, dt: float, world_width: int) -> bool:
        self.x += self.vx * dt * FPS
        self.y += self.vy * dt * FPS
        return -20 <= self.x <= world_width + 20 and -40 <= self.y <= SCREEN_HEIGHT + 40

    def draw(self, surface: pygame.Surface, camera_x: float) -> None:
        center = (round(self.x - camera_x), round(self.y))
        trail = (round(center[0] - self.vx * 4), round(center[1] - self.vy * 4))
        core = tuple(min(255, channel + 80) for channel in self.color)
        pygame.draw.line(surface, self.color, trail, center, 6)
        pygame.draw.circle(surface, core, center, 4)


class ShootingEnemy:
    WIDTH = 40
    HEIGHT = 38
    RANGE = 620
    FIRE_INTERVAL = 1.7

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
        self.alive = True
        self.cooldown = 0.7
        self.flash = 0.0
        self.aim = (1.0, 0.0)
        self.projectiles: list[Projectile] = []

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, self.y, self.WIDTH, self.HEIGHT)

    def update(self, dt: float, target: tuple[int, int], world_width: int) -> bool:
        if not self.alive:
            return False
        dx = target[0] - self.rect.centerx
        dy = target[1] - self.rect.centery
        distance = max(1.0, math.hypot(dx, dy))
        self.aim = (dx / distance, dy / distance)
        self.cooldown -= dt
        self.flash = max(0.0, self.flash - dt)

        fired = distance <= self.RANGE and self.cooldown <= 0
        if fired:
            muzzle = (
                self.rect.centerx + round(self.aim[0] * 22),
                self.rect.centery + round(self.aim[1] * 22),
            )
            self.projectiles.append(Projectile(*muzzle, target))
            self.cooldown = self.FIRE_INTERVAL
            self.flash = 0.12

        self.projectiles = [
            projectile
            for projectile in self.projectiles
            if projectile.update(dt, world_width)
        ]
        return fired

    def reset(self) -> None:
        self.alive = True
        self.cooldown = 0.7
        self.flash = 0.0
        self.projectiles.clear()

    def draw(self, surface: pygame.Surface, camera_x: float) -> None:
        if not self.alive:
            return
        for projectile in self.projectiles:
            projectile.draw(surface, camera_x)

        x = self.x - round(camera_x)
        center = (x + self.WIDTH // 2, self.y + self.HEIGHT // 2)
        muzzle = (
            center[0] + round(self.aim[0] * 24),
            center[1] + round(self.aim[1] * 24),
        )
        barrel_color = (255, 177, 101) if self.flash > 0 else (72, 75, 106)
        pygame.draw.line(surface, (49, 54, 82), center, muzzle, 11)
        pygame.draw.line(surface, barrel_color, center, muzzle, 6)
        pygame.draw.ellipse(surface, (79, 92, 139), (x, self.y + 5, self.WIDTH, self.HEIGHT - 5))
        pygame.draw.ellipse(surface, (117, 137, 190), (x + 4, self.y + 3, self.WIDTH - 8, 27))
        pygame.draw.circle(surface, (255, 224, 155), (center[0], center[1] - 1), 7)
        pygame.draw.circle(surface, (47, 57, 91), (center[0] + round(self.aim[0] * 3), center[1] - 1), 3)


class SpiderBoss:
    WIDTH = 154
    LEG_COUNT = 8
    FIRE_INTERVAL = 1.65

    def __init__(self, x: int, y: int, patrol_left: int, patrol_right: int, world_width: int) -> None:
        self.start_x = float(x)
        self.x = float(x)
        self.y = y
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.world_width = world_width
        self.direction = -1
        self.speed = 0.9
        self.legs_remaining = self.LEG_COUNT
        self.alive = True
        self.cooldown = 1.2
        self.flash = 0.0
        self.projectiles: list[Projectile] = []

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(round(self.x + 13), self.y + 22, self.WIDTH - 26, 72)

    def update(self, dt: float, target: tuple[int, int]) -> bool:
        if not self.alive:
            return False
        self.x += self.direction * self.speed * dt * FPS
        if self.x < self.patrol_left or self.x + self.WIDTH > self.patrol_right:
            self.direction *= -1
            self.x = max(self.patrol_left, min(self.x, self.patrol_right - self.WIDTH))

        self.cooldown -= dt
        self.flash = max(0.0, self.flash - dt)
        fired = self.cooldown <= 0 and abs(target[0] - self.rect.centerx) <= 760
        if fired:
            muzzle = (self.rect.centerx + self.direction * 48, self.rect.centery + 8)
            self.projectiles.append(
                Projectile(muzzle[0], muzzle[1], target, speed=3.7, color=(168, 113, 224))
            )
            self.cooldown = self.FIRE_INTERVAL
            self.flash = 0.16

        self.projectiles = [
            projectile
            for projectile in self.projectiles
            if projectile.update(dt, self.world_width)
        ]
        return fired

    def take_hit(self) -> bool:
        if not self.alive:
            return False
        self.legs_remaining -= 1
        self.flash = 0.2
        if self.legs_remaining == 0:
            self.alive = False
            self.projectiles.clear()
            return True
        return False

    def reset(self) -> None:
        self.x = self.start_x
        self.direction = -1
        self.legs_remaining = self.LEG_COUNT
        self.alive = True
        self.cooldown = 1.2
        self.flash = 0.0
        self.projectiles.clear()

    def draw(self, surface: pygame.Surface, camera_x: float) -> None:
        if not self.alive:
            return
        for projectile in self.projectiles:
            projectile.draw(surface, camera_x)

        x = round(self.x - camera_x)
        center_x = x + self.WIDTH // 2
        for index in range(self.legs_remaining):
            row, side_index = divmod(index, 2)
            side = -1 if side_index == 0 else 1
            hip = (center_x + side * 42, self.y + 42 + row * 7)
            knee = (center_x + side * (70 + row * 9), self.y + 25 + row * 18)
            foot = (center_x + side * (72 + row * 18), self.y + 112)
            pygame.draw.lines(surface, (54, 43, 79), False, (hip, knee, foot), 9)
            pygame.draw.lines(surface, (143, 104, 180), False, (hip, knee, foot), 3)
            pygame.draw.circle(surface, (225, 192, 231), knee, 5)

        body_color = (255, 171, 105) if self.flash > 0 else (115, 77, 150)
        pygame.draw.ellipse(surface, (48, 39, 72), (x + 18, self.y + 26, 120, 77))
        pygame.draw.ellipse(surface, body_color, (x + 22, self.y + 20, 112, 73))
        pygame.draw.ellipse(surface, (153, 111, 191), (x + 43, self.y + 28, 70, 37))
        pygame.draw.circle(surface, (255, 231, 164), (center_x - 17, self.y + 54), 8)
        pygame.draw.circle(surface, (255, 231, 164), (center_x + 17, self.y + 54), 8)
        pygame.draw.circle(surface, (53, 39, 78), (center_x - 17, self.y + 55), 3)
        pygame.draw.circle(surface, (53, 39, 78), (center_x + 17, self.y + 55), 3)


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
        self.last_safe_position = (self.x, self.y)
        self.invulnerability_time = 0.0
        self.knockback_velocity = 0.0
        self.knockback_time = 0.0
        self.coyote_timer = 0.0

    def reset(self) -> None:
        self.x, self.y = map(float, self.spawn)
        self.vx = self.vy = 0.0
        self.rect.topleft = self.spawn
        self.on_ground = False
        self.last_safe_position = (self.x, self.y)
        self.invulnerability_time = 0.0
        self.knockback_velocity = 0.0
        self.knockback_time = 0.0
        self.coyote_timer = 0.0

    @property
    def is_invulnerable(self) -> bool:
        return self.invulnerability_time > 0

    def take_damage(self, knockback_direction: int) -> None:
        self.invulnerability_time = 1.2
        self.knockback_velocity = knockback_direction * 5.5
        self.knockback_time = 0.18
        self.vy = -8.5
        self.on_ground = False
        self.coyote_timer = 0.0

    def respawn_at_safe_position(self) -> None:
        self.x, self.y = self.last_safe_position
        self.rect.topleft = (round(self.x), round(self.y))
        self.vx = self.vy = 0.0
        self.on_ground = False
        self.invulnerability_time = 1.2
        self.knockback_velocity = 0.0
        self.knockback_time = 0.0
        self.coyote_timer = 0.0
        self.previous_bottom = self.rect.bottom

    def update(self, keys: pygame.key.ScancodeWrapper, platforms: list[Platform], dt: float) -> None:
        self.previous_bottom = self.rect.bottom
        self.invulnerability_time = max(0.0, self.invulnerability_time - dt)
        self.knockback_time = max(0.0, self.knockback_time - dt)
        if self.on_ground:
            self.coyote_timer = COYOTE_TIME
        else:
            self.coyote_timer = max(0.0, self.coyote_timer - dt)
        horizontal = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(keys[pygame.K_LEFT] or keys[pygame.K_a])
        self.vx = horizontal * 4.2
        horizontal_velocity = self.knockback_velocity if self.knockback_time > 0 else self.vx
        jump_pressed = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]
        if jump_pressed and (self.on_ground or self.coyote_timer > 0):
            self.vy = -13.4
            self.on_ground = False
            self.coyote_timer = 0.0

        self.x += horizontal_velocity * dt * FPS
        self.rect.x = round(self.x)
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if horizontal_velocity > 0:
                    self.rect.right = platform.rect.left
                elif horizontal_velocity < 0:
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

        if self.on_ground:
            for platform in platforms:
                overlaps_platform = self.rect.right > platform.rect.left and self.rect.left < platform.rect.right
                if self.rect.bottom == platform.rect.top and overlaps_platform:
                    safe_x = max(
                        platform.rect.left + 12,
                        min(self.x, platform.rect.right - self.WIDTH - 12),
                    )
                    self.last_safe_position = (float(safe_x), self.y)
                    break
        if horizontal:
            self.anim_time += dt * 13

    def draw(self, surface: pygame.Surface, camera_x: float) -> None:
        if self.is_invulnerable and int(self.invulnerability_time * 12) % 2 == 0:
            return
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
