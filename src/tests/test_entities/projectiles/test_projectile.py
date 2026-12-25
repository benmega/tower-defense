# test_projectile.py

import unittest
from unittest.mock import Mock
import pygame
from src.tests import support
from src.entities.projectiles.projectile import Projectile
from src.entities.enemies.basic_enemy import BasicEnemy

class TestProjectile(unittest.TestCase):
    def setUp(self):
        # Setup a projectile and a mock enemy for each test
        support.init_display()
        self.enemy = Mock(spec=BasicEnemy)
        self.enemy.rect = pygame.Rect(100, 100, 33, 37)
        self.projectile = Projectile(0, 0, self.enemy, 5, 10)  # Starting at (0, 0) going to enemy speed 5, damage 10

    def test_initial_state(self):
        # Test initial state of the projectile
        self.assertEqual(self.projectile.rect.topleft, (0, 0))
        self.assertEqual(self.projectile.state, 'in-flight')

    def test_movement_towards_target(self):
        # Test movement towards the target
        self.projectile.move()
        self.assertGreater(self.projectile.rect.x, 0)
        self.assertGreater(self.projectile.rect.y, 0)

    def test_hit_target(self):
        # Test hitting the target
        for _ in range(100):
            if self.projectile.state != 'in-flight':
                break
            self.projectile.move()
        self.assertEqual(self.projectile.state, 'expired')
        self.enemy.take_damage.assert_called_once_with(10)
        self.assertTrue(self.projectile.hit_target())

    def test_out_of_bounds(self):
        # Test behavior when projectile goes out of bounds
        # A projectile chasing a target off the screen expires at the edge without hitting it
        self.enemy.rect.topleft = (-100, 0)
        for _ in range(50):
            if self.projectile.state != 'in-flight':
                break
            self.projectile.move()
        self.assertTrue(self.projectile.out_of_bounds())
        self.assertEqual(self.projectile.state, 'expired')
        self.enemy.take_damage.assert_not_called()

    def tearDown(self):
        # Teardown if necessary
        pass

if __name__ == '__main__':
    unittest.main()
