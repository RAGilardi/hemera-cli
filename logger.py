import logging
from logging.handlers import RotatingFileHandler

import configParams as cp

# ==================================================
# LOG FILE (rotated, so it stays small)
# ==================================================

log = logging.getLogger("hemera")
log.setLevel(logging.INFO)

handler = RotatingFileHandler(cp.LOG_FILE, maxBytes=100_000, backupCount=1, delay=True)
handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
log.addHandler(handler)
