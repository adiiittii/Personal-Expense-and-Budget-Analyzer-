"""
main.py - Main Interactive Menu and Module Integration
Contributor: Tejas Mittal (S26CSEU3480)

Integrates storage.py, analysis.py, and alerts.py into a user-friendly
console application for managing personal income, expenses, and budgets.
"""

from datetime import datetime
import storage
import analysis
import alerts


def print_header():
    print("\n" + "=" * 60)
    print("         PERSONAL EXPENSE & BUDGET ANALYZER (v2.0)")
    print("=" * 60)


def print_menu(current_budget):
    print(f"\nCurrent Monthly Budget: INR {current_budget:.2f}")
    print("-" * 45)
    print("  1. Add Income")
    print("  2. Add Expense")
    print("  3. View Monthly Budget Summary & Alerts")
    print("  4. View Category-Wise Spending Breakdown")
    print("  5. View All Recorded Transactions")
    print("  6. Update Monthly Budget Limit")
    print("  7. Export Summary Report to TXT File")
    print("  8. Exit")
    print("-" * 45)


def build_summary_text(transactions, monthly_budget):
    """Build a formatted text block for both screen display and TXT export."""
    summary = analysis.calculate_summary(transactions)
    cat_totals = analysis.calculate_category_totals(transactions)
    top_cat, top_amt = analysis.find_highest_spending(cat_totals)
    alert_info = alerts.evaluate_budget_status(
        summary["total_expenses"], monthly_budget, cat_totals
    )

    lines = []
    lines.append("=" * 60)
    lines.append("                   MONTHLY BUDGET SUMMARY")
    lines.append("=" * 60)
    lines.append(f"  Total Income      : INR {summary['total_income']:,.2f}")
    lines.append(f"  Total Expenses    : INR {summary['total_expenses']:,.2f}")
    lines.append(f"  Net Balance       : INR {summary['net_balance']:,.2f}")
    lines.append(f"  Savings Rate      : {summary['savings_rate']:.1f}%")
    lines.append(f"  Monthly Budget    : INR {monthly_budget:,.2f}")
    lines.append(f"  Budget Used       : {alert_info['percent_used']:.1f}%")
    if top_cat:
        lines.append(f"  Highest Spending  : INR {top_amt:,.2f} on {top_cat}")
    else:
        lines.append("  Highest Spending  : None")
    lines.append("-" * 60)
    lines.append(f"  STATUS [{alert_info['level']}]: {alert_info['message']}")
    if alert_info["suggestions"]:
        lines.append("  Recommendations:")
        for idx, tip in enumerate(alert_info["suggestions"], start=1):
            lines.append(f"    {idx}. {tip}")
    lines.append("=" * 60)
    return "\n".join(lines)


def handle_add_transaction(transactions, trans_type):
    print(f"\n--- Add New {trans_type} ---")
    amount = storage.get_valid_amount(f"Enter {trans_type.lower()} amount (INR): ")
    cat_prompt = "Enter income source (e.g., Salary, Freelance): " if trans_type == "Income" else "Enter expense category (e.g., Rent, Food, Transport): "
    category = storage.get_valid_category(cat_prompt)
    note = input("Enter short note (optional): ").strip()
    date_str = storage.get_valid_date()

    record = storage.add_transaction(transactions, trans_type, amount, category, note, date_str)
    storage.save_transactions(transactions)
    print(f"  [Success] Recorded {record['type']} of INR {record['amount']:.2f} under '{record['category']}' on {record['date']}.")


def handle_view_transactions(transactions):
    print("\n--- All Recorded Transactions ---")
    if not transactions:
        print("  No transactions recorded yet.")
        return

    print(f"  {'#':<3} | {'Date':<10} | {'Type':<8} | {'Category':<14} | {'Amount (INR)':>12} | Note")
    print("  " + "-" * 72)
    for idx, t in enumerate(transactions, start=1):
        print(
            f"  {idx:<3} | {t['date']:<10} | {t['type']:<8} | "
            f"{t['category']:<14} | {t['amount']:>12.2f} | {t.get('note', '')}"
        )


def handle_export_report(transactions, monthly_budget, filename="monthly_report.txt"):
    summary_text = build_summary_text(transactions, monthly_budget)
    cat_totals = analysis.calculate_category_totals(transactions)
    chart_text = analysis.format_category_chart(cat_totals)

    with open(filename, mode="w", encoding="utf-8") as file:
        file.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        file.write(summary_text + "\n\n")
        file.write("CATEGORY-WISE SPENDING BREAKDOWN\n")
        file.write(chart_text + "\n")

    print(f"  [Success] Monthly report exported to '{filename}'.")


def main():
    transactions = storage.load_transactions()
    monthly_budget = storage.load_budget()

    print_header()
    print(f"Loaded {len(transactions)} transaction(s) from '{storage.DEFAULT_DATA_FILE}'.")

    while True:
        print_menu(monthly_budget)
        choice = input("Choose an option (1-8): ").strip()

        if choice == "1":
            handle_add_transaction(transactions, "Income")
        elif choice == "2":
            handle_add_transaction(transactions, "Expense")
        elif choice == "3":
            print("\n" + build_summary_text(transactions, monthly_budget))
        elif choice == "4":
            print("\n--- Category-Wise Spending Breakdown ---")
            cat_totals = analysis.calculate_category_totals(transactions)
            print(analysis.format_category_chart(cat_totals))
        elif choice == "5":
            handle_view_transactions(transactions)
        elif choice == "6":
            print("\n--- Update Monthly Budget ---")
            new_budget = storage.get_valid_amount("Enter new monthly budget limit (INR): ")
            monthly_budget = new_budget
            storage.save_budget(monthly_budget)
            print(f"  [Success] Monthly budget updated to INR {monthly_budget:.2f}.")
        elif choice == "7":
            handle_export_report(transactions, monthly_budget)
        elif choice == "8":
            storage.save_transactions(transactions)
            print("\nAll data saved safely. Thank you for using Personal Expense & Budget Analyzer!")
            break
        else:
            print("  [Error] Invalid menu option. Please enter a number from 1 to 8.")


if __name__ == "__main__":
    main()
