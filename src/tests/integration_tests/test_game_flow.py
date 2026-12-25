# test_game_flow.py

import unittest
from unittest.mock import patch

import pygame

from src.tests import support
from src.config.config import PLAYER_GOLD, PLAYER_HEALTH, TOWER_TYPES, TILE_SIZE
from src.game.game import Game
from src.game.game_state import GameState


class TestGameFlow(unittest.TestCase):
    def setUp(self):
        support.init_display()
        self.game = Game()
        self.game.initialize_game(0)

    def test_game_start(self):
        self.assertEqual(self.game.current_state, GameState.PLAYING)
        self.assertEqual(self.game.level_manager.current_level_index, 0)
        self.assertEqual(self.game.player.gold, PLAYER_GOLD)
        self.assertEqual(self.game.player.health, PLAYER_HEALTH)

    def test_click_builds_tower(self):
        click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(10 * TILE_SIZE[0], 10 * TILE_SIZE[1]), button=1)
        self.game.board.path_layout = [['G'] * self.game.board.width for _ in range(self.game.board.height)]
        with patch('pygame.event.get', return_value=[click]):
            self.game.event_manager.process_events(self.game)
        self.assertEqual(len(self.game.tower_manager.towers), 1)
        self.assertEqual(self.game.player.gold, PLAYER_GOLD - TOWER_TYPES['Basic']['cost'])

    def test_game_end(self):
        # An enemy walking off the end of the path with the player on their last health ends the level
        level = self.game.level_manager.current_level
        wave = level.enemy_wave_list[0]
        enemy = wave.enemy_type(level.path)
        enemy.rect.topleft = level.path[-1]
        enemy.path_index = len(level.path)
        self.game.enemy_manager.add_enemy(enemy)
        self.game.player.health = enemy.damage_to_player

        self.game.update(0.016)

        self.assertEqual(self.game.player.health, 0)
        self.assertEqual(self.game.current_state, GameState.LEVEL_DEFEAT)


if __name__ == '__main__':
    unittest.main()
