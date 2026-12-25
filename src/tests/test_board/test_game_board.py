# test_game_board.py

import unittest
import pygame

from src.tests import support
from src.board.game_board import GameBoard
from src.config.config import TILE_SIZE


class TestGameBoard(unittest.TestCase):
    def setUp(self):
        support.init_display()
        self.board = GameBoard(10, 10)  # 10x10 grid
        width, height = TILE_SIZE
        self.path = [(0, 0), (5 * width, 0), (5 * width, 5 * height)]

    def test_update_board(self):
        # A new path replaces the layout
        self.assertIs(self.board.get_tile_image(0, 0, self.path), self.board.entrance_image)
        self.assertIs(self.board.get_tile_image(3, 0), self.board.path_image)
        self.assertIs(self.board.get_tile_image(5, 5), self.board.exit_image)
        self.assertIs(self.board.get_tile_image(3, 3), self.board.grass_image)

    def test_draw_board(self):
        screen = pygame.Surface((10 * TILE_SIZE[0], 10 * TILE_SIZE[1]))
        self.board.draw_board(screen, self.path)

        for (x, y), image in [((0, 0), self.board.entrance_image), ((3, 0), self.board.path_image),
                              ((5, 5), self.board.exit_image), ((3, 3), self.board.grass_image)]:
            expected = pygame.Surface(TILE_SIZE)
            expected.blit(image, (0, 0))
            drawn = screen.subsurface((x * TILE_SIZE[0], y * TILE_SIZE[1], *TILE_SIZE))
            self.assertEqual(pygame.image.tobytes(drawn, 'RGB'), pygame.image.tobytes(expected, 'RGB'), (x, y))


if __name__ == '__main__':
    unittest.main()
