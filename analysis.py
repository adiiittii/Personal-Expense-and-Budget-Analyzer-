"""
analysis.py - Summary Calculations and Category Analysis Module
Contributor: Shaurya Singh (S26CSEU3479)

Performs financial computations: total income, total expenses, net balance,
savings rate, category-wise expense totals, highest spending category,
and text-based bar chart visualization.
"""


def calculate_summary(transactions):
    """Calculate total income, total expenses, net balance, and savings rate."""
    total_income = 0.0
    total_expenses = 0.0

    for t in transactions:
        if t["type"] == "Income":
            total_income += t["amount"]
        elif t["type"] == "Expense":
            total_expenses += t["amount"]

    net_balance = total_income - total_expenses
    savings_rate = (net_balance / total_income * 100) if total_income > 0 else 0.0

    return {
        "total_income": round(total_income, 2),
        "total_expenses": round(total_expenses, 2),
        "net_balance": round(net_balance, 2),
        "savings_rate": round(savings_rate, 1)
    }


def calculate_category_totals(transactions):
    """Group expenses by category and return a dictionary sorted by highest spend."""
    category_totals = {}
    for t in transactions:
        if t["type"] == "Expense":
            cat = t["category"]
            category_totals[cat] = category_totals.get(cat, 0.0) + t["amount"]

    # Sort categories from highest to lowest spending
    sorted_totals = dict(
        sorted(category_totals.items(), key=lambda item: item[1], reverse=True)
    )
    return sorted_totals


def find_highest_spending(category_totals):
    """Return a tuple (category_name, amount) for the highest expense category."""
    if not category_totals:
        return None, 0.0
    highest_cat = max(category_totals, key=category_totals.get)
    return highest_cat, round(category_totals[highest_cat], 2)


def filter_by_month(transactions, year_month):
    """Filter transactions matching a 'YYYY-MM' prefix (e.g., '2026-11')."""
    return [t for t in transactions if t.get("date", "").startswith(year_month)]


def format_category_chart(category_totals, bar_width=25):
    """Create a readable ASCII bar chart showing category-wise expense distribution."""
    if not category_totals:
        return "  No expense records available to display."

    total_exp = sum(category_totals.values())
    max_val = max(category_totals.values())
    lines = []
    lines.append(f"  {'Category':<14} | {'Amount (INR)':>12} | {'Share':>6} | Distribution")
    lines.append("  " + "-" * 65)

    for cat, amt in category_totals.items():
        pct = (amt / total_exp * 100) if total_exp > 0 else 0
        filled = int((amt / max_val) * bar_width) if max_val > 0 else 0
        bar = "#" * max(filled, 1)
        lines.append(f"  {cat:<14} | {amt:>12.2f} | {pct:>5.1f}% | {bar}")

    return "\n".join(lines)
