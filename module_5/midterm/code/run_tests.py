#!/usr/bin/env python3
"""Run the SG5 midterm regression suite from any working directory."""
import os
import sys
import unittest

from _root import ROOT

if __name__ == "__main__":
    os.chdir(ROOT)  # tests use repository-relative paths
    suite = unittest.defaultTestLoader.discover(str(ROOT / "module_5" / "midterm" / "tests"))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
