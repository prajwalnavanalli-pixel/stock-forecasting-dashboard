from dash import dcc, html

def get_layout():
    return html.Div(
        style={
            "font-family": "Arial, sans-serif",
            "margin": "10px auto",
            "max-width": "900px",
            "text-align": "center",
            "background-color": "#f0f8ff",
            "padding": "25px",
            "border-radius": "10px",
            "box-shadow": "0 4px 8px rgba(0, 0, 0, 0.1)",
        },
        children=[
            # --- HEADER ---
            html.H1(
                " Visualization and Forecasting of Indian Stocks",
                style={"color": "#4CAF50", "margin-bottom": "20px"}
            ),

            # --- INPUT SECTION ---
            html.Div(
                style={"margin-bottom": "20px"},
                children=[
                    html.Div(
                        style={"display": "flex", "justify-content": "center", "flex-wrap": "wrap"},
                        children=[
                            # Stock symbol
                            html.Div(
                                style={"margin": "10px"},
                                children=[
                                    html.Label("Stock Symbol"),
                                    dcc.Input(
                                        id="input-symbol",
                                        type="text",
                                        placeholder="e.g., TCS.NS / RELIANCE.NS",
                                        style={
                                            "padding": "10px",
                                            "font-size": "16px",
                                            "width": "220px",
                                            "border": "2px solid #4CAF50",
                                            "border-radius": "5px",
                                        },
                                    ),
                                ],
                            ),
                            # Start date
                            html.Div(
                                style={"margin": "10px"},
                                children=[
                                    html.Label("Start Date"),
                                    dcc.Input(
                                        id="input-start-date",
                                        type="text",
                                        placeholder="YYYY-MM-DD",
                                        style={
                                            "padding": "10px",
                                            "font-size": "16px",
                                            "width": "200px",
                                            "border": "2px solid #4CAF50",
                                            "border-radius": "5px",
                                        },
                                    ),
                                ],
                            ),
                            # End date
                            html.Div(
                                style={"margin": "10px"},
                                children=[
                                    html.Label("End Date"),
                                    dcc.Input(
                                        id="input-end-date",
                                        type="text",
                                        placeholder="YYYY-MM-DD",
                                        style={
                                            "padding": "10px",
                                            "font-size": "16px",
                                            "width": "200px",
                                            "border": "2px solid #4CAF50",
                                            "border-radius": "5px",
                                        },
                                    ),
                                ],
                            ),
                        ],
                    ),

                    # --- Indicator Selection ---
                    html.Div(
                        style={"margin-top": "10px"},
                        children=[
                            html.Label("Indicators"),
                            dcc.Dropdown(
                                id="input-indicators",
                                options=[
                                    {"label": "Open", "value": "Open"},
                                    {"label": "High", "value": "High"},
                                    {"label": "Low", "value": "Low"},
                                    {"label": "Close", "value": "Close"},
                                    {"label": "Volume", "value": "Volume"},
                                ],
                                value=["Close"],
                                multi=True,
                                style={
                                    "font-size": "16px",
                                    "width": "400px",
                                    "margin": "auto",
                                    "border": "2px solid #4CAF50",
                                    "border-radius": "5px",
                                },
                            ),
                        ],
                    ),

                    html.Button(
                        "Submit",
                        id="submit-button",
                        n_clicks=0,
                        style={
                            "margin-top": "15px",
                            "padding": "10px 20px",
                            "font-size": "16px",
                            "background-color": "#4CAF50",
                            "color": "white",
                            "border": "none",
                            "border-radius": "5px",
                            "cursor": "pointer",
                        },
                    ),
                ],
            ),

            # --- STOCK DETAILS SECTION ---
            html.Div(
                id="stock-description",
                style={"margin-top": "20px", "font-size": "16px", "color": "#333"},
            ),

            # --- MAIN STOCK GRAPH ---
            dcc.Graph(id="output-graph"),
            html.Div(id="output-info"),

            html.Hr(),

            # --- FUNDAMENTAL ANALYSIS SECTION ---
            html.Div(
                [
                    html.H3(" Fundamental Analysis", style={"color": "#2c3e50", "margin-top": "20px"}),
                    html.Div(id="fundamental-analysis"),
                ],
                style={"margin": "30px 0"},
            ),

            html.Hr(),

            # --- TECHNICAL INDICATORS SECTION ---
            html.Div(
                [
                    html.H3(" Technical Indicators", style={"color": "#2c3e50", "margin-top": "20px"}),
                    dcc.Graph(id="technical-indicators-graph"),
                ],
                style={"margin": "30px 0"},
            ),

            html.Hr(),

            # --- FORECAST INPUT SECTION ---
            html.Div(
                style={"margin-top": "20px"},
                children=[
                    html.Label("Forecast Range (Days)"),
                    dcc.Input(
                        id="input-forecast-days",
                        type="number",
                        placeholder="Enter number of forecast days",
                        style={
                            "padding": "10px",
                            "font-size": "16px",
                            "width": "220px",
                            "border": "2px solid #2196F3",
                            "border-radius": "5px",
                        },
                    ),
                ],
            ),

            html.Button(
                "Generate Forecast",
                id="forecast-button",
                n_clicks=0,
                style={
                    "margin-top": "10px",
                    "padding": "10px 20px",
                    "font-size": "16px",
                    "background-color": "#2196F3",
                    "color": "white",
                    "border": "none",
                    "border-radius": "5px",
                    "cursor": "pointer",
                },
            ),

            # --- FORECAST OUTPUT SECTION ---
            html.Div(
                [
                    html.H3(" Forecast Comparison", style={"color": "#2c3e50", "margin-top": "30px"}),
                    dcc.Graph(id="forecast-comparison-graph"),
                    html.Div(id="model-comparison-table"),
                    html.Div(id="forecast-info"),
                ],
                style={"margin": "30px 0"},
            ),

            # --- DISCLAIMER & FOOTER ---
            html.Footer(
                style={
                    "background-color": "#f9f9f9",
                    "padding": "15px",
                    "color": "#333",
                    "border-top": "1px solid #ccc",
                    "margin-top": "30px",
                    "border-radius": "5px",
                },
                children=[
                    html.P(
                        " Disclaimer: The data, analysis, and forecasts in this dashboard are for educational and research purposes only.",
                        style={"margin": "5px 0"},
                    ),
                    html.P(
                        "They do not constitute investment advice. Please consult a financial advisor before making investment decisions.",
                        style={"margin": "5px 0"},
                    ),
                    html.Hr(),
                    html.P("Developed by Team  — shreya , shweta, shweta m, soumya"),
                ],
            ),
        ],
    ) 
# -----------------------------
# Portfolio Profit & Loss Tracker
# -----------------------------

html.H2(
    "Portfolio Profit & Loss Tracker",
    style={
        'textAlign': 'center',
        'marginTop': '50px',
        'color': '#2c3e50'
    }
),

html.Div([

    dcc.Input(
        id='buy-price',
        type='number',
        placeholder='Buy Price',
        style={
            'margin': '10px',
            'padding': '10px',
            'width': '200px'
        }
    ),

    dcc.Input(
        id='quantity',
        type='number',
        placeholder='Quantity',
        style={
            'margin': '10px',
            'padding': '10px',
            'width': '200px'
        }
    ),

    html.Button(
        'Calculate Portfolio',
        id='portfolio-button',
        n_clicks=0,
        style={
            'backgroundColor': '#9b59b6',
            'color': 'white',
            'padding': '10px 20px',
            'border': 'none',
            'borderRadius': '5px',
            'margin': '10px'
        }
    )

], style={'textAlign': 'center'}),

html.Div(
    id='portfolio-output',
    style={
        'textAlign': 'center',
        'marginTop': '20px',
        'fontWeight': 'bold'
    }
),

dcc.Graph(id='portfolio-graph'),
