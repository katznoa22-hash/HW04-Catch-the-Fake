# /// script
# requires-python = ">=3.10"
# dependencies = ["sentence-transformers==6.3.0", "transformers==5.27.1", "torch==2.15.0", "matplotlib==3.10.7"]
# ///
"""Run all tests:  uv run tests/run_tests.py"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "tools")]
suite = unittest.defaultTestLoader.discover(str(HERE))
sys.exit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
