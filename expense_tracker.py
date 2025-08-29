from db import init_db, add_expense, get_expenses, delete_expense, get_total

def main():
    init_db()

    while True:
        print("\n===== Expense Tracker =====")
        print("1. Add Expense")
        print("2. View Expenses")
        print("3. Delete Expense")
        print("4. Show Total")
        print("5. Quit")

        choice = input("Enter choice: ")

        if choice == "1":
            amount = float(input("Enter amount: "))
            category = input("Enter category: ")
            note = input("Enter note (optional): ")
            add_expense(amount, category, note)
            print("Expense added ✅")

        elif choice == "2":
            expenses = get_expenses()
            print("\nID | Amount | Category | Note | Date")
            print("-"*50)
            for row in expenses:
                print(row)

        elif choice == "3":
            expense_id = int(input("Enter expense ID to delete: "))
            delete_expense(expense_id)
            print("Expense deleted ❌")

        elif choice == "4":
            total = get_total()
            print(f"\nTotal spent: ₹{total}")

        elif choice == "5":
            print("Goodbye 👋")
            break

        else:
            print("Invalid choice!")

if __name__ == "__main__":
    main()
