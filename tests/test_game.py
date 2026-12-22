import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from platformer.audio import AudioManager
from platformer.entities import Coin, Enemy, Platform, Player, Projectile, ShootingEnemy
from platformer.game import Game
from platformer.level import Level
from platformer.level_data import LEVELS


class PressedKeys:
    def __init__(self, *keys: int) -> None:
        self.keys = set(keys)

    def __getitem__(self, key: int) -> bool:
        return key in self.keys


class PlatformerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((1, 1))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_game_has_three_adventure_levels_and_a_boss_level(self):
        self.assertEqual(len(LEVELS), 4)
        for spec in LEVELS[:-1]:
            level = Level(spec)
            self.assertGreaterEqual(spec.goal_x, 0)
            self.assertTrue(level.platforms)
            self.assertTrue(level.coins)
            self.assertTrue(level.enemies)
            self.assertTrue(level.shooters)
            self.assertIsNone(level.boss)

        boss_level = Level(LEVELS[-1])
        self.assertTrue(boss_level.platforms)
        self.assertIsNotNone(boss_level.boss)
        self.assertFalse(boss_level.enemies)
        self.assertFalse(boss_level.shooters)

    def test_collected_coins_persist_when_enemies_reset(self):
        level = Level(LEVELS[0])
        original_enemy_x = level.enemies[0].x
        level.coins[0].collected = True
        level.enemies[0].alive = False
        level.enemies[0].x += 25
        level.shooters[0].alive = False
        level.shooters[0].projectiles.append(Projectile(10, 10, (20, 20)))

        level.reset_enemies()

        self.assertTrue(level.coins[0].collected)
        self.assertTrue(level.enemies[0].alive)
        self.assertEqual(level.enemies[0].x, original_enemy_x)
        self.assertTrue(all(shooter.alive for shooter in level.shooters))
        self.assertTrue(all(not shooter.projectiles for shooter in level.shooters))

    def test_player_lands_on_platform(self):
        platform = Level(LEVELS[0]).platforms[0]
        player = Player(100, 410)
        keys = pygame.key.get_pressed()

        for _ in range(30):
            player.update(keys, [platform], 1 / 60)

        self.assertTrue(player.on_ground)
        self.assertEqual(player.rect.bottom, platform.rect.top)
        self.assertEqual(player.last_safe_position, (player.x, player.y))

    def test_player_can_jump_just_after_leaving_a_platform(self):
        platform = Platform((0, 100, 100, 20))
        player = Player(65, 56)
        player.on_ground = True
        move_right = PressedKeys(pygame.K_RIGHT)

        for _ in range(12):
            player.update(move_right, [platform], 1 / 60)
            if not player.on_ground:
                break

        self.assertFalse(player.on_ground)
        self.assertGreater(player.coyote_timer, 0)

        player.update(PressedKeys(pygame.K_SPACE), [platform], 1 / 60)

        self.assertLess(player.vy, 0)
        self.assertEqual(player.coyote_timer, 0)

    def test_coyote_time_expires_while_airborne(self):
        player = Player(200, 100)
        player.coyote_timer = 0.01

        player.update(PressedKeys(pygame.K_SPACE), [], 1 / 60)

        self.assertGreater(player.vy, 0)
        self.assertEqual(player.coyote_timer, 0)

    def test_level_restarts_only_after_three_hits(self):
        game = Game()
        try:
            game.start()
            current_level = game.level
            game.level.coins[0].collected = True
            game.score = 3

            self.assertFalse(game._take_damage(200))
            self.assertEqual(game.health, 2)
            self.assertIs(game.level, current_level)
            self.assertTrue(game.level.coins[0].collected)

            game._take_damage(200)
            self.assertEqual(game.health, 2)
            game.player.invulnerability_time = 0
            game._take_damage(200)
            self.assertEqual(game.health, 1)
            game.player.invulnerability_time = 0
            restarted = game._take_damage(200)

            self.assertTrue(restarted)
            self.assertIsNot(game.level, current_level)
            self.assertEqual(game.health, game.MAX_HEALTH)
            self.assertEqual(game.score, 2)
            self.assertFalse(game.level.coins[0].collected)
        finally:
            game.audio.stop()

    def test_fall_costs_health_and_returns_to_last_safe_position(self):
        game = Game()
        try:
            game.start()
            current_level = game.level
            enemy = game.level.enemies[0]
            enemy.alive = False
            game.player.last_safe_position = (100.0, 422.0)
            game.player.x = 100.0
            game.player.y = 700.0
            game.player.rect.topleft = (100, 700)

            game._update(1 / 60)

            self.assertEqual(game.health, 2)
            self.assertIs(game.level, current_level)
            self.assertFalse(enemy.alive)
            self.assertEqual(game.player.rect.topleft, (100, 422))
            self.assertTrue(game.player.is_invulnerable)
        finally:
            game.audio.stop()

    def test_walking_enemies_patrol_and_turn_at_their_limits(self):
        for spec in LEVELS:
            for x, y, left, right in spec.enemies:
                enemy = Enemy(x, y, left, right)
                self.assertLessEqual(left, x)
                self.assertLess(x + enemy.rect.width, right)

                enemy.update(1 / 60)
                self.assertGreater(enemy.x, x)

                enemy.x = float(right - enemy.rect.width)
                enemy.direction = 1
                enemy.update(1 / 60)
                self.assertEqual(enemy.direction, -1)
                self.assertEqual(enemy.x + enemy.rect.width, right)

    def test_coin_and_enemy_have_expected_collision_rectangles(self):
        self.assertEqual(Coin(50, 60).rect.center, (50, 60))
        self.assertEqual(Enemy(10, 20, 0, 100).rect.size, (34, 30))

    def test_shooter_aims_and_fires_projectiles(self):
        shooter = ShootingEnemy(100, 100)
        shooter.cooldown = 0

        fired = shooter.update(1 / 60, (300, 200), 1000)

        self.assertTrue(fired)
        self.assertEqual(len(shooter.projectiles), 1)
        self.assertGreater(shooter.projectiles[0].vx, 0)
        self.assertGreater(shooter.projectiles[0].vy, 0)

    def test_spider_boss_loses_one_leg_per_stomp(self):
        boss = Level(LEVELS[-1]).boss
        if boss is None:
            self.fail("The final level must contain the spider boss.")

        for remaining_legs in range(boss.LEG_COUNT - 1, 0, -1):
            self.assertFalse(boss.take_hit())
            self.assertEqual(boss.legs_remaining, remaining_legs)

        self.assertTrue(boss.take_hit())
        self.assertFalse(boss.alive)
        self.assertEqual(boss.legs_remaining, 0)

    def test_final_goal_unlocks_only_after_spider_boss_is_defeated(self):
        game = Game()
        try:
            game.start()
            game.level_index = len(LEVELS) - 1
            game.level = Level(LEVELS[-1])
            game.player.x = float(game.level.goal.x)
            game.player.y = float(game.level.goal.top - Player.HEIGHT)
            game.player.rect.topleft = (game.level.goal.x, game.level.goal.top - Player.HEIGHT)
            game.player.on_ground = True

            game._update(1 / 60)

            self.assertEqual(game.state, "playing")
            self.assertEqual(game.level_index, len(LEVELS) - 1)
            boss = game.level.boss
            if boss is None:
                self.fail("The final level must contain the spider boss.")
            boss.alive = False

            game._update(1 / 60)

            self.assertEqual(game.state, "win")
        finally:
            game.audio.stop()

    def test_stomped_turret_stays_destroyed_while_player_bounces(self):
        game = Game()
        try:
            game.start()
            shooter = game.level.shooters[0]
            shooter.alive = False
            game.player.x = float(shooter.x)
            game.player.y = float(shooter.y - Player.HEIGHT)
            game.player.rect.topleft = (shooter.x, shooter.y - Player.HEIGHT)
            game.player.on_ground = True
            game.player.vy = -8.5

            game._update(1 / 60)

            self.assertFalse(shooter.alive)
            self.assertNotEqual(game.player.rect.topleft, game.player.spawn)
        finally:
            game.audio.stop()

    def test_audio_manager_generates_music_and_can_mute(self):
        audio = AudioManager()
        self.assertTrue(audio.available)
        self.assertGreater(audio.music.get_length(), 5)
        self.assertEqual(set(audio.effects), {"jump", "coin", "stomp", "hurt", "shoot", "level", "victory"})

        audio.toggle_mute()
        self.assertTrue(audio.muted)
        self.assertEqual(audio.music_channel.get_volume(), 0)
        audio.toggle_mute()
        self.assertAlmostEqual(audio.music_channel.get_volume(), audio.MUSIC_VOLUME, delta=0.01)
        audio.stop()


if __name__ == "__main__":
    unittest.main()
