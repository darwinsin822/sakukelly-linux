import unittest, tempfile, shutil
from pathlib import Path
from sakukelly.database.database import DB
from sakukelly.streaming.download_manager import RisukoDownloadManager, DownloadTask

class TestRisukoDownloadManager(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.db_path = Path(self.tmp) / "test_library.db"
        self.db = DB(db_path=self.db_path)
        self.mgr = RisukoDownloadManager(db=self.db, max_concurrent=3)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_concurrency_bounds(self):
        self.assertEqual(self.mgr.max_concurrent, 3)
        self.mgr.set_max_concurrent(5)
        self.assertEqual(self.mgr.max_concurrent, 5)
        self.mgr.set_max_concurrent(10)  # Debería limitar a 5
        self.assertEqual(self.mgr.max_concurrent, 5)
        self.mgr.set_max_concurrent(0)   # Debería limitar a 1
        self.assertEqual(self.mgr.max_concurrent, 1)

    def test_add_and_list_tasks(self):
        id1 = self.mgr.add_download(
            source_url="https://open.spotify.com/track/4cOdK2wGLETKBW3PvgPWqT",
            title="Never Gonna Give You Up",
            artist="Rick Astley",
            folder=self.tmp
        )
        self.assertGreater(id1, 0)
        items = self.mgr.list_queue()
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["provider"], "spotdl")
        self.assertEqual(items[0]["title"], "Never Gonna Give You Up")

    def test_pause_and_resume_task(self):
        id1 = self.mgr.add_download("https://www.youtube.com/watch?v=123", "Video Title", folder=self.tmp)
        self.mgr.pause_task(id1)
        item = self.db.queue_get_download(id1)
        self.assertEqual(item["status"], "paused")

        self.mgr.resume_task(id1)
        item = self.db.queue_get_download(id1)
        self.assertIn(item["status"], ("queued", "downloading"))

    def test_cancel_task(self):
        id1 = self.mgr.add_download("https://www.youtube.com/watch?v=123", "To Cancel", folder=self.tmp)
        self.mgr.cancel_task(id1)
        item = self.db.queue_get_download(id1)
        self.assertIsNone(item)

    def test_clear_completed(self):
        id1 = self.mgr.add_download("url1", "Song 1", folder=self.tmp)
        id2 = self.mgr.add_download("url2", "Song 2", folder=self.tmp)
        self.db.queue_update_status(id1, "completed", progress=100)
        self.mgr.clear_completed()
        remaining = self.mgr.list_queue()
        self.assertEqual(len(remaining), 1)
        self.assertEqual(remaining[0]["id"], id2)

if __name__ == "__main__":
    unittest.main()
