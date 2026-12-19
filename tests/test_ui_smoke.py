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

    def test_player_buttons_and_apple_lyrics_safe(self):
        # Shuffle / Repeat toggles
        self.window.shuffleBtn.setChecked(True)
        self.assertTrue(self.window.shuffle)
        self.window.shuffleBtn.setChecked(False)
        self.assertFalse(self.window.shuffle)
        self.window.repeatBtn.setChecked(True)
        self.assertTrue(self.window.repeat)
        self.window.repeatBtn.setChecked(False)
        self.assertFalse(self.window.repeat)
        # Transport & favorite with empty queue must not crash
        self.window.toggle()
        self.window.prev()
        self.window.next()
        self.window.favorite()
        # show_track_info(False) regression (signal clicked(bool)): patch QMessageBox so no modal blocks
        from unittest.mock import patch
        with patch("sakukelly.ui.main_window.QMessageBox.information") as mock_info:
            self.window.show_track_info(False)
            self.assertTrue(mock_info.called or not self.window.local_current)
        # Lyrics toggle & Apple Music KaraokeLabel depth/click-to-seek
        self.window.lyricsBtn.setChecked(True)
        self.app.processEvents()
        self.assertTrue(self.window.lyricsPanel.isVisible())
        lbl = self.window._make_lyric_label("Test lyric line", timestamp=12.5)
        lbl.set_distance(0)
        self.assertTrue(lbl.property("current"))
        lbl.set_distance(1)
        self.assertTrue(lbl.property("near"))
        self.window.lyricsBtn.setChecked(False)
        self.app.processEvents()
        self.assertFalse(self.window.lyricsPanel.isVisible())

    def test_volume_mute_seek_and_local_actions(self):
        # Volumen + silencio desde los controles reales del reproductor
        self.window.volSlider.setValue(40)
        self.assertAlmostEqual(self.window.base_volume, 0.40, places=2)
        self.window.muteBtn.click()
        self.app.processEvents()
        self.assertTrue(self.window.au.isMuted())
        self.assertTrue(self.window.muteBtn.isChecked())
        self.window.muteBtn.click()
        self.app.processEvents()
        self.assertFalse(self.window.au.isMuted())
        self.assertFalse(self.window.muteBtn.isChecked())
        # Arrastrar el slider sin fuente cargada no debe romper ni bloquear
        self.window.sl.sliderPressed.emit()
        self.window.sl.sliderMoved.emit(500)
        self.assertEqual(self.window.tm.text(), "0:00")
        self.window.sl.sliderReleased.emit()
        self.assertFalse(self.window._slider_dragging)
        # Radio local: no debe intentar abrir una sección de streaming inexistente
        self.window.start_radio("Artist", "Title")
        self.assertEqual(self.window.view, "Canciones")
        # Las acciones de vídeo local existen y no lanzan AttributeError
        self.window.local_current = None
        self.assertIsNone(self.window.find_local_video(True))


if __name__ == "__main__":
    unittest.main()
