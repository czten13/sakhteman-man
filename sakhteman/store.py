"""JSON-backed data store for units, charges, expenses, repairs and announcements."""
import json
import os

REPAIR_STATUSES = ["باز", "در حال انجام", "انجام‌شده"]
EXPENSE_CATEGORIES = ["تعمیرات", "نظافت", "آب و برق", "سایر"]


def _default_data():
    return {
        "units": [],
        "charges": [],
        "expenses": [],
        "repairs": [],
        "announcements": [],
        "next_id": 1,
    }


class Store:
    def __init__(self, path):
        self.path = path
        self.data = self._load()

    # ------------------------------------------------------------------ storage
    def _load(self):
        if not os.path.exists(self.path):
            return _default_data()
        try:
            with open(self.path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            return _default_data()
        if not isinstance(data, dict):
            return _default_data()
        for key, value in _default_data().items():
            data.setdefault(key, value)
        return data

    def save(self):
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.data, fh, ensure_ascii=False, indent=1)
        os.replace(tmp, self.path)

    def _new_id(self):
        new_id = self.data["next_id"]
        self.data["next_id"] = new_id + 1
        return new_id

    def _get(self, collection, item_id):
        for item in self.data[collection]:
            if item["id"] == item_id:
                return item
        raise KeyError(item_id)

    @staticmethod
    def _clean_amount(amount):
        try:
            value = int(str(amount).replace(",", "").replace("،", "").strip() or "0")
        except ValueError:
            raise ValueError("مبلغ باید عدد صحیح باشد")
        if value <= 0:
            raise ValueError("مبلغ باید بزرگ‌تر از صفر باشد")
        return value

    # -------------------------------------------------------------------- units
    def units(self):
        return list(self.data["units"])

    def add_unit(self, name, floor="", resident="", phone="", area=""):
        name = str(name).strip()
        if not name:
            raise ValueError("نام واحد الزامی است")
        unit = {
            "id": self._new_id(),
            "name": name,
            "floor": str(floor).strip(),
            "resident": str(resident).strip(),
            "phone": str(phone).strip(),
            "area": str(area).strip(),
        }
        self.data["units"].append(unit)
        self.save()
        return unit

    def update_unit(self, unit_id, **fields):
        unit = self._get("units", unit_id)
        for key in ("name", "floor", "resident", "phone", "area"):
            if key in fields:
                unit[key] = str(fields[key]).strip()
        if not unit["name"]:
            raise ValueError("نام واحد الزامی است")
        self.save()
        return unit

    def delete_unit(self, unit_id):
        self.data["units"] = [u for u in self.data["units"] if u["id"] != unit_id]
        self.data["charges"] = [c for c in self.data["charges"] if c["unit_id"] != unit_id]
        self.data["repairs"] = [r for r in self.data["repairs"] if r["unit_id"] != unit_id]
        self.save()

    def unit_name(self, unit_id):
        for unit in self.data["units"]:
            if unit["id"] == unit_id:
                return unit["name"]
        return "بدون واحد"

    # ------------------------------------------------------------------ charges
    def charges(self, unit_id=None):
        items = list(self.data["charges"])
        if unit_id is not None:
            items = [c for c in items if c["unit_id"] == unit_id]
        return items

    def add_charge(self, unit_id, title, amount, month="", paid=False, date=""):
        self._get("units", unit_id)
        title = str(title).strip() or "شارژ"
        charge = {
            "id": self._new_id(),
            "unit_id": unit_id,
            "title": title,
            "month": str(month).strip(),
            "amount": self._clean_amount(amount),
            "paid": bool(paid),
            "date": str(date).strip(),
        }
        self.data["charges"].append(charge)
        self.save()
        return charge

    def set_charge_paid(self, charge_id, paid):
        charge = self._get("charges", charge_id)
        charge["paid"] = bool(paid)
        self.save()
        return charge

    def delete_charge(self, charge_id):
        self.data["charges"] = [c for c in self.data["charges"] if c["id"] != charge_id]
        self.save()

    # ----------------------------------------------------------------- expenses
    def expenses(self):
        return list(self.data["expenses"])

    def add_expense(self, title, amount, category="سایر", date=""):
        title = str(title).strip()
        if not title:
            raise ValueError("عنوان هزینه الزامی است")
        expense = {
            "id": self._new_id(),
            "title": title,
            "category": str(category).strip() or "سایر",
            "amount": self._clean_amount(amount),
            "date": str(date).strip(),
        }
        self.data["expenses"].append(expense)
        self.save()
        return expense

    def delete_expense(self, expense_id):
        self.data["expenses"] = [e for e in self.data["expenses"] if e["id"] != expense_id]
        self.save()

    # ------------------------------------------------------------------ repairs
    def repairs(self, status=None):
        items = list(self.data["repairs"])
        if status is not None:
            items = [r for r in items if r["status"] == status]
        return items

    def add_repair(self, unit_id, title, description="", date=""):
        self._get("units", unit_id)
        title = str(title).strip()
        if not title:
            raise ValueError("عنوان درخواست الزامی است")
        repair = {
            "id": self._new_id(),
            "unit_id": unit_id,
            "title": title,
            "description": str(description).strip(),
            "status": REPAIR_STATUSES[0],
            "date": str(date).strip(),
        }
        self.data["repairs"].append(repair)
        self.save()
        return repair

    def set_repair_status(self, repair_id, status):
        if status not in REPAIR_STATUSES:
            raise ValueError("وضعیت نامعتبر است")
        repair = self._get("repairs", repair_id)
        repair["status"] = status
        self.save()
        return repair

    def next_repair_status(self, repair_id):
        repair = self._get("repairs", repair_id)
        index = REPAIR_STATUSES.index(repair["status"]) if repair["status"] in REPAIR_STATUSES else -1
        repair["status"] = REPAIR_STATUSES[(index + 1) % len(REPAIR_STATUSES)]
        self.save()
        return repair

    def delete_repair(self, repair_id):
        self.data["repairs"] = [r for r in self.data["repairs"] if r["id"] != repair_id]
        self.save()

    # ------------------------------------------------------------ announcements
    def announcements(self):
        return list(reversed(self.data["announcements"]))

    def add_announcement(self, title, text, date=""):
        title = str(title).strip()
        if not title:
            raise ValueError("عنوان اطلاعیه الزامی است")
        item = {
            "id": self._new_id(),
            "title": title,
            "text": str(text).strip(),
            "date": str(date).strip(),
        }
        self.data["announcements"].append(item)
        self.save()
        return item

    def delete_announcement(self, announcement_id):
        self.data["announcements"] = [
            a for a in self.data["announcements"] if a["id"] != announcement_id
        ]
        self.save()

    # ------------------------------------------------------------------ reports
    def unit_debt(self, unit_id):
        return sum(
            c["amount"]
            for c in self.data["charges"]
            if c["unit_id"] == unit_id and not c["paid"]
        )

    def summary(self):
        units = self.data["units"]
        unpaid = sum(c["amount"] for c in self.data["charges"] if not c["paid"])
        open_repairs = sum(1 for r in self.data["repairs"] if r["status"] != REPAIR_STATUSES[-1])
        return {
            "units": len(units),
            "unpaid": unpaid,
            "open_repairs": open_repairs,
            "announcements": len(self.data["announcements"]),
        }

    def report(self):
        rows = []
        for unit in self.data["units"]:
            charges = [c for c in self.data["charges"] if c["unit_id"] == unit["id"]]
            charged = sum(c["amount"] for c in charges)
            paid = sum(c["amount"] for c in charges if c["paid"])
            rows.append(
                {"unit": unit, "charged": charged, "paid": paid, "debt": charged - paid}
            )
        expenses = sum(e["amount"] for e in self.data["expenses"])
        paid = sum(r["paid"] for r in rows)
        debt = sum(r["debt"] for r in rows)
        return {
            "rows": rows,
            "expenses": expenses,
            "paid": paid,
            "debt": debt,
            "balance": paid - expenses,
        }
