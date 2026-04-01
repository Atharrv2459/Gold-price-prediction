"""
Gold Price Prediction - Flask Backend
Contains 3 ML Models: Linear Regression, ARIMA, Logistic Regression
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, accuracy_score
from statsmodels.tsa.arima.model import ARIMA
import warnings
import os

warnings.filterwarnings('ignore')

app = Flask(__name__)
CORS(app)

# Global variables for trained models
linear_model = None
logistic_model = None
arima_forecast_df = None
linear_metrics = {}
logistic_metrics = {}

def get_data_path(filename):
    """Get the correct path for data files"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, 'data', filename)

def train_linear_regression():
    """Train Linear Regression model"""
    global linear_model, linear_metrics

    data = pd.read_csv(get_data_path('gold_price_data.csv'))
    data.dropna(inplace=True)
    data['Date'] = pd.to_datetime(data['Date'])
    data = data.sort_values(by='Date')

    X = data[['SPX', 'USO', 'SLV', 'EUR/USD']]
    y = data['GLD']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    linear_model = LinearRegression()
    linear_model.fit(X_train, y_train)

    y_pred = linear_model.predict(X_test)
    linear_metrics = {
        'mae': round(mean_absolute_error(y_test, y_pred), 3),
        'rmse': round(np.sqrt(mean_squared_error(y_test, y_pred)), 3),
        'r2': round(r2_score(y_test, y_pred), 3)
    }

    print("Linear Regression Model Trained Successfully!")
    return linear_metrics

def train_logistic_regression():
    """Train Logistic Regression model"""
    global logistic_model, logistic_metrics

    data = pd.read_csv(get_data_path('gold_price_data.csv'))
    data.dropna(inplace=True)
    data['Date'] = pd.to_datetime(data['Date'])
    data = data.sort_values(by='Date')

    data['Price_Change'] = data['GLD'].diff()
    data['Price_Up'] = np.where(data['Price_Change'] > 0, 1, 0)
    data.dropna(inplace=True)

    X = data[['SPX', 'USO', 'SLV', 'EUR/USD']]
    y = data['Price_Up']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    logistic_model = LogisticRegression(max_iter=1000)
    logistic_model.fit(X_train, y_train)

    y_pred = logistic_model.predict(X_test)
    logistic_metrics = {
        'accuracy': round(accuracy_score(y_test, y_pred) * 100, 2)
    }

    print("Logistic Regression Model Trained Successfully!")
    return logistic_metrics

def train_arima_model():
    """Train ARIMA model and generate forecasts"""
    global arima_forecast_df

    data = pd.read_csv(get_data_path('daily_gold_2015_2025.csv'))
    data['Date'] = pd.to_datetime(data['Date'])
    data.set_index('Date', inplace=True)
    data = data.sort_index()

    print("Training ARIMA model with optimized parameters...")
    # ARIMA(5,2,0) avoids the near-flat long-range behavior seen with (2,1,2)
    # on this dataset and gives date-wise variation in forecasts.
    model = ARIMA(
        data['Price'].astype(float),
        order=(5, 2, 0),
        enforce_stationarity=False,
        enforce_invertibility=False
    )
    model_fit = model.fit()

    # Forecast for next 2 years (730 days)
    forecast_steps = 730
    forecast = model_fit.forecast(steps=forecast_steps)

    last_date = data.index[-1]
    future_dates = pd.date_range(start=last_date, periods=forecast_steps+1, freq='D')[1:]
    arima_forecast_df = pd.DataFrame(
        {'Date': future_dates, 'Forecasted_Price': forecast}
    ).set_index('Date')

    print("ARIMA Model Trained Successfully!")
    return True

# Routes
@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/train', methods=['POST'])
def train_models():
    """Train all models"""
    try:
        lr_metrics = train_linear_regression()
        log_metrics = train_logistic_regression()
        train_arima_model()

        return jsonify({
            'success': True,
            'message': 'All models trained successfully!',
            'linear_regression': lr_metrics,
            'logistic_regression': log_metrics
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/predict/linear', methods=['POST'])
def predict_linear():
    """Predict gold price using Linear Regression"""
    global linear_model

    if linear_model is None:
        train_linear_regression()

    try:
        data = request.json
        spx = float(data['spx'])
        uso = float(data['uso'])
        slv = float(data['slv'])
        eur_usd = float(data['eur_usd'])

        sample_input = np.array([[spx, uso, slv, eur_usd]])
        predicted_price = linear_model.predict(sample_input)[0]

        return jsonify({
            'success': True,
            'predicted_price': round(predicted_price, 2),
            'metrics': linear_metrics
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/predict/arima', methods=['POST'])
def predict_arima():
    """Predict gold price for a specific date using ARIMA"""
    global arima_forecast_df

    if arima_forecast_df is None:
        train_arima_model()

    try:
        data = request.json
        user_date = pd.to_datetime(data['date']).normalize()

        if user_date in arima_forecast_df.index:
            predicted_price = arima_forecast_df.loc[user_date, 'Forecasted_Price']
            return jsonify({
                'success': True,
                'date': str(user_date.date()),
                'predicted_price': round(predicted_price, 2)
            })
        else:
            # Return a clear range error when date is outside available forecast window.
            min_date = arima_forecast_df.index.min()
            max_date = arima_forecast_df.index.max()
            return jsonify({
                'success': False,
                'error': f'Date out of forecast range. Available range: {min_date.date()} to {max_date.date()}'
            })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/predict/logistic', methods=['POST'])
def predict_logistic():
    """Predict if gold price will increase or decrease"""
    global logistic_model

    if logistic_model is None:
        train_logistic_regression()

    try:
        data = request.json
        spx = float(data['spx'])
        uso = float(data['uso'])
        slv = float(data['slv'])
        eur_usd = float(data['eur_usd'])

        user_input = np.array([[spx, uso, slv, eur_usd]])
        prediction = logistic_model.predict(user_input)[0]
        probability = logistic_model.predict_proba(user_input)[0]

        return jsonify({
            'success': True,
            'prediction': 'INCREASE' if prediction == 1 else 'DECREASE',
            'confidence': round(max(probability) * 100, 2),
            'metrics': logistic_metrics
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/forecast/range', methods=['GET'])
def get_forecast_range():
    """Get the available forecast date range"""
    global arima_forecast_df

    if arima_forecast_df is None:
        train_arima_model()

    return jsonify({
        'min_date': str(arima_forecast_df.index.min().date()),
        'max_date': str(arima_forecast_df.index.max().date())
    })

@app.route('/api/status', methods=['GET'])
def status():
    """Check if models are trained"""
    return jsonify({
        'linear_regression': linear_model is not None,
        'logistic_regression': logistic_model is not None,
        'arima': arima_forecast_df is not None
    })

if __name__ == '__main__':
    print("\n" + "="*50)
    print("  Gold Price Prediction System")
    print("="*50)
    print("\nTraining quick models on startup...")

    # Train fast models on startup (Linear & Logistic)
    train_linear_regression()
    train_logistic_regression()
    # ARIMA will be trained on-demand (takes longer)

    print("\nBasic models ready! ARIMA will train on first use.")
    print("Starting Flask server at http://localhost:5000")
    print("="*50 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000)
