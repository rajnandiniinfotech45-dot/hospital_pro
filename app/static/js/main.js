// Hospital Management System JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Form validation
    var forms = document.querySelectorAll('.needs-validation');
    Array.prototype.slice.call(forms).forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });

    // Search functionality
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            const tableRows = document.querySelectorAll('tbody tr');
            
            tableRows.forEach(function(row) {
                const text = row.textContent.toLowerCase();
                if (text.includes(searchTerm)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }

    // Confirm delete actions
    const deleteButtons = document.querySelectorAll('.btn-delete');
    deleteButtons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            if (!confirm('Are you sure you want to delete this item? This action cannot be undone.')) {
                e.preventDefault();
            }
        });
    });

    // Auto-refresh dashboard stats every 30 seconds
    if (window.location.pathname === '/dashboard') {
        setInterval(function() {
            fetch('/api/dashboard-stats')
                .then(response => response.json())
                .then(data => {
                    // Update dashboard statistics
                    updateDashboardStats(data);
                })
                .catch(error => console.log('Error updating dashboard:', error));
        }, 30000);
    }
});

// Utility Functions
function showLoading(element) {
    element.innerHTML = '<span class="loading"></span> Loading...';
    element.disabled = true;
}

function hideLoading(element, originalText) {
    element.innerHTML = originalText;
    element.disabled = false;
}

function showNotification(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('.container-fluid');
    container.insertBefore(alertDiv, container.firstChild);
    
    // Auto-hide after 5 seconds
    setTimeout(function() {
        const bsAlert = new bootstrap.Alert(alertDiv);
        bsAlert.close();
    }, 5000);
}

function updateDashboardStats(data) {
    // Update statistics cards on dashboard
    const statsElements = {
        'total_patients': document.querySelector('.stats-patients'),
        'total_doctors': document.querySelector('.stats-doctors'),
        'total_appointments': document.querySelector('.stats-appointments'),
        'today_appointments': document.querySelector('.stats-today'),
        'pending_bills': document.querySelector('.stats-bills')
    };
    
    Object.keys(statsElements).forEach(key => {
        if (statsElements[key] && data[key] !== undefined) {
            statsElements[key].textContent = data[key];
        }
    });
}

// AJAX Functions for dynamic content
function loadPatients() {
    return fetch('/api/patients')
        .then(response => response.json())
        .catch(error => {
            console.error('Error loading patients:', error);
            return [];
        });
}

function loadDoctors() {
    return fetch('/api/doctors')
        .then(response => response.json())
        .catch(error => {
            console.error('Error loading doctors:', error);
            return [];
        });
}

// Form helpers
function validateEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

function validatePhone(phone) {
    const re = /^[\+]?[1-9][\d]{0,15}$/;
    return re.test(phone.replace(/\s/g, ''));
}

function formatDate(date) {
    return new Date(date).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

function formatTime(time) {
    return new Date('2000-01-01 ' + time).toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Export functions for global use
window.HospitalMS = {
    showLoading,
    hideLoading,
    showNotification,
    loadPatients,
    loadDoctors,
    validateEmail,
    validatePhone,
    formatDate,
    formatTime
};