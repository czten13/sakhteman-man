"""Persian text helpers: RTL shaping and Persian digits."""
import string

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except ImportError:  # pragma: no cover - fallback for environments without dependencies
    arabic_reshaper = None

_FA_DIGITS = str.maketrans(string.digits, "۰۱۲۳۴۵۶۷۸۹")


def fa_digits(text):
    return str(text).translate(_FA_DIGITS)


def fa(text):
    """Return display-ready Persian text (reshaped, bidi-ordered, Persian digits)."""
    text = fa_digits(text)
    if arabic_reshaper is None:
        return text
    return get_display(arabic_reshaper.reshape(text))


def money(amount):
    """Format an integer Toman amount as logical text, e.g. '۱,۲۵۰,۰۰۰ تومان'."""
    return fa_digits(f"{int(round(amount)):,}") + " تومان"
