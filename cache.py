import json
import time

import configParams as cp
from logger import log

# ==================================================
# SINGLE FILE CACHE (colors and holidays)
# ==================================================

# This whole section was added in the end just to improve the load time in successive operations, but can be easily removed

def cached(key, days, fetch):
    """Return the cached value of key, or fetch() it and save it."""

    try:
        data = json.loads(cp.CACHE_FILE.read_text())
    except (OSError, ValueError):
        data = {}

    entry = data.get(key)

    if entry and time.time() - entry["saved"] < days * 86400:
        return entry["value"]

    # If fetch() fails, nothing is saved
    value = fetch()
    data[key] = {"saved": time.time(), "value": value}

    # Keep only the newest entries, so the file cannot grow forever
    newest = sorted(data.items(), key=lambda item: item[1]["saved"], reverse=True)

    try:
        cp.CACHE_FILE.write_text(json.dumps(dict(newest[:cp.CACHE_MAX_ENTRIES])))
    except OSError as error:
        log.warning("Could not write cache: %s", error)

    return value
