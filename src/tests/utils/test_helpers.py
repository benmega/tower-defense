# test_helpers.py
import unittest
from src.utils.helpers import load_scaled_image


class TestHelpers(unittest.TestCase):

    def test_load_scaled_image_without_path(self):
        self.assertIsNone(load_scaled_image('', (10, 10)))
        self.assertIsNone(load_scaled_image(None, (10, 10)))

    def test_load_scaled_image_invalid_path(self):
        # A missing file is an error, not a silent blank
        with self.assertRaises(FileNotFoundError):
            load_scaled_image('assets/images/no_such_image.png', (10, 10))


if __name__ == '__main__':
    unittest.main()
