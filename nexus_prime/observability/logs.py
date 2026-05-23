"""
NEXUS PRIME - Structured Logging
"""
import logging
import sys
import time
from pathlib import Path
from nexus_prime.config.settings import config

class Logger:
    def __init__(self, name: str = "nexus", log_dir: str = None, level: str = "INFO"):
        self._log_dir = Path(log_dir or config.log_dir)
        self._log_dir.mkdir(parents=True, exist_ok=True)
        self._logger = logging.getLogger(name)
        self._logger.setLevel(getattr(logging, level.upper(), logging.INFO))
        fmt = logging.Formatter("[%(asctime)s] %(levelname)-8s %(name)s: %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
        ch = logging.StreamHandler(sys.stdout)
        ch.setFormatter(fmt)
        self._logger.addHandler(ch)
        fh = logging.FileHandler(self._log_dir / "nexus.log")
        fh.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"))
        self._logger.addHandler(fh)
        eh = logging.FileHandler(self._log_dir / "errors.log")
        eh.setLevel(logging.ERROR)
        eh.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"))
        self._logger.addHandler(eh)

    def info(self, msg: str): self._logger.info(msg)
    def warn(self, msg: str): self._logger.warning(msg)
    def error(self, msg: str): self._logger.error(msg)
    def debug(self, msg: str): self._logger.debug(msg)
    def critical(self, msg: str): self._logger.critical(msg)

logger = Logger()
