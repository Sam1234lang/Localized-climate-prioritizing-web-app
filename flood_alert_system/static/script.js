/**
 * Flood Risk Alert System - JavaScript
 * Frontend interactivity and utilities
 */

// ==================== Utilities ====================

/**
 * Show notification message
 */
function showNotification(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.innerHTML = message + `<button class="alert-close" onclick="this.parentElement.style.display='none';">×</button>`;
    
    const mainContent = document.querySelector('.main-content');
    if (mainContent) {
        mainContent.insertBefore(alertDiv, mainContent.firstChild);
    }
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentElement) {
            alertDiv.remove();
        }
    }, 5000);
}

/**
 * Format date for display
 */
function formatDate(date) {
    const d = new Date(date);
    return d.toLocaleDateString() + ' ' + d.toLocaleTimeString();
}

/**
 * Format rainfall value
 */
function formatRainfall(mm) {
    return (mm / 10).toFixed(1) + ' cm';
}

/**
 * Get risk level color
 */
function getRiskColor(level) {
    const colors = {
        'Low': '#28a745',
        'Moderate': '#ffc107',
        'High': '#dc3545'
    };
    return colors[level] || '#999';
}

// ==================== Modal Controls ====================

/**
 * Open modal by ID
 */
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'block';
    }
}

/**
 * Close modal by ID
 */
function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'none';
    }
}

/**
 * Close all modals when clicking outside
 */
window.onclick = function(event) {
    if (event.target.classList.contains('modal')) {
        event.target.style.display = 'none';
    }
}

// ==================== Area Functions ====================

/**
 * Fetch and display area data
 */
async function loadAreaData(areaId) {
    try {
        const response = await fetch(`/api/area-data/${areaId}`);
        if (!response.ok) throw new Error('Failed to load area data');
        
        const data = await response.json();
        displayAreaData(data);
    } catch (error) {
        showNotification('Error loading area data: ' + error.message, 'error');
    }
}

/**
 * Display area data in modal or panel
 */
function displayAreaData(data) {
    const html = `
        <div class="area-data">
            <h3>${data.name}</h3>
            <p><strong>Location:</strong> ${data.location || 'N/A'}</p>
            <p><strong>Rainfall (24h):</strong> ${data.rainfall_24h.toFixed(1)} cm</p>
            <p><strong>Risk Level:</strong> <span class="badge badge-${data.risk_level.toLowerCase()}">${data.risk_level}</span></p>
            ${data.latitude ? `<p><strong>Coordinates:</strong> ${data.latitude}, ${data.longitude}</p>` : ''}
        </div>
    `;
    return html;
}

/**
 * Send alert for an area
 */
async function sendAlertToArea(areaId, alertType = 'Email') {
    try {
        const response = await fetch(`/api/send-alert/${areaId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ alert_type: alertType })
        });

        const data = await response.json();

        if (data.success) {
            showNotification('✓ Alert sent successfully!', 'success');
            return true;
        } else {
            showNotification('✗ Failed to send alert: ' + data.message, 'error');
            return false;
        }
    } catch (error) {
        showNotification('Error: ' + error.message, 'error');
        return false;
    }
}

// ==================== CSV Import ====================

/**
 * Validate CSV file
 */
function validateCSVFile(file) {
    if (!file) {
        showNotification('Please select a file', 'warning');
        return false;
    }

    if (file.type !== 'text/csv' && !file.name.endsWith('.csv')) {
        showNotification('Only CSV files are allowed', 'error');
        return false;
    }

    const maxSize = 5 * 1024 * 1024; // 5MB
    if (file.size > maxSize) {
        showNotification('File size exceeds 5MB limit', 'error');
        return false;
    }

    return true;
}

/**
 * Import CSV file
 */
async function importCSV(file) {
    if (!validateCSVFile(file)) {
        return false;
    }

    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch('/api/import-csv', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            showNotification(`✓ Successfully imported ${data.imported} records!`, 'success');
            closeModal('uploadModal');
            
            // Reload page after 1.5 seconds
            setTimeout(() => {
                location.reload();
            }, 1500);
            
            return true;
        } else {
            showNotification('Error: ' + (data.error || 'Unknown error'), 'error');
            return false;
        }
    } catch (error) {
        showNotification('Upload failed: ' + error.message, 'error');
        return false;
    }
}

// ==================== Form Handling ====================

/**
 * Initialize form event listeners
 */
function initializeFormListeners() {
    // CSV file input change
    const csvFileInput = document.getElementById('csvFile');
    if (csvFileInput) {
        csvFileInput.addEventListener('change', function(e) {
            if (this.files.length > 0) {
                const fileName = this.files[0].name;
                showNotification(`Selected: ${fileName}`, 'info');
            }
        });
    }

    // Demo: Dynamic form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const inputs = this.querySelectorAll('input[required]');
            for (let input of inputs) {
                if (!input.value.trim()) {
                    e.preventDefault();
                    showNotification('Please fill all required fields', 'warning');
                    return false;
                }
            }
        });
    });
}

// ==================== Risk Assessment ====================

/**
 * Calculate risk level based on rainfall
 */
function calculateRiskLevel(rainfall, thresholdHigh = 20, thresholdModerate = 10) {
    if (rainfall >= thresholdHigh) {
        return 'High';
    } else if (rainfall >= thresholdModerate) {
        return 'Moderate';
    } else {
        return 'Low';
    }
}

/**
 * Get recommendation based on risk level
 */
function getRecommendation(riskLevel) {
    const recommendations = {
        'High': '⚠️ CRITICAL: Evacuate affected areas. Activate emergency response.',
        'Moderate': '⚡ Alert: Prepare evacuation plans. Monitor situation.',
        'Low': '✓ Normal: Continue routine monitoring.'
    };
    return recommendations[riskLevel] || 'Unknown risk level';
}

// ==================== Charts & Visualization ====================

/**
 * Create rainfall chart (requires Chart.js)
 */
function createRainfallChart(canvasId, dates, rainfallData, areaName) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    // Check if Chart.js is available
    if (typeof Chart === 'undefined') {
        console.warn('Chart.js not loaded');
        return;
    }

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: dates,
            datasets: [{
                label: `Rainfall - ${areaName}`,
                data: rainfallData,
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                pointRadius: 4,
                pointBackgroundColor: '#667eea',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointHoverRadius: 6,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        usePointStyle: true,
                        padding: 15
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return value + ' cm';
                        }
                    },
                    title: {
                        display: true,
                        text: 'Rainfall (cm)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Date & Time'
                    }
                }
            }
        }
    });
}

// ==================== Data Table Functions ====================

/**
 * Filter table rows
 */
function filterTable(inputId, tableId) {
    const input = document.getElementById(inputId);
    const table = document.getElementById(tableId);
    
    if (!input || !table) return;

    input.addEventListener('keyup', function() {
        const filter = this.value.toUpperCase();
        const rows = table.querySelectorAll('tbody tr');

        rows.forEach(row => {
            const text = row.textContent.toUpperCase();
            row.style.display = text.indexOf(filter) > -1 ? '' : 'none';
        });
    });
}

/**
 * Sort table column
 */
function sortTableColumn(columnIndex, tableId) {
    const table = document.getElementById(tableId);
    if (!table) return;

    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));

    rows.sort((a, b) => {
        const aVal = a.cells[columnIndex].textContent.trim();
        const bVal = b.cells[columnIndex].textContent.trim();

        // Try numeric sort
        const aNum = parseFloat(aVal);
        const bNum = parseFloat(bVal);

        if (!isNaN(aNum) && !isNaN(bNum)) {
            return aNum - bNum;
        }

        return aVal.localeCompare(bVal);
    });

    rows.forEach(row => tbody.appendChild(row));
}

// ==================== Local Storage ====================

/**
 * Save user preference
 */
function savePreference(key, value) {
    try {
        localStorage.setItem(`flood-alert-${key}`, JSON.stringify(value));
    } catch (error) {
        console.warn('LocalStorage not available:', error);
    }
}

/**
 * Get user preference
 */
function getPreference(key, defaultValue = null) {
    try {
        const value = localStorage.getItem(`flood-alert-${key}`);
        return value ? JSON.parse(value) : defaultValue;
    } catch (error) {
        console.warn('LocalStorage not available:', error);
        return defaultValue;
    }
}

// ==================== Initialization ====================

/**
 * Initialize on page load
 */
document.addEventListener('DOMContentLoaded', function() {
    initializeFormListeners();
});

// Expose to global scope for inline HTML handlers
window.openModal = openModal;
window.closeModal = closeModal;
window.sendAlertToArea = sendAlertToArea;
window.importCSV = importCSV;
window.calculateRiskLevel = calculateRiskLevel;
window.getRecommendation = getRecommendation;
window.showNotification = showNotification;
