import time
import requests
import pandas as pd
import numpy as np
import plotly.graph_objs as go
from plotly.subplots import make_subplots
import dash
from dash.dependencies import Input, Output, State
from dash import html, dcc
import yfinance as yf
from datetime import datetime, timedelta
from models_file import (
    forecast_linear_regression,
    forecast_technical_analysis, 
    forecast_fundamental_analysis,
    calculate_technical_indicators
)
from fundamental_analysis import analyze_fundamentals
from layout import get_layout

# -----------------------------
# Global Caches
# -----------------------------
data_cache = {}
fundamental_cache = {}

# Shared session with browser headers to avoid yfinance 429 / empty responses
_session = requests.Session()
_session.headers.update({
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
})

def get_cache_key(symbol, start_date, end_date):
    return f"{symbol}_{start_date}_{end_date}"

# -----------------------------
# Data Fetching
# -----------------------------
def get_stock_data(symbol, start_date, end_date, retry=0):
    key = get_cache_key(symbol, start_date, end_date)
    if key in data_cache:
        return data_cache[key]

    try:
        # Use shared session to avoid "Expecting value" / empty response errors
        stock = yf.Ticker(symbol, session=_session)
        data = stock.history(start=start_date, end=end_date, auto_adjust=True)

        # Fallback: try yf.download if history() returns empty
        if data is None or data.empty:
            data = yf.download(
                symbol,
                start=start_date,
                end=end_date,
                auto_adjust=True,
                progress=False,
                session=_session
            )
            # yf.download returns MultiIndex columns sometimes — flatten
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = data.columns.get_level_values(0)

        if data is None or data.empty:
            print(f"[WARN] No data returned for {symbol}")
            return None

        # Strip timezone info to avoid "No timezone found" errors in plotly/pandas
        if data.index.tz is not None:
            data.index = data.index.tz_localize(None)

        data_cache[key] = data
        return data

    except Exception as e:
        print(f"[ERROR] get_stock_data({symbol}): {e}")
        # Retry on rate-limit
        if '429' in str(e) or (hasattr(e, 'response') and e.response is not None and e.response.status_code == 429):
            if retry < 5:
                print(f"[RETRY] Rate limited. Waiting 120s... (attempt {retry+1}/5)")
                time.sleep(120)
                return get_stock_data(symbol, start_date, end_date, retry + 1)
        return None

def get_stock_info(symbol):
    if symbol in fundamental_cache:
        return fundamental_cache[symbol]
    
    try:
        stock = yf.Ticker(symbol, session=_session)
        info = stock.info
        fundamental_cache[symbol] = info
        return info
    except Exception as e:
        print(f"[ERROR] get_stock_info({symbol}): {e}")
        return {}

# -----------------------------
# App Initialization
# -----------------------------
app = dash.Dash(__name__, suppress_callback_exceptions=True)
app.title = "AI Stock Forecasting Dashboard - India"
app.layout = html.Div([
    get_layout(),
    html.Div([
        html.Hr(),
        html.P(
            " Disclaimer: The information and forecasts provided by this dashboard are for educational "
            "and research purposes only. They are not financial advice. Investing involves risk. "
            "Please consult a certified financial advisor.",
            style={'color': '#7f8c8d', 'font-size': '14px', 'text-align': 'center', 'margin-top': '30px', 'margin-bottom': '10px'}
        )
    ])
])

# -----------------------------
# Main Graph Update
# -----------------------------
@app.callback(
    [Output("output-graph", "figure"),
     Output("output-info", "children"),
     Output("technical-indicators-graph", "figure")],
    [Input("submit-button", "n_clicks")],
    [State("input-symbol", "value"),
     State("input-start-date", "value"),
     State("input-end-date", "value"),
     State("input-indicators", "value")]
)
def update_graph(n_clicks, stock_symbol, start_date, end_date, indicators):
    empty_fig = go.Figure()
    
    if not (n_clicks and stock_symbol and start_date and end_date):
        return empty_fig, "Please enter valid inputs and click Submit", empty_fig

    data = get_stock_data(stock_symbol, start_date, end_date)
    if data is None or data.empty:
        return empty_fig, f" No data available for {stock_symbol}", empty_fig

    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
        subplot_titles=('Stock Price', 'Volume'),
        row_heights=[0.7, 0.3]
    )

    if not indicators:
        indicators = ['Close']

    for ind in indicators:
        if ind in data.columns:
            fig.add_trace(go.Scatter(
                x=data.index, y=data[ind], name=ind, line=dict(width=2)
            ), row=1, col=1)

    fig.add_trace(go.Bar(
        x=data.index, y=data['Volume'], name='Volume',
        marker_color='orange', opacity=0.6
    ), row=2, col=1)

    fig.update_layout(
        title=f"Stock Analysis for {stock_symbol.upper()}",
        xaxis_title="Date",
        yaxis_title="Price (₹)",
        height=600,
        template="plotly_white",
        hovermode='x unified'
    )

    data_with_indicators = calculate_technical_indicators(data.copy())
    tech_fig = create_technical_indicators_chart(data_with_indicators, stock_symbol)

    return fig, f" Data fetched successfully for {stock_symbol.upper()}", tech_fig

def create_technical_indicators_chart(data, symbol):
    fig = make_subplots(rows=3, cols=2, shared_xaxes=True, 
                        vertical_spacing=0.08, horizontal_spacing=0.15,
                        subplot_titles=('Bollinger Bands', 'Indicator Explanations',
                                        'RSI (Relative Strength Index)', '',
                                        'MACD (Moving Avg Convergence Divergence)', ''),
                        row_heights=[0.35, 0.32, 0.33],
                        column_widths=[0.7, 0.3],
                        specs=[[{"type": "scatter"}, {"type": "table"}],
                               [{"type": "scatter"}, {"type": "table"}],
                               [{"type": "scatter"}, {"type": "table"}]])

    fig.add_trace(go.Scatter(x=data.index, y=data['Close'], name='Close', 
                            line=dict(color='blue', width=2)), row=1, col=1)
    fig.add_trace(go.Scatter(x=data.index, y=data['BB_upper'], name='Upper BB', 
                            line=dict(color='red', dash='dash')), row=1, col=1)
    fig.add_trace(go.Scatter(x=data.index, y=data['BB_lower'], name='Lower BB', 
                            line=dict(color='green', dash='dash')), row=1, col=1)
    fig.add_trace(go.Scatter(x=data.index, y=data['SMA_20'], name='SMA 20', 
                            line=dict(color='orange')), row=1, col=1)
    
    fig.add_trace(go.Scatter(x=data.index, y=data['RSI'], name='RSI', 
                            line=dict(color='purple', width=2)), row=2, col=1)
    fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
    
    fig.add_trace(go.Scatter(x=data.index, y=data['MACD'], name='MACD', 
                            line=dict(color='blue', width=2)), row=3, col=1)
    fig.add_trace(go.Scatter(x=data.index, y=data['MACD_signal'], name='Signal', 
                            line=dict(color='red', width=2)), row=3, col=1)
    fig.add_trace(go.Bar(x=data.index, y=data['MACD_histogram'], name='Histogram',
                        marker_color='gray', opacity=0.3), row=3, col=1)
    
    fig.update_layout(title=f"Technical Indicators - {symbol.upper()}", height=900,
                      showlegend=True, template="plotly_white")
    
    fig.update_yaxes(title_text="Price (₹)", row=1, col=1)
    fig.update_yaxes(title_text="RSI", row=2, col=1)
    fig.update_yaxes(title_text="MACD", row=3, col=1)
    
    return fig

@app.callback(
    Output("stock-description", "children"),
    Output("fundamental-analysis", "children"),
    [Input("input-symbol", "value")]
)
def update_stock_info(stock_symbol):
    if stock_symbol:
        info = get_stock_info(stock_symbol)
        if not info:
            return html.P("Unable to fetch company information."), html.Div()
        
        desc = info.get("longBusinessSummary", "No description available.")
        words = desc.split()
        truncated = ' '.join(words[:100]) + "..." if len(words) > 100 else desc
        
        description = html.Div([
            html.H4(" Company Overview", style={'color': '#2c3e50'}),
            html.P(truncated, style={'text-align': 'justify'})
        ])
        fundamental_analysis = analyze_fundamentals(info, stock_symbol)
        return description, fundamental_analysis
    
    return html.P("Enter a stock symbol to view details."), html.Div()

# -----------------------------
# Forecast Comparison
# -----------------------------
@app.callback(
    [Output("forecast-comparison-graph", "figure"),
     Output("model-comparison-table", "children"),
     Output("forecast-info", "children")],
    [Input("forecast-button", "n_clicks")],
    [State("input-symbol", "value"),
     State("input-start-date", "value"),
     State("input-end-date", "value"),
     State("input-forecast-days", "value")]
)
def update_forecast(n_clicks, stock_symbol, start_date, end_date, forecast_days):

    empty_fig = go.Figure()

    if not (n_clicks and stock_symbol and start_date and end_date and forecast_days):
        return empty_fig, html.Div(), "Click 'Forecast' to generate predictions"

    data = get_stock_data(stock_symbol, start_date, end_date)

    if data is None or data.empty:
        return empty_fig, html.Div(), "No data available"

    forecast_days = int(forecast_days)

    current_price = data['Close'].iloc[-1]

    stock_info = get_stock_info(stock_symbol)

    # Forecasts
    lr_fc = forecast_linear_regression(data.copy(), forecast_days)
    ta_fc = forecast_technical_analysis(data.copy(), forecast_days)
    fa_fc = forecast_fundamental_analysis(data.copy(), forecast_days, stock_info)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=data.index[-120:],
        y=data['Close'][-120:],
        mode='lines',
        name='Historical Price',
        line=dict(color='black', width=3)
    ))

    fig.add_hline(
        y=current_price,
        line_dash="dash",
        line_color="gray",
        annotation_text=f"Current: ₹{current_price:.2f}",
        annotation_position="right"
    )

    if lr_fc is not None:
        fig.add_trace(go.Scatter(
            x=lr_fc['date'], y=lr_fc['prediction'],
            mode='lines', name='Linear Regression',
            line=dict(color='blue', width=4),
        ))

    if ta_fc is not None:
        fig.add_trace(go.Scatter(
            x=ta_fc['date'], y=ta_fc['prediction'],
            mode='lines', name='Technical Analysis',
            line=dict(color='green', width=4),
        ))

    if fa_fc is not None:
        fig.add_trace(go.Scatter(
            x=fa_fc['date'], y=fa_fc['prediction'],
            mode='lines', name='Fundamental Analysis',
            line=dict(color='red', width=4),
        ))

    future_end = max(
        lr_fc['date'].max() if lr_fc is not None else data.index[-1],
        ta_fc['date'].max() if ta_fc is not None else data.index[-1],
        fa_fc['date'].max() if fa_fc is not None else data.index[-1]
    )

    fig.update_xaxes(range=[data.index[-120], future_end + timedelta(days=5)])

    fig.update_layout(
        title={'text': f"{stock_symbol.upper()} - {forecast_days} Days Price Forecast", 'x': 0.5, 'xanchor': 'center'},
        xaxis_title="Date", yaxis_title="Price (₹)",
        height=650, template="plotly_white", hovermode='x unified',
        plot_bgcolor='white', paper_bgcolor='white', font=dict(size=14),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5)
    )
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='#e5e5e5')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='#e5e5e5')

    table = create_model_comparison_table(data, lr_fc, ta_fc, fa_fc, forecast_days)

    info = html.Div([
        html.H3("Forecast generated successfully!", style={'color': 'green', 'textAlign': 'center'}),
        html.P(f"Forecast generated for next {forecast_days} business days.", style={'textAlign': 'center', 'fontSize': '16px'})
    ])

    return fig, table, info

def create_model_comparison_table(data, lr_fc, ta_fc, fa_fc, days):
    current_price = data['Close'].iloc[-1]
    models_data = []

    def get_change(pred): 
        return ((pred - current_price) / current_price) * 100
    
    def get_color(change):
        return '#2ecc71' if change > 0 else '#e74c3c' if change < 0 else '#95a5a6'

    if lr_fc is not None:
        p = lr_fc['prediction'].iloc[-1]
        change = get_change(p)
        models_data.append([' Linear Regression', f"₹{p:.2f}", 'Simple trend-based', f"{change:+.2f}%", get_color(change)])
    
    if ta_fc is not None:
        r = ta_fc['prediction'].iloc[-1]
        change = get_change(r)
        models_data.append([' Technical Analysis', f"₹{r:.2f}", 'MA, RSI, MACD based', f"{change:+.2f}%", get_color(change)])
    
    if fa_fc is not None:
        f = fa_fc['prediction'].iloc[-1]
        change = get_change(f)
        models_data.append([' Fundamental Analysis', f"₹{f:.2f}", 'Growth rate based', f"{change:+.2f}%", get_color(change)])
    
    valid_preds = [m[1] for m in models_data]
    if len(valid_preds) >= 2:
        avg_pred = sum([float(p.replace('₹', '')) for p in valid_preds]) / len(valid_preds)
        avg_change = get_change(avg_pred)
        models_data.append([' Average (All Models)', f"₹{avg_pred:.2f}", 'Combined Forecast', f"{avg_change:+.2f}%", get_color(avg_change)])

    header = html.Thead(html.Tr([
        html.Th("Model", style={'padding': '15px', 'background-color': '#3498db', 'color': 'white', 'text-align': 'left', 'font-size': '16px'}),
        html.Th(f"Predicted Price ({days}d)", style={'padding': '15px', 'background-color': '#3498db', 'color': 'white', 'text-align': 'center', 'font-size': '16px'}),
        html.Th("Method", style={'padding': '15px', 'background-color': '#3498db', 'color': 'white', 'text-align': 'center', 'font-size': '16px'}),
        html.Th("Change %", style={'padding': '15px', 'background-color': '#3498db', 'color': 'white', 'text-align': 'center', 'font-size': '16px'})
    ]))
    
    body_rows = []
    for m in models_data:
        body_rows.append(html.Tr([
            html.Td(m[0], style={'padding': '12px', 'border-bottom': '1px solid #ddd', 'font-weight': 'bold', 'font-size': '15px'}),
            html.Td(m[1], style={'padding': '12px', 'border-bottom': '1px solid #ddd', 'text-align': 'center', 'font-size': '15px', 'font-weight': 'bold'}),
            html.Td(m[2], style={'padding': '12px', 'border-bottom': '1px solid #ddd', 'text-align': 'center', 'font-size': '14px', 'color': '#7f8c8d'}),
            html.Td(m[3], style={'padding': '12px', 'border-bottom': '1px solid #ddd', 'text-align': 'center', 'font-size': '15px', 'font-weight': 'bold', 'color': m[4]})
        ]))
    
    body = html.Tbody(body_rows)
    
    insights = html.Div([
        html.H5(" Forecast Method Details:", style={'color': '#2c3e50', 'margin-top': '20px', 'margin-bottom': '10px'}),
        html.Ul([
            html.Li(" Linear Regression: Simple trend analysis based on historical price movement", style={'margin': '8px 0', 'color': '#34495e', 'font-size': '14px'}),
            html.Li(" Technical Analysis: Uses Moving Averages, RSI, and MACD indicators", style={'margin': '8px 0', 'color': '#34495e', 'font-size': '14px'}),
            html.Li(" Fundamental Analysis: Based on company growth rate and financial metrics", style={'margin': '8px 0', 'color': '#34495e', 'font-size': '14px'}),
            html.Li(f" Current Price: ₹{current_price:.2f}", style={'margin': '8px 0', 'color': '#2c3e50', 'font-size': '15px', 'font-weight': 'bold'})
        ], style={'list-style-type': 'none', 'padding-left': '0'})
    ], style={'background-color': '#ecf0f1', 'padding': '15px', 'border-radius': '8px', 'margin-top': '15px'})
    
    return html.Div([
        html.Table([header, body], style={
            'width': '100%', 'border-collapse': 'collapse', 'margin-top': '20px',
            'box-shadow': '0 2px 8px rgba(0,0,0,0.1)', 'border-radius': '8px',
            'overflow': 'hidden', 'background-color': 'white'
        }),
        insights
    ])

@app.callback(
    [Output('portfolio-output', 'children'),
     Output('portfolio-graph', 'figure')],
    [Input('portfolio-button', 'n_clicks')],
    [State('buy-price', 'value'),
     State('quantity', 'value'),
     State('input-symbol', 'value')]
)
def calculate_portfolio(n_clicks, buy_price, quantity, stock_symbol):

    empty_fig = go.Figure()

    if not n_clicks:
        return "", empty_fig

    if not buy_price or not quantity:
        return "Enter valid inputs", empty_fig

    stock = yf.Ticker(stock_symbol, session=_session)
    data = stock.history(period="1d", auto_adjust=True)

    # Strip timezone
    if data.index.tz is not None:
        data.index = data.index.tz_localize(None)

    if data.empty:
        return "Could not fetch current price.", empty_fig

    current_price = float(data['Close'].iloc[-1])
    investment = buy_price * quantity
    current_value = current_price * quantity
    profit_loss = current_value - investment
    profit_percent = (profit_loss / investment) * 100
    color = 'green' if profit_loss >= 0 else 'red'

    output = html.Div([
        html.H3(f"Current Price: ₹{current_price:.2f}"),
        html.H3(f"Investment: ₹{investment:.2f}"),
        html.H3(f"Current Value: ₹{current_value:.2f}"),
        html.H2(f"Profit/Loss: ₹{profit_loss:.2f} ({profit_percent:.2f}%)", style={'color': color})
    ])

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=['Investment', 'Current Value'],
        y=[investment, current_value],
        marker_color=['blue', color]
    ))
    fig.update_layout(title='Portfolio Comparison', template='plotly_white', height=400)

    return output, fig

if __name__ == "__main__":
    app.run(debug=True)