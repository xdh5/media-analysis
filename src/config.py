"""工作目录和本地数据路径。"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path.cwd() / ".env")
PROJECT_ROOT = Path(os.getenv("MEDIA_ANALYSIS_WORKSPACE", Path.cwd())).expanduser().resolve()
load_dotenv(PROJECT_ROOT / ".env")
PROJECT_DATA_ROOT = PROJECT_ROOT / "data"
PROJECT_CACHE_ROOT = PROJECT_ROOT / "cache"
