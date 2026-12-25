# test_tower_manager.py
import unittest
from unittest.mock import patch

import pygame

from src.tests import support
from src.config.config import TOWER_TYPES, PROJECTILE_TYPES, ENEMY_GOLD_VALUE
from src.entities.Player import Player
from src.entities.enemies.basic_enemy import BasicEnemy
from src.entities.towers.tower_types import BasicTower, SniperTower
from src.managers.collision_manager import CollisionManager
from src.managers.projectile_manager import ProjectileManager
from src.managers.tower_manager import TowerManager


class TestTowerManager(unittest.TestCase):
    def setUp(self):
        support.init_display()
        pygame.mixer.init()  # The manager loads its build sound
        self.player = Player(None, None)
        self.tower_manager = TowerManager(self.player)

    def fire_and_land(self, tower_type, enemy):
        """Builds a tower next to the enemy and runs the game's frame steps until its first shot hits."""
        self.tower_manager.towers = []
        self.tower_manager.select_tower_type(tower_type)
        self.tower_manager.add_tower(0, 0)
        projectiles = ProjectileManager()
        with patch.object(enemy, 'take_damage', wraps=enemy.take_damage) as take_damage:
            for _ in range(60):
                self.tower_manager.update([enemy], projectiles)
                projectiles.update_entities()
                CollisionManager().handle_group_collisions([enemy], projectiles.projectiles)
                if take_damage.called:
                    break
        take_damage.assert_any_call(PROJECTILE_TYPES[tower_type]['damage'])

    def test_every_tower_type_fires_and_hits(self):
        for tower_type in TOWER_TYPES:
            with self.subTest(tower_type):
                self.fire_and_land(tower_type, BasicEnemy([(20, 0), (400, 0)]))

    def test_frost_tower_slows_enemy(self):
        enemy = BasicEnemy([(20, 0), (400, 0)])
        self.fire_and_land('Frost', enemy)
        self.assertEqual(enemy.speed, enemy.original_speed * 0.5)

    def test_gold_boost_tower_raises_enemy_gold(self):
        enemy = BasicEnemy([(20, 0), (400, 0)])
        self.fire_and_land('GoldBoost', enemy)
        self.assertEqual(enemy.gold_value, int(ENEMY_GOLD_VALUE * 1.2))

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
