# test_helpers.py
import unittest
from src.utils import helpers
import os
from src.tests import support

class TestHelpers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        support.init_display()
        # An image the game ships, relative to the repository root like every asset path
        cls.example_image_path = 'assets/images/towers/basic_tower.png'
        cls.expected_dimensions = (64, 64)  # Example expected dimensions after scaling

    def test_load_scaled_image(self):
        # Test loading an image with a valid path and scaling it
        if not os.path.exists(self.example_image_path):
            self.fail(f"Test image not found at path: {self.example_image_path}")

        image = helpers.load_scaled_image(self.example_image_path, self.expected_dimensions)
        self.assertIsNotNone(image, "The loaded image should not be None")
        self.assertEqual(image.get_size(), self.expected_dimensions, "The image dimensions should match the expected dimensions")


if __name__ == '__main__':
    unittest.main()
