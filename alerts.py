"""
alerts.py - Rule-Based Budget Alert & Recommendation Module
Contributor: Advik Singh (S26BMTCSU0013)

Compares total expenditure against the monthly budget and generates
tiered budget warnings along with category-based saving suggestions.
"""


def evaluate_budget_status(total_expenses, monthly_budget, category_totals=None):
    """
    Evaluate spending against the monthly budget using clear rules:
      - 0% to <75%   : SAFE (Good Job)
      - 75% to <100% : WARNING (Approaching limit)
      - >= 100%      : EXCEEDED (Over budget alert)
    Also checks if any single category dominates (>40%) total spending.
    """
    if monthly_budget <= 0:
        raise ValueError("Monthly budget must be greater than 0.")

    percent_used = round((total_expenses / monthly_budget) * 100, 1)
    remaining_budget = round(monthly_budget - total_expenses, 2)

    if total_expenses == 0:
        level = "SAFE"
        message = "No expenses recorded yet. You have 100% of your monthly budget available."
    elif percent_used < 75.0:
        level = "SAFE"
        message = (
            f"GOOD JOB: You are well within your monthly budget "
            f"({percent_used:.1f}% used, INR {remaining_budget:.2f} remaining)."
        )
    elif percent_used < 100.0:
        level = "WARNING"
        message = (
            f"CAUTION: You have used {percent_used:.1f}% of your monthly budget! "
            f"Only INR {remaining_budget:.2f} left."
        )
    else:
        level = "EXCEEDED"
        over_by = abs(remaining_budget)
        message = (
            f"BUDGET ALERT: Monthly budget exceeded by INR {over_by:.2f} "
            f"({percent_used:.1f}% of INR {monthly_budget:.2f} limit)!"
        )

    suggestions = []
    if category_totals and total_expenses > 0:
        top_cat = max(category_totals, key=category_totals.get)
        top_amt = category_totals[top_cat]
        top_share = (top_amt / total_expenses) * 100
        if top_share > 40.0:
            suggestions.append(
                f"'{top_cat}' accounts for {top_share:.1f}% of your total expenses "
                f"(INR {top_amt:.2f}). Review if discretionary costs here can be trimmed."
            )
    if level == "WARNING":
        suggestions.append("Pause non-essential purchases until the next billing cycle.")
    elif level == "EXCEEDED":
        suggestions.append("Immediate action: Cut non-essential spending and consider revising next month's budget.")
    elif level == "SAFE" and total_expenses > 0:
        suggestions.append("Keep up the steady pace and transfer surplus balance into savings.")

    return {
        "level": level,
        "percent_used": percent_used,
        "remaining_budget": remaining_budget,
        "message": message,
        "suggestions": suggestions
    }
