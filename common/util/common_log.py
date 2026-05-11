# log_config.py
import logging.handlers, sys
from pathlib import Path

def init_logger(log_dir, level=logging.INFO):
    log_dir = Path(log_dir)
    log_dir.mkdir(exist_ok=True)
    root = logging.getLogger()
    root.setLevel(level)

    # 控制台
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(logging.Formatter(
        "[%(asctime)s] %(levelname)s | %(name)s | %(message)s"))
    root.addHandler(sh)

    # 文件（按大小滚动）
    fh = logging.handlers.RotatingFileHandler(
        log_dir / "autotest.log", maxBytes=10*1024*1024, backupCount=5)
    fh.setFormatter(logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
    root.addHandler(fh)