# test_basic_enemy.py

import unittest
from src.tests import support
from src.entities.enemies.basic_enemy import BasicEnemy

class TestBasicEnemy(unittest.TestCase):
    def setUp(self):
        # Setup a basic enemy instance for each test
        support.init_display()
        self.path = [(0, 0), (10, 0), (10, 10)]
        self.enemy = BasicEnemy(self.path)

    def test_initial_position(self):
        # Test if the enemy is correctly positioned at the start of the path
        self.assertEqual(self.enemy.rect.topleft, self.path[0])

    def test_movement(self):
        # Test if the enemy moves along the path
        self.enemy.move()  # reaches the first path point, where it spawned
        self.enemy.move()
        self.assertEqual(self.enemy.rect.topleft, (1, 0))

    def test_slowed_enemy_moves_at_half_speed_in_every_direction(self):
        for start, end in [((0, 0), (100, 0)), ((100, 0), (0, 0)), ((0, 0), (0, 100)), ((0, 100), (0, 0))]:
            with self.subTest(start=start, end=end):
                enemy = BasicEnemy([start, end])
                enemy.move()  # reaches the first path point, where it spawned
                enemy.apply_slow_effect(percentage_reduction=0.5, duration=60)
                for _ in range(20):
                    enemy.update()
                self.assertEqual(abs(enemy.rect.x - start[0]) + abs(enemy.rect.y - start[1]), 10)

    def test_health_reduction(self):
        # Test if health reduces correctly when taking damage
        initial_health = self.enemy.health
        self.enemy.take_damage(10)
        self.assertEqual(self.enemy.health, initial_health - 10)

    def test_death(self):
        # Test if enemy correctly dies when health reaches zero
        self.enemy.take_damage(self.enemy.health)
        self.assertEqual(self.enemy.health, 0)
        self.assertEqual(self.enemy.state, 'dead')

    def test_reached_goal(self):
        # Test if the enemy correctly identifies reaching the end of the path
        for _ in range(30):  # the path is 20 pixels long at 1 pixel per frame
            self.enemy.move()
        self.assertEqual(self.enemy.rect.topleft, self.path[-1])
        self.assertEqual(self.enemy.state, 'finished')
        self.assertTrue(self.enemy.reached_goal)

    def tearDown(self):
        # Teardown if necessary
        pass

if __name__ == '__main__':
    unittest.main()
