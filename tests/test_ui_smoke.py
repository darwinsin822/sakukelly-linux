import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication

from sakukelly.ui.main_window import NAV_SECTIONS, Win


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

    def test_visible_navigation_sections(self):
        names = [name for _, name in NAV_SECTIONS]
        self.assertNotIn("Offline", names)
        self.assertNotIn("Playlists", names)
        self.assertEqual(len(names), len(set(names)))

    def test_remaining_sections_open_without_exception(self):
        sections = [
            "Inicio", "Streaming", "Spotify", "Favoritos", "Canciones",
            "Carpetas", "Álbumes", "Artistas", "Géneros", "Descargas",
            "Cola", "Recientes", "Estadísticas", "Top Picks",
        ]
        for section in sections:
            with self.subTest(section=section):
                self.window.nav(section)
                self.app.processEvents()
                self.assertEqual(self.window.view, section)

    def test_material_player_state(self):
        self.window.set_now("Smoke track", "Smoke artist")
        self.window.play.set_playing_state(True)
        self.assertTrue(self.window.play._is_playing)
        self.window.play.set_playing_state(False)
        self.assertFalse(self.window.play._is_playing)


if __name__ == "__main__":
    unittest.main()
