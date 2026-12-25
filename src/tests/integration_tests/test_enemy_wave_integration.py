# test_enemy_wave_integration.py

import unittest
from unittest.mock import Mock

from src.tests import support
from src.game.level import Level
from src.entities.enemies.enemy_wave import EnemyWave
from src.entities.enemies.basic_enemy import BasicEnemy
from src.managers.enemy_manager import EnemyManager


class TestEnemyWaveIntegration(unittest.TestCase):
    def setUp(self):
        # Create a sample level with a specific path and an enemy wave
        support.init_display()
        self.path = [(0, 0), (100, 0), (100, 100)]
        self.enemy_wave = EnemyWave(BasicEnemy, 5, 2000, self.path, 0)  # 5 enemies, 2-second spawn interval
        self.level = Level([self.enemy_wave], self.path, 1)

    def test_enemy_spawn(self):
        start = self.enemy_wave.start_time
        self.assertEqual(self.level.update_level(start - 1), [])
        spawned = self.level.update_level(start)
        self.assertEqual(len(spawned), 1)
        self.assertEqual(spawned[0].rect.topleft, self.path[0])
        self.assertEqual(self.level.update_level(start + 1999), [])
        self.assertEqual(len(self.level.update_level(start + 2000)), 1)

    def test_enemy_movement(self):
        # An enemy follows the path to its end, where it damages the player and leaves
        reached_end = Mock()
        manager = EnemyManager(Mock(current_level=None), reach_end_callback=reached_end)
        enemy = self.level.update_level(self.enemy_wave.start_time)[0]
        manager.add_enemy(enemy)

        for _ in range(150):
            manager.update()
        self.assertEqual(enemy.rect.x, 100)
        self.assertGreater(enemy.rect.y, 0)
        self.assertLess(enemy.rect.y, 100)

        for _ in range(100):
            manager.update()
        reached_end.assert_called_once_with(enemy.damage_to_player)
        self.assertNotIn(enemy, manager.entities)


if __name__ == '__main__':
    unittest.main()
