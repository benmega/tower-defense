# test_game.py
import unittest
from unittest.mock import Mock, patch
import pygame
from src.tests import support
from src.game.game import Game
from src.game.game_state import GameState

class TestGame(unittest.TestCase):
    def setUp(self):
        # Setup a game instance for each test
        support.init_display()
        self.game = Game()
        # Mocking necessary attributes and methods
        self.game.screen = Mock()
        self.game.clock = Mock()
        self.game.clock.tick.return_value = 16

    def test_initialization(self):
        # Test game initialization state
        self.assertIsNotNone(self.game.screen)
        self.assertEqual(self.game.is_running, False)
        self.assertIsNone(self.game.current_state)
        self.assertEqual(self.game.tower_manager.towers, [])

    @patch('pygame.event.get')
    def test_event_handling(self, mock_event_get):
        # Closing the window stops the main loop
        self.game.is_running = True
        mock_event_get.return_value = [pygame.event.Event(pygame.QUIT)]
        self.game.event_manager.process_events(self.game)
        self.assertFalse(self.game.is_running)

    def test_game_loop(self):
        # The loop processes events, updates and draws until something stops it
        def process_events(game):
            game.is_running = self.game.event_manager.process_events.call_count < 2

        with patch.object(self.game.event_manager, 'process_events', side_effect=process_events), \
                patch.object(self.game, 'update') as update, patch.object(self.game, 'draw') as draw:
            self.game.run()
        self.assertEqual(update.call_count, 2)
        self.assertEqual(draw.call_count, 2)

    def test_level_progression(self):
        # Test starting and completing a level
        self.game.initialize_game(0)
        level = self.game.level_manager.current_level
        self.assertIs(level, self.game.level_manager.levels[0])
        self.assertEqual(len(self.game.level_manager.wave_panel.buttons), len(level.enemy_wave_list))
        self.assertFalse(self.game.level_manager.check_level_complete())

        for wave in level.enemy_wave_list:
            wave.spawned_count = wave.count
        self.game.update(0.016)
        self.assertEqual(self.game.current_state, GameState.LEVEL_COMPLETE)
        self.assertIn(1, self.game.player.unlocked_levels)

    def test_game_over_condition(self):
        self.game.initialize_game(0)
        self.assertFalse(self.game.check_game_over())
        self.game.player_take_damage_callback(self.game.player.health)
        self.assertEqual(self.game.player.health, 0)
        self.assertTrue(self.game.check_game_over())
        self.assertEqual(self.game.current_state, GameState.LEVEL_DEFEAT)

    def tearDown(self):
        # Teardown if necessary
        pass

if __name__ == '__main__':
    unittest.main()
