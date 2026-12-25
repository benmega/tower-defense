# test_level.py
import json
import unittest
from src.game.level import Level
from src.entities.enemies.enemy_wave import EnemyWave
from src.config.config import LEVELS_JSON_PATH


class TestLevel(unittest.TestCase):
    def setUp(self):
        self.path = [(0, 0), (100, 0), (100, 100)]
        self.enemy_wave_list = [EnemyWave(MockEnemy, 10, 1, self.path, 0), EnemyWave(MockEnemy, 5, 2, self.path, 1)]
        self.level = Level(self.enemy_wave_list, self.path, 1)

    def test_initialization(self):
        self.assertEqual(len(self.level.enemy_wave_list), len(self.enemy_wave_list))
        self.assertEqual(self.level.path, self.path)
        self.assertEqual(self.level.level_number, 1)
        self.assertEqual(self.level.current_wave_index, -1)
        self.assertEqual(self.level.active_waves, [])
        first, second = self.level.enemy_wave_list
        self.assertEqual(first.start_time, self.level.start_time + 5000)
        self.assertEqual(second.start_time, first.start_time + 10000)

    def test_enemy_wave_handling(self):
        # Each call activates one more wave, until there are none left
        first, second = self.enemy_wave_list
        self.assertEqual(self.level.get_next_wave(), [first])
        self.assertEqual(self.level.get_next_wave(), [first, second])
        self.assertEqual(self.level.get_next_wave(), [])
        self.assertEqual(self.level.current_wave_index, 1)

    def test_level_progression(self):
        first, second = self.enemy_wave_list
        self.level.update_level(first.start_time)
        self.assertEqual((first.spawned_count, second.spawned_count), (1, 0))
        self.level.update_level(second.start_time)
        self.assertEqual((first.spawned_count, second.spawned_count), (2, 1))
        self.assertEqual(self.level.current_wave_index, 1)

        self.level.reset()
        self.assertEqual((first.spawned_count, second.spawned_count), (0, 0))
        self.assertEqual(self.level.current_wave_index, -1)
        self.assertEqual(self.level.active_waves, [])

    def test_load_levels(self):
        with open(LEVELS_JSON_PATH) as file:
            data = json.load(file)['levels']
        levels = Level.load_levels()

        self.assertEqual(len(levels), len(data))
        for level, expected in zip(levels, data):
            self.assertEqual(level.level_number, expected['level_number'])
            self.assertEqual(level.path, [(point['x'], point['y']) for point in expected['path']])
            self.assertEqual([(wave.enemy_type.__name__, wave.count, wave.spawn_interval)
                              for wave in level.enemy_wave_list],
                             [(wave['enemy_type'], wave['count'], wave['spawn_interval'])
                              for wave in expected['enemy_waves']])


# Mock class for Enemy, as EnemyWave requires an enemy type
class MockEnemy:
    def __init__(self, path):
        self.path = path


if __name__ == '__main__':
    unittest.main()
