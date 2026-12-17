import logging
from contextlib import contextmanager


@contextmanager
def scenario_logger(folder):
    logger = logging.getLogger("orders")
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(folder / "api.log", mode="w", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    try:
        yield logger
    finally:
        logger.removeHandler(handler)
        handler.close()
