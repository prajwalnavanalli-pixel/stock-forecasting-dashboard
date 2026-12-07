from dash import html
import pandas as pd

def analyze_fundamentals(info, symbol):
    """Analyze fundamental metrics and provide a score"""
    
    if not info or len(info) == 0:
        return html.Div([
            html.H4("Fundamental Analysis", style={'color': '#2c3e50', 'margin-top': '30px'}),
            html.Div([
                html.P(" No fundamental data available for this stock.", 
                      style={'color': '#e74c3c', 'text-align': 'center', 'padding': '20px'})
            ], style={'background-color': '#ecf0f1', 'padding': '15px', 'border-radius': '8px'})
        ])
    
    # Extract key metrics
    metrics = {
        'PE Ratio': info.get('trailingPE', 'N/A'),
        'Forward PE': info.get('forwardPE', 'N/A'),
        'PEG Ratio': info.get('pegRatio', 'N/A'),
        'Price to Book': info.get('priceToBook', 'N/A'),
        'Debt to Equity': info.get('debtToEquity', 'N/A'),
        'ROE': info.get('returnOnEquity', 'N/A'),
        'ROA': info.get('returnOnAssets', 'N/A'),
        'Profit Margin': info.get('profitMargins', 'N/A'),
        'Operating Margin': info.get('operatingMargins', 'N/A'),
        'Revenue Growth': info.get('revenueGrowth', 'N/A'),
        'Earnings Growth': info.get('earningsGrowth', 'N/A'),
        'Current Ratio': info.get('currentRatio', 'N/A'),
        'Quick Ratio': info.get('quickRatio', 'N/A'),
        'Dividend Yield': info.get('dividendYield', 'N/A'),
        'Payout Ratio': info.get('payoutRatio', 'N/A'),
    }
    
    # Calculate investment score (0-100)
    score, breakdown = calculate_investment_score(metrics, info)
    
    # Create layout
    layout = html.Div([
        html.H4(" Fundamental Analysis", style={'color': '#2c3e50', 'margin-top': '30px'}),
        
        # Investment Score Card
        html.Div([
            html.Div([
                html.H2(f"{score}/100", style={'color': get_score_color(score), 'margin': '0'}),
                html.P("Investment Score", style={'margin': '5px 0', 'color': '#7f8c8d'}),
                html.P(get_score_label(score), style={
                    'font-weight': 'bold',
                    'color': get_score_color(score),
                    'margin': '0'
                })
            ], style={
                'text-align': 'center',
                'padding': '20px',
                'background': f'linear-gradient(135deg, {get_score_color(score)}22, {get_score_color(score)}44)',
                'border-radius': '10px',
                'border': f'3px solid {get_score_color(score)}',
                'margin-bottom': '20px'
            })
        ]),
        
        # Score Breakdown
        html.Div([
            html.H5(" Score Breakdown:", style={'color': '#34495e'}),
            html.Ul([
                html.Li(f"{category}: {points}/20 - {comment}", 
                       style={'margin': '5px 0', 'color': '#2c3e50'})
                for category, points, comment in breakdown
            ])
        ], style={'background-color': '#ecf0f1', 'padding': '15px', 'border-radius': '8px', 'margin-bottom': '20px'}),
        
        # Key Metrics Table
        html.H5(" Key Financial Metrics:", style={'color': '#34495e', 'margin-top': '20px'}),
        create_metrics_table(metrics, info),
        
        # Company Info
        html.Div([
            html.H5(" Company Information:", style={'color': '#34495e', 'margin-top': '20px'}),
            html.P([
                html.Strong("Sector: "), info.get('sector', 'N/A')
            ]),
            html.P([
                html.Strong("Industry: "), info.get('industry', 'N/A')
            ]),
            html.P([
                html.Strong("Market Cap: "), format_large_number(info.get('marketCap', 0))
            ]),
            html.P([
                html.Strong("Employees: "), f"{info.get('fullTimeEmployees', 'N/A'):,}" if info.get('fullTimeEmployees') else 'N/A'
            ]),
        ], style={'background-color': '#ecf0f1', 'padding': '15px', 'border-radius': '8px'})
    ])
    
    return layout

def calculate_investment_score(metrics, info):
    """Calculate investment score based on fundamental metrics"""
    score = 0
    breakdown = []
    
    # 1. Valuation Score (0-20)
    val_score = 0
    val_comment = []
    pe = metrics['PE Ratio']
    pb = metrics['Price to Book']
    
    if pe != 'N/A' and pe is not None:
        if pe < 15:
            val_score += 10
            val_comment.append("Good PE")
        elif pe < 25:
            val_score += 7
            val_comment.append("Fair PE")
        elif pe < 35:
            val_score += 4
            val_comment.append("High PE")
        else:
            val_comment.append("Very High PE")
    
    if pb != 'N/A' and pb is not None:
        if pb < 3:
            val_score += 10
            val_comment.append("Good P/B")
        elif pb < 5:
            val_score += 6
            val_comment.append("Fair P/B")
        else:
            val_score += 2
            val_comment.append("High P/B")
    
    breakdown.append(('Valuation', val_score, ', '.join(val_comment) if val_comment else 'Insufficient data'))
    score += val_score
    
    # 2. Profitability Score (0-20)
    prof_score = 0
    prof_comment = []
    roe = metrics['ROE']
    profit_margin = metrics['Profit Margin']
    
    if roe != 'N/A' and roe is not None:
        roe_pct = roe * 100 if roe < 1 else roe
        if roe_pct > 15:
            prof_score += 10
            prof_comment.append("Strong ROE")
        elif roe_pct > 10:
            prof_score += 7
            prof_comment.append("Good ROE")
        elif roe_pct > 5:
            prof_score += 4
            prof_comment.append("Moderate ROE")
    
    if profit_margin != 'N/A' and profit_margin is not None:
        margin_pct = profit_margin * 100 if profit_margin < 1 else profit_margin
        if margin_pct > 20:
            prof_score += 10
            prof_comment.append("Excellent margins")
        elif margin_pct > 10:
            prof_score += 7
            prof_comment.append("Good margins")
        elif margin_pct > 5:
            prof_score += 4
            prof_comment.append("Fair margins")
    
    breakdown.append(('Profitability', prof_score, ', '.join(prof_comment) if prof_comment else 'Insufficient data'))
    score += prof_score
    
    # 3. Growth Score (0-20)
    growth_score = 0
    growth_comment = []
    rev_growth = metrics['Revenue Growth']
    earn_growth = metrics['Earnings Growth']
    
    if rev_growth != 'N/A' and rev_growth is not None:
        rev_pct = rev_growth * 100 if rev_growth < 1 else rev_growth
        if rev_pct > 15:
            growth_score += 10
            growth_comment.append("Strong revenue growth")
        elif rev_pct > 8:
            growth_score += 7
            growth_comment.append("Moderate revenue growth")
        elif rev_pct > 3:
            growth_score += 4
            growth_comment.append("Slow revenue growth")

    if earn_growth != 'N/A' and earn_growth is not None:
        earn_pct = earn_growth * 100 if earn_growth < 1 else earn_growth
        if earn_pct > 15:
            growth_score += 10
            growth_comment.append("Strong earnings growth")
        elif earn_pct > 8:
            growth_score += 7
            growth_comment.append("Moderate earnings growth")
        elif earn_pct > 3:
            growth_score += 4
            growth_comment.append("Slow earnings growth")

    breakdown.append(('Growth', growth_score, ', '.join(growth_comment) if growth_comment else 'Insufficient data'))
    score += growth_score

    # 4. Liquidity (0-20)
    liq_score = 0
    liq_comment = []
    current_ratio = metrics['Current Ratio']
    quick_ratio = metrics['Quick Ratio']

    if current_ratio != 'N/A' and current_ratio is not None:
        if current_ratio > 2:
            liq_score += 10
            liq_comment.append("Excellent liquidity")
        elif current_ratio > 1.5:
            liq_score += 7
            liq_comment.append("Good liquidity")
        elif current_ratio > 1:
            liq_score += 4
            liq_comment.append("Fair liquidity")

    if quick_ratio != 'N/A' and quick_ratio is not None:
        if quick_ratio > 1.5:
            liq_score += 10
            liq_comment.append("Strong quick ratio")
        elif quick_ratio > 1:
            liq_score += 7
            liq_comment.append("Good quick ratio")

    breakdown.append(('Liquidity', liq_score, ', '.join(liq_comment) if liq_comment else 'Insufficient data'))
    score += liq_score

    # 5. Dividend (0-20)
    div_score = 0
    div_comment = []
    dividend_yield = metrics['Dividend Yield']
    payout_ratio = metrics['Payout Ratio']

    if dividend_yield != 'N/A' and dividend_yield is not None:
        if dividend_yield > 0.03:
            div_score += 10
            div_comment.append("Good dividend yield")
        elif dividend_yield > 0.01:
            div_score += 7
            div_comment.append("Fair dividend yield")

    if payout_ratio != 'N/A' and payout_ratio is not None:
        if payout_ratio < 0.6:
            div_score += 10
            div_comment.append("Healthy payout ratio")
        elif payout_ratio < 0.8:
            div_score += 7
            div_comment.append("Moderate payout ratio")

    breakdown.append(('Dividend', div_score, ', '.join(div_comment) if div_comment else 'Insufficient data'))
    score += div_score

    return score, breakdown

def get_score_color(score):
    """Return color based on score"""
    if score >= 80:
        return '#27ae60'  # Green
    elif score >= 60:
        return '#f39c12'  # Orange
    elif score >= 40:
        return '#e67e22'  # Dark Orange
    else:
        return '#e74c3c'  # Red

def get_score_label(score):
    """Return label based on score"""
    if score >= 80:
        return "Excellent Investment"
    elif score >= 60:
        return "Good Investment"
    elif score >= 40:
        return "Moderate Investment"
    else:
        return "High Risk"

def create_metrics_table(metrics, info):
    """Create a formatted table for financial metrics"""
    
    def format_value(value):
        if value == 'N/A' or value is None:
            return 'N/A'
        if isinstance(value, float):
            if abs(value) < 1:
                return f"{value*100:.2f}%"
            else:
                return f"{value:.2f}"
        return str(value)
    
    rows = []
    for metric, value in metrics.items():
        rows.append(
            html.Tr([
                html.Td(metric, style={
                    'padding': '10px',
                    'border-bottom': '1px solid #ddd',
                    'font-weight': 'bold',
                    'color': '#2c3e50'
                }),
                html.Td(format_value(value), style={
                    'padding': '10px',
                    'border-bottom': '1px solid #ddd',
                    'text-align': 'right',
                    'color': '#34495e'
                })
            ])
        )
    
    table = html.Table([
        html.Thead(
            html.Tr([
                html.Th("Metric", style={
                    'padding': '12px',
                    'background-color': '#3498db',
                    'color': 'white',
                    'text-align': 'left'
                }),
                html.Th("Value", style={
                    'padding': '12px',
                    'background-color': '#3498db',
                    'color': 'white',
                    'text-align': 'right'
                })
            ])
        ),
        html.Tbody(rows)
    ], style={
        'width': '100%',
        'border-collapse': 'collapse',
        'margin-top': '10px',
        'box-shadow': '0 2px 4px rgba(0,0,0,0.1)',
        'background-color': 'white'
    })
    
    return table

def format_large_number(num):
    """Format large numbers in readable format"""
    if num == 0 or num == 'N/A':
        return 'N/A'
    
    try:
        num = float(num)
        if num >= 1e12:
            return f"₹{num/1e12:.2f}T"
        elif num >= 1e9:
            return f"₹{num/1e9:.2f}B"
        elif num >= 1e7:
            return f"₹{num/1e7:.2f}Cr"
        elif num >= 1e5:
            return f"₹{num/1e5:.2f}L"
        else:
            return f"₹{num:,.0f}"
    except:
        return 'N/A'