"""
storage.py - Transaction Storage and Input Handling Module
Contributor: Aditi Kumari (S26CSEU3601)

Handles reading/writing transactions to CSV, saving/loading the monthly budget,
and validating user inputs so invalid values never crash the program.
"""

import csv
import os
from datetime import datetime

DEFAULT_DATA_FILE = "transactions.csv"
DEFAULT_BUDGET_FILE = "budget.txt"
DEFAULT_BUDGET = 15000.0
CSV_HEADERS = ["date", "type", "amount", "category", "note"]


def load_transactions(filename=DEFAULT_DATA_FILE):
    """Load transactions from a CSV file into a list of dictionaries."""
    transactions = []
    if not os.path.exists(filename):
        return transactions

    with open(filename, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                transactions.append({
                    "date": row["date"].strip(),
                    "type": row["type"].strip().capitalize(),
                    "amount": float(row["amount"]),
                    "category": row["category"].strip().title(),
                    "note": row.get("note", "").strip()
                })
            except (ValueError, KeyError):
                # Skip corrupted rows safely
                continue
    return transactions


def save_transactions(transactions, filename=DEFAULT_DATA_FILE):
    """Save the list of transaction dictionaries to a CSV file."""
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_HEADERS)
        writer.writeheader()
        for t in transactions:
            writer.writerow({
                "date": t.get("date", datetime.now().strftime("%Y-%m-%d")),
                "type": t["type"],
                "amount": f"{float(t['amount']):.2f}",
                "category": t["category"],
                "note": t.get("note", "")
            })


def load_budget(filename=DEFAULT_BUDGET_FILE):
    """Load the monthly budget limit from a text file."""
    if not os.path.exists(filename):
        return DEFAULT_BUDGET
    try:
        with open(filename, mode="r", encoding="utf-8") as file:
            value = float(file.read().strip())
            return value if value > 0 else DEFAULT_BUDGET
    except ValueError:
        return DEFAULT_BUDGET


def save_budget(budget_amount, filename=DEFAULT_BUDGET_FILE):
    """Save the updated monthly budget limit to a text file."""
    with open(filename, mode="w", encoding="utf-8") as file:
        file.write(f"{float(budget_amount):.2f}")


def add_transaction(transactions, trans_type, amount, category, note="", date_str=None):
    """Validate and append a new transaction dictionary to the list."""
    trans_type = trans_type.strip().capitalize()
    if trans_type not in ("Income", "Expense"):
        raise ValueError("Transaction type must be 'Income' or 'Expense'.")

    amount = float(amount)
    if amount <= 0:
        raise ValueError("Amount must be greater than 0.")

    category = category.strip().title()
    if not category:
        raise ValueError("Category cannot be empty.")

    if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")
    else:
        # Validate YYYY-MM-DD format
        datetime.strptime(date_str, "%Y-%m-%d")

    record = {
        "date": date_str,
        "type": trans_type,
        "amount": amount,
        "category": category,
        "note": note.strip()
    }
    transactions.append(record)
    return record


def get_valid_amount(prompt="Enter amount (INR): "):
    """Prompt the user until a valid positive number is entered."""
    while True:
        raw = input(prompt).strip()
        try:
            amount = float(raw)
            if amount <= 0:
                print("  [Error] Amount must be a positive number greater than 0.")
            else:
                return amount
        except ValueError:
            print("  [Error] Invalid input. Please enter a numeric value (e.g., 1500).")


def get_valid_category(prompt="Enter category: "):
    """Prompt the user until a non-empty alphabetic/alphanumeric category is entered."""
    while True:
        category = input(prompt).strip()
        if not category:
            print("  [Error] Category cannot be empty. Please try again.")
        elif category.isdigit():
            print("  [Error] Category name cannot be only numbers (e.g., Food, Rent).")
        else:
            return category.title()


def get_valid_date(prompt="Enter date (YYYY-MM-DD) or press Enter for today: "):
    """Prompt for an optional date and validate its format."""
    while True:
        raw = input(prompt).strip()
        if not raw:
            return datetime.now().strftime("%Y-%m-%d")
        try:
            datetime.strptime(raw, "%Y-%m-%d")
            return raw
        except ValueError:
            print("  [Error] Invalid date format. Please use YYYY-MM-DD (e.g., 2026-11-24).")
