#!/usr/bin/env python3
"""Run s3a_marker_map_draft.py unmodified, pacing urlopen to 1 request/second.

Only request timing is changed; the script's queries, parsing and output are untouched.
"""
import runpy
import sys
import time
import urllib.request

_orig_urlopen = urllib.request.urlopen
_last = [0.0]


def _throttled(*args, **kwargs):
    wait = 1.0 - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    try:
        return _orig_urlopen(*args, **kwargs)
    finally:
        _last[0] = time.time()


urllib.request.urlopen = _throttled
sys.argv = ["s3a_marker_map_draft.py", "confirmation_adt_features.txt", "."]
runpy.run_path("s3a_marker_map_draft.py", run_name="__main__")
