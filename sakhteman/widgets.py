"""Reusable Kivy widgets and the visual theme for «ساختمان من»."""
import os

from kivy.core.text import LabelBase
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.textinput import TextInput

from sakhteman.text import fa

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_REGULAR = os.path.join(BASE_DIR, "assets", "fonts", "Vazirmatn-Regular.ttf")
FONT_BOLD = os.path.join(BASE_DIR, "assets", "fonts", "Vazirmatn-Bold.ttf")

_fonts_registered = False


def register_fonts():
    global _fonts_registered
    if _fonts_registered:
        return
    LabelBase.register("Vazir", fn_regular=FONT_REGULAR)
    LabelBase.register("VazirBold", fn_regular=FONT_BOLD)
    _fonts_registered = True


# palette
BG = (0.957, 0.965, 0.976, 1)
CARD = (1, 1, 1, 1)
SOFT = (0.906, 0.925, 0.949, 1)
PRIMARY = (0.059, 0.463, 0.431, 1)
BLUE = (0.114, 0.306, 0.847, 1)
AMBER = (0.706, 0.325, 0.035, 1)
PURPLE = (0.427, 0.157, 0.851, 1)
DANGER = (0.839, 0.153, 0.157, 1)
DANGER_SOFT = (0.992, 0.914, 0.914, 1)
OK = (0.118, 0.565, 0.294, 1)
TEXT = (0.122, 0.161, 0.220, 1)
MUTED = (0.435, 0.490, 0.553, 1)
INPUT_BG = (0.941, 0.953, 0.969, 1)

_FA_TO_EN = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def numeric_filter(text, from_undo=False):
    return "".join(ch for ch in text.translate(_FA_TO_EN) if ch.isdigit())


def rounded(widget, radius=14, bg=CARD):
    with widget.canvas.before:
        color = Color(*bg)
        rect = RoundedRectangle(radius=[dp(radius)])
    widget._bg_color = color
    widget._bg_rect = rect

    def _update(*_):
        rect.pos = widget.pos
        rect.size = widget.size

    widget.bind(pos=_update, size=_update)
    _update()
    return widget


class TLabel(Label):
    """Label that reshapes Persian text and aligns right by default."""

    def __init__(self, text="", bold=False, **kw):
        kw.setdefault("font_name", "VazirBold" if bold else "Vazir")
        kw.setdefault("color", TEXT)
        kw.setdefault("halign", "right")
        kw.setdefault("valign", "middle")
        kw.setdefault("shorten", True)
        kw.setdefault("shorten_from", "right")
        super().__init__(**kw)
        self.text = fa(text)
        self.bind(size=self._fit)
        self._fit()

    def _fit(self, *_):
        self.text_size = (self.width, None)

    def set_text(self, text):
        self.text = fa(text)


class PButton(Button):
    def __init__(self, text="", bg=PRIMARY, fg=(1, 1, 1, 1), radius=12, bold=True, **kw):
        kw.setdefault("font_name", "VazirBold" if bold else "Vazir")
        kw.setdefault("font_size", sp(15))
        kw.setdefault("background_normal", "")
        kw.setdefault("background_down", "")
        kw.setdefault("background_color", (0, 0, 0, 0))
        kw.setdefault("color", fg)
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(46))
        super().__init__(text=fa(text), **kw)
        rounded(self, radius=radius, bg=bg)

    def set_text(self, text):
        self.text = fa(text)

    def set_bg(self, rgba):
        self._bg_color.rgba = rgba


class PInput(TextInput):
    def __init__(self, **kw):
        kw.setdefault("font_name", "Vazir")
        kw.setdefault("font_size", sp(15))
        kw.setdefault("multiline", False)
        kw.setdefault("halign", "right")
        kw.setdefault("padding", [dp(12), dp(10), dp(12), dp(10)])
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(46))
        kw.setdefault("background_normal", "")
        kw.setdefault("background_active", "")
        kw.setdefault("background_color", INPUT_BG)
        kw.setdefault("foreground_color", TEXT)
        kw.setdefault("cursor_color", PRIMARY)
        kw.setdefault("hint_text_color", MUTED)
        super().__init__(**kw)


class FarsiSpinnerOption(SpinnerOption):
    def __init__(self, **kw):
        kw.setdefault("font_name", "Vazir")
        kw.setdefault("font_size", sp(15))
        kw.setdefault("background_normal", "")
        kw.setdefault("background_down", "")
        kw.setdefault("background_color", CARD)
        kw.setdefault("color", TEXT)
        super().__init__(**kw)


class PSpinner(Spinner):
    """Spinner that maps display labels (value, label) and handles Persian text."""

    def __init__(self, options=(), **kw):
        self._pairs = [(value, label) for value, label in options]
        kw.setdefault("font_name", "Vazir")
        kw.setdefault("font_size", sp(15))
        kw.setdefault("background_normal", "")
        kw.setdefault("background_down", "")
        kw.setdefault("background_color", INPUT_BG)
        kw.setdefault("color", TEXT)
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(46))
        kw.setdefault("option_cls", FarsiSpinnerOption)
        kw.setdefault("sync_height", True)
        kw.setdefault("text_autoupdate", True)
        super().__init__(values=[fa(label) for _, label in self._pairs], **kw)
        if self._pairs and not self.text:
            self.text = fa(self._pairs[0][1])

    def value(self):
        for value, label in self._pairs:
            if fa(label) == self.text:
                return value
        return None

    def select_value(self, value):
        for item_value, label in self._pairs:
            if item_value == value:
                self.text = fa(label)
                return


class Card(BoxLayout):
    def __init__(self, **kw):
        kw.setdefault("orientation", "vertical")
        kw.setdefault("size_hint_y", None)
        kw.setdefault("padding", [dp(12), dp(10), dp(12), dp(10)])
        kw.setdefault("spacing", dp(4))
        super().__init__(**kw)
        rounded(self, radius=14, bg=CARD)
        self.bind(minimum_height=self.setter("height"))


class ScrollList(ScrollView):
    def __init__(self, **kw):
        kw.setdefault("do_scroll_x", False)
        kw.setdefault("bar_width", dp(3))
        kw.setdefault("bar_color", (0.55, 0.6, 0.66, 0.5))
        kw.setdefault("size_hint_y", 1)
        super().__init__(**kw)
        self.content = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(8))
        self.content.bind(minimum_height=self.content.setter("height"))
        self.add_widget(self.content)

    def clear(self):
        self.content.clear_widgets()

    def add(self, widget):
        self.content.add_widget(widget)


class HeaderBar(BoxLayout):
    def __init__(self, title, on_back=None, action_text=None, on_action=None, **kw):
        kw.setdefault("orientation", "horizontal")
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(50))
        kw.setdefault("spacing", dp(8))
        super().__init__(**kw)
        if on_action is not None and action_text:
            action = PButton(
                action_text, size_hint_x=None, width=dp(94),
                height=dp(40), font_size=sp(14), radius=10,
            )
            action.bind(on_release=lambda *_: on_action())
            self.add_widget(action)
        self.title_label = TLabel(
            title, bold=True, font_size=sp(20), size_hint_x=1,
            height=dp(40), color=TEXT,
        )
        self.add_widget(self.title_label)
        if on_back is not None:
            back = PButton(
                "بازگشت", bg=SOFT, fg=TEXT, size_hint_x=None, width=dp(78),
                height=dp(40), font_size=sp(13), radius=10, bold=False,
            )
            back.bind(on_release=lambda *_: on_back())
            self.add_widget(back)


def hrow(height=dp(30), spacing=dp(6)):
    return BoxLayout(
        orientation="horizontal", size_hint_y=None, height=height, spacing=spacing,
    )


def empty_label(text):
    label = TLabel(text, color=MUTED, font_size=sp(14), halign="center")
    label.shorten = False
    label.size_hint_y = None
    label.height = dp(110)
    return label


def multiline_label(text, width_hint=36, min_lines=1, max_lines=5):
    """Label with an estimated height for wrapped announcement text."""
    lines = max(min_lines, min(max_lines, len(text) // width_hint + 1))
    label = TLabel(text, font_size=sp(13), color=TEXT)
    label.shorten = False
    label.valign = "top"
    label.size_hint_y = None
    label.height = dp(20) * lines
    return label
