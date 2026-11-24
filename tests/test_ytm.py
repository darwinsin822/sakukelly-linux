import unittest, tempfile, shutil
from pathlib import Path
from sakukelly.database.database import DB
from sakukelly.streaming.ytmusic_catalog import (
    YTMClient, YTMError, YTMSessionExpiredError, YTMRateLimitError, YTMNetworkError
)
from sakukelly.streaming.ytm_auth import clean_cookie_headers, get_auth_status

class TestYTMIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.db_path = Path(self.tmp) / "test_library.db"
        self.db = DB(db_path=self.db_path)
        self.creds_file = Path(self.tmp) / "credentials.json"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_clean_cookie_headers(self):
        cookie_raw = "Cookie: __Secure-3PAPISID=abc123xyz; SAPISID=def456uvw;"
        headers = clean_cookie_headers(cookie_raw)
        self.assertIn("cookie", headers)
        self.assertIn("__Secure-3PAPISID=abc123xyz", headers["cookie"])
        self.assertEqual(headers["X-Origin"], "https://music.youtube.com")

    def test_clean_cookie_dict(self):
        d = {"SAPISID": "123", "__Secure-3PAPISID": "456"}
        headers = clean_cookie_headers(d)
        self.assertIn("SAPISID=123", headers["cookie"])
        self.assertIn("__Secure-3PAPISID=456", headers["cookie"])

    def test_auth_status_no_file(self):
        status = get_auth_status(target_path=self.creds_file)
        self.assertFalse(status["authenticated"])

    def test_ytm_client_cache_fallback(self):
        # Poblar cache manual para simular offline
        cached_sections = [{"title": "Descubrimientos", "contents": [{"id": "xyz987", "title": "Test Track", "artist": "Test Artist"}]}]
        self.db.ytm_set_cache("ytm_home_feed", cached_sections)

        client = YTMClient(db=self.db, credentials_path=self.creds_file)
        # No tiene red activa hacia mock, pero debe recuperar de cache
        feed = client.get_home(use_cache=True)
        self.assertEqual(len(feed), 1)
        self.assertEqual(feed[0]["title"], "Descubrimientos")
        self.assertEqual(feed[0]["contents"][0]["title"], "Test Track")

if __name__ == "__main__":
    unittest.main()
