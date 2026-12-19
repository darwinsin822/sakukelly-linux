import unittest

from sakukelly.dsp.volume import (
    AUDIO_PREFERENCES_VERSION,
    DEFAULT_OUTPUT_VOLUME,
    migrate_audio_preferences,
    output_volume,
    replaygain_multiplier,
)


class TestVolumePolicy(unittest.TestCase):
    def test_output_volume_is_bounded_to_qt_supported_range(self):
        self.assertEqual(output_volume(0.0), 0.0)
        self.assertEqual(output_volume(0.5, 0.5), 0.25)
        self.assertEqual(output_volume(1.0), 1.0)
        self.assertEqual(output_volume(1.0, 1.5), 1.0)
        self.assertEqual(output_volume(-1.0), 0.0)
        self.assertEqual(output_volume(-1.0, -1.0), 0.0)
        self.assertEqual(output_volume(float("nan")), 0.0)

    def test_replaygain_targets_spotify_level_with_bounded_gain(self):
        self.assertAlmostEqual(replaygain_multiplier(-14.0), 1.0)
        self.assertAlmostEqual(replaygain_multiplier(-20.0), 10 ** (6 / 20))
        self.assertAlmostEqual(replaygain_multiplier(-50.0), 10 ** (9.5 / 20))
        self.assertEqual(replaygain_multiplier(float("nan")), 1.0)

    def test_legacy_audio_defaults_migrate_once(self):
        legacy = {
            "replaygain": False,
            "session": {"volume": 0.78, "position": 1234},
            "theme": "gold",
        }

        migrated = migrate_audio_preferences(legacy)

        self.assertEqual(migrated["audio_preferences_version"], AUDIO_PREFERENCES_VERSION)
        self.assertTrue(migrated["replaygain"])
        self.assertEqual(migrated["session"]["volume"], DEFAULT_OUTPUT_VOLUME)
        self.assertEqual(migrated["session"]["position"], 1234)
        self.assertEqual(migrated["theme"], "gold")
        self.assertFalse(legacy["replaygain"])

    def test_migration_preserves_new_user_volume_preference(self):
        migrated = migrate_audio_preferences({
            "audio_preferences_version": AUDIO_PREFERENCES_VERSION,
            "replaygain": False,
            "session": {"volume": 0.42},
        })
        self.assertFalse(migrated["replaygain"])
        self.assertEqual(migrated["session"]["volume"], 0.42)


if __name__ == "__main__":
    unittest.main()
