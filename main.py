"""ورودی اپلیکیشن «ساختمان من» (Kivy)."""
import os

from kivy.config import Config

Config.set("graphics", "width", "412")
Config.set("graphics", "height", "860")
Config.set("input", "mouse", "mouse,multitouch_on_demand")

from kivy.app import App  # noqa: E402
from kivy.core.window import Window  # noqa: E402
from kivy.uix.screenmanager import ScreenManager, SlideTransition  # noqa: E402

from sakhteman.screens import (  # noqa: E402
    AnnouncementsScreen, ChargesScreen, HomeScreen, RepairsScreen, UnitsScreen,
)
from sakhteman.store import Store  # noqa: E402
from sakhteman.widgets import register_fonts  # noqa: E402


class SakhtemanApp(App):
    title = "ساختمان من"

    def build(self):
        register_fonts()
        Window.softinput_mode = "below_target"
        Window.bind(on_keyboard=self._on_keyboard)
        data_path = os.path.join(self.user_data_dir, "sakhteman.json")
        self.store = Store(data_path)

        self.sm = ScreenManager(transition=SlideTransition(duration=0.18))
        self.sm.add_widget(HomeScreen(self, name="home"))
        self.sm.add_widget(UnitsScreen(self, name="units"))
        self.sm.add_widget(ChargesScreen(self, name="charges"))
        self.sm.add_widget(RepairsScreen(self, name="repairs"))
        self.sm.add_widget(AnnouncementsScreen(self, name="announcements"))
        return self.sm

    def goto(self, name):
        if self.sm.current == name:
            return
        self.sm.transition.direction = "right" if name == "home" else "left"
        self.sm.current = name

    def _on_keyboard(self, _window, key, *_args):
        if key == 27 and self.sm.current != "home":
            self.goto("home")
            return True
        return False


if __name__ == "__main__":
    SakhtemanApp().run()
