import pandas as pd
from prophet import Prophet

def forecast_stock(data, forecast_days):
    """
    Generate a stock price forecast using the Prophet model.

    Parameters:
    data (pd.DataFrame): Historical stock data (should include a 'Close' column).
    forecast_days (int): Number of future days to predict.

    Returns:
    pd.DataFrame: Forecasted values with columns ['ds', 'yhat', 'yhat_lower', 'yhat_upper'].
    """
    # Reset index to ensure a proper Date column
    data = data.reset_index()
    if 'Date' not in data.columns:
        data.rename(columns={'index': 'Date'}, inplace=True)

    # Prepare the data for Prophet
    df = data[['Date', 'Close', 'Volume']].rename(
        columns={'Date': 'ds', 'Close': 'y', 'Volume': 'volume'}
    )
    df['ds'] = pd.to_datetime(df['ds']).dt.tz_localize(None)

    # Initialize Prophet model with additional seasonality and volume as regressor
    model = Prophet(
        changepoint_prior_scale=0.05,
        yearly_seasonality=True,
        daily_seasonality=False,
        weekly_seasonality=True
    )
    model.add_seasonality(name='monthly', period=30.5, fourier_order=5)
    model.add_regressor('volume')

    # Fit the model
    model.fit(df)

    # Create future dates
    future = model.make_future_dataframe(periods=forecast_days)
    future = future.merge(df[['ds', 'volume']], how='left', on='ds')
    future['volume'] = future['volume'].fillna(method='ffill')

    # Predict
    forecast = model.predict(future)
    return forecast