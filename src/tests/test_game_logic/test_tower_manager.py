# test_tower_manager.py
import unittest

import pygame

from src.tests import support
from src.entities.Player import Player
from src.entities.enemies.basic_enemy import BasicEnemy
from src.entities.towers.tower_types import BasicTower, SniperTower
from src.managers.projectile_manager import ProjectileManager
from src.managers.tower_manager import TowerManager


class TestTowerManager(unittest.TestCase):
    def setUp(self):
        support.init_display()
        pygame.mixer.init()  # The manager loads its build sound
        self.player = Player(None, None)
        self.tower_manager = TowerManager(self.player)

    def test_add_tower(self):
        self.tower_manager.select_tower_type('Sniper')
        self.tower_manager.add_tower(66, 74)
        [tower] = self.tower_manager.get_towers()
        self.assertIsInstance(tower, SniperTower)
        self.assertEqual((tower.x, tower.y), (66, 74))

    def test_add_tower_with_damage_boost(self):
        self.player.skills = {'damage_boost': 2}
        self.tower_manager.add_tower(0, 0)
        self.assertAlmostEqual(self.tower_manager.towers[0].damage, 11)

    def test_remove_tower(self):
        self.tower_manager.add_tower(0, 0)
        self.tower_manager.add_tower(66, 74)
        first, second = self.tower_manager.towers
        self.assertIsInstance(first, BasicTower)

        self.tower_manager.remove_tower(first.id)
        self.assertEqual(self.tower_manager.towers, [second])
        self.tower_manager.remove_tower(first.id)  # already gone
        self.assertEqual(self.tower_manager.towers, [second])

    def test_attack_speed_skill_makes_towers_fire_more_often(self):
        def shots_in_two_seconds(skill_level):
            self.player.skills = {'attack_speed': skill_level}
            manager = TowerManager(self.player)
            manager.add_tower(0, 0)
            projectiles = ProjectileManager()
            enemy = BasicEnemy([(40, 0), (400, 0)])
            for _ in range(120):
                manager.update([enemy], projectiles)
            return len(projectiles.projectiles)

        # One frame less between shots per level: 20 frames unskilled, 12 at the maximum level of 8
        self.assertEqual(shots_in_two_seconds(0), 6)
        self.assertEqual(shots_in_two_seconds(8), 10)

    def test_update_towers(self):
        # A tower fires at an enemy in range, then waits out its cooldown
        projectiles = ProjectileManager()
        enemy = BasicEnemy([(40, 0), (400, 0)])
        self.tower_manager.add_tower(0, 0)
        frames_between_shots = self.tower_manager.towers[0].attack_speed

        for _ in range(frames_between_shots):
            self.tower_manager.update([enemy], projectiles)
        self.assertEqual(len(projectiles.projectiles), 1)
        self.assertIs(projectiles.projectiles[0].target, enemy)

        self.tower_manager.update([enemy], projectiles)
        self.assertEqual(len(projectiles.projectiles), 2)


if __name__ == '__main__':
    unittest.main()
