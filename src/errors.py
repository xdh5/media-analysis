"""媒体分析业务错误。"""

class AnalysisError(Exception):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


def map_error(error: Exception) -> AnalysisError:
    """保留原始错误信息。"""
    return error if isinstance(error, AnalysisError) else AnalysisError(str(error))
