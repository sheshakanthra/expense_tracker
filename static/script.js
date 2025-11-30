// Expense Tracker JavaScript

// Delete expense function
async function deleteExpense(id) {
    if (!confirm('Are you sure you want to delete this expense?')) {
        return;
    }

    try {
        const response = await fetch(`/api/expenses/${id}`, {
            method: 'DELETE'
        });

        const data = await response.json();
        if (data.success) {
            showNotification('Expense deleted successfully!', 'success');
            setTimeout(() => location.reload(), 1000);
        } else {
            showNotification(data.error || 'Failed to delete expense', 'error');
        }
    } catch (error) {
        showNotification('Error: ' + error.message, 'error');
    }
}

// Show notification
function showNotification(message, type = 'success') {
    // Remove existing notifications
    const existing = document.querySelector('.flash-messages');
    if (existing) {
        existing.remove();
    }

    // Create notification
    const flashContainer = document.createElement('div');
    flashContainer.className = 'flash-messages';
    
    const flashMessage = document.createElement('div');
    flashMessage.className = `flash-message flash-${type}`;
    
    const icon = type === 'success' ? 'check-circle' : 'exclamation-circle';
    flashMessage.innerHTML = `
        <i class="fas fa-${icon}"></i>
        ${message}
        <button class="flash-close" onclick="this.parentElement.parentElement.remove()">&times;</button>
    `;
    
    flashContainer.appendChild(flashMessage);
    
    // Insert at the top of main content
    const mainContent = document.querySelector('.main-content');
    if (mainContent) {
        mainContent.insertBefore(flashContainer, mainContent.firstChild);
    } else {
        document.body.insertBefore(flashContainer, document.body.firstChild);
    }

    // Auto remove after 5 seconds
    setTimeout(() => {
        if (flashContainer.parentNode) {
            flashContainer.remove();
        }
    }, 5000);
}

// Format currency
function formatCurrency(amount) {
    return '₹' + parseFloat(amount).toFixed(2);
}

// Initialize tooltips and other UI enhancements
document.addEventListener('DOMContentLoaded', function() {
    // Add smooth scrolling
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
                showNotification('Please fill in all required fields correctly.', 'error');
            }
            form.classList.add('was-validated');
        }, false);
    });
});

