import sys, tempfile, threading, unittest, urllib.error, urllib.request
from http.server import HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
import server

class Security(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server.TOKEN = Path(tempfile.mkdtemp()) / "token"
        server.TOKEN.write_text("a" * 48)
        cls.http = HTTPServer(("127.0.0.1", server.PORT), server.Handler)
        threading.Thread(target=cls.http.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()

    def status(self, path, method="GET", **headers):
        req = urllib.request.Request(f"http://127.0.0.1:{server.PORT}{path}", method=method, headers=headers)
        try:
            with urllib.request.urlopen(req) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code

    def test_token_required(self):
        self.assertEqual(self.status("/commands"), 403)
        self.assertEqual(self.status("/do/max", "POST"), 403)
        self.assertEqual(self.status("/commands", **{"X-Token": "a" * 48}), 200)

    def test_unknown_action_and_foreign_host(self):
        ok = {"X-Token": "a" * 48}
        self.assertEqual(self.status("/do/rm", "POST", **ok), 404)
        self.assertEqual(self.status("/commands", Host="evil.example", **ok), 403)

    def test_no_path_traversal(self):
        self.assertEqual(self.status("/fonts/../server.py"), 403)

if __name__ == "__main__":
    unittest.main()
