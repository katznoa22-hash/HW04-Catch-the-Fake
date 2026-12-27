"""SHA-256 commitment over the exact bytes of an answer key.

    keyhash.py FILE                      print the SHA-256 of FILE
    keyhash.py FILE --expect HEX         verify FILE against a commitment
    keyhash.py FILE --base64             print FILE as Base64 (to reveal a key in a message)
    keyhash.py B64FILE --decode OUT [--expect HEX]   restore the exact bytes, then verify
Exit codes: 0 ok/match, 1 MISMATCH, 2 invalid input.
"""
import argparse
import base64
import binascii
import hashlib
import re
import sys
from pathlib import Path


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 2


def main(argv=None):
    ap = argparse.ArgumentParser(description="SHA-256 of a file (exact bytes).")
    ap.add_argument("file")
    ap.add_argument("--expect", help="committed SHA-256 (64 hex characters)")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--base64", action="store_true", help="print the file as Base64")
    mode.add_argument("--decode", metavar="OUT", help="decode Base64 FILE into OUT")
    args = ap.parse_args(argv)
    expected = args.expect.strip().lower() if args.expect else None
    if expected is not None and not re.fullmatch(r"[0-9a-f]{64}", expected):
        return fail("--expect must be 64 hex characters")
    path = Path(args.file)
    if not path.is_file():
        return fail(f"file not found: {path}")
    data = path.read_bytes()
    if not data:
        return fail(f"file is empty: {path}")
    if args.base64:
        print(base64.b64encode(data).decode("ascii"))
        return 0
    if args.decode:
        try:
            data = base64.b64decode(b"".join(data.split()), validate=True)
        except binascii.Error as exc:
            return fail(f"invalid Base64: {exc}")
        out = Path(args.decode)
        if out.exists():
            return fail(f"refusing to overwrite: {out}")
        out.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    print(digest)
    if expected is None:
        return 0
    print("MATCH" if digest == expected else "MISMATCH")
    return 0 if digest == expected else 1


if __name__ == "__main__":
    sys.exit(main())
