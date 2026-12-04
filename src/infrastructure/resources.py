"""定位安装包中的只读提示词。"""

from importlib.resources import files
from pathlib import Path


def package_resource_path(package: str, *parts: str) -> Path:
    """返回指定包内的资源路径。"""
    return Path(str(files(package).joinpath(*parts)))
