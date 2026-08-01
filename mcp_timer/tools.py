"""Timer tool implementations."""

import asyncio
from datetime import datetime, timedelta

from croniter import croniter
from mcp.server.mcpserver import Context


async def wait(seconds: int) -> str:
    """Wait for specified seconds"""
    await asyncio.sleep(seconds)
    return f"Waited {seconds} seconds, current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"


async def wait_until(target_time: str, next_day_if_passed: bool = False) -> str:
    """Wait until specified time (format: HH:MM:SS or YYYY-MM-DD HH:MM:SS)

    Args:
        target_time: Target time
        next_day_if_passed: If time has passed, wait until same time tomorrow (only for HH:MM:SS format)
    """
    now = datetime.now()
    try:
        if len(target_time) <= 8:
            target = datetime.strptime(target_time, "%H:%M:%S").replace(
                year=now.year, month=now.month, day=now.day
            )
            if target <= now:
                if next_day_if_passed:
                    target = target + timedelta(days=1)
                else:
                    return f"Target time {target_time} has passed, current time: {now.strftime('%H:%M:%S')}"
        else:
            target = datetime.strptime(target_time, "%Y-%m-%d %H:%M:%S")
            if target <= now:
                return f"Target time {target_time} has passed, current time: {now.strftime('%Y-%m-%d %H:%M:%S')}"

        wait_seconds = (target - now).total_seconds()
        await asyncio.sleep(wait_seconds)
        return f"Reached {target_time}, current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    except ValueError as e:
        return f"Invalid time format: {e}"


async def cron_wait(expression: str, timeout_seconds: int = 86400) -> str:
    """Wait until the next time matching a cron expression.

    Supports standard 5-field cron syntax: minute hour day month weekday
    Examples:
        '*/5 * * * *'      - every 5 minutes
        '0 9 * * MON-FRI'  - 9:00 AM on weekdays
        '30 */2 * * *'     - half past every 2 hours
        '0 0 1 * *'        - midnight on the 1st of each month

    Args:
        expression: Cron expression (5 fields: minute hour day month weekday)
        timeout_seconds: Maximum seconds to wait (default: 86400 = 24h)
    """
    now = datetime.now()

    if not croniter.is_valid(expression):
        return f"Invalid cron expression: '{expression}'"

    cron = croniter(expression, now)
    next_time = cron.get_next(datetime)
    wait_secs = (next_time - now).total_seconds()

    if wait_secs > timeout_seconds:
        return (
            f"Next match is {next_time.strftime('%Y-%m-%d %H:%M:%S')}, "
            f"which is {wait_secs:.0f}s away (exceeds timeout of {timeout_seconds}s)"
        )

    await asyncio.sleep(wait_secs)
    return (
        f"Cron '{expression}' matched, "
        f"current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )


async def countdown(seconds: int, interval: int = 60, ctx: Context = None) -> str:
    """Countdown timer with periodic progress reports.

    Reports remaining time at each interval. Useful for long waits where
    the caller needs visibility into progress.

    Args:
        seconds: Total seconds to count down
        interval: Seconds between progress reports (default: 60)
        ctx: Injected context for progress reporting
    """
    if seconds <= 0:
        return "Countdown seconds must be positive"
    if interval <= 0:
        interval = 60

    elapsed = 0
    while elapsed < seconds:
        sleep_time = min(interval, seconds - elapsed)
        await asyncio.sleep(sleep_time)
        elapsed += sleep_time

        if ctx:
            remaining = seconds - elapsed
            await ctx.report_progress(
                elapsed, seconds, message=f"{remaining}s remaining"
            )

    return (
        f"Countdown complete ({seconds}s), "
        f"current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )


async def timeout_guard(seconds: int, message: str = "Operation timed out") -> str:
    """Wait for specified seconds, then return a timeout message.

    Use as a deadline signal: start this alongside another operation,
    and if this returns first, the other operation has exceeded its time budget.

    Args:
        seconds: Maximum seconds to wait before signaling timeout
        message: Custom timeout message
    """
    if seconds <= 0:
        return "Timeout seconds must be positive"

    await asyncio.sleep(seconds)
    return f"TIMEOUT after {seconds}s: {message} (at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')})"


def timestamp(fmt: str = "iso", offset_seconds: int = 0) -> str:
    """Get current time in various formats, with optional offset.

    Args:
        fmt: Output format - 'iso', 'unix', 'date', 'time', or a strftime pattern (e.g. '%Y/%m/%d')
        offset_seconds: Offset from now in seconds (positive=future, negative=past)
    """
    now = datetime.now() + timedelta(seconds=offset_seconds)

    formats = {
        "iso": lambda: now.isoformat(),
        "unix": lambda: str(int(now.timestamp())),
        "date": lambda: now.strftime("%Y-%m-%d"),
        "time": lambda: now.strftime("%H:%M:%S"),
    }

    if fmt in formats:
        result = formats[fmt]()
    else:
        try:
            result = now.strftime(fmt)
        except ValueError as e:
            return f"Invalid format: {e}"

    if offset_seconds:
        return f"{result} (offset {offset_seconds:+d}s from now)"
    return result
