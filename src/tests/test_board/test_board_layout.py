# test_board_layout.py

import unittest
from unittest.mock import Mock

from src.tests import support
from src.board.game_board import GameBoard
from src.config.config import TILE_SIZE, TOWER_TYPES
from src.entities.Player import Player
from src.managers.tower_manager import TowerManager


def pixel(grid_x, grid_y):
    return grid_x * TILE_SIZE[0], grid_y * TILE_SIZE[1]


class TestBoardLayout(unittest.TestCase):
    def setUp(self):
        support.init_display()
        self.board = GameBoard(10, 10)  # 10x10 grid
        # Down the left edge, then along row 5
        self.board.path_layout = self.board.create_path_layout([pixel(0, 0), pixel(0, 5), pixel(9, 5)])

    def test_tower_placement(self):
        # A tower is built on grass and paid for, and refused on the path
        player = Player(None, None)
        manager = TowerManager(player)
        game = Mock(board=self.board)
        cost = TOWER_TYPES['Basic']['cost']
        gold = player.gold

        self.assertFalse(manager.add_tower_if_possible(*pixel(0, 3), player, game))
        self.assertEqual((manager.towers, player.gold), ([], gold))

        x, y = pixel(4, 2)
        self.assertTrue(manager.add_tower_if_possible(x + 5, y + 5, player, game))
        self.assertEqual((manager.towers[0].x, manager.towers[0].y), (x, y))
        self.assertEqual(player.gold, gold - cost)

        player.gold = cost - 1
        self.assertFalse(manager.add_tower_if_possible(*pixel(5, 2), player, game))
        self.assertEqual(len(manager.towers), 1)

    def test_grid_boundaries(self):
        self.assertTrue(self.board.is_valid_position(0, 0))
        self.assertTrue(self.board.is_valid_position(9, 9))
        for outside in [(-1, 0), (0, -1), (10, 0), (0, 10)]:
            self.assertFalse(self.board.is_valid_position(*outside), outside)
            self.assertIsNone(self.board.get_tower_at(*outside))
        self.assertFalse(self.board.can_build_at(pixel(10, 2)))
        self.assertFalse(self.board.can_build_at(pixel(2, 10)))


if __name__ == '__main__':
    unittest.main()
