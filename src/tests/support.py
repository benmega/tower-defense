# Shared test setup: run pygame without a window or a sound card.
import os

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import pygame


def init_display():
    """Images can only be converted once a display exists."""
    pygame.display.init()
    pygame.display.set_mode((1, 1))
