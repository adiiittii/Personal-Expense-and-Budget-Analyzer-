"""
test_analyzer.py - Automated Test Suite
Contributors: Advik Singh (S26BMTCSU0013) & Anushka (S26CSEU3571)

Verifies all Milestone 1 planned tests plus Milestone 2 edge cases,
CSV data persistence, and input validation rules.
"""

import os
import storage
import analysis
import alerts


def run_tests():
    print("=" * 62)
    print("       RUNNING AUTOMATED TEST SUITE (10 TEST CASES)")
    print("=" * 62)

    passed = 0
    total = 10

    # Base starting dataset (matches Milestone 1 prototype)
    sample_data = [
        {"date": "2026-11-01", "type": "Income",  "amount": 25000.0, "category": "Salary",    "note": "Monthly stipend/salary"},
        {"date": "2026-11-02", "type": "Expense", "amount": 5000.0,  "category": "Rent",      "note": "Hostel/PG rent"},
        {"date": "2026-11-05", "type": "Expense", "amount": 2000.0,  "category": "Food",      "note": "Groceries & mess"},
        {"date": "2026-11-08", "type": "Expense", "amount": 1500.0,  "category": "Transport", "note": "Metro & auto"},
    ]
    budget = 15000.0

    # Test 1: Summary calculation with initial data
    summary = analysis.calculate_summary(sample_data)
    assert summary["total_income"] == 25000.0
    assert summary["total_expenses"] == 8500.0
    assert summary["net_balance"] == 16500.0
    print("[PASS] Test 1: Initial summary (Income=25000, Expenses=8500, Net=16500)")
    passed += 1

    # Test 2: Highest spending category detection
    cat_totals = analysis.calculate_category_totals(sample_data)
    top_cat, top_amt = analysis.find_highest_spending(cat_totals)
    assert top_cat == "Rent" and top_amt == 5000.0
    print("[PASS] Test 2: Highest spending identified as Rent (INR 5000.00)")
    passed += 1

    # Test 3: Budget status within safe limit (<75%)
    alert_safe = alerts.evaluate_budget_status(8500.0, budget, cat_totals)
    assert alert_safe["level"] == "SAFE" and alert_safe["percent_used"] == 56.7
    print("[PASS] Test 3: Safe budget alert triggered at 56.7% utilization")
    passed += 1

    # Test 4: Adding 1000 Food expense updates Food total to 3000
    storage.add_transaction(sample_data, "Expense", 1000.0, "Food", "Dining out", "2026-11-12")
    cat_totals = analysis.calculate_category_totals(sample_data)
    assert cat_totals["Food"] == 3000.0
    print("[PASS] Test 4: Added INR 1000 Food expense -> Food total updated to 3000")
    passed += 1

    # Test 5: Warning threshold (75% <= used < 100%)
    alert_warn = alerts.evaluate_budget_status(12000.0, budget, cat_totals)
    assert alert_warn["level"] == "WARNING" and alert_warn["percent_used"] == 80.0
    print("[PASS] Test 5: Caution warning triggered at 80.0% utilization")
    passed += 1

    # Test 6: Adding 6000 expense triggers EXCEEDED budget alert (Total = 15500)
    storage.add_transaction(sample_data, "Expense", 6000.0, "Electronics", "Headphones", "2026-11-18")
    summary_after = analysis.calculate_summary(sample_data)
    assert summary_after["total_expenses"] == 15500.0
    alert_over = alerts.evaluate_budget_status(summary_after["total_expenses"], budget)
    assert alert_over["level"] == "EXCEEDED" and alert_over["remaining_budget"] == -500.0
    print("[PASS] Test 6: Added INR 6000 expense -> Total=15500, EXCEEDED alert triggered")
    passed += 1

    # Test 7: Input validation rejects negative/zero amounts
    try:
        storage.add_transaction(sample_data, "Expense", -500, "Food")
        assert False, "Negative amount should raise ValueError"
    except ValueError:
        print("[PASS] Test 7: Validation correctly rejected negative amount (-500)")
        passed += 1

    # Test 8: Input validation rejects empty category
    try:
        storage.add_transaction(sample_data, "Income", 1000, "   ")
        assert False, "Empty category should raise ValueError"
    except ValueError:
        print("[PASS] Test 8: Validation correctly rejected blank category")
        passed += 1

    # Test 9: CSV storage save and reload persistence
    temp_csv = "_test_temp_transactions.csv"
    storage.save_transactions(sample_data, temp_csv)
    reloaded = storage.load_transactions(temp_csv)
    os.remove(temp_csv)
    assert len(reloaded) == len(sample_data)
    assert reloaded[-1]["category"] == "Electronics" and reloaded[-1]["amount"] == 6000.0
    print("[PASS] Test 9: CSV save & reload preserved all 6 records accurately")
    passed += 1

    # Test 10: Empty transaction list handled gracefully without ZeroDivisionError
    empty_sum = analysis.calculate_summary([])
    empty_cat, empty_amt = analysis.find_highest_spending({})
    empty_alert = alerts.evaluate_budget_status(0.0, budget)
    assert empty_sum["net_balance"] == 0.0 and empty_cat is None and empty_alert["level"] == "SAFE"
    print("[PASS] Test 10: Empty dataset handled safely with zero errors")
    passed += 1

    print("=" * 62)
    print(f"RESULT: {passed}/{total} TESTS PASSED (100% Success Rate)")
    print("=" * 62)


if __name__ == "__main__":
    run_tests()
