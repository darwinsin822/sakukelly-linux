import unittest
from sakukelly.lyrics.translator import ArgosLyricsTranslator

class TestLyricsTranslator(unittest.TestCase):
    def test_lrc_lines_timestamp_preservation(self):
        translator = ArgosLyricsTranslator(from_code="en", to_code="es")
        # Inyectar traducciones mock en cache para test determinista
        translator._translation_cache["Hello world"] = "Hola mundo"
        translator._translation_cache["Singing in the rain"] = "Cantando bajo la lluvia"

        original_lines = [
            (0.0, "Hello world"),
            (12.45, "Singing in the rain"),
            (25.80, "♪"),
        ]

        translated = translator.translate_lrc_lines(original_lines, bilingual=False)
        self.assertEqual(len(translated), 3)

        # Verificación milimétrica de timestamps
        self.assertEqual(translated[0][0], 0.0)
        self.assertEqual(translated[0][1], "Hola mundo")

        self.assertEqual(translated[1][0], 12.45)
        self.assertEqual(translated[1][1], "Cantando bajo la lluvia")

        self.assertEqual(translated[2][0], 25.80)
        self.assertEqual(translated[2][1], "♪")

    def test_bilingual_mode(self):
        translator = ArgosLyricsTranslator()
        translator._translation_cache["Goodbye my friend"] = "Adiós mi amigo"

        lines = [(5.0, "Goodbye my friend")]
        res = translator.translate_lrc_lines(lines, bilingual=True)
        self.assertEqual(res[0][0], 5.0)
        self.assertIn("Goodbye my friend", res[0][1])
        self.assertIn("Adiós mi amigo", res[0][1])

    def test_translate_lrc_text_format(self):
        translator = ArgosLyricsTranslator()
        translator._translation_cache["We are the champions"] = "Somos los campeones"

        raw_lrc = "[00:15.50] We are the champions\n[00:20.00] ♪"
        out_lrc = translator.translate_lrc_text(raw_lrc)

        self.assertIn("[00:15.50]", out_lrc)
        self.assertIn("Somos los campeones", out_lrc)
        self.assertIn("[00:20.00]", out_lrc)

    def test_translate_plain_text_preserves_blank_lines_and_bilingual_lyrics(self):
        translator = ArgosLyricsTranslator()
        translator._translation_cache["Hello"] = "Hola"

        self.assertEqual(
            translator.translate_plain_text("Hello\n\n♪", bilingual=True),
            "Hello  —  Hola\n\n♪",
        )
        self.assertEqual(translator.translate_plain_text(""), "")

if __name__ == "__main__":
    unittest.main()
