"""
时间处理工具
"""
from datetime import datetime, timedelta, timezone


UTC_PLUS_8 = timezone(timedelta(hours=8))


def format_local_datetime(dt: datetime | None) -> str | None:
    """
    统一格式化为 UTC+8:00（北京时间），避免前端时区解析偏差。
    """
    if not dt:
        return None
    if dt.tzinfo is None:
        # 项目当前存储的是无时区时间，按 UTC+8 解释并输出。
        dt = dt.replace(tzinfo=UTC_PLUS_8)
    else:
        dt = dt.astimezone(UTC_PLUS_8)
    return dt.strftime("%Y-%m-%d %H:%M:%S")
