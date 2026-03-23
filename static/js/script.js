/**
 * Gold Price Prediction - Frontend JavaScript
 */

// API Base URL
const API_BASE = '';

// DOM Elements
const tabs = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');
const loadingOverlay = document.getElementById('loading-overlay');

// Tab switching
tabs.forEach(tab => {
    tab.addEventListener('click', () => {
        const targetTab = tab.dataset.tab;

        // Update active tab button
        tabs.forEach(t => t.classList.remove('active'));
        tab.classList.add('active');

        // Update active tab content
        tabContents.forEach(content => {
            content.classList.remove('active');
            if (content.id === targetTab) {
                content.classList.add('active');
            }
        });
    });
});

// Show/Hide loading
function showLoading() {
    loadingOverlay.classList.remove('hidden');
}

function hideLoading() {
    loadingOverlay.classList.add('hidden');
}

// Format number with commas
function formatNumber(num) {
    return num.toLocaleString('en-IN', { maximumFractionDigits: 2 });
}

// Linear Regression Form Handler
document.getElementById('linear-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    showLoading();

    const formData = {
        spx: document.getElementById('linear-spx').value,
        uso: document.getElementById('linear-uso').value,
        slv: document.getElementById('linear-slv').value,
        eur_usd: document.getElementById('linear-eur').value
    };

    try {
        const response = await fetch(`${API_BASE}/api/predict/linear`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        const data = await response.json();

        if (data.success) {
            // Display result
            document.getElementById('linear-price').textContent = formatNumber(data.predicted_price);
            document.getElementById('linear-mae').textContent = data.metrics.mae;
            document.getElementById('linear-rmse').textContent = data.metrics.rmse;
            document.getElementById('linear-r2').textContent = data.metrics.r2;
            document.getElementById('linear-result').classList.remove('hidden');
        } else {
            alert('Error: ' + data.error);
        }
    } catch (error) {
        alert('Error connecting to server. Please make sure the server is running.');
        console.error(error);
    } finally {
        hideLoading();
    }
});

// ARIMA Form Handler
document.getElementById('arima-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    showLoading();

    const formData = {
        date: document.getElementById('arima-date').value
    };

    try {
        const response = await fetch(`${API_BASE}/api/predict/arima`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        const data = await response.json();

        if (data.success) {
            // Display result
            document.getElementById('arima-forecast-date').textContent = data.date;
            document.getElementById('arima-price').textContent = formatNumber(data.predicted_price);
            document.getElementById('arima-result').classList.remove('hidden');
        } else {
            alert('Error: ' + data.error);
        }
    } catch (error) {
        alert('Error connecting to server. Please make sure the server is running.');
        console.error(error);
    } finally {
        hideLoading();
    }
});

// Logistic Regression Form Handler
document.getElementById('logistic-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    showLoading();

    const formData = {
        spx: document.getElementById('logistic-spx').value,
        uso: document.getElementById('logistic-uso').value,
        slv: document.getElementById('logistic-slv').value,
        eur_usd: document.getElementById('logistic-eur').value
    };

    try {
        const response = await fetch(`${API_BASE}/api/predict/logistic`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        const data = await response.json();

        if (data.success) {
            const trendDisplay = document.getElementById('trend-display');
            const trendIcon = document.getElementById('trend-icon');
            const trendText = document.getElementById('trend-text');

            // Update trend display
            if (data.prediction === 'INCREASE') {
                trendDisplay.className = 'trend-display up';
                trendIcon.innerHTML = '&#8593;';
                trendText.textContent = 'INCREASE';
            } else {
                trendDisplay.className = 'trend-display down';
                trendIcon.innerHTML = '&#8595;';
                trendText.textContent = 'DECREASE';
            }

            document.getElementById('logistic-confidence').textContent = data.confidence + '%';
            document.getElementById('logistic-accuracy').textContent = data.metrics.accuracy;
            document.getElementById('logistic-result').classList.remove('hidden');
        } else {
            alert('Error: ' + data.error);
        }
    } catch (error) {
        alert('Error connecting to server. Please make sure the server is running.');
        console.error(error);
    } finally {
        hideLoading();
    }
});

// Set date input constraints for ARIMA
async function setDateConstraints() {
    try {
        const response = await fetch(`${API_BASE}/api/forecast/range`);
        const data = await response.json();

        const dateInput = document.getElementById('arima-date');
        dateInput.min = data.min_date;
        dateInput.max = data.max_date;

        // Set default value to min date
        dateInput.value = data.min_date;
    } catch (error) {
        console.log('Could not fetch date range. Using defaults.');
        // Set default constraints
        const dateInput = document.getElementById('arima-date');
        dateInput.min = '2025-01-07';
        dateInput.max = '2027-01-05';
    }
}

// Sample data for quick testing
function fillSampleData(formType) {
    if (formType === 'linear' || formType === 'logistic') {
        const prefix = formType === 'linear' ? 'linear' : 'logistic';
        document.getElementById(`${prefix}-spx`).value = '1500.25';
        document.getElementById(`${prefix}-uso`).value = '75.50';
        document.getElementById(`${prefix}-slv`).value = '15.80';
        document.getElementById(`${prefix}-eur`).value = '1.4700';
    }
}

// Add sample data buttons (for testing)
function addSampleButtons() {
    const linearForm = document.getElementById('linear-form');
    const logisticForm = document.getElementById('logistic-form');

    const createSampleBtn = (formType) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'btn-sample';
        btn.innerHTML = 'Fill Sample Data';
        btn.style.cssText = `
            background: transparent;
            border: 1px solid var(--gold-primary);
            color: var(--gold-primary);
            padding: 8px 16px;
            border-radius: 20px;
            cursor: pointer;
            margin-right: 15px;
            font-size: 0.9rem;
        `;
        btn.addEventListener('click', () => fillSampleData(formType));
        btn.addEventListener('mouseover', () => {
            btn.style.background = 'rgba(255, 215, 0, 0.1)';
        });
        btn.addEventListener('mouseout', () => {
            btn.style.background = 'transparent';
        });
        return btn;
    };

    // Insert before submit button
    const linearSubmit = linearForm.querySelector('.btn-predict');
    const logisticSubmit = logisticForm.querySelector('.btn-predict');

    const linearBtnContainer = document.createElement('div');
    linearBtnContainer.style.cssText = 'display: flex; justify-content: center; align-items: center; gap: 10px;';
    linearBtnContainer.appendChild(createSampleBtn('linear'));
    linearBtnContainer.appendChild(linearSubmit.cloneNode(true));
    linearSubmit.parentNode.replaceChild(linearBtnContainer, linearSubmit);
    linearBtnContainer.querySelector('.btn-predict').addEventListener('click', (e) => {
        e.preventDefault();
        linearForm.dispatchEvent(new Event('submit'));
    });

    const logisticBtnContainer = document.createElement('div');
    logisticBtnContainer.style.cssText = 'display: flex; justify-content: center; align-items: center; gap: 10px;';
    logisticBtnContainer.appendChild(createSampleBtn('logistic'));
    logisticBtnContainer.appendChild(logisticSubmit.cloneNode(true));
    logisticSubmit.parentNode.replaceChild(logisticBtnContainer, logisticSubmit);
    logisticBtnContainer.querySelector('.btn-predict').addEventListener('click', (e) => {
        e.preventDefault();
        logisticForm.dispatchEvent(new Event('submit'));
    });
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setDateConstraints();
    addSampleButtons();
    console.log('Gold Price Prediction System Loaded');
});
