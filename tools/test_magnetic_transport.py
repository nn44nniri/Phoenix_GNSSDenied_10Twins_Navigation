"""Validate byte-exact range transport with a temporary local HTTP fixture."""
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
from pathlib import Path
import tempfile
import threading
import unittest

spec = importlib.util.spec_from_file_location("transport", Path(__file__).with_name("download_magnetic_sources.py"))
transport = importlib.util.module_from_spec(spec)
spec.loader.exec_module(transport)


class TransportTests(unittest.TestCase):
    def setUp(self):
        self.payload = bytes(range(256)) * 1024
        owner = self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass
            def do_HEAD(self):
                self.send_response(200)
                self.send_header("Content-Length", str(len(owner.payload)))
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("ETag", '"controlled-test"')
                self.end_headers()
            def do_GET(self):
                first, last = map(int, self.headers["Range"].split("=")[1].split("-"))
                data = owner.payload[first:last + 1]
                self.send_response(206)
                start = first + 1 if owner.bad_range else first
                self.send_header("Content-Range", f"bytes {start}-{last}/{len(owner.payload)}")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
        self.bad_range = False
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.target = Path(self.temp.name) / "controlled.tif"
        self.url = f"http://127.0.0.1:{self.server.server_port}/fixture"

    def test_complete_byte_identity(self):
        result = transport.download(self.url, self.target)
        self.assertEqual(self.target.read_bytes(), self.payload)
        self.assertEqual(result["sha256"], hashlib.sha256(self.payload).hexdigest())
        self.assertEqual(result["verified_ranges"], 4)

    def test_invalid_range_cannot_publish_or_overwrite(self):
        self.bad_range = True
        self.target.write_bytes(b"existing input")
        with self.assertRaises(RuntimeError):
            transport.download(self.url, self.target)
        self.assertEqual(self.target.read_bytes(), b"existing input")

    def test_existing_complete_file_is_preserved(self):
        self.target.write_bytes(self.payload)
        result = transport.download(self.url, self.target)
        self.assertEqual(result["status"], "EXISTING")
        self.assertEqual(self.target.read_bytes(), self.payload)


if __name__ == "__main__":
    unittest.main()
