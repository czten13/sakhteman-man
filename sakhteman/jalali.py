"""Jalali (Persian) calendar helpers with no external dependencies."""
import datetime

J_MONTHS = [
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
]


def g2j(gy, gm, gd):
    """Convert a Gregorian date to Jalali (year, month, day)."""
    g_days_in_month = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    if gy > 1600:
        jy = 979
        gy -= 1600
    else:
        jy = 0
        gy -= 621
    gy2 = gy + 1 if gm > 2 else gy
    days = (
        365 * gy
        + (gy2 + 3) // 4
        - (gy2 + 99) // 100
        + (gy2 + 399) // 400
        - 80
        + gd
        + g_days_in_month[gm - 1]
    )
    jy += 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + days // 31
        jd = 1 + days % 31
    else:
        jm = 7 + (days - 186) // 30
        jd = 1 + (days - 186) % 30
    return jy, jm, jd


def today():
    t = datetime.date.today()
    return g2j(t.year, t.month, t.day)


def today_str():
    jy, jm, jd = today()
    return f"{jy}/{jm:02d}/{jd:02d}"


def today_month_str():
    jy, jm, _ = today()
    return f"{jy}/{jm:02d}"


def month_label(value):
    """Convert '1404/10' into 'دی ۱۴۰۴'; anything else is returned unchanged."""
    parts = str(value).strip().replace("-", "/").split("/")
    if len(parts) < 2:
        return str(value)
    try:
        year = int(parts[0])
        month = int(parts[1])
    except ValueError:
        return str(value)
    if not 1 <= month <= 12:
        return str(value)
    return f"{J_MONTHS[month - 1]} {year}"
