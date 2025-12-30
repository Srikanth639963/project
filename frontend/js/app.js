// Global utility functions for the application
// Hardcoded API URL - no user configuration needed
const API_URL = 'https://krlg7umn58.execute-api.ap-south-1.amazonaws.com/prod';

/**
 * Display message
 */
function showMessage(message, type = 'info') {
    const messageContainer = document.getElementById('messageContainer');
    if (!messageContainer) return;

    messageContainer.textContent = message;
    messageContainer.className = 'form-message ' + type;
    messageContainer.classList.remove('hidden');

    // Auto-hide after 5 seconds for success messages
    if (type === 'success') {
        setTimeout(() => {
            messageContainer.classList.add('hidden');
        }, 5000);
    }
}

/**
 * Validate email format
 */
function validateEmail(email) {
    const pattern = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    return pattern.test(email);
}

/**
 * Validate mobile number (10 digits)
 */
function validateMobile(mobile) {
    const pattern = /^\d{10}$/;
    return pattern.test(mobile);
}

/**
 * Validate password (minimum 6 characters)
 */
function validatePassword(password) {
    return password && password.length >= 6;
}

/**
 * Make API request
 */
async function apiRequest(endpoint, options = {}) {
    try {
        const url = `${API_URL}${endpoint}`;
        const requestOptions = {
            method: options.method || 'POST',
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };

        const response = await fetch(url, requestOptions);
        const data = await response.json();

        return {
            statusCode: response.status,
            body: JSON.stringify(data)
        };
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

/**
 * Check authentication
 */
function checkAuth() {
    const token = localStorage.getItem('token');
    if (!token) {
        return false;
    }
    return true;
}

/**
 * Logout user
 */
function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('studentData');
    window.location.href = 'login.html';
}
