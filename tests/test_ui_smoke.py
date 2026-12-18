import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PyQt6.QtWidgets import QApplication
    from sakukelly.ui.main_window import NAV_SECTIONS, Win
    from sakukelly.ui.widgets import VinylDiscWidget, RechordPlayButton
    HAS_PYQT6 = True
except ImportError:
    HAS_PYQT6 = False


@unittest.skipUnless(HAS_PYQT6, "PyQt6 not available in headless test environment")
class TestUISmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.window = Win()
        cls.window.show()
        cls.app.processEvents()

    @classmethod
    def tearDownClass(cls):
        cls.window.close()
        cls.app.processEvents()

    def test_visible_navigation_sections_local_only(self):
        names = [name for _, name in NAV_SECTIONS]
        self.assertNotIn("Streaming", names)
        self.assertNotIn("Offline", names)
        self.assertNotIn("Playlists", names)
        self.assertIn("Inicio", names)
        self.assertIn("Spotify", names)
        self.assertIn("Canciones", names)
        self.assertIn("Favoritos", names)
        self.assertEqual(len(names), len(set(names)))

    def test_local_sections_open_without_exception(self):
        sections = [
            "Inicio", "Spotify", "Favoritos", "Canciones", "Carpetas",
            "Álbumes", "Artistas", "Géneros", "Cola",
            "Recientes", "Estadísticas", "Top Picks",
        ]
        for section in sections:
            with self.subTest(section=section):
                self.window.nav(section)
                self.app.processEvents()
                self.assertEqual(self.window.view, section)

    def test_rechord_vinyl_and_play_button(self):
        self.assertIsInstance(self.window.vinyl, VinylDiscWidget)
        self.assertIsInstance(self.window.play, RechordPlayButton)
        self.window.set_now("Smoke track", "Smoke artist")
        self.window.play.set_playing_state(True)
        self.window.vinyl.set_playing_state(True)
        self.assertTrue(self.window.play._is_playing)
        self.assertTrue(self.window.vinyl._is_playing)
        self.window.play.set_playing_state(False)
        self.window.vinyl.set_playing_state(False)
        self.assertFalse(self.window.play._is_playing)
        self.assertFalse(self.window.vinyl._is_playing)


if __name__ == "__main__":
    unittest.main()
