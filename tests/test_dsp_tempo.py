import unittest
from sakukelly.dsp.audio_backend import SkipSilenceProcessor, TempoPitchProcessor

class TestDSPTempoSilence(unittest.TestCase):
    def test_tempo_processor_bounds(self):
        proc = TempoPitchProcessor(default_tempo=1.0)
        self.assertEqual(proc.tempo, 1.0)

        # Velocidades dentro de rango
        self.assertEqual(proc.set_tempo(1.25), 1.25)
        self.assertEqual(proc.set_tempo(0.75), 0.75)

        # Límite superior 2.0x
        self.assertEqual(proc.set_tempo(3.5), 2.0)

        # Límite inferior 0.5x
        self.assertEqual(proc.set_tempo(0.1), 0.5)

    def test_pitch_pipeline_slot(self):
        proc = TempoPitchProcessor(default_tempo=1.0)
        self.assertEqual(proc.pitch, 0.0)

        # Modificación de semitonos (preparado para v1.1)
        proc.set_pitch(2.0)
        self.assertEqual(proc.pitch, 2.0)

        proc.set_pitch(-15.0)  # limit -12 semitones
        self.assertEqual(proc.pitch, -12.0)

    def test_skip_silence_disabled_by_default(self):
        silence = SkipSilenceProcessor(enabled=False)
        self.assertFalse(silence.enabled)
        # Con disabled devuelve 0 ms sin procesar
        self.assertEqual(silence.detect_leading_silence("non_existent_file.mp3"), 0)

    def test_skip_silence_enabled_flag(self):
        silence = SkipSilenceProcessor(enabled=True, threshold_db=-45.0)
        self.assertTrue(silence.enabled)
        self.assertEqual(silence.threshold_db, -45.0)

if __name__ == "__main__":
    unittest.main()
