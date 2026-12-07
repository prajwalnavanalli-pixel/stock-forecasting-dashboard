import pandas as pd
import numpy as np
from datetime import timedelta
from sklearn.linear_model import LinearRegression
import warnings

warnings.filterwarnings('ignore')

# -----------------------------
# Technical Indicators
# -----------------------------
def calculate_technical_indicators(data):
    """Calculate technical indicators for stock data"""

    df = data.copy()

    # Moving averages
    df['SMA_20'] = df['Close'].rolling(window=20).mean()
    df['SMA_50'] = df['Close'].rolling(window=50).mean()

    # Bollinger Bands
    df['BB_middle'] = df['Close'].rolling(window=20).mean()
    bb_std = df['Close'].rolling(window=20).std()

    df['BB_upper'] = df['BB_middle'] + (bb_std * 2)
    df['BB_lower'] = df['BB_middle'] - (bb_std * 2)

    # RSI
    delta = df['Close'].diff()

    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()

    rs = gain / loss

    df['RSI'] = 100 - (100 / (1 + rs))

    # MACD
    exp1 = df['Close'].ewm(span=12, adjust=False).mean()
    exp2 = df['Close'].ewm(span=26, adjust=False).mean()

    df['MACD'] = exp1 - exp2
    df['MACD_signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
    df['MACD_histogram'] = df['MACD'] - df['MACD_signal']

    return df


# -----------------------------
# 1. Linear Regression Forecast
# -----------------------------
def forecast_linear_regression(data, forecast_days):

    try:
        print(f"Linear Regression Forecast Started for {forecast_days} days")

        df = data.copy().reset_index()

        # Ensure proper date column
        df.rename(columns={df.columns[0]: 'Date'}, inplace=True)

        if len(df) < 30:
            print("Insufficient data for Linear Regression")
            return None

        recent_window = min(60, len(df))

        df_recent = df.tail(recent_window).copy()

        df_recent['Days'] = (
            pd.to_datetime(df_recent['Date'])
            - pd.to_datetime(df_recent['Date'].iloc[0])
        ).dt.days

        X = df_recent['Days'].values.reshape(-1, 1)
        y = df_recent['Close'].values

        model = LinearRegression()
        model.fit(X, y)

        last_day = df_recent['Days'].iloc[-1]
        last_date = pd.to_datetime(df_recent['Date'].iloc[-1])
        last_close = float(df_recent['Close'].iloc[-1])

        future_days = np.array([
            last_day + i
            for i in range(1, forecast_days + 1)
        ]).reshape(-1, 1)

        predictions = model.predict(future_days)

        adjusted_predictions = []

        max_daily_change = 0.05

        for i, pred in enumerate(predictions):

            pred = float(pred)

            if i == 0:
                max_allowed = last_close * (1 + max_daily_change)
                min_allowed = last_close * (1 - max_daily_change)
            else:
                max_allowed = adjusted_predictions[-1] * (1 + max_daily_change)
                min_allowed = adjusted_predictions[-1] * (1 - max_daily_change)

            adjusted_pred = np.clip(pred, min_allowed, max_allowed)

            adjusted_predictions.append(float(adjusted_pred))

        future_dates = pd.date_range(
            start=last_date + timedelta(days=1),
            periods=forecast_days,
            freq='B'
        )

        result = pd.DataFrame({
            'date': future_dates,
            'prediction': adjusted_predictions
        })

        print(result.head())

        return result

    except Exception as e:
        print(f"Linear Regression Error: {e}")
        return None


# -----------------------------
# 2. Technical Analysis Forecast
# -----------------------------
def forecast_technical_analysis(data, forecast_days):

    try:
        print(f"Technical Analysis Forecast Started for {forecast_days} days")

        df = data.copy()

        if len(df) < 50:
            print("Insufficient data for Technical Analysis")
            return None

        # Indicators
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
        df['SMA_50'] = df['Close'].rolling(window=50).mean()

        df['EMA_12'] = df['Close'].ewm(span=12, adjust=False).mean()

        df['Returns'] = df['Close'].pct_change()
        df['Momentum'] = df['Close'].pct_change(10)

        # RSI
        delta = df['Close'].diff()

        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()

        rs = gain / loss

        df['RSI'] = 100 - (100 / (1 + rs))

        df = df.dropna()

        last_close = float(df['Close'].iloc[-1])
        last_sma20 = float(df['SMA_20'].iloc[-1])
        last_sma50 = float(df['SMA_50'].iloc[-1])
        last_rsi = float(df['RSI'].iloc[-1])

        avg_momentum = float(df['Momentum'].tail(10).mean())

        # Trend logic
        if last_close > last_sma20 > last_sma50:
            trend_strength = 1.0
        elif last_close < last_sma20 < last_sma50:
            trend_strength = -1.0
        else:
            trend_strength = 0.0

        if last_rsi > 70:
            trend_strength *= 0.5
        elif last_rsi < 30:
            trend_strength *= 1.5

        predictions = []

        last_date = df.index[-1]

        base_daily_change = avg_momentum * trend_strength * 0.3

        for day in range(1, forecast_days + 1):

            daily_change = base_daily_change * (
                1 + np.random.uniform(-0.2, 0.2)
            )

            pred_price = last_close * (
                1 + daily_change * day / 10
            )

            pred_price = max(pred_price, last_close * 0.7)
            pred_price = min(pred_price, last_close * 1.3)

            predictions.append(float(pred_price))

        future_dates = pd.date_range(
            start=last_date + timedelta(days=1),
            periods=forecast_days,
            freq='B'
        )

        result = pd.DataFrame({
            'date': future_dates,
            'prediction': predictions
        })

        print(result.head())

        return result

    except Exception as e:
        print(f"Technical Analysis Error: {e}")
        return None


# -----------------------------
# 3. Fundamental Analysis Forecast
# -----------------------------
def forecast_fundamental_analysis(data, forecast_days, stock_info=None):

    try:
        print(f"Fundamental Analysis Forecast Started for {forecast_days} days")

        df = data.copy()

        if len(df) < 60:
            print("Insufficient data for Fundamental Analysis")
            return None

        prices_30d = df['Close'].tail(30)
        prices_90d = df['Close'].tail(90)

        growth_30d = (
            (df['Close'].iloc[-1] - prices_30d.iloc[0])
            / prices_30d.iloc[0]
        )

        growth_90d = (
            (df['Close'].iloc[-1] - prices_90d.iloc[0])
            / prices_90d.iloc[0]
        )

        annual_growth_rate = (growth_90d / 90) * 365

        if stock_info:

            pe_ratio = stock_info.get('trailingPE', 20)
            roe = stock_info.get('returnOnEquity', 0.15)

            if pe_ratio < 15:
                growth_multiplier = 1.2
            elif pe_ratio > 30:
                growth_multiplier = 0.8
            else:
                growth_multiplier = 1.0

            if roe and roe > 0.15:
                growth_multiplier *= 1.1

            annual_growth_rate *= growth_multiplier

        daily_growth = annual_growth_rate / 365

        predictions = []

        last_close = float(df['Close'].iloc[-1])
        last_date = df.index[-1]

        for day in range(1, forecast_days + 1):

            pred_price = last_close * (
                1 + daily_growth * day
            )

            variation = np.random.uniform(0.98, 1.02)

            pred_price *= variation

            pred_price = max(pred_price, last_close * 0.8)
            pred_price = min(pred_price, last_close * 1.2)

            predictions.append(float(pred_price))

        future_dates = pd.date_range(
            start=last_date + timedelta(days=1),
            periods=forecast_days,
            freq='B'
        )

        result = pd.DataFrame({
            'date': future_dates,
            'prediction': predictions
        })

        print(result.head())

        return result

    except Exception as e:
        print(f"Fundamental Analysis Error: {e}")
        return None


# -----------------------------
# Compatibility Functions
# -----------------------------
def forecast_prophet(data, forecast_days):
    return forecast_linear_regression(data, forecast_days)


def forecast_random_forest(data, forecast_days):
    return forecast_technical_analysis(data, forecast_days)