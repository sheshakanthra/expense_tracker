"""
Database module for Expense Tracker application.
Handles all database operations with proper error handling and connection management.
"""

import sqlite3
import logging
from typing import List, Tuple, Optional, Dict, Any
from contextlib import contextmanager
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DB_NAME = "expenses.db"


class DatabaseError(Exception):
    """Custom exception for database-related errors."""
    pass


@contextmanager
def get_db_connection():
    """
    Context manager for database connections.
    Ensures proper connection handling and automatic cleanup.
    """
    conn = None
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        yield conn
        conn.commit()
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        logger.error(f"Database error: {e}")
        raise DatabaseError(f"Database operation failed: {e}")
    finally:
        if conn:
            conn.close()


def init_db() -> None:
    """
    Initialize the database and create tables if they don't exist.
    Raises DatabaseError if initialization fails.
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    amount REAL NOT NULL CHECK(amount > 0),
                    category TEXT NOT NULL CHECK(length(category) > 0),
                    note TEXT,
                    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Create index for better query performance
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_category ON expenses(category)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_date ON expenses(date)
            """)
            logger.info("Database initialized successfully")
    except DatabaseError:
        raise
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise DatabaseError(f"Database initialization failed: {e}")


def add_expense(amount: float, category: str, note: str = "") -> int:
    """
    Add a new expense to the database.
    
    Args:
        amount: Expense amount (must be positive)
        category: Expense category (must not be empty)
        note: Optional note/description
    
    Returns:
        The ID of the newly created expense
    
    Raises:
        DatabaseError: If the operation fails
        ValueError: If input validation fails
    """
    if amount <= 0:
        raise ValueError("Amount must be positive")
    if not category or not category.strip():
        raise ValueError("Category cannot be empty")
    
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO expenses (amount, category, note) VALUES (?, ?, ?)",
                (amount, category.strip(), note.strip() if note else "")
            )
            expense_id = cursor.lastrowid
            logger.info(f"Expense added: ID={expense_id}, Amount={amount}, Category={category}")
            return expense_id
    except sqlite3.IntegrityError as e:
        logger.error(f"Integrity error adding expense: {e}")
        raise ValueError(f"Invalid data: {e}")
    except DatabaseError:
        raise
    except Exception as e:
        logger.error(f"Failed to add expense: {e}")
        raise DatabaseError(f"Failed to add expense: {e}")


def get_expenses(
    category: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: Optional[int] = None
) -> List[Dict[str, Any]]:
    """
    Retrieve expenses from the database with optional filtering.
    
    Args:
        category: Filter by category (optional)
        start_date: Filter by start date in YYYY-MM-DD format (optional)
        end_date: Filter by end date in YYYY-MM-DD format (optional)
        limit: Maximum number of records to return (optional)
    
    Returns:
        List of expense dictionaries
    
    Raises:
        DatabaseError: If the operation fails
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            query = "SELECT id, amount, category, note, date FROM expenses WHERE 1=1"
            params = []
            
            if category:
                query += " AND category LIKE ?"
                params.append(f"%{category}%")
            
            if start_date:
                query += " AND date >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND date <= ?"
                params.append(end_date + " 23:59:59")
            
            query += " ORDER BY date DESC"
            
            if limit:
                query += " LIMIT ?"
                params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            expenses = []
            for row in rows:
                expenses.append({
                    'id': row['id'],
                    'amount': row['amount'],
                    'category': row['category'],
                    'note': row['note'] or '',
                    'date': row['date']
                })
            
            return expenses
    except DatabaseError:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve expenses: {e}")
        raise DatabaseError(f"Failed to retrieve expenses: {e}")


def get_expense_by_id(expense_id: int) -> Optional[Dict[str, Any]]:
    """
    Retrieve a single expense by ID.
    
    Args:
        expense_id: The ID of the expense
    
    Returns:
        Expense dictionary or None if not found
    
    Raises:
        DatabaseError: If the operation fails
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, amount, category, note, date FROM expenses WHERE id = ?",
                (expense_id,)
            )
            row = cursor.fetchone()
            
            if row:
                return {
                    'id': row['id'],
                    'amount': row['amount'],
                    'category': row['category'],
                    'note': row['note'] or '',
                    'date': row['date']
                }
            return None
    except DatabaseError:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve expense: {e}")
        raise DatabaseError(f"Failed to retrieve expense: {e}")


def delete_expense(expense_id: int) -> bool:
    """
    Delete an expense from the database.
    
    Args:
        expense_id: The ID of the expense to delete
    
    Returns:
        True if expense was deleted, False if not found
    
    Raises:
        DatabaseError: If the operation fails
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
            deleted = cursor.rowcount > 0
            
            if deleted:
                logger.info(f"Expense deleted: ID={expense_id}")
            else:
                logger.warning(f"Expense not found: ID={expense_id}")
            
            return deleted
    except DatabaseError:
        raise
    except Exception as e:
        logger.error(f"Failed to delete expense: {e}")
        raise DatabaseError(f"Failed to delete expense: {e}")


def update_expense(expense_id: int, amount: Optional[float] = None,
                   category: Optional[str] = None, note: Optional[str] = None) -> bool:
    """
    Update an existing expense.
    
    Args:
        expense_id: The ID of the expense to update
        amount: New amount (optional)
        category: New category (optional)
        note: New note (optional)
    
    Returns:
        True if expense was updated, False if not found
    
    Raises:
        DatabaseError: If the operation fails
        ValueError: If input validation fails
    """
    if amount is not None and amount <= 0:
        raise ValueError("Amount must be positive")
    if category is not None and not category.strip():
        raise ValueError("Category cannot be empty")
    
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Build dynamic update query
            updates = []
            params = []
            
            if amount is not None:
                updates.append("amount = ?")
                params.append(amount)
            
            if category is not None:
                updates.append("category = ?")
                params.append(category.strip())
            
            if note is not None:
                updates.append("note = ?")
                params.append(note.strip())
            
            if not updates:
                return False
            
            params.append(expense_id)
            query = f"UPDATE expenses SET {', '.join(updates)} WHERE id = ?"
            
            cursor.execute(query, params)
            updated = cursor.rowcount > 0
            
            if updated:
                logger.info(f"Expense updated: ID={expense_id}")
            else:
                logger.warning(f"Expense not found for update: ID={expense_id}")
            
            return updated
    except sqlite3.IntegrityError as e:
        logger.error(f"Integrity error updating expense: {e}")
        raise ValueError(f"Invalid data: {e}")
    except DatabaseError:
        raise
    except Exception as e:
        logger.error(f"Failed to update expense: {e}")
        raise DatabaseError(f"Failed to update expense: {e}")


def get_total(category: Optional[str] = None,
              start_date: Optional[str] = None,
              end_date: Optional[str] = None) -> float:
    """
    Calculate the total of expenses with optional filtering.
    
    Args:
        category: Filter by category (optional)
        start_date: Filter by start date in YYYY-MM-DD format (optional)
        end_date: Filter by end date in YYYY-MM-DD format (optional)
    
    Returns:
        Total amount (0 if no expenses match)
    
    Raises:
        DatabaseError: If the operation fails
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            query = "SELECT SUM(amount) as total FROM expenses WHERE 1=1"
            params = []
            
            if category:
                query += " AND category LIKE ?"
                params.append(f"%{category}%")
            
            if start_date:
                query += " AND date >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND date <= ?"
                params.append(end_date + " 23:59:59")
            
            cursor.execute(query, params)
            result = cursor.fetchone()
            total = result['total'] if result['total'] is not None else 0.0
            return float(total)
    except DatabaseError:
        raise
    except Exception as e:
        logger.error(f"Failed to calculate total: {e}")
        raise DatabaseError(f"Failed to calculate total: {e}")


def get_category_statistics() -> List[Dict[str, Any]]:
    """
    Get statistics grouped by category.
    
    Returns:
        List of dictionaries with category, count, and total amount
    
    Raises:
        DatabaseError: If the operation fails
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    category,
                    COUNT(*) as count,
                    SUM(amount) as total
                FROM expenses
                GROUP BY category
                ORDER BY total DESC
            """)
            rows = cursor.fetchall()
            
            stats = []
            for row in rows:
                stats.append({
                    'category': row['category'],
                    'count': row['count'],
                    'total': float(row['total'])
                })
            
            return stats
    except DatabaseError:
        raise
    except Exception as e:
        logger.error(f"Failed to get category statistics: {e}")
        raise DatabaseError(f"Failed to get category statistics: {e}")


def get_all_categories() -> List[str]:
    """
    Get a list of all unique categories.
    
    Returns:
        List of category names
    
    Raises:
        DatabaseError: If the operation fails
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT category FROM expenses ORDER BY category")
            rows = cursor.fetchall()
            return [row['category'] for row in rows]
    except DatabaseError:
        raise
    except Exception as e:
        logger.error(f"Failed to get categories: {e}")
        raise DatabaseError(f"Failed to get categories: {e}")
