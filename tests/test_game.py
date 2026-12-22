import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from platformer.audio import AudioManager
from platformer.entities import Coin, Enemy, Player
from platformer.level import Level
from platformer.level_data import LEVELS


class PlatformerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((1, 1))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_game_has_three_playable_level_specs(self):
        self.assertEqual(len(LEVELS), 3)
        for spec in LEVELS:
            level = Level(spec)
            self.assertGreaterEqual(spec.goal_x, 0)
            self.assertTrue(level.platforms)
            self.assertTrue(level.coins)
            self.assertTrue(level.enemies)

    def test_collected_coins_persist_when_enemies_reset(self):
        level = Level(LEVELS[0])
        original_enemy_x = level.enemies[0].x
        level.coins[0].collected = True
        level.enemies[0].alive = False
        level.enemies[0].x += 25

        level.reset_enemies()

        self.assertTrue(level.coins[0].collected)
        self.assertTrue(level.enemies[0].alive)
        self.assertEqual(level.enemies[0].x, original_enemy_x)

    def test_player_lands_on_platform(self):
        platform = Level(LEVELS[0]).platforms[0]
        player = Player(100, 410)
        keys = pygame.key.get_pressed()

        for _ in range(30):
            player.update(keys, [platform], 1 / 60)

        self.assertTrue(player.on_ground)
        self.assertEqual(player.rect.bottom, platform.rect.top)

    def test_coin_and_enemy_have_expected_collision_rectangles(self):
        self.assertEqual(Coin(50, 60).rect.center, (50, 60))
        self.assertEqual(Enemy(10, 20, 0, 100).rect.size, (34, 30))

    def test_audio_manager_generates_music_and_can_mute(self):
        audio = AudioManager()
        self.assertTrue(audio.available)
        self.assertGreater(audio.music.get_length(), 5)
        self.assertEqual(set(audio.effects), {"jump", "coin", "stomp", "hurt", "level", "victory"})

        audio.toggle_mute()
        self.assertTrue(audio.muted)
        self.assertEqual(audio.music_channel.get_volume(), 0)
        audio.toggle_mute()
        self.assertAlmostEqual(audio.music_channel.get_volume(), audio.MUSIC_VOLUME, delta=0.01)
        audio.stop()


if __name__ == "__main__":
    unittest.main()
