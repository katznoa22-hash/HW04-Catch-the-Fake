"""Hash commitment: correct verification, tamper detection, Base64 round trip."""
import contextlib
import hashlib
import io
import tempfile
import unittest
from pathlib import Path

import keyhash
from make_fixtures import OUT


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        return keyhash.main([str(a) for a in args]), out.getvalue()


class KeyHash(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        self.key = self.dir / "key.json"
        self.key.write_bytes((OUT / "SYNTHETIC_key.json").read_bytes())
        self.digest = hashlib.sha256(self.key.read_bytes()).hexdigest()

    def test_correct_hash(self):
        self.assertEqual(run(self.key, "--expect", self.digest), (0, f"{self.digest}\nMATCH\n"))

    def test_changed_key_is_detected(self):
        for change in (lambda b: b.replace(b"81", b"82"), lambda b: b.replace(b"\n", b"\r\n")):
            self.key.write_bytes(change((OUT / "SYNTHETIC_key.json").read_bytes()))
            code, out = run(self.key, "--expect", self.digest)
            self.assertEqual((code, out.split()[-1]), (1, "MISMATCH"))

    def test_base64_round_trip_keeps_bytes(self):
        b64, back = self.dir / "key.b64", self.dir / "back.json"
        b64.write_text(run(self.key, "--base64")[1], encoding="ascii")
        self.assertEqual(run(b64, "--decode", back, "--expect", self.digest)[0], 0)
        self.assertEqual(back.read_bytes(), self.key.read_bytes())

    def test_invalid_input(self):
        empty, junk = self.dir / "empty", self.dir / "junk"
        empty.write_bytes(b"")
        junk.write_bytes(b"not base64 !!")
        for args in ((self.dir / "nope",), (empty,), (self.dir,), (self.key, "--expect", "abc"),
                     (junk, "--decode", self.dir / "o")):
            self.assertEqual(run(*args)[0], 2)


if __name__ == "__main__":
    unittest.main()
