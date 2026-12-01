"""Command line expense tracker. Run with: python expense_tracker.py"""

import json
from datetime import date

DATA_FILE = "expenses.json"


class Record:
    """Base class: anything with an id and a date."""

    def __init__(self, record_id, on=None):
        self.id = record_id
        self.date = on or date.today().isoformat()

    def to_dict(self):
        return {"id": self.id, "date": self.date}


class Expense(Record):
    """An Expense is a Record with money details (inheritance)."""

    def __init__(self, record_id, amount, category, note="", on=None):
        super().__init__(record_id, on)
        self.amount = amount
        self.category = category
        self.note = note

    def to_dict(self):
        data = super().to_dict()
        data.update(amount=self.amount, category=self.category, note=self.note)
        return data

    def __str__(self):
        return (f"{self.id:<4}{self.date:<12}{self.category:<12}"
                f"{self.amount:>10.2f}  {self.note}")


class ExpenseTracker:
    def __init__(self, filename=DATA_FILE):
        self.filename = filename
        self.expenses = self.load()

    def load(self):
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                return [
                    Expense(d["id"], d["amount"], d["category"], d["note"], d["date"])
                    for d in json.load(file)
                ]
        except FileNotFoundError:
            return []  # first run, no file yet
        except (json.JSONDecodeError, KeyError, TypeError):
            # Stop here, so the next save does not overwrite your data
            raise SystemExit(f"{self.filename} is damaged. Fix or rename it.")

    def save(self):
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump([e.to_dict() for e in self.expenses], file, indent=2)

    def add(self, amount, category, note=""):
        new_id = max((e.id for e in self.expenses), default=0) + 1
        expense = Expense(new_id, amount, category, note)
        self.expenses.append(expense)
        self.save()
        return expense

    def delete(self, expense_id):
        remaining = [e for e in self.expenses if e.id != expense_id]
        if len(remaining) == len(self.expenses):
            return False
        self.expenses = remaining
        self.save()
        return True

    def categories(self):
        return {e.category for e in self.expenses}  # set comprehension

    def filter(self, **conditions):
        """Example: filter(category="food")"""
        return [
            e for e in self.expenses
            if all(getattr(e, key) == value for key, value in conditions.items())
        ]

    def total(self, *categories):
        """total() gives everything; total("food", "travel") gives only those."""
        return sum(
            e.amount for e in self.expenses
            if not categories or e.category in categories
        )

    def summary(self):
        return {c: self.total(c) for c in sorted(self.categories())}  # dict comprehension


def show(expenses):
    if not expenses:
        print("No expenses found.")
        return
    print(f"{'ID':<4}{'Date':<12}{'Category':<12}{'Amount':>10}  Note")
    for expense in expenses:
        print(expense)


def ask_amount():
    while True:
        try:
            amount = float(input("Amount: "))
            if 0 < amount < float("inf"):
                return amount
            print("Enter a number greater than 0.")
        except ValueError:
            print("That is not a number. Try again.")


def ask_text(prompt):
    while True:
        text = input(prompt).strip().lower()
        if text:
            return text
        print("This cannot be empty.")


def main():
    tracker = ExpenseTracker()
    menu = """
=== Expense Tracker ===
1. Add expense
2. View all
3. View by category
4. Summary
5. Delete expense
6. Exit"""

    while True:
        print(menu)
        choice = input("Choose (1-6): ").strip()

        if choice == "1":
            amount = ask_amount()
            category = ask_text("Category: ")
            note = input("Note (optional): ").strip()
            added = tracker.add(amount, category, note)
            print(f"Saved with ID {added.id}.")
        elif choice == "2":
            show(tracker.expenses)
        elif choice == "3":
            print("Categories:", ", ".join(sorted(tracker.categories())) or "none")
            show(tracker.filter(category=ask_text("Category: ")))
        elif choice == "4":
            for category, amount in tracker.summary().items():
                print(f"{category:<12}{amount:>10.2f}")
            print(f"{'TOTAL':<12}{tracker.total():>10.2f}")
        elif choice == "5":
            try:
                expense_id = int(input("ID to delete: "))
            except ValueError:
                print("ID must be a whole number.")
                continue
            print("Deleted." if tracker.delete(expense_id) else "ID not found.")
        elif choice == "6":
            print("Bye!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nBye!")