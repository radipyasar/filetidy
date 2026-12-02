"""Small helpers that many files use."""
import datetime
import time
# ^ datetime turns a time into a readable date; time gives the current time.


def fmt_size(n):
    """1536 -> '1.5 KB'.  None -> '-'."""
    if n is None:
        return "-"
    # ^ Some rows have no size (for example an error row): show a dash.
    n = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if round(abs(n), 1) < 1024 or unit == "TB":   # so 1023.99 KB is "1.0 MB"
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    # ^ Start in bytes. While the number is 1024 or more, divide by 1024 and go to
    #   the next unit (B -> KB -> MB ...). Bytes get no decimals, the rest get one.


def fmt_time(timestamp):
    """Seconds since 1970 -> '2026-12-02 14:05'."""
    return datetime.datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M")
    # ^ The OS stores times as "seconds since 1 January 1970". fromtimestamp()
    #   turns that into a date in your time zone, strftime() formats it.


def fmt_age(timestamp):
    """How long ago: 'today', '5 days', '3 months', '2 years'."""
    days = (time.time() - timestamp) / 86400
    # ^ Now minus then = the age in seconds. A day has 86,400 seconds.
    if days < 1:
        return "today"
    if days < 60:
        n = round(days)
        return "1 day" if n == 1 else f"{n} days"
    if days < 730:
        return f"{round(days / 30)} months"
    return f"{round(days / 365)} years"
    # ^ Pick the unit that is easiest to read: days up to 2 months, then months
    #   up to 2 years, then years.
