"""
Personal Expense Tracker
A beginner-friendly command-line project using Python + SQLite.

Run:
    python main.py
"""

import sqlite3
import csv
from datetime import datetime
from pathlib import Path

DB_FILE = Path(__file__).with_name("expenses.db")


def connect_db():
    return sqlite3.connect(DB_FILE)


def create_table():
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT,
                amount REAL NOT NULL CHECK(amount > 0)
            )
        """)


def add_expense():
    print("\n--- Add Expense ---")
    date = input("Date (YYYY-MM-DD, blank for today): ").strip()
    if not date:
        date = datetime.today().strftime("%Y-%m-%d")
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        print("Invalid date. Please use YYYY-MM-DD.")
        return

    category = input("Category (Food/Travel/Shopping/Bills/etc.): ").strip()
    if not category:
        print("Category cannot be empty.")
        return

    description = input("Description: ").strip()

    try:
        amount = float(input("Amount (₹): ").strip())
        if amount <= 0:
            raise ValueError
    except ValueError:
        print("Please enter a valid amount greater than zero.")
        return

    with connect_db() as conn:
        conn.execute(
            "INSERT INTO expenses (date, category, description, amount) VALUES (?, ?, ?, ?)",
            (date, category, description, amount),
        )
    print("Expense added successfully!")


def view_expenses():
    print("\n--- All Expenses ---")
    with connect_db() as conn:
        rows = conn.execute(
            "SELECT id, date, category, description, amount FROM expenses ORDER BY date DESC, id DESC"
        ).fetchall()

    if not rows:
        print("No expenses recorded yet.")
        return

    print(f"{'ID':<5}{'Date':<13}{'Category':<16}{'Amount (₹)':>13}  Description")
    print("-" * 75)
    for expense_id, date, category, description, amount in rows:
        print(f"{expense_id:<5}{date:<13}{category:<16}{amount:>13.2f}  {description or ''}")


def monthly_summary():
    print("\n--- Monthly Summary ---")
    month = input("Enter month (YYYY-MM, blank for current month): ").strip()
    if not month:
        month = datetime.today().strftime("%Y-%m")
    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month. Please use YYYY-MM.")
        return

    with connect_db() as conn:
        total = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE substr(date, 1, 7) = ?",
            (month,),
        ).fetchone()[0]
        categories = conn.execute(
            """SELECT category, SUM(amount)
               FROM expenses
               WHERE substr(date, 1, 7) = ?
               GROUP BY category
               ORDER BY SUM(amount) DESC""",
            (month,),
        ).fetchall()

    print(f"\nTotal spent in {month}: ₹{total:.2f}")
    if categories:
        print("\nCategory breakdown:")
        for category, amount in categories:
            print(f"  {category:<20} ₹{amount:.2f}")
    else:
        print("No expenses found for this month.")


def delete_expense():
    print("\n--- Delete Expense ---")
    try:
        expense_id = int(input("Enter expense ID to delete: ").strip())
    except ValueError:
        print("Please enter a valid numeric ID.")
        return

    with connect_db() as conn:
        cursor = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    if cursor.rowcount:
        print("Expense deleted successfully.")
    else:
        print("No expense found with that ID.")


def export_csv():
    print("\n--- Export Expenses ---")
    with connect_db() as conn:
        rows = conn.execute(
            "SELECT id, date, category, description, amount FROM expenses ORDER BY date, id"
        ).fetchall()

    if not rows:
        print("No data to export.")
        return

    output_file = Path(__file__).with_name("expenses_export.csv")
    with output_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["ID", "Date", "Category", "Description", "Amount"])
        writer.writerows(rows)

    print(f"Export complete: {output_file.name}")


def show_menu():
    print("\n========== EXPENSE TRACKER ==========")
    print("1. Add Expense")
    print("2. View All Expenses")
    print("3. Monthly Summary")
    print("4. Delete Expense")
    print("5. Export to CSV")
    print("0. Exit")
    print("=====================================")


def main():
    create_table()
    print("Welcome to your Personal Expense Tracker!")
    while True:
        show_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_expense()
        elif choice == "2":
            view_expenses()
        elif choice == "3":
            monthly_summary()
        elif choice == "4":
            delete_expense()
        elif choice == "5":
            export_csv()
        elif choice == "0":
            print("Thank you for using Expense Tracker. Goodbye!")
            break
        else:
            print("Invalid option. Please choose from the menu.")


if __name__ == "__main__":
    main()
