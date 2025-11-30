# 💰 Expense Tracker

A comprehensive, production-ready expense management application built with Python and SQLite. Features a clean command-line interface with robust error handling, data validation, and advanced filtering capabilities.

## ✨ Features

### Core Functionality
- ➕ **Add Expenses** - Record expenses with amount, category, and optional notes
- 📊 **View Expenses** - Display all expenses in a formatted table
- ✏️ **Update Expenses** - Modify existing expense records
- 🗑️ **Delete Expenses** - Remove expenses with confirmation
- 💵 **View Total** - Calculate total expenses with optional category filtering

### Advanced Features
- 🔍 **Search & Filter** - Filter expenses by category and date range
- 📈 **Category Statistics** - View spending breakdown by category
- 📤 **Export to CSV** - Export all expenses to a CSV file for external analysis
- ✅ **Input Validation** - Comprehensive validation for all user inputs
- 🛡️ **Error Handling** - Robust error handling with user-friendly messages
- 📝 **Logging** - Built-in logging for debugging and monitoring

### Technical Features
- 🗄️ **SQLite Database** - Reliable data storage with proper connection management
- 🔒 **Data Integrity** - Database constraints and validation
- ⚡ **Performance** - Indexed database queries for fast retrieval
- 🎯 **Type Hints** - Full type annotations for better code maintainability
- 📦 **Context Managers** - Proper resource management for database connections

## 🚀 Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Setup

#### For Web Application (Recommended)
1. Clone or download this repository
2. Navigate to the project directory
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the web application:
   ```bash
   python app.py
   ```
5. Open your browser and navigate to:
   ```
   http://localhost:5000
   ```

#### For Command-Line Application
1. Navigate to the project directory
2. Run the CLI application:
   ```bash
   python expense_tracker.py
   ```

## 📖 Usage

### Web Application Features

The web application provides a modern, responsive interface with the following features:

- **📊 Dashboard** - Overview with total expenses, recent transactions, and category statistics
- **➕ Add Expense** - Quick form to add new expenses with amount, category, and notes
- **📋 View All Expenses** - Complete list with filtering options
- **🔍 Filter & Search** - Filter by category and date range
- **✏️ Edit Expenses** - Update existing expense details
- **🗑️ Delete Expenses** - Remove expenses with confirmation
- **📈 Statistics** - Visual breakdown by category with progress bars
- **📤 Export to CSV** - Download expenses data for external analysis

### Command-Line Application Features

1. **Add Expense** - Enter amount, category, and optional note
2. **View Expenses** - Display all expenses (with optional limit)
3. **Search/Filter Expenses** - Filter by category and/or date range
4. **Update Expense** - Modify existing expense details
5. **Delete Expense** - Remove an expense (with confirmation)
6. **View Total** - Calculate total expenses (with optional category filter)
7. **Category Statistics** - View spending breakdown by category
8. **Export to CSV** - Export all expenses to a CSV file
9. **Quit** - Exit the application

### Example Workflow

```
1. Add Expense
   - Amount: 150.50
   - Category: Groceries
   - Note: Weekly shopping

2. View Expenses
   - See all your expenses in a formatted table

3. Search/Filter Expenses
   - Filter by category: "Groceries"
   - Date range: 2024-01-01 to 2024-01-31

4. Category Statistics
   - See how much you've spent in each category

5. Export to CSV
   - Export all data for analysis in Excel or other tools
```

## 🗄️ Database Schema

The application uses SQLite with the following schema:

```sql
CREATE TABLE expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL NOT NULL CHECK(amount > 0),
    category TEXT NOT NULL CHECK(length(category) > 0),
    note TEXT,
    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### Indexes
- Index on `category` for fast category-based queries
- Index on `date` for efficient date range filtering

## 🛠️ Project Structure

```
expense-tracker/
├── expense_tracker.py  # Main application file
├── db.py               # Database operations module
├── expenses.db         # SQLite database (created automatically)
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## 🔧 Technical Details

### Error Handling
- Custom `DatabaseError` exception for database-related errors
- Input validation for all user inputs
- Graceful handling of edge cases (empty results, invalid IDs, etc.)
- Keyboard interrupt handling for clean exits

### Code Quality
- Type hints throughout the codebase
- Context managers for database connections
- Comprehensive docstrings
- Logging for debugging and monitoring
- Separation of concerns (database layer vs. UI layer)

### Security
- Parameterized SQL queries (prevents SQL injection)
- Input sanitization and validation
- Database constraints for data integrity

## 📝 Notes

- The database file (`expenses.db`) is created automatically on first run
- All dates are stored in ISO format (YYYY-MM-DD HH:MM:SS)
- Currency symbol defaults to ₹ (Indian Rupee) but can be modified in code
- CSV exports include all expense fields with UTF-8 encoding

## 🐛 Troubleshooting

### Common Issues

**Database errors:**
- Ensure you have write permissions in the project directory
- Check that `expenses.db` is not locked by another process

**Input errors:**
- Amount must be a positive number
- Category cannot be empty
- Date format must be YYYY-MM-DD

**Export errors:**
- Ensure you have write permissions for the export location
- Check that the filename doesn't contain invalid characters

## 🔮 Future Enhancements

Potential features for future versions:
- Budget tracking and alerts
- Recurring expenses
- Multiple currency support
- Graphical reports and charts
- Web interface
- Mobile app integration
- Cloud sync

## 📄 License

This project is open source and available for personal and commercial use.

## 👤 Author

Expense Tracker - A production-ready expense management solution

---

**Enjoy tracking your expenses! 💰**
