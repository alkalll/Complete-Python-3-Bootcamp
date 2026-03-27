"""
Personal Finance Tracker
========================
A simple CLI tool to track your monthly budget, investment portfolio,
net worth, and moving costs. No coding knowledge needed — just run:

    python finance_tracker.py

All data is saved automatically to finance_data.json in this folder.
"""

import json
import os
from datetime import datetime

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "finance_data.json")

EXPENSE_CATEGORIES = [
    "Housing",
    "Food & Groceries",
    "Utilities",
    "Transportation",
    "Childcare / Baby",
    "Healthcare",
    "Entertainment",
    "Savings / Investments",
    "Other",
]


# ─── Data persistence ────────────────────────────────────────────────────────

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {
        "budget": {"income": [], "expenses": []},
        "portfolio": [],
        "net_worth": {"assets": [], "liabilities": []},
        "moving": {"budget": 0.0, "expenses": []},
    }


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


# ─── Display helpers ──────────────────────────────────────────────────────────

def clear():
    os.system("cls" if os.name == "nt" else "clear")


def header(title):
    print("\n" + "=" * 52)
    print(f"  {title}")
    print("=" * 52)


def pause():
    input("\nPress Enter to continue...")


def fmt(amount):
    """Format a number as a dollar amount."""
    return f"${amount:,.2f}"


def pick_month():
    """Ask the user to enter a month or default to current."""
    now = datetime.now().strftime("%Y-%m")
    raw = input(f"  Month (YYYY-MM) [default: {now}]: ").strip()
    return raw if raw else now


def ask_float(prompt, allow_zero=False):
    while True:
        try:
            val = float(input(prompt).strip())
            if val < 0:
                print("  Please enter a positive number.")
                continue
            if not allow_zero and val == 0:
                print("  Value cannot be zero.")
                continue
            return val
        except ValueError:
            print("  Invalid number. Try again.")


def ask_string(prompt):
    while True:
        val = input(prompt).strip()
        if val:
            return val
        print("  This field cannot be blank.")


def pick_from_list(label, items):
    print(f"\n  {label}")
    for i, item in enumerate(items, 1):
        print(f"    {i}. {item}")
    while True:
        try:
            choice = int(input("  Your choice: ").strip())
            if 1 <= choice <= len(items):
                return items[choice - 1]
            print(f"  Please enter a number between 1 and {len(items)}.")
        except ValueError:
            print("  Please enter a number.")


# ─── Monthly Budget ───────────────────────────────────────────────────────────

def budget_menu(data):
    while True:
        header("MONTHLY BUDGET")
        print("  1. Add income")
        print("  2. Add expense")
        print("  3. View monthly summary")
        print("  4. Delete an entry")
        print("  0. Back to main menu")
        choice = input("\n  Choose: ").strip()

        if choice == "1":
            add_income(data)
        elif choice == "2":
            add_expense(data)
        elif choice == "3":
            view_budget_summary(data)
        elif choice == "4":
            delete_budget_entry(data)
        elif choice == "0":
            break
        else:
            print("  Invalid choice.")


def add_income(data):
    header("ADD INCOME")
    name = ask_string("  Source (e.g. Salary, Bonus, Dividends): ")
    amount = ask_float("  Amount: $")
    month = pick_month()
    data["budget"]["income"].append({"name": name, "amount": amount, "month": month})
    save_data(data)
    print(f"\n  Saved: {name}  {fmt(amount)}  [{month}]")
    pause()


def add_expense(data):
    header("ADD EXPENSE")
    name = ask_string("  Description: ")
    category = pick_from_list("Category:", EXPENSE_CATEGORIES)
    amount = ask_float("  Amount: $")
    month = pick_month()
    data["budget"]["expenses"].append(
        {"name": name, "category": category, "amount": amount, "month": month}
    )
    save_data(data)
    print(f"\n  Saved: {name} ({category})  {fmt(amount)}  [{month}]")
    pause()


def view_budget_summary(data):
    header("BUDGET SUMMARY")
    months = sorted(
        set(
            [e["month"] for e in data["budget"]["income"]]
            + [e["month"] for e in data["budget"]["expenses"]]
        )
    )
    if not months:
        print("  No data yet. Add some income and expenses first.")
        pause()
        return

    print("  Available months:", ", ".join(months))
    now = datetime.now().strftime("%Y-%m")
    raw = input(f"  Filter by month (YYYY-MM) or press Enter for all [{now}]: ").strip()
    selected = raw if raw else now

    income_entries = [e for e in data["budget"]["income"] if e["month"] == selected]
    expense_entries = [e for e in data["budget"]["expenses"] if e["month"] == selected]

    if not income_entries and not expense_entries:
        print(f"\n  No entries found for {selected}.")
        pause()
        return

    total_income = sum(e["amount"] for e in income_entries)
    total_expenses = sum(e["amount"] for e in expense_entries)
    surplus = total_income - total_expenses

    print(f"\n  ── {selected} ──────────────────────────────")
    if income_entries:
        print("\n  INCOME")
        for e in income_entries:
            print(f"    {e['name']:<30} {fmt(e['amount']):>12}")
        print(f"    {'TOTAL INCOME':<30} {fmt(total_income):>12}")

    if expense_entries:
        print("\n  EXPENSES BY CATEGORY")
        by_cat = {}
        for e in expense_entries:
            by_cat.setdefault(e["category"], []).append(e)
        for cat, entries in sorted(by_cat.items()):
            cat_total = sum(e["amount"] for e in entries)
            print(f"\n    [{cat}]")
            for e in entries:
                print(f"      {e['name']:<28} {fmt(e['amount']):>12}")
            print(f"      {'Subtotal':<28} {fmt(cat_total):>12}")
        print(f"\n    {'TOTAL EXPENSES':<30} {fmt(total_expenses):>12}")

    print(f"\n  {'─' * 44}")
    label = "SURPLUS" if surplus >= 0 else "DEFICIT"
    print(f"  {label:<30} {fmt(abs(surplus)):>12}")
    if total_income > 0:
        savings_rate = (surplus / total_income) * 100
        print(f"  {'Savings rate':<30} {savings_rate:>11.1f}%")
    pause()


def delete_budget_entry(data):
    header("DELETE BUDGET ENTRY")
    print("  Delete from: 1. Income  2. Expenses  0. Cancel")
    choice = input("  Choose: ").strip()
    if choice == "1":
        entries = data["budget"]["income"]
        key = "income"
    elif choice == "2":
        entries = data["budget"]["expenses"]
        key = "expenses"
    else:
        return

    if not entries:
        print("  No entries to delete.")
        pause()
        return

    for i, e in enumerate(entries, 1):
        print(f"  {i}. {e['name']}  {fmt(e['amount'])}  [{e['month']}]")
    try:
        idx = int(input("  Entry number to delete (0 to cancel): ").strip())
        if idx == 0:
            return
        if 1 <= idx <= len(entries):
            removed = entries.pop(idx - 1)
            save_data(data)
            print(f"  Deleted: {removed['name']}")
        else:
            print("  Invalid number.")
    except ValueError:
        print("  Invalid input.")
    pause()


# ─── Investment Portfolio ─────────────────────────────────────────────────────

def portfolio_menu(data):
    while True:
        header("INVESTMENT PORTFOLIO")
        print("  1. Add holding")
        print("  2. Update price")
        print("  3. View portfolio")
        print("  4. Delete holding")
        print("  0. Back to main menu")
        choice = input("\n  Choose: ").strip()

        if choice == "1":
            add_holding(data)
        elif choice == "2":
            update_price(data)
        elif choice == "3":
            view_portfolio(data)
        elif choice == "4":
            delete_holding(data)
        elif choice == "0":
            break
        else:
            print("  Invalid choice.")


def add_holding(data):
    header("ADD HOLDING")
    ticker = ask_string("  Ticker (e.g. VTI, SPY, QQQ): ").upper()
    name = ask_string("  Name / description: ")
    shares = ask_float("  Number of shares: ")
    purchase_price = ask_float("  Purchase price per share: $")
    current_price = ask_float("  Current price per share: $")
    expense_ratio = ask_float("  Expense ratio (%) [0 for stocks]: ", allow_zero=True)

    data["portfolio"].append(
        {
            "ticker": ticker,
            "name": name,
            "shares": shares,
            "purchase_price": purchase_price,
            "current_price": current_price,
            "expense_ratio": expense_ratio,
        }
    )
    save_data(data)
    print(f"\n  Saved: {ticker} — {name}")
    pause()


def update_price(data):
    if not data["portfolio"]:
        header("UPDATE PRICE")
        print("  No holdings yet.")
        pause()
        return
    header("UPDATE PRICE")
    for i, h in enumerate(data["portfolio"], 1):
        print(f"  {i}. {h['ticker']}  current: {fmt(h['current_price'])}")
    try:
        idx = int(input("  Holding number to update (0 to cancel): ").strip())
        if idx == 0:
            return
        if 1 <= idx <= len(data["portfolio"]):
            new_price = ask_float("  New current price: $")
            data["portfolio"][idx - 1]["current_price"] = new_price
            save_data(data)
            print("  Price updated.")
        else:
            print("  Invalid number.")
    except ValueError:
        print("  Invalid input.")
    pause()


def view_portfolio(data):
    header("INVESTMENT PORTFOLIO")
    if not data["portfolio"]:
        print("  No holdings yet. Add some to get started.")
        pause()
        return

    total_value = 0.0
    total_cost = 0.0
    weighted_er = 0.0

    print(f"\n  {'Ticker':<8} {'Name':<22} {'Shares':>7} {'Cost':>10} {'Value':>10} {'Gain/Loss':>11} {'ER':>5}")
    print("  " + "─" * 75)

    for h in data["portfolio"]:
        cost = h["shares"] * h["purchase_price"]
        value = h["shares"] * h["current_price"]
        gain = value - cost
        pct = ((value - cost) / cost * 100) if cost > 0 else 0
        total_value += value
        total_cost += cost
        weighted_er += value * h["expense_ratio"]

        gain_str = f"{fmt(gain)} ({pct:+.1f}%)"
        er_str = f"{h['expense_ratio']:.2f}%"
        print(
            f"  {h['ticker']:<8} {h['name'][:22]:<22} {h['shares']:>7.2f} "
            f"{fmt(cost):>10} {fmt(value):>10} {gain_str:>18} {er_str:>5}"
        )

    print("  " + "─" * 75)
    total_gain = total_value - total_cost
    total_pct = ((total_value - total_cost) / total_cost * 100) if total_cost > 0 else 0
    avg_er = (weighted_er / total_value) if total_value > 0 else 0

    print(f"\n  Total portfolio value:        {fmt(total_value):>12}")
    print(f"  Total cost basis:             {fmt(total_cost):>12}")
    print(f"  Total gain / loss:            {fmt(total_gain):>12}  ({total_pct:+.1f}%)")
    print(f"  Weighted avg expense ratio:   {avg_er:>11.3f}%")
    pause()


def delete_holding(data):
    if not data["portfolio"]:
        header("DELETE HOLDING")
        print("  No holdings to delete.")
        pause()
        return
    header("DELETE HOLDING")
    for i, h in enumerate(data["portfolio"], 1):
        print(f"  {i}. {h['ticker']} — {h['name']}")
    try:
        idx = int(input("  Holding number to delete (0 to cancel): ").strip())
        if idx == 0:
            return
        if 1 <= idx <= len(data["portfolio"]):
            removed = data["portfolio"].pop(idx - 1)
            save_data(data)
            print(f"  Deleted: {removed['ticker']}")
        else:
            print("  Invalid number.")
    except ValueError:
        print("  Invalid input.")
    pause()


# ─── Net Worth ────────────────────────────────────────────────────────────────

def net_worth_menu(data):
    while True:
        header("NET WORTH TRACKER")
        print("  1. Add asset")
        print("  2. Add liability")
        print("  3. View net worth")
        print("  4. Update a value")
        print("  5. Delete an entry")
        print("  0. Back to main menu")
        choice = input("\n  Choose: ").strip()

        if choice == "1":
            add_nw_item(data, "assets")
        elif choice == "2":
            add_nw_item(data, "liabilities")
        elif choice == "3":
            view_net_worth(data)
        elif choice == "4":
            update_nw_item(data)
        elif choice == "5":
            delete_nw_item(data)
        elif choice == "0":
            break
        else:
            print("  Invalid choice.")


def add_nw_item(data, section):
    label = "ASSET" if section == "assets" else "LIABILITY"
    header(f"ADD {label}")
    examples = (
        "e.g. Home equity, Savings, 401k, Brokerage"
        if section == "assets"
        else "e.g. Mortgage, Car loan, Credit card"
    )
    name = ask_string(f"  Name ({examples}): ")
    value = ask_float("  Value: $")
    data["net_worth"][section].append({"name": name, "value": value})
    save_data(data)
    print(f"\n  Saved: {name}  {fmt(value)}")
    pause()


def view_net_worth(data):
    header("NET WORTH")
    assets = data["net_worth"]["assets"]
    liabilities = data["net_worth"]["liabilities"]

    total_assets = sum(a["value"] for a in assets)
    total_liabilities = sum(l["value"] for l in liabilities)
    net_worth = total_assets - total_liabilities

    print("\n  ASSETS")
    if assets:
        for a in assets:
            print(f"    {a['name']:<35} {fmt(a['value']):>12}")
    else:
        print("    (none)")
    print(f"    {'TOTAL ASSETS':<35} {fmt(total_assets):>12}")

    print("\n  LIABILITIES")
    if liabilities:
        for l in liabilities:
            print(f"    {l['name']:<35} {fmt(l['value']):>12}")
    else:
        print("    (none)")
    print(f"    {'TOTAL LIABILITIES':<35} {fmt(total_liabilities):>12}")

    print(f"\n  {'─' * 49}")
    print(f"  {'NET WORTH':<35} {fmt(net_worth):>12}")

    # Add portfolio value as a note if it exists
    if data["portfolio"]:
        portfolio_value = sum(h["shares"] * h["current_price"] for h in data["portfolio"])
        print(f"\n  (Portfolio value tracked separately: {fmt(portfolio_value)})")
        print("   Add it as an asset above to include it in net worth.")
    pause()


def update_nw_item(data):
    header("UPDATE VALUE")
    print("  Update: 1. Asset  2. Liability  0. Cancel")
    choice = input("  Choose: ").strip()
    if choice == "1":
        section = "assets"
    elif choice == "2":
        section = "liabilities"
    else:
        return

    items = data["net_worth"][section]
    if not items:
        print("  No entries.")
        pause()
        return

    for i, item in enumerate(items, 1):
        print(f"  {i}. {item['name']}  {fmt(item['value'])}")
    try:
        idx = int(input("  Entry number to update (0 to cancel): ").strip())
        if idx == 0:
            return
        if 1 <= idx <= len(items):
            new_val = ask_float("  New value: $")
            items[idx - 1]["value"] = new_val
            save_data(data)
            print("  Updated.")
        else:
            print("  Invalid number.")
    except ValueError:
        print("  Invalid input.")
    pause()


def delete_nw_item(data):
    header("DELETE ENTRY")
    print("  Delete from: 1. Assets  2. Liabilities  0. Cancel")
    choice = input("  Choose: ").strip()
    if choice == "1":
        section = "assets"
    elif choice == "2":
        section = "liabilities"
    else:
        return

    items = data["net_worth"][section]
    if not items:
        print("  No entries to delete.")
        pause()
        return

    for i, item in enumerate(items, 1):
        print(f"  {i}. {item['name']}  {fmt(item['value'])}")
    try:
        idx = int(input("  Entry number to delete (0 to cancel): ").strip())
        if idx == 0:
            return
        if 1 <= idx <= len(items):
            removed = items.pop(idx - 1)
            save_data(data)
            print(f"  Deleted: {removed['name']}")
        else:
            print("  Invalid number.")
    except ValueError:
        print("  Invalid input.")
    pause()


# ─── Moving Budget ────────────────────────────────────────────────────────────

def moving_menu(data):
    while True:
        header("MOVING BUDGET  (Virginia → Ohio)")
        print("  1. Set moving budget")
        print("  2. Add moving expense")
        print("  3. View moving summary")
        print("  4. Mark expense as paid / unpaid")
        print("  5. Delete expense")
        print("  0. Back to main menu")
        choice = input("\n  Choose: ").strip()

        if choice == "1":
            set_moving_budget(data)
        elif choice == "2":
            add_moving_expense(data)
        elif choice == "3":
            view_moving(data)
        elif choice == "4":
            toggle_paid(data)
        elif choice == "5":
            delete_moving_expense(data)
        elif choice == "0":
            break
        else:
            print("  Invalid choice.")


def set_moving_budget(data):
    header("SET MOVING BUDGET")
    current = data["moving"]["budget"]
    if current > 0:
        print(f"  Current budget: {fmt(current)}")
    budget = ask_float("  Total moving budget: $")
    data["moving"]["budget"] = budget
    save_data(data)
    print(f"  Moving budget set to {fmt(budget)}")
    pause()


def add_moving_expense(data):
    header("ADD MOVING EXPENSE")
    suggestions = [
        "Moving company", "Truck rental", "Packing supplies",
        "Security deposit", "First/last month rent", "Storage unit",
        "Travel costs", "Hotel/lodging", "Meals during move",
        "Utility setup fees", "Other",
    ]
    print("  Common categories (or type your own):")
    for i, s in enumerate(suggestions, 1):
        print(f"    {i}. {s}")
    raw = input("  Name (number or custom text): ").strip()
    try:
        idx = int(raw)
        name = suggestions[idx - 1] if 1 <= idx <= len(suggestions) else raw
    except ValueError:
        name = raw if raw else "Other"

    amount = ask_float("  Estimated amount: $")
    paid = input("  Already paid? (y/n) [n]: ").strip().lower() == "y"

    data["moving"]["expenses"].append({"name": name, "amount": amount, "paid": paid})
    save_data(data)
    print(f"  Saved: {name}  {fmt(amount)}  {'[PAID]' if paid else '[UNPAID]'}")
    pause()


def view_moving(data):
    header("MOVING SUMMARY  (Virginia → Ohio)")
    budget = data["moving"]["budget"]
    expenses = data["moving"]["expenses"]

    if budget == 0 and not expenses:
        print("  No moving budget or expenses set yet.")
        pause()
        return

    total = sum(e["amount"] for e in expenses)
    paid = sum(e["amount"] for e in expenses if e["paid"])
    unpaid = total - paid

    print(f"\n  {'Item':<35} {'Amount':>10}  {'Status'}")
    print("  " + "─" * 58)
    for e in expenses:
        status = "PAID" if e["paid"] else "unpaid"
        print(f"  {e['name']:<35} {fmt(e['amount']):>10}  {status}")

    print("  " + "─" * 58)
    print(f"  {'Total estimated cost':<35} {fmt(total):>10}")
    print(f"  {'Amount paid so far':<35} {fmt(paid):>10}")
    print(f"  {'Amount still owed':<35} {fmt(unpaid):>10}")

    if budget > 0:
        remaining = budget - total
        print(f"\n  {'Moving budget':<35} {fmt(budget):>10}")
        label = "Under budget" if remaining >= 0 else "OVER BUDGET"
        print(f"  {label:<35} {fmt(abs(remaining)):>10}")
    pause()


def toggle_paid(data):
    expenses = data["moving"]["expenses"]
    if not expenses:
        header("MARK PAID / UNPAID")
        print("  No expenses yet.")
        pause()
        return
    header("MARK PAID / UNPAID")
    for i, e in enumerate(expenses, 1):
        status = "PAID" if e["paid"] else "unpaid"
        print(f"  {i}. {e['name']}  {fmt(e['amount'])}  [{status}]")
    try:
        idx = int(input("  Entry number to toggle (0 to cancel): ").strip())
        if idx == 0:
            return
        if 1 <= idx <= len(expenses):
            expenses[idx - 1]["paid"] = not expenses[idx - 1]["paid"]
            save_data(data)
            new_status = "PAID" if expenses[idx - 1]["paid"] else "unpaid"
            print(f"  Marked as {new_status}.")
        else:
            print("  Invalid number.")
    except ValueError:
        print("  Invalid input.")
    pause()


def delete_moving_expense(data):
    expenses = data["moving"]["expenses"]
    if not expenses:
        header("DELETE EXPENSE")
        print("  No expenses to delete.")
        pause()
        return
    header("DELETE EXPENSE")
    for i, e in enumerate(expenses, 1):
        print(f"  {i}. {e['name']}  {fmt(e['amount'])}")
    try:
        idx = int(input("  Entry number to delete (0 to cancel): ").strip())
        if idx == 0:
            return
        if 1 <= idx <= len(expenses):
            removed = expenses.pop(idx - 1)
            save_data(data)
            print(f"  Deleted: {removed['name']}")
        else:
            print("  Invalid number.")
    except ValueError:
        print("  Invalid input.")
    pause()


# ─── Dashboard ────────────────────────────────────────────────────────────────

def view_dashboard(data):
    header("DASHBOARD — QUICK OVERVIEW")
    now = datetime.now().strftime("%Y-%m")

    # Budget
    income_this_month = sum(
        e["amount"] for e in data["budget"]["income"] if e["month"] == now
    )
    expenses_this_month = sum(
        e["amount"] for e in data["budget"]["expenses"] if e["month"] == now
    )
    surplus = income_this_month - expenses_this_month

    print(f"\n  BUDGET ({now})")
    print(f"    Income:    {fmt(income_this_month):>12}")
    print(f"    Expenses:  {fmt(expenses_this_month):>12}")
    label = "Surplus" if surplus >= 0 else "Deficit"
    print(f"    {label}:  {fmt(abs(surplus)):>12}")

    # Portfolio
    if data["portfolio"]:
        port_value = sum(h["shares"] * h["current_price"] for h in data["portfolio"])
        port_cost = sum(h["shares"] * h["purchase_price"] for h in data["portfolio"])
        port_gain = port_value - port_cost
        port_pct = (port_gain / port_cost * 100) if port_cost > 0 else 0
        print(f"\n  PORTFOLIO")
        print(f"    Value:     {fmt(port_value):>12}")
        print(f"    Gain/Loss: {fmt(port_gain):>12}  ({port_pct:+.1f}%)")

    # Net worth
    total_assets = sum(a["value"] for a in data["net_worth"]["assets"])
    total_liab = sum(l["value"] for l in data["net_worth"]["liabilities"])
    net = total_assets - total_liab
    if total_assets > 0 or total_liab > 0:
        print(f"\n  NET WORTH")
        print(f"    Assets:      {fmt(total_assets):>12}")
        print(f"    Liabilities: {fmt(total_liab):>12}")
        print(f"    Net Worth:   {fmt(net):>12}")

    # Moving
    if data["moving"]["budget"] > 0 or data["moving"]["expenses"]:
        move_total = sum(e["amount"] for e in data["moving"]["expenses"])
        move_budget = data["moving"]["budget"]
        move_paid = sum(e["amount"] for e in data["moving"]["expenses"] if e["paid"])
        print(f"\n  MOVING BUDGET (VA → OH)")
        print(f"    Budget:      {fmt(move_budget):>12}")
        print(f"    Estimated:   {fmt(move_total):>12}")
        print(f"    Paid so far: {fmt(move_paid):>12}")

    pause()


# ─── Main menu ────────────────────────────────────────────────────────────────

def main():
    data = load_data()

    while True:
        clear()
        print("\n" + "=" * 52)
        print("      PERSONAL FINANCE TRACKER")
        print("      Built for your family's financial future")
        print("=" * 52)
        print("\n  1. Dashboard (quick overview)")
        print("  2. Monthly Budget")
        print("  3. Investment Portfolio")
        print("  4. Net Worth")
        print("  5. Moving Budget  (VA → OH)")
        print("\n  0. Exit")
        print()
        choice = input("  Choose an option: ").strip()

        if choice == "1":
            view_dashboard(data)
        elif choice == "2":
            budget_menu(data)
        elif choice == "3":
            portfolio_menu(data)
        elif choice == "4":
            net_worth_menu(data)
        elif choice == "5":
            moving_menu(data)
        elif choice == "0":
            print("\n  Goodbye! Your data is saved.\n")
            break
        else:
            print("  Invalid choice. Please enter 1–5 or 0.")


if __name__ == "__main__":
    main()
