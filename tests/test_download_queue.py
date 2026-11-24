import unittest, tempfile, shutil
from pathlib import Path
from sakukelly.database.database import DB

class TestDownloadQueue(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.db_path = Path(self.tmp) / "test_library.db"
        self.db = DB(db_path=self.db_path)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_queue_add_and_list(self):
        item_id = self.db.queue_add_download(
            source_url="https://music.youtube.com/watch?v=abcdef12345",
            provider="ytmusic",
            title="Song Test",
            artist="Artist Test",
            album="Album Test",
            cover_url="https://example.com/cover.jpg",
            target_folder="/tmp/music"
        )
        self.assertGreater(item_id, 0)
        items = self.db.queue_list_downloads()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "Song Test")
        self.assertEqual(items[0]["status"], "queued")
        self.assertEqual(items[0]["progress"], 0)

    def test_queue_update_status(self):
        item_id = self.db.queue_add_download(
            source_url="https://open.spotify.com/track/123",
            provider="spotdl",
            title="Spotify Song",
            target_folder="/tmp/music"
        )
        self.db.queue_update_status(item_id, "downloading", progress=45, speed="1.2 MB/s", eta="00:30")
        item = self.db.queue_get_download(item_id)
        self.assertEqual(item["status"], "downloading")
        self.assertEqual(item["progress"], 45)
        self.assertEqual(item["speed"], "1.2 MB/s")

        self.db.queue_update_status(item_id, "completed", progress=100, file_path="/tmp/music/song.mp3")
        item = self.db.queue_get_download(item_id)
        self.assertEqual(item["status"], "completed")
        self.assertEqual(item["file_path"], "/tmp/music/song.mp3")
        self.assertIsNotNone(item["completed_at"])

    def test_queue_clear_completed(self):
        id1 = self.db.queue_add_download("url1", "spotdl", "Track 1")
        id2 = self.db.queue_add_download("url2", "spotdl", "Track 2")
        self.db.queue_update_status(id1, "completed", progress=100)
        self.db.queue_clear_completed()
        items = self.db.queue_list_downloads()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["id"], id2)

    def test_ytm_cache(self):
        sample_data = {"home": [{"title": "Quick Picks", "contents": []}]}
        self.db.ytm_set_cache("home_feed", sample_data)
        cached = self.db.ytm_get_cache("home_feed", max_age_seconds=3600)
        self.assertIsNotNone(cached)
        self.assertEqual(cached["home"][0]["title"], "Quick Picks")

if __name__ == "__main__":
    unittest.main()
