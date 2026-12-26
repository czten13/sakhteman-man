"""Screens and popups for the «ساختمان من» app."""
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget

from sakhteman import jalali
from sakhteman.store import EXPENSE_CATEGORIES
from sakhteman.text import fa, fa_digits, money
from sakhteman.widgets import (
    AMBER, BG, BLUE, DANGER, DANGER_SOFT, MUTED, OK, PRIMARY, PURPLE, SOFT, TEXT,
    Card, HeaderBar, PButton, PInput, PSpinner, ScrollList, TLabel, empty_label,
    hrow, multiline_label, numeric_filter,
)


class ConfirmPopup(Popup):
    def __init__(self, text, on_confirm=None, confirm_text="حذف"):
        super().__init__()
        self.title = fa("تأیید")
        self.title_font = "VazirBold"
        self.title_size = sp(16)
        self.title_align = "right"
        self.separator_color = PRIMARY
        self.background_color = (0.1, 0.12, 0.16, 0.55)
        self.size_hint = (0.9, None)
        self.height = dp(215)
        self.auto_dismiss = True

        root = BoxLayout(orientation="vertical", spacing=dp(14), padding=[dp(16), dp(8), dp(16), dp(14)])
        message = TLabel(text, font_size=sp(14))
        message.shorten = False
        root.add_widget(message)
        buttons = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), spacing=dp(8))
        confirm = PButton(confirm_text, bg=DANGER)
        confirm.bind(on_release=lambda *_: self._confirm())
        cancel = PButton("انصراف", bg=SOFT, fg=TEXT)
        cancel.bind(on_release=lambda *_: self.dismiss())
        buttons.add_widget(confirm)
        buttons.add_widget(cancel)
        root.add_widget(buttons)
        self.content = root
        self._on_confirm = on_confirm

    def _confirm(self):
        callback = self._on_confirm
        self.dismiss()
        if callback:
            callback()


class MessagePopup(Popup):
    def __init__(self, text, button="باشه"):
        super().__init__()
        self.title = fa("توجه")
        self.title_font = "VazirBold"
        self.title_size = sp(16)
        self.title_align = "right"
        self.separator_color = PRIMARY
        self.background_color = (0.1, 0.12, 0.16, 0.55)
        self.size_hint = (0.9, None)
        self.height = dp(215)
        self.auto_dismiss = True

        root = BoxLayout(orientation="vertical", spacing=dp(14), padding=[dp(16), dp(8), dp(16), dp(14)])
        message = TLabel(text, font_size=sp(14))
        message.shorten = False
        root.add_widget(message)
        ok = PButton(button)
        ok.bind(on_release=lambda *_: self.dismiss())
        root.add_widget(ok)
        self.content = root


class FormPopup(Popup):
    """Popup with a simple generated form.

    Each field is a dict: key, label, type ('text' | 'multiline' | 'select'),
    value, hint, options [(value, label)], required, numeric, error.
    """

    def __init__(self, title, fields, submit_text="ثبت", on_submit=None):
        super().__init__()
        self.title = fa(title)
        self.title_font = "VazirBold"
        self.title_size = sp(16)
        self.title_align = "right"
        self.separator_color = PRIMARY
        self.background_color = (0.1, 0.12, 0.16, 0.55)
        self.size_hint = (0.92, None)
        self.auto_dismiss = False
        self._on_submit = on_submit
        self._inputs = {}

        fields_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(2))
        for field in fields:
            fields_box.add_widget(
                TLabel(field["label"], color=MUTED, font_size=sp(12), height=dp(20)),
            )
            widget = self._make_widget(field)
            self._inputs[field["key"]] = (field, widget)
            fields_box.add_widget(widget)
            fields_box.add_widget(Widget(size_hint_y=None, height=dp(6)))
        fields_box.bind(minimum_height=fields_box.setter("height"))

        window_h = Window.height or dp(720)
        title_h = dp(46)
        error_h = dp(18)
        buttons_h = dp(46)
        chrome = title_h + error_h + buttons_h + dp(60)
        max_fields = max(dp(140), window_h * 0.94 - chrome)
        view_h = min(fields_box.minimum_height, max_fields)

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        scroll.add_widget(fields_box)

        root = BoxLayout(orientation="vertical", spacing=dp(8), padding=[dp(16), dp(4), dp(16), dp(12)])
        self.error_label = TLabel("", color=DANGER, font_size=sp(12), size_hint_y=None, height=error_h)
        root.add_widget(self.error_label)
        root.add_widget(scroll)

        buttons = BoxLayout(orientation="horizontal", size_hint_y=None, height=buttons_h, spacing=dp(8))
        submit = PButton(submit_text)
        submit.bind(on_release=self.submit)
        cancel = PButton("انصراف", bg=SOFT, fg=TEXT)
        cancel.bind(on_release=lambda *_: self.dismiss())
        buttons.add_widget(submit)
        buttons.add_widget(cancel)
        root.add_widget(buttons)

        self.content = root
        self.height = min(window_h * 0.96, title_h + view_h + chrome)

    def _make_widget(self, field):
        field_type = field.get("type", "text")
        if field_type == "select":
            spinner = PSpinner(options=field.get("options") or [])
            if field.get("value") is not None:
                spinner.select_value(field["value"])
            return spinner
        if field_type == "multiline":
            return PInput(
                text=field.get("value", ""),
                multiline=True,
                height=dp(96),
                hint_text=fa(field.get("hint", "")),
            )
        widget = PInput(
            text=field.get("value", ""),
            hint_text=fa(field.get("hint", "")),
        )
        if field.get("numeric"):
            widget.input_filter = numeric_filter
            widget.input_type = "number"
        return widget

    def _collect(self):
        values = {}
        for key, (field, widget) in self._inputs.items():
            if field.get("type") == "select":
                values[key] = widget.value()
            else:
                values[key] = widget.text.strip()
            if field.get("required") and values[key] in (None, ""):
                raise ValueError(field.get("error") or f"{field['label']} الزامی است")
        return values

    def submit(self, *_):
        try:
            values = self._collect()
            if self._on_submit is not None:
                self._on_submit(values)
        except (ValueError, KeyError) as exc:
            message = str(exc) if isinstance(exc, ValueError) else "خطا در ثبت اطلاعات"
            self.error_label.set_text(message)
            return
        self.dismiss()


class BaseScreen(Screen):
    title = ""
    action_text = None

    def __init__(self, app, **kw):
        super().__init__(**kw)
        self.app = app
        with self.canvas.before:
            Color(*BG)
            self._bg_rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._sync_bg, size=self._sync_bg)

        root = BoxLayout(
            orientation="vertical", padding=[dp(14), dp(10), dp(14), dp(10)], spacing=dp(10),
        )
        self.add_widget(root)
        self.header = HeaderBar(
            self.title, on_back=self.go_back,
            action_text=self.action_text, on_action=self.on_action,
        )
        root.add_widget(self.header)
        self.body = BoxLayout(orientation="vertical", spacing=dp(10))
        root.add_widget(self.body)
        self.bind(on_pre_enter=self._on_pre_enter)

    def _sync_bg(self, *_):
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size

    def _on_pre_enter(self, *_):
        self.refresh()

    def refresh(self):
        self.body.clear_widgets()
        self.fill()

    def fill(self):
        pass

    def go_back(self):
        self.app.goto("home")

    def on_action(self):
        pass


class HomeScreen(BaseScreen):
    title = "ساختمان من"

    def fill(self):
        summary = self.app.store.summary()

        grid = GridLayout(cols=2, spacing=dp(10), size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        cards = [
            ("واحدها", fa_digits(summary["units"]), PRIMARY),
            ("بدهی شارژ", money(summary["unpaid"]), DANGER if summary["unpaid"] else OK),
            ("درخواست‌های باز", fa_digits(summary["open_repairs"]), AMBER),
            ("اطلاعیه‌ها", fa_digits(summary["announcements"]), PURPLE),
        ]
        for caption, value, color in cards:
            card = Card(spacing=dp(2))
            size = sp(14) if len(value) > 11 else sp(19)
            card.add_widget(TLabel(value, bold=True, font_size=size, color=color, height=dp(32)))
            card.add_widget(TLabel(caption, color=MUTED, font_size=sp(12), height=dp(20)))
            grid.add_widget(card)
        self.body.add_widget(grid)

        nav = BoxLayout(orientation="vertical", spacing=dp(10), size_hint_y=None)
        nav.bind(minimum_height=nav.setter("height"))
        items = [
            ("واحدها و ساکنین", PRIMARY, "units"),
            ("شارژ و هزینه‌ها", BLUE, "charges"),
            ("درخواست‌های تعمیرات", AMBER, "repairs"),
            ("اطلاعیه‌ها و گزارش مالی", PURPLE, "announcements"),
        ]
        for label, color, target in items:
            button = PButton(label, bg=color, height=dp(52))
            button.bind(on_release=lambda *_, t=target: self.app.goto(t))
            nav.add_widget(button)
        self.body.add_widget(nav)

        self.body.add_widget(Widget())
        footer = TLabel(
            "مدیریت آسان امور ساختمان - نسخه ۰٫۱٫۰",
            color=MUTED, font_size=sp(11), height=dp(20), halign="center",
        )
        self.body.add_widget(footer)


class UnitsScreen(BaseScreen):
    title = "واحدها و ساکنین"
    action_text = "افزودن +"

    def on_action(self):
        self.open_form()

    def fill(self):
        units = self.app.store.units()
        if not units:
            self.body.add_widget(empty_label("هنوز واحدی ثبت نشده است.\nاز دکمه «افزودن +» شروع کنید."))
            return
        scroll = ScrollList()
        for unit in units:
            scroll.add(self._unit_card(unit))
        self.body.add_widget(scroll)

    def _unit_card(self, unit):
        store = self.app.store
        card = Card()

        top = hrow(height=dp(34))
        delete = PButton(
            "حذف", bg=DANGER_SOFT, fg=DANGER, width=dp(50), size_hint_x=None,
            height=dp(30), font_size=sp(11), radius=8, bold=False,
        )
        delete.bind(on_release=lambda *_: self.confirm_delete(unit))
        edit = PButton(
            "ویرایش", bg=SOFT, fg=TEXT, width=dp(58), size_hint_x=None,
            height=dp(30), font_size=sp(11), radius=8, bold=False,
        )
        edit.bind(on_release=lambda *_: self.open_form(unit))
        top.add_widget(delete)
        top.add_widget(edit)
        top.add_widget(
            TLabel(unit["name"], bold=True, font_size=sp(16), height=dp(34), size_hint_x=1),
        )
        card.add_widget(top)

        resident = unit["resident"] or "ثبت نشده"
        phone = unit["phone"] or "ثبت نشده"
        card.add_widget(
            TLabel(f"ساکن: {resident} | تلفن: {phone}", color=MUTED, font_size=sp(12), height=dp(20)),
        )
        floor = unit["floor"] or "-"
        area = unit["area"] or "-"
        card.add_widget(
            TLabel(f"طبقه: {floor} | متراژ: {area} متر", color=MUTED, font_size=sp(12), height=dp(20)),
        )
        debt = store.unit_debt(unit["id"])
        if debt:
            card.add_widget(
                TLabel(f"بدهی شارژ: {money(debt)}", bold=True, font_size=sp(12), color=DANGER, height=dp(22)),
            )
        else:
            card.add_widget(
                TLabel("بدهی شارژ: تسویه شده", bold=True, font_size=sp(12), color=OK, height=dp(22)),
            )
        return card

    def open_form(self, unit=None):
        fields = [
            {
                "key": "name", "label": "نام واحد (مثلاً واحد ۱)", "required": True,
                "value": unit["name"] if unit else "", "hint": "واحد ۱",
            },
            {"key": "floor", "label": "طبقه", "value": unit["floor"] if unit else "", "hint": "مثلاً ۲"},
            {"key": "resident", "label": "نام ساکن", "value": unit["resident"] if unit else ""},
            {
                "key": "phone", "label": "شماره تماس",
                "value": unit["phone"] if unit else "", "hint": "۰۹۱۲۳۴۵۶۷۸۹",
            },
            {"key": "area", "label": "متراژ (متر مربع)", "value": unit["area"] if unit else "", "hint": "۸۵"},
        ]

        def submit(values):
            if unit is None:
                self.app.store.add_unit(**values)
            else:
                self.app.store.update_unit(unit["id"], **values)
            self.refresh()

        FormPopup(
            "ویرایش واحد" if unit else "افزودن واحد", fields,
            submit_text="ذخیره" if unit else "ثبت", on_submit=submit,
        ).open()

    def confirm_delete(self, unit):
        def do_delete():
            self.app.store.delete_unit(unit["id"])
            self.refresh()

        ConfirmPopup(
            f"واحد «{unit['name']}» همراه با شارژها و درخواست‌های آن حذف شود؟",
            on_confirm=do_delete,
        ).open()


class ChargesScreen(BaseScreen):
    title = "شارژ و هزینه‌ها"
    action_text = "افزودن +"

    def __init__(self, app, **kw):
        self.tab = "charges"
        super().__init__(app, **kw)

    def on_action(self):
        if self.tab == "charges":
            self.open_charge_form()
        else:
            self.open_expense_form()

    def switch_tab(self, key):
        if key != self.tab:
            self.tab = key
            self.refresh()

    def fill(self):
        toggle = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(42), spacing=dp(8))
        for key, label in (("expenses", "هزینه‌های ساختمان"), ("charges", "شارژ واحدها")):
            active = self.tab == key
            button = PButton(
                label, bg=PRIMARY if active else SOFT,
                fg=(1, 1, 1, 1) if active else TEXT,
                height=dp(40), font_size=sp(14), radius=10, bold=active,
            )
            button.bind(on_release=lambda *_, k=key: self.switch_tab(k))
            toggle.add_widget(button)
        self.body.add_widget(toggle)

        if self.tab == "charges":
            self._fill_charges()
        else:
            self._fill_expenses()

    def _fill_charges(self):
        charges = list(reversed(self.app.store.charges()))
        unpaid = sum(c["amount"] for c in charges if not c["paid"])
        stats = Card(padding=[dp(12), dp(8), dp(12), dp(8)])
        stats.add_widget(
            TLabel(
                f"جمع پرداخت‌نشده: {money(unpaid)}", bold=True, font_size=sp(13),
                color=DANGER if unpaid else OK, height=dp(22),
            ),
        )
        self.body.add_widget(stats)
        if not charges:
            self.body.add_widget(empty_label("هنوز شارژی ثبت نشده است."))
            return
        scroll = ScrollList()
        for charge in charges:
            scroll.add(self._charge_card(charge))
        self.body.add_widget(scroll)

    def _charge_card(self, charge):
        store = self.app.store
        paid = charge["paid"]
        card = Card()

        top = hrow(height=dp(26))
        top.add_widget(
            TLabel(
                money(charge["amount"]), bold=True, font_size=sp(13), height=dp(26),
                size_hint_x=None, width=dp(128), halign="left",
            ),
        )
        top.add_widget(TLabel(charge["title"], bold=True, font_size=sp(15), height=dp(26), size_hint_x=1))
        card.add_widget(top)

        month = jalali.month_label(charge["month"]) if charge["month"] else "-"
        unit = store.unit_name(charge["unit_id"])
        card.add_widget(
            TLabel(f"واحد: {unit} | ماه: {month}", color=MUTED, font_size=sp(12), height=dp(20)),
        )

        bottom = hrow(height=dp(34))
        delete = PButton(
            "حذف", bg=DANGER_SOFT, fg=DANGER, width=dp(50), size_hint_x=None,
            height=dp(30), font_size=sp(11), radius=8, bold=False,
        )
        delete.bind(on_release=lambda *_: self.confirm_delete(charge))
        toggle = PButton(
            "لغو تسویه" if paid else "تسویه شد",
            bg=SOFT if paid else PRIMARY, fg=TEXT if paid else (1, 1, 1, 1),
            width=dp(84), size_hint_x=None, height=dp(30),
            font_size=sp(11), radius=8, bold=False,
        )
        toggle.bind(on_release=lambda *_: self.toggle_paid(charge))
        bottom.add_widget(delete)
        bottom.add_widget(toggle)
        bottom.add_widget(
            TLabel(
                "پرداخت‌شده" if paid else "پرداخت‌نشده", bold=True, font_size=sp(12),
                color=OK if paid else DANGER, height=dp(34), size_hint_x=1,
            ),
        )
        card.add_widget(bottom)
        return card

    def toggle_paid(self, charge):
        self.app.store.set_charge_paid(charge["id"], not charge["paid"])
        self.refresh()

    def confirm_delete(self, charge):
        def do_delete():
            self.app.store.delete_charge(charge["id"])
            self.refresh()

        ConfirmPopup(f"شارژ «{charge['title']}» حذف شود؟", on_confirm=do_delete).open()

    def open_charge_form(self):
        units = self.app.store.units()
        if not units:
            MessagePopup("ابتدا در بخش «واحدها و ساکنین» حداقل یک واحد ثبت کنید.").open()
            return
        options = [(unit["id"], unit["name"]) for unit in units]
        fields = [
            {
                "key": "unit_id", "label": "واحد", "type": "select",
                "options": options, "required": True, "error": "انتخاب واحد الزامی است",
            },
            {"key": "title", "label": "عنوان شارژ", "value": "شارژ ماهانه", "required": True},
            {
                "key": "month", "label": "ماه (مثلاً ۱۴۰۴/۱۰)",
                "value": jalali.today_month_str(),
            },
            {
                "key": "amount", "label": "مبلغ (تومان)", "numeric": True,
                "required": True, "hint": "۵۰۰۰۰۰", "error": "مبلغ را به عدد وارد کنید",
            },
            {
                "key": "paid", "label": "وضعیت پرداخت", "type": "select",
                "options": [(False, "پرداخت‌نشده"), (True, "پرداخت‌شده")], "value": False,
            },
        ]

        def submit(values):
            self.app.store.add_charge(
                unit_id=values["unit_id"],
                title=values["title"],
                amount=values["amount"],
                month=values["month"],
                paid=bool(values["paid"]),
                date=jalali.today_str(),
            )
            self.refresh()

        FormPopup("افزودن شارژ", fields, on_submit=submit).open()

    def _fill_expenses(self):
        expenses = list(reversed(self.app.store.expenses()))
        total = sum(e["amount"] for e in expenses)
        stats = Card(padding=[dp(12), dp(8), dp(12), dp(8)])
        stats.add_widget(
            TLabel(f"جمع هزینه‌ها: {money(total)}", bold=True, font_size=sp(13), color=AMBER, height=dp(22)),
        )
        self.body.add_widget(stats)
        if not expenses:
            self.body.add_widget(empty_label("هنوز هزینه‌ای ثبت نشده است."))
            return
        scroll = ScrollList()
        for expense in expenses:
            scroll.add(self._expense_card(expense))
        self.body.add_widget(scroll)

    def _expense_card(self, expense):
        card = Card()
        top = hrow(height=dp(26))
        top.add_widget(
            TLabel(
                money(expense["amount"]), bold=True, font_size=sp(13), height=dp(26),
                size_hint_x=None, width=dp(128), halign="left",
            ),
        )
        top.add_widget(
            TLabel(expense["title"], bold=True, font_size=sp(15), height=dp(26), size_hint_x=1),
        )
        card.add_widget(top)

        bottom = hrow(height=dp(32))
        delete = PButton(
            "حذف", bg=DANGER_SOFT, fg=DANGER, width=dp(50), size_hint_x=None,
            height=dp(28), font_size=sp(11), radius=8, bold=False,
        )
        delete.bind(on_release=lambda *_: self.confirm_delete_expense(expense))
        bottom.add_widget(delete)
        info = f"دسته: {expense['category']} | تاریخ: {expense['date'] or '-'}"
        bottom.add_widget(TLabel(info, color=MUTED, font_size=sp(12), height=dp(32), size_hint_x=1))
        card.add_widget(bottom)
        return card

    def confirm_delete_expense(self, expense):
        def do_delete():
            self.app.store.delete_expense(expense["id"])
            self.refresh()

        ConfirmPopup(f"هزینه «{expense['title']}» حذف شود؟", on_confirm=do_delete).open()

    def open_expense_form(self):
        fields = [
            {"key": "title", "label": "عنوان هزینه", "required": True, "hint": "تعمیر آسانسور"},
            {
                "key": "amount", "label": "مبلغ (تومان)", "numeric": True,
                "required": True, "hint": "۲۰۰۰۰۰", "error": "مبلغ را به عدد وارد کنید",
            },
            {
                "key": "category", "label": "دسته", "type": "select",
                "options": [(c, c) for c in EXPENSE_CATEGORIES], "value": EXPENSE_CATEGORIES[0],
            },
            {"key": "date", "label": "تاریخ", "value": jalali.today_str()},
        ]

        def submit(values):
            self.app.store.add_expense(
                title=values["title"], amount=values["amount"],
                category=values["category"], date=values["date"],
            )
            self.refresh()

        FormPopup("افزودن هزینه", fields, on_submit=submit).open()


class RepairsScreen(BaseScreen):
    title = "درخواست‌های تعمیرات"
    action_text = "افزودن +"

    STATUS_COLORS = {"باز": DANGER, "در حال انجام": AMBER, "انجام‌شده": OK}
    NEXT_ACTION = {"باز": "شروع تعمیر", "در حال انجام": "تکمیل شد", "انجام‌شده": "بازگشایی"}

    def on_action(self):
        self.open_form()

    def fill(self):
        repairs = list(reversed(self.app.store.repairs()))
        if not repairs:
            self.body.add_widget(empty_label("درخواست تعمیری ثبت نشده است."))
            return
        scroll = ScrollList()
        for repair in repairs:
            scroll.add(self._repair_card(repair))
        self.body.add_widget(scroll)

    def _repair_card(self, repair):
        status = repair["status"]
        color = self.STATUS_COLORS.get(status, MUTED)
        card = Card()

        top = hrow(height=dp(26))
        top.add_widget(
            TLabel(
                f"وضعیت: {status}", bold=True, font_size=sp(12), color=color,
                height=dp(26), size_hint_x=None, width=dp(118), halign="left",
            ),
        )
        top.add_widget(TLabel(repair["title"], bold=True, font_size=sp(15), height=dp(26), size_hint_x=1))
        card.add_widget(top)

        unit = self.app.store.unit_name(repair["unit_id"])
        card.add_widget(
            TLabel(
                f"واحد: {unit} | تاریخ: {repair['date'] or '-'}",
                color=MUTED, font_size=sp(12), height=dp(20),
            ),
        )
        if repair["description"]:
            card.add_widget(multiline_label(repair["description"], max_lines=4))

        bottom = hrow(height=dp(34))
        delete = PButton(
            "حذف", bg=DANGER_SOFT, fg=DANGER, width=dp(50), size_hint_x=None,
            height=dp(30), font_size=sp(11), radius=8, bold=False,
        )
        delete.bind(on_release=lambda *_: self.confirm_delete(repair))
        advance = PButton(
            self.NEXT_ACTION.get(status, "تغییر وضعیت"), bg=SOFT, fg=TEXT,
            width=dp(86), size_hint_x=None, height=dp(30),
            font_size=sp(11), radius=8, bold=False,
        )
        advance.bind(on_release=lambda *_: self.advance(repair))
        bottom.add_widget(delete)
        bottom.add_widget(advance)
        bottom.add_widget(Widget(size_hint_x=1))
        card.add_widget(bottom)
        return card

    def advance(self, repair):
        self.app.store.next_repair_status(repair["id"])
        self.refresh()

    def confirm_delete(self, repair):
        def do_delete():
            self.app.store.delete_repair(repair["id"])
            self.refresh()

        ConfirmPopup(f"درخواست «{repair['title']}» حذف شود؟", on_confirm=do_delete).open()

    def open_form(self):
        units = self.app.store.units()
        if not units:
            MessagePopup("ابتدا در بخش «واحدها و ساکنین» حداقل یک واحد ثبت کنید.").open()
            return
        options = [(unit["id"], unit["name"]) for unit in units]
        fields = [
            {
                "key": "unit_id", "label": "واحد", "type": "select",
                "options": options, "required": True, "error": "انتخاب واحد الزامی است",
            },
            {"key": "title", "label": "عنوان درخواست", "required": True, "hint": "چکه شیر آب"},
            {"key": "description", "label": "توضیحات", "type": "multiline", "hint": "جزئیات مشکل"},
        ]

        def submit(values):
            self.app.store.add_repair(
                unit_id=values["unit_id"], title=values["title"],
                description=values["description"], date=jalali.today_str(),
            )
            self.refresh()

        FormPopup("ثبت درخواست تعمیر", fields, on_submit=submit).open()


class AnnouncementsScreen(BaseScreen):
    title = "اطلاعیه‌ها و گزارش"

    def __init__(self, app, **kw):
        self.tab = "announcements"
        super().__init__(app, **kw)

    def switch_tab(self, key):
        if key != self.tab:
            self.tab = key
            self.refresh()

    def fill(self):
        toggle = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(42), spacing=dp(8))
        for key, label in (("report", "گزارش مالی"), ("announcements", "اطلاعیه‌ها")):
            active = self.tab == key
            button = PButton(
                label, bg=PRIMARY if active else SOFT,
                fg=(1, 1, 1, 1) if active else TEXT,
                height=dp(40), font_size=sp(14), radius=10, bold=active,
            )
            button.bind(on_release=lambda *_, k=key: self.switch_tab(k))
            toggle.add_widget(button)
        self.body.add_widget(toggle)

        if self.tab == "announcements":
            self._fill_announcements()
        else:
            self._fill_report()

    def _fill_announcements(self):
        add_button = PButton("افزودن اطلاعیه +", height=dp(42), font_size=sp(14))
        add_button.bind(on_release=lambda *_: self.open_form())
        self.body.add_widget(add_button)

        items = self.app.store.announcements()
        if not items:
            self.body.add_widget(empty_label("اطلاعیه‌ای ثبت نشده است."))
            return
        scroll = ScrollList()
        for item in items:
            scroll.add(self._announcement_card(item))
        self.body.add_widget(scroll)

    def _announcement_card(self, item):
        card = Card()

        top = hrow(height=dp(32))
        delete = PButton(
            "حذف", bg=DANGER_SOFT, fg=DANGER, width=dp(50), size_hint_x=None,
            height=dp(28), font_size=sp(11), radius=8, bold=False,
        )
        delete.bind(on_release=lambda *_: self.confirm_delete(item))
        top.add_widget(delete)
        top.add_widget(TLabel(item["title"], bold=True, font_size=sp(15), height=dp(32), size_hint_x=1))
        card.add_widget(top)

        if item["date"]:
            card.add_widget(
                TLabel(f"تاریخ: {item['date']}", color=MUTED, font_size=sp(11), height=dp(18)),
            )
        if item["text"]:
            card.add_widget(multiline_label(item["text"]))
        return card

    def confirm_delete(self, item):
        def do_delete():
            self.app.store.delete_announcement(item["id"])
            self.refresh()

        ConfirmPopup(f"اطلاعیه «{item['title']}» حذف شود؟", on_confirm=do_delete).open()

    def open_form(self):
        fields = [
            {"key": "title", "label": "عنوان اطلاعیه", "required": True, "hint": "قطعی آب"},
            {"key": "text", "label": "متن اطلاعیه", "type": "multiline", "hint": "جزئیات اطلاعیه"},
        ]

        def submit(values):
            self.app.store.add_announcement(
                title=values["title"], text=values["text"], date=jalali.today_str(),
            )
            self.refresh()

        FormPopup("افزودن اطلاعیه", fields, on_submit=submit).open()

    def _fill_report(self):
        report = self.app.store.report()

        summary_card = Card()
        rows = [
            ("دریافتی شارژ", money(report["paid"]), OK),
            ("جمع هزینه‌ها", money(report["expenses"]), AMBER),
            (
                "موجودی صندوق",
                money(report["balance"]),
                OK if report["balance"] >= 0 else DANGER,
            ),
            ("بدهی ساکنین", money(report["debt"]), DANGER if report["debt"] else OK),
        ]
        for label, value, color in rows:
            row = hrow(height=dp(30))
            row.add_widget(
                TLabel(
                    value, bold=True, font_size=sp(13), color=color, height=dp(30),
                    size_hint_x=None, width=dp(150), halign="left",
                ),
            )
            row.add_widget(TLabel(label, font_size=sp(13), height=dp(30), size_hint_x=1))
            summary_card.add_widget(row)
        self.body.add_widget(summary_card)

        scroll = ScrollList()
        if not report["rows"]:
            scroll.add(empty_label("واحدی برای محاسبه گزارش ثبت نشده است."))
        for row in report["rows"]:
            unit = row["unit"]
            card = Card()
            top = hrow(height=dp(26))
            top.add_widget(
                TLabel(
                    money(row["debt"]), bold=True, font_size=sp(12),
                    color=DANGER if row["debt"] else OK, height=dp(26),
                    size_hint_x=None, width=dp(128), halign="left",
                ),
            )
            top.add_widget(
                TLabel(unit["name"], bold=True, font_size=sp(15), height=dp(26), size_hint_x=1),
            )
            card.add_widget(top)
            info = f"شارژ: {money(row['charged'])} | پرداخت‌شده: {money(row['paid'])}"
            card.add_widget(TLabel(info, color=MUTED, font_size=sp(12), height=dp(20)))
            scroll.add(card)
        self.body.add_widget(scroll)
