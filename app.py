"""
Flask Web Application for Expense Tracker
A modern, responsive web interface for managing expenses.
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_file
from datetime import datetime, timedelta
import csv
import io
from db import (
    init_db, add_expense, get_expenses, delete_expense, update_expense,
    get_total, get_category_statistics, get_all_categories, get_expense_by_id,
    DatabaseError
)

app = Flask(__name__)
app.secret_key = 'expense-tracker-secret-key-2024'  # Change this in production
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = True

# Initialize database on startup
try:
    init_db()
except DatabaseError as e:
    print(f"Warning: Database initialization issue: {e}")


@app.route('/')
def index():
    """Main dashboard page."""
    try:
        expenses = get_expenses(limit=10)
        total = get_total()
        stats = get_category_statistics()
        categories = get_all_categories()
        
        return render_template('index.html', 
                             expenses=expenses,
                             total=total,
                             stats=stats[:5],  # Top 5 categories
                             categories=categories)
    except DatabaseError as e:
        flash(f'Error loading data: {e}', 'error')
        return render_template('index.html', 
                             expenses=[],
                             total=0,
                             stats=[],
                             categories=[])


@app.route('/expenses')
def expenses():
    """View all expenses page."""
    try:
        category = request.args.get('category', '').strip() or None
        start_date = request.args.get('start_date', '').strip() or None
        end_date = request.args.get('end_date', '').strip() or None
        
        expenses_list = get_expenses(category=category, 
                                    start_date=start_date, 
                                    end_date=end_date)
        categories = get_all_categories()
        
        return render_template('expenses.html',
                             expenses=expenses_list,
                             categories=categories,
                             selected_category=category or '',
                             start_date=start_date or '',
                             end_date=end_date or '')
    except DatabaseError as e:
        flash(f'Error loading expenses: {e}', 'error')
        return render_template('expenses.html', expenses=[], categories=[])


@app.route('/api/expenses', methods=['POST'])
def api_add_expense():
    """API endpoint to add a new expense."""
    try:
        data = request.get_json()
        amount = float(data.get('amount', 0))
        category = data.get('category', '').strip()
        note = data.get('note', '').strip()
        
        if amount <= 0:
            return jsonify({'success': False, 'error': 'Amount must be positive'}), 400
        
        if not category:
            return jsonify({'success': False, 'error': 'Category cannot be empty'}), 400
        
        expense_id = add_expense(amount, category, note)
        return jsonify({
            'success': True,
            'message': 'Expense added successfully',
            'expense_id': expense_id
        }), 201
        
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except DatabaseError as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': f'Unexpected error: {e}'}), 500


@app.route('/api/expenses/<int:expense_id>', methods=['GET'])
def api_get_expense(expense_id):
    """API endpoint to get a single expense."""
    try:
        expense = get_expense_by_id(expense_id)
        if expense:
            return jsonify({
                'success': True,
                'expense': expense
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Expense not found'
            }), 404
    except DatabaseError as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/expenses/<int:expense_id>', methods=['PUT'])
def api_update_expense(expense_id):
    """API endpoint to update an expense."""
    try:
        data = request.get_json()
        amount = data.get('amount')
        category = data.get('category')
        note = data.get('note')
        
        # Convert amount to float if provided
        if amount is not None:
            amount = float(amount)
        
        # Strip strings if provided
        if category is not None:
            category = category.strip()
        if note is not None:
            note = note.strip()
        
        success = update_expense(expense_id, amount, category, note)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Expense updated successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Expense not found'
            }), 404
            
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except DatabaseError as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': f'Unexpected error: {e}'}), 500


@app.route('/api/expenses/<int:expense_id>', methods=['DELETE'])
def api_delete_expense(expense_id):
    """API endpoint to delete an expense."""
    try:
        success = delete_expense(expense_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Expense deleted successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Expense not found'
            }), 404
            
    except DatabaseError as e:
        return jsonify({'success': False, 'error': str(e)}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': f'Unexpected error: {e}'}), 500


@app.route('/api/statistics')
def api_statistics():
    """API endpoint to get statistics."""
    try:
        stats = get_category_statistics()
        total = get_total()
        
        return jsonify({
            'success': True,
            'statistics': stats,
            'total': total
        })
    except DatabaseError as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/export')
def export_csv():
    """Export expenses to CSV."""
    try:
        category = request.args.get('category', '').strip() or None
        start_date = request.args.get('start_date', '').strip() or None
        end_date = request.args.get('end_date', '').strip() or None
        
        expenses_list = get_expenses(category=category,
                                    start_date=start_date,
                                    end_date=end_date)
        
        # Create CSV in memory
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=['id', 'amount', 'category', 'note', 'date'])
        writer.writeheader()
        
        for expense in expenses_list:
            writer.writerow(expense)
        
        # Create response
        output.seek(0)
        filename = f'expenses_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        
        return send_file(
            io.BytesIO(output.getvalue().encode('utf-8')),
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        flash(f'Error exporting CSV: {e}', 'error')
        return redirect(url_for('expenses'))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

