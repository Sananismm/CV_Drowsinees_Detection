#!/usr/bin/env python3
"""Reproduce the A/B/C controlled comparison on the two labelled synthetic drives.

Thin entry point for the post-midterm submission layout. The implementation
stays in module_5/midterm/evaluate.py so existing imports, tests and commands keep
working. All arguments are passed through unchanged; see code/README.md.
"""
import runpy

import _root  # noqa: F401  (adds the repository root to sys.path)

if __name__ == "__main__":
    runpy.run_module("module_5.midterm.evaluate", run_name="__main__", alter_sys=True)
