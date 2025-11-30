"""
Expense Tracker - A comprehensive expense management application.
Features: Add, view, update, delete expenses with filtering, statistics, and export.
"""

import sys
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import csv
import os

from db import (
    init_db, add_expense, get_expenses, delete_expense, update_expense,
    get_total, get_category_statistics, get_all_categories, get_expense_by_id,
    DatabaseError
)


class ExpenseTracker:
    """Main application class for Expense Tracker."""
    
    def __init__(self):
        """Initialize the expense tracker application."""
        try:
            init_db()
            self.currency_symbol = "₹"
        except DatabaseError as e:
            print(f"❌ Failed to initialize database: {e}")
            sys.exit(1)
    
    def clear_screen(self):
        """Clear the console screen."""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_header(self):
        """Display the application header."""
        print("\n" + "="*60)
        print(" " * 15 + "💰 EXPENSE TRACKER 💰")
        print("="*60)
    
    def display_menu(self):
        """Display the main menu."""
        print("\n📋 MAIN MENU")
        print("-" * 60)
        print("1. ➕ Add Expense")
        print("2. 📊 View Expenses")
        print("3. 🔍 Search/Filter Expenses")
        print("4. ✏️  Update Expense")
        print("5. 🗑️  Delete Expense")
        print("6. 💵 View Total")
        print("7. 📈 Category Statistics")
        print("8. 📤 Export to CSV")
        print("9. 🚪 Quit")
        print("-" * 60)
    
    def get_float_input(self, prompt: str, min_value: float = 0.01) -> float:
        """
        Get a valid float input from the user.
        
        Args:
            prompt: Input prompt message
            min_value: Minimum allowed value
        
        Returns:
            Valid float value
        """
        while True:
            try:
                value = float(input(prompt))
                if value < min_value:
                    print(f"❌ Value must be at least {min_value}")
                    continue
                return value
            except ValueError:
                print("❌ Invalid input. Please enter a valid number.")
            except KeyboardInterrupt:
                print("\n\n👋 Operation cancelled.")
                return None
    
    def get_int_input(self, prompt: str, min_value: int = 1) -> Optional[int]:
        """
        Get a valid integer input from the user.
        
        Args:
            prompt: Input prompt message
            min_value: Minimum allowed value
        
        Returns:
            Valid integer value or None if cancelled
        """
        while True:
            try:
                value = int(input(prompt))
                if value < min_value:
                    print(f"❌ Value must be at least {min_value}")
                    continue
                return value
            except ValueError:
                print("❌ Invalid input. Please enter a valid number.")
            except KeyboardInterrupt:
                print("\n\n👋 Operation cancelled.")
                return None
    
    def get_date_input(self, prompt: str) -> Optional[str]:
        """
        Get a valid date input from the user in YYYY-MM-DD format.
        
        Args:
            prompt: Input prompt message
        
        Returns:
            Date string in YYYY-MM-DD format or None
        """
        while True:
            try:
                date_str = input(prompt + " (YYYY-MM-DD) or press Enter for today: ").strip()
                if not date_str:
                    return datetime.now().strftime("%Y-%m-%d")
                
                # Validate date format
                datetime.strptime(date_str, "%Y-%m-%d")
                return date_str
            except ValueError:
                print("❌ Invalid date format. Please use YYYY-MM-DD")
            except KeyboardInterrupt:
                print("\n\n👋 Operation cancelled.")
                return None
    
    def handle_add_expense(self):
        """Handle adding a new expense."""
        print("\n➕ ADD EXPENSE")
        print("-" * 60)
        
        try:
            amount = self.get_float_input("Enter amount: ")
            if amount is None:
                return
            
            category = input("Enter category: ").strip()
            if not category:
                print("❌ Category cannot be empty!")
                input("\nPress Enter to continue...")
                return
            
            note = input("Enter note (optional): ").strip()
            
            expense_id = add_expense(amount, category, note)
            print(f"\n✅ Expense added successfully! (ID: {expense_id})")
            
        except ValueError as e:
            print(f"❌ Error: {e}")
        except DatabaseError as e:
            print(f"❌ Database error: {e}")
        except KeyboardInterrupt:
            print("\n\n👋 Operation cancelled.")
        
        input("\nPress Enter to continue...")
    
    def display_expenses(self, expenses: List[Dict[str, Any]], show_total: bool = True):
        """
        Display expenses in a formatted table.
        
        Args:
            expenses: List of expense dictionaries
            show_total: Whether to show the total at the bottom
        """
        if not expenses:
            print("\n📭 No expenses found.")
            return
        
        print("\n" + "="*80)
        print(f"{'ID':<5} {'Amount':<12} {'Category':<20} {'Note':<25} {'Date':<18}")
        print("="*80)
        
        total = 0.0
        for exp in expenses:
            amount = exp['amount']
            total += amount
            note = exp['note'][:23] + "..." if len(exp['note']) > 25 else exp['note']
            date_str = exp['date'][:10] if len(exp['date']) > 10 else exp['date']
            
            print(f"{exp['id']:<5} {self.currency_symbol}{amount:<11.2f} "
                  f"{exp['category']:<20} {note:<25} {date_str:<18}")
        
        print("="*80)
        
        if show_total:
            print(f"{'TOTAL:':<5} {self.currency_symbol}{total:>11.2f}")
            print("="*80)
    
    def handle_view_expenses(self):
        """Handle viewing all expenses."""
        print("\n📊 VIEW EXPENSES")
        print("-" * 60)
        
        try:
            limit_input = input("Enter number of recent expenses to show (or press Enter for all): ").strip()
            limit = int(limit_input) if limit_input else None
            
            expenses = get_expenses(limit=limit)
            self.display_expenses(expenses)
            
        except ValueError:
            print("❌ Invalid number entered.")
        except DatabaseError as e:
            print(f"❌ Database error: {e}")
        except KeyboardInterrupt:
            print("\n\n👋 Operation cancelled.")
        
        input("\nPress Enter to continue...")
    
    def handle_search_expenses(self):
        """Handle searching/filtering expenses."""
        print("\n🔍 SEARCH/FILTER EXPENSES")
        print("-" * 60)
        
        try:
            category = input("Enter category to filter (or press Enter to skip): ").strip()
            category = category if category else None
            
            print("\nDate Range Filter:")
            start_date = self.get_date_input("Start date")
            if start_date is None:
                return
            
            end_date = self.get_date_input("End date")
            if end_date is None:
                return
            
            if start_date and end_date and start_date > end_date:
                print("❌ Start date must be before end date!")
                input("\nPress Enter to continue...")
                return
            
            expenses = get_expenses(
                category=category,
                start_date=start_date if start_date else None,
                end_date=end_date if end_date else None
            )
            
            self.display_expenses(expenses)
            
            if expenses:
                total = get_total(
                    category=category,
                    start_date=start_date if start_date else None,
                    end_date=end_date if end_date else None
                )
                print(f"\n📊 Filtered Total: {self.currency_symbol}{total:.2f}")
            
        except DatabaseError as e:
            print(f"❌ Database error: {e}")
        except KeyboardInterrupt:
            print("\n\n👋 Operation cancelled.")
        
        input("\nPress Enter to continue...")
    
    def handle_update_expense(self):
        """Handle updating an existing expense."""
        print("\n✏️  UPDATE EXPENSE")
        print("-" * 60)
        
        try:
            expense_id = self.get_int_input("Enter expense ID to update: ")
            if expense_id is None:
                return
            
            expense = get_expense_by_id(expense_id)
            if not expense:
                print(f"❌ Expense with ID {expense_id} not found!")
                input("\nPress Enter to continue...")
                return
            
            print(f"\nCurrent expense details:")
            print(f"  Amount: {self.currency_symbol}{expense['amount']}")
            print(f"  Category: {expense['category']}")
            print(f"  Note: {expense['note']}")
            print(f"  Date: {expense['date']}")
            
            print("\nEnter new values (press Enter to keep current value):")
            
            amount_input = input(f"New amount (current: {expense['amount']}): ").strip()
            amount = float(amount_input) if amount_input else None
            
            category = input(f"New category (current: {expense['category']}): ").strip()
            category = category if category else None
            
            note = input(f"New note (current: {expense['note']}): ").strip()
            note = note if note else None
            
            if amount is None and category is None and note is None:
                print("❌ No changes provided!")
                input("\nPress Enter to continue...")
                return
            
            if update_expense(expense_id, amount, category, note):
                print(f"\n✅ Expense updated successfully!")
            else:
                print(f"❌ Failed to update expense!")
                
        except ValueError as e:
            print(f"❌ Error: {e}")
        except DatabaseError as e:
            print(f"❌ Database error: {e}")
        except KeyboardInterrupt:
            print("\n\n👋 Operation cancelled.")
        
        input("\nPress Enter to continue...")
    
    def handle_delete_expense(self):
        """Handle deleting an expense."""
        print("\n🗑️  DELETE EXPENSE")
        print("-" * 60)
        
        try:
            expense_id = self.get_int_input("Enter expense ID to delete: ")
            if expense_id is None:
                return
            
            expense = get_expense_by_id(expense_id)
            if not expense:
                print(f"❌ Expense with ID {expense_id} not found!")
                input("\nPress Enter to continue...")
                return
            
            print(f"\nExpense to delete:")
            print(f"  Amount: {self.currency_symbol}{expense['amount']}")
            print(f"  Category: {expense['category']}")
            print(f"  Note: {expense['note']}")
            
            confirm = input("\n⚠️  Are you sure you want to delete this expense? (yes/no): ").strip().lower()
            
            if confirm in ['yes', 'y']:
                if delete_expense(expense_id):
                    print(f"\n✅ Expense deleted successfully!")
                else:
                    print(f"❌ Failed to delete expense!")
            else:
                print("\n❌ Deletion cancelled.")
                
        except DatabaseError as e:
            print(f"❌ Database error: {e}")
        except KeyboardInterrupt:
            print("\n\n👋 Operation cancelled.")
        
        input("\nPress Enter to continue...")
    
    def handle_view_total(self):
        """Handle viewing total expenses."""
        print("\n💵 VIEW TOTAL")
        print("-" * 60)
        
        try:
            filter_choice = input("Filter by category? (yes/no): ").strip().lower()
            category = None
            if filter_choice in ['yes', 'y']:
                category = input("Enter category: ").strip()
                if not category:
                    category = None
            
            total = get_total(category=category)
            
            print(f"\n{'='*60}")
            if category:
                print(f"Total for category '{category}': {self.currency_symbol}{total:.2f}")
            else:
                print(f"Total Expenses: {self.currency_symbol}{total:.2f}")
            print(f"{'='*60}")
            
        except DatabaseError as e:
            print(f"❌ Database error: {e}")
        except KeyboardInterrupt:
            print("\n\n👋 Operation cancelled.")
        
        input("\nPress Enter to continue...")
    
    def handle_category_statistics(self):
        """Handle displaying category statistics."""
        print("\n📈 CATEGORY STATISTICS")
        print("-" * 60)
        
        try:
            stats = get_category_statistics()
            
            if not stats:
                print("\n📭 No expenses found.")
                input("\nPress Enter to continue...")
                return
            
            print("\n" + "="*60)
            print(f"{'Category':<25} {'Count':<10} {'Total':<15}")
            print("="*60)
            
            grand_total = 0.0
            for stat in stats:
                grand_total += stat['total']
                print(f"{stat['category']:<25} {stat['count']:<10} "
                      f"{self.currency_symbol}{stat['total']:<14.2f}")
            
            print("="*60)
            print(f"{'GRAND TOTAL':<25} {'':<10} {self.currency_symbol}{grand_total:<14.2f}")
            print("="*60)
            
        except DatabaseError as e:
            print(f"❌ Database error: {e}")
        except KeyboardInterrupt:
            print("\n\n👋 Operation cancelled.")
        
        input("\nPress Enter to continue...")
    
    def handle_export_csv(self):
        """Handle exporting expenses to CSV file."""
        print("\n📤 EXPORT TO CSV")
        print("-" * 60)
        
        try:
            filename = input("Enter filename (default: expenses_export.csv): ").strip()
            if not filename:
                filename = f"expenses_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            elif not filename.endswith('.csv'):
                filename += '.csv'
            
            expenses = get_expenses()
            
            if not expenses:
                print("❌ No expenses to export!")
                input("\nPress Enter to continue...")
                return
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['id', 'amount', 'category', 'note', 'date']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for expense in expenses:
                    writer.writerow(expense)
            
            print(f"\n✅ Exported {len(expenses)} expenses to '{filename}'")
            
        except PermissionError:
            print(f"❌ Permission denied. Cannot write to '{filename}'")
        except Exception as e:
            print(f"❌ Error exporting to CSV: {e}")
        except KeyboardInterrupt:
            print("\n\n👋 Operation cancelled.")
        
        input("\nPress Enter to continue...")
    
    def run(self):
        """Run the main application loop."""
        while True:
            try:
                self.clear_screen()
                self.display_header()
                self.display_menu()
                
                choice = input("\nEnter your choice (1-9): ").strip()
                
                if choice == "1":
                    self.handle_add_expense()
                elif choice == "2":
                    self.handle_view_expenses()
                elif choice == "3":
                    self.handle_search_expenses()
                elif choice == "4":
                    self.handle_update_expense()
                elif choice == "5":
                    self.handle_delete_expense()
                elif choice == "6":
                    self.handle_view_total()
                elif choice == "7":
                    self.handle_category_statistics()
                elif choice == "8":
                    self.handle_export_csv()
                elif choice == "9":
                    print("\n👋 Thank you for using Expense Tracker! Goodbye!")
                    break
                else:
                    print("\n❌ Invalid choice! Please enter a number between 1-9.")
                    input("\nPress Enter to continue...")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Thank you for using Expense Tracker! Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ An unexpected error occurred: {e}")
                input("\nPress Enter to continue...")


def main():
    """Main entry point for the application."""
    app = ExpenseTracker()
    app.run()


if __name__ == "__main__":
    main()
