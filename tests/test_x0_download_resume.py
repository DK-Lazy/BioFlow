"""The x0 download must survive a host that cuts transfers part-way.

ftp.ebi.ac.uk cut run 1 of the Stephenson step at 821 MB of 7.19 GB. The
fix is a Range resume, and this test is what proves it without spending a
Kaggle run: a server that delivers a random slice and then hangs up, and a
download that must still reproduce the file's hash exactly.
"""
import hashlib
import importlib.util
import os
import pathlib
import random
import socketserver
import threading
import http.server

STEP = pathlib.Path(__file__).resolve().parents[1] / \
    "projects/cross_cohort_liability/steps/x0_stephenson_inventory.py"


def _load():
    spec = importlib.util.spec_from_file_location("x0_step", STEP)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_resumes_until_the_file_is_whole(tmp_path):
    data = os.urandom(3_000_000)
    expected = hashlib.sha256(data).hexdigest()

    class Dropper(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            rng = self.headers.get("Range")
            start = 0
            if rng:
                start = int(rng.split("=")[1].split("-")[0])
                self.send_response(206)
                self.send_header("Content-Range",
                                 f"bytes {start}-{len(data)-1}/{len(data)}")
            else:
                self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
            self.send_header("Accept-Ranges", "bytes")
            self.end_headers()
            n = random.randint(100_000, 600_000)
            try:
                self.wfile.write(data[start:start + n])
                self.wfile.flush()
            except Exception:
                pass
            self.close_connection = True

    srv = socketserver.TCPServer(("127.0.0.1", 0), Dropper)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    try:
        out = tmp_path / "f.bin"
        res = _load().download([f"http://127.0.0.1:{port}/f"], str(out))
    finally:
        srv.shutdown()

    assert res["n_attempts"] > 1, "the server must have forced a resume"
    assert not res.get("TRUNCATED")
    assert res["bytes"] == len(data)
    assert res["sha256"] == expected
    assert hashlib.sha256(out.read_bytes()).hexdigest() == expected
