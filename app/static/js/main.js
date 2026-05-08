// Auto-dismiss alerts after 5 seconds
document.addEventListener('DOMContentLoaded', function() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
});

// Password strength indicator
function checkPasswordStrength(password) {
    let strength = 0;
    const feedback = {
        message: '',
        class: ''
    };

    if (password.length >= 8) strength++;
    if (password.length >= 12) strength++;
    if (/[a-z]/.test(password)) strength++;
    if (/[A-Z]/.test(password)) strength++;
    if (/[0-9]/.test(password)) strength++;
    if (/[^a-zA-Z0-9]/.test(password)) strength++;

    switch(strength) {
        case 0:
        case 1:
        case 2:
            feedback.message = 'Weak';
            feedback.class = 'text-danger';
            break;
        case 3:
        case 4:
            feedback.message = 'Medium';
            feedback.class = 'text-warning';
            break;
        case 5:
        case 6:
            feedback.message = 'Strong';
            feedback.class = 'text-success';
            break;
    }

    return feedback;
}

// Add password strength indicator to registration form
const passwordInput = document.getElementById('password');
if (passwordInput) {
    const strengthIndicator = document.createElement('div');
    strengthIndicator.className = 'mt-2 fw-bold';
    passwordInput.parentNode.appendChild(strengthIndicator);

    passwordInput.addEventListener('input', function() {
        const feedback = checkPasswordStrength(this.value);
        strengthIndicator.textContent = this.value ? `Password Strength: ${feedback.message}` : '';
        strengthIndicator.className = `mt-2 fw-bold ${feedback.class}`;
    });
}

// Confirm password matching
const confirmPasswordInput = document.getElementById('confirm_password');
if (confirmPasswordInput && passwordInput) {
    const matchIndicator = document.createElement('div');
    matchIndicator.className = 'mt-2';
    confirmPasswordInput.parentNode.appendChild(matchIndicator);

    confirmPasswordInput.addEventListener('input', function() {
        if (this.value) {
            if (this.value === passwordInput.value) {
                matchIndicator.innerHTML = '<i class="bi bi-check-circle text-success"></i> Passwords match';
                matchIndicator.className = 'mt-2 text-success';
            } else {
                matchIndicator.innerHTML = '<i class="bi bi-x-circle text-danger"></i> Passwords do not match';
                matchIndicator.className = 'mt-2 text-danger';
            }
        } else {
            matchIndicator.textContent = '';
        }
    });
}

// TOTP input auto-advance and validation
const totpInput = document.getElementById('totp_code');
if (totpInput) {
    totpInput.addEventListener('input', function(e) {
        // Only allow numbers
        this.value = this.value.replace(/[^0-9]/g, '');
        
        // Auto-submit when 6 digits entered
        if (this.value.length === 6) {
            // Add a small delay for better UX
            setTimeout(() => {
                if (this.value.length === 6) {
                    this.form.submit();
                }
            }, 300);
        }
    });

    // Paste handling for TOTP
    totpInput.addEventListener('paste', function(e) {
        e.preventDefault();
        const pastedText = (e.clipboardData || window.clipboardData).getData('text');
        const numbers = pastedText.replace(/[^0-9]/g, '').slice(0, 6);
        this.value = numbers;
        
        if (numbers.length === 6) {
            setTimeout(() => {
                this.form.submit();
            }, 300);
        }
    });
}

// Form validation and submission handler
const forms = document.querySelectorAll('form');
forms.forEach(function(form) {
    form.addEventListener('submit', function(e) {
        // Check validity first
        if (!form.checkValidity()) {
            e.preventDefault();
            e.stopPropagation();
            form.classList.add('was-validated');
            return; // Stop here if invalid
        }

        // If valid, show loading spinner (but don't prevent submission)
        const submitButton = this.querySelector('button[type="submit"]');
        if (submitButton && !submitButton.classList.contains('submitting')) {
            submitButton.classList.add('submitting');
            const originalHTML = submitButton.innerHTML;
            submitButton.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Processing...';

            // Re-enable after 5 seconds as fallback
            setTimeout(() => {
                submitButton.innerHTML = originalHTML;
                submitButton.classList.remove('submitting');
            }, 5000);
        }
        // Form will submit naturally here
    });
});

// Smooth scroll to alerts
if (document.querySelector('.alert')) {
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
}

// Copy to clipboard functionality
function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(function() {
            showToast('Copied to clipboard!', 'success');
        }).catch(function(err) {
            console.error('Failed to copy:', err);
        });
    } else {
        // Fallback for older browsers
        const textarea = document.createElement('textarea');
        textarea.value = text;
        document.body.appendChild(textarea);
        textarea.select();
        try {
            document.execCommand('copy');
            showToast('Copied to clipboard!', 'success');
        } catch (err) {
            console.error('Failed to copy:', err);
        }
        document.body.removeChild(textarea);
    }
}

// Toast notification system
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toast-container') || createToastContainer();
    
    const toast = document.createElement('div');
    toast.className = `alert alert-${type} alert-dismissible fade show`;
    toast.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    toastContainer.appendChild(toast);
    
    setTimeout(() => {
        const bsAlert = new bootstrap.Alert(toast);
        bsAlert.close();
    }, 3000);
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    container.style.cssText = 'position: fixed; top: 80px; right: 20px; z-index: 1050; max-width: 350px;';
    document.body.appendChild(container);
    return container;
}

// Add copy buttons to code elements
document.querySelectorAll('code').forEach(function(codeElement) {
    if (codeElement.textContent.length > 10) {
        const copyButton = document.createElement('button');
        copyButton.className = 'btn btn-sm btn-outline-secondary ms-2';
        copyButton.innerHTML = '<i class="bi bi-clipboard"></i>';
        copyButton.onclick = function() {
            copyToClipboard(codeElement.textContent);
        };
        codeElement.parentNode.insertBefore(copyButton, codeElement.nextSibling);
    }
});

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + K to focus search (if implemented)
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        const searchInput = document.querySelector('input[type="search"]');
        if (searchInput) searchInput.focus();
    }
    
    // Escape to close modals
    if (e.key === 'Escape') {
        const modals = document.querySelectorAll('.modal.show');
        modals.forEach(modal => {
            const bsModal = bootstrap.Modal.getInstance(modal);
            if (bsModal) bsModal.hide();
        });
    }
});

// Page visibility change handling
document.addEventListener('visibilitychange', function() {
    if (document.hidden) {
        console.log('Page hidden');
    } else {
        console.log('Page visible');
        // Refresh TOTP if on verification page
        if (totpInput) {
            totpInput.value = '';
            totpInput.focus();
        }
    }
});

// Session timeout warning (optional)
let sessionTimeout;
function resetSessionTimer() {
    clearTimeout(sessionTimeout);
    // Warn user 2 minutes before session expires (28 minutes)
    sessionTimeout = setTimeout(() => {
        showToast('Your session will expire in 2 minutes', 'warning');
    }, 28 * 60 * 1000);
}

// Reset timer on user activity
['mousedown', 'keypress', 'scroll', 'touchstart'].forEach(event => {
    document.addEventListener(event, resetSessionTimer);
});

// Initialize session timer
resetSessionTimer();

console.log('MFA System initialized successfully');