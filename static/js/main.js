// Main JavaScript file for FantasyBot

// Utility functions
function formatPercentage(value) {
    return (value * 100).toFixed(1) + '%';
}

function formatNumber(value, decimals = 1) {
    return value.toFixed(decimals);
}

// Error handling
window.addEventListener('error', function(e) {
    console.error('Error:', e.error);
});

// API helper
async function apiCall(endpoint, options = {}) {
    try {
        const response = await fetch(endpoint, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        throw error;
    }
}

