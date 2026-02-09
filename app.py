import dash
from dash import dcc, html, Input, Output, State, callback
import dash_bootstrap_components as dbc
import plotly.graph_objs as go
import pandas as pd
import base64
import io
from datetime import datetime

# Initialize the Dash app with Bootstrap theme
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Time Series Dashboard"

# Store for uploaded data
app.layout = dbc.Container([
    # Header section with FGV style and logo
    dbc.Row([
        dbc.Col([
            html.Div([
                html.Div([
                    html.Img(src='/assets/fgv-logo.png',
                            style={'height': '60px', 'marginBottom': '1rem'},
                            className='fgv-logo'),
                ], style={'textAlign': 'left', 'marginTop': '1rem'}),
                html.H1("Time Series Dashboard", className="text-center mb-2"),
                html.P("FGV DINT - Data Intelligence and Analytics",
                       className="text-center text-muted mb-4",
                       style={'fontSize': '1.1rem'})
            ]),
            html.Hr()
        ])
    ]),

    # File upload section
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("Upload Excel File", className="card-title"),
                    dcc.Upload(
                        id='upload-data',
                        children=html.Div([
                            'Drag and Drop or ',
                            html.A('Select Excel File')
                        ]),
                        style={
                            'width': '100%',
                            'height': '60px',
                            'lineHeight': '60px',
                            'borderWidth': '1px',
                            'borderStyle': 'dashed',
                            'borderRadius': '5px',
                            'textAlign': 'center',
                            'margin': '10px'
                        },
                        multiple=False
                    ),
                    html.Div(id='upload-status', className="mt-2")
                ])
            ], className="mb-4")
        ])
    ]),

    # Data info and controls
    dbc.Row([
        dbc.Col([
            html.Div(id='data-info', className="mb-3")
        ])
    ]),

    # Date range selector and column selector
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Date Range Filter"),
                    dcc.DatePickerRange(
                        id='date-picker-range',
                        display_format='YYYY-MM-DD',
                        className="mb-2"
                    ),
                    dbc.Button("Reset Zoom", id="reset-zoom-btn", color="secondary", size="sm", className="mt-2")
                ])
            ], className="mb-4")
        ], width=6),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Select Columns to Display"),
                    dcc.Dropdown(
                        id='column-selector',
                        multi=True,
                        placeholder="Select columns to visualize"
                    )
                ])
            ], className="mb-4")
        ], width=6)
    ]),

    # Main chart (Line chart)
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Time Series Line Chart"),
                    dcc.Graph(id='line-chart', config={'displayModeBar': True})
                ])
            ], className="mb-4")
        ])
    ]),

    # Additional charts row
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Bar Chart View"),
                    dcc.Graph(id='bar-chart')
                ])
            ], className="mb-4")
        ], width=6),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Statistics Summary"),
                    html.Div(id='stats-summary')
                ])
            ], className="mb-4")
        ], width=6)
    ]),

    # Export section
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("Export Data"),
                    dbc.Button("Download Filtered Data (CSV)", id="download-btn", color="primary", className="me-2"),
                    dcc.Download(id="download-dataframe-csv")
                ])
            ], className="mb-4")
        ])
    ]),

    # Hidden div to store the uploaded data
    dcc.Store(id='stored-data'),
    dcc.Store(id='filtered-data')

], fluid=True)


def parse_excel(contents, filename):
    """Parse uploaded Excel file"""
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)

    try:
        # Read Excel file
        df = pd.read_excel(io.BytesIO(decoded))

        # Auto-detect date column (look for datetime types or date-like column names)
        date_col = None
        for col in df.columns:
            if pd.api.types.is_datetime64_any_dtype(df[col]):
                date_col = col
                break
            elif 'date' in col.lower() or 'time' in col.lower():
                try:
                    df[col] = pd.to_datetime(df[col])
                    date_col = col
                    break
                except:
                    pass

        if date_col is None:
            return None, None, None, "Could not find a date/datetime column in the Excel file"

        # Get all numeric columns as potential value columns
        numeric_cols = df.select_dtypes(include=['int64', 'float64', 'int32', 'float32']).columns.tolist()

        # Remove index-like columns (unnamed, id, etc.)
        value_cols = [col for col in numeric_cols if 'unnamed' not in col.lower() and col != date_col]

        if len(value_cols) == 0:
            return None, None, None, "No numeric columns found for visualization"

        # Sort by date
        df = df.sort_values(date_col)

        return df, date_col, value_cols, None

    except Exception as e:
        return None, None, None, f"Error processing file: {str(e)}"


@callback(
    Output('stored-data', 'data'),
    Output('upload-status', 'children'),
    Output('data-info', 'children'),
    Output('date-picker-range', 'start_date'),
    Output('date-picker-range', 'end_date'),
    Output('date-picker-range', 'min_date_allowed'),
    Output('date-picker-range', 'max_date_allowed'),
    Output('column-selector', 'options'),
    Output('column-selector', 'value'),
    Input('upload-data', 'contents'),
    State('upload-data', 'filename')
)
def upload_file(contents, filename):
    if contents is None:
        return None, "", "", None, None, None, None, [], []

    df, date_col, value_cols, error = parse_excel(contents, filename)

    if error:
        return None, dbc.Alert(error, color="danger"), "", None, None, None, None, [], []

    # Store data as JSON with metadata
    data_store = {
        'df': df.to_json(date_format='iso', orient='split'),
        'date_col': date_col,
        'value_cols': value_cols
    }

    min_date = df[date_col].min()
    max_date = df[date_col].max()

    status = dbc.Alert(f"Successfully loaded {filename} with {len(df)} records", color="success")

    info = dbc.Alert([
        html.Strong("Data Info: "),
        f"Date Column: {date_col}, Value Columns: {', '.join(value_cols)}, Records: {len(df)}, "
        f"Date Range: {min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}"
    ], color="info")

    # Prepare dropdown options
    column_options = [{'label': col, 'value': col} for col in value_cols]

    # Default to first column or all columns if there are few
    default_selection = value_cols[:min(3, len(value_cols))]

    return data_store, status, info, min_date, max_date, min_date, max_date, column_options, default_selection


@callback(
    Output('filtered-data', 'data'),
    Input('stored-data', 'data'),
    Input('date-picker-range', 'start_date'),
    Input('date-picker-range', 'end_date'),
    Input('column-selector', 'value')
)
def filter_data(stored_data, start_date, end_date, selected_columns):
    if not stored_data:
        return None

    df = pd.read_json(io.StringIO(stored_data['df']), orient='split')
    date_col = stored_data['date_col']

    if start_date and end_date:
        mask = (df[date_col] >= start_date) & (df[date_col] <= end_date)
        df = df[mask]

    # Use selected columns or default to all value columns
    value_cols = selected_columns if selected_columns else stored_data['value_cols']

    return {
        'df': df.to_json(date_format='iso', orient='split'),
        'date_col': stored_data['date_col'],
        'value_cols': value_cols
    }


@callback(
    Output('line-chart', 'figure'),
    Input('filtered-data', 'data')
)
def update_line_chart(filtered_data):
    if not filtered_data:
        return go.Figure().add_annotation(
            text="Upload an Excel file to get started",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=20)
        )

    df = pd.read_json(io.StringIO(filtered_data['df']), orient='split')
    date_col = filtered_data['date_col']
    value_cols = filtered_data['value_cols']

    fig = go.Figure()

    # Define a color palette for multiple series (FGV color scheme)
    colors = ['#058ed0', '#047ab8', '#0a5f8a', '#2c3e50', '#34495e', '#7f8c8d', '#95a5a6', '#bdc3c7']

    # Add a trace for each selected value column
    for i, value_col in enumerate(value_cols):
        fig.add_trace(go.Scatter(
            x=df[date_col],
            y=df[value_col],
            mode='lines+markers',
            name=value_col,
            line=dict(color=colors[i % len(colors)], width=2),
            marker=dict(size=4)
        ))

    fig.update_layout(
        xaxis_title=date_col,
        yaxis_title='Value',
        hovermode='x unified',
        template='plotly_white',
        height=500,
        margin=dict(l=50, r=50, t=30, b=50),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    fig.update_xaxes(
        rangeslider_visible=True,
        rangeselector=dict(
            buttons=list([
                dict(count=7, label="1w", step="day", stepmode="backward"),
                dict(count=1, label="1m", step="month", stepmode="backward"),
                dict(count=3, label="3m", step="month", stepmode="backward"),
                dict(count=1, label="1y", step="year", stepmode="backward"),
                dict(step="all", label="All")
            ])
        )
    )

    return fig


@callback(
    Output('bar-chart', 'figure'),
    Input('filtered-data', 'data')
)
def update_bar_chart(filtered_data):
    if not filtered_data:
        return go.Figure()

    df = pd.read_json(io.StringIO(filtered_data['df']), orient='split')
    date_col = filtered_data['date_col']
    value_cols = filtered_data['value_cols']

    fig = go.Figure()

    # Define a color palette for multiple series (FGV color scheme)
    colors = ['#058ed0', '#047ab8', '#0a5f8a', '#2c3e50', '#34495e', '#7f8c8d', '#95a5a6', '#bdc3c7']

    # Add a trace for each selected value column
    for i, value_col in enumerate(value_cols):
        fig.add_trace(go.Bar(
            x=df[date_col],
            y=df[value_col],
            name=value_col,
            marker_color=colors[i % len(colors)]
        ))

    fig.update_layout(
        xaxis_title=date_col,
        yaxis_title='Value',
        template='plotly_white',
        height=400,
        margin=dict(l=50, r=50, t=30, b=50),
        barmode='group',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    return fig


@callback(
    Output('stats-summary', 'children'),
    Input('filtered-data', 'data')
)
def update_stats(filtered_data):
    if not filtered_data:
        return html.P("No data loaded")

    df = pd.read_json(io.StringIO(filtered_data['df']), orient='split')
    value_cols = filtered_data['value_cols']

    # Create stats table for selected columns
    stats_tables = []
    for value_col in value_cols:
        stats = df[value_col].describe()
        stats_tables.append(
            html.Div([
                html.H6(value_col, className="mt-2 mb-2"),
                dbc.Table([
                    html.Tbody([
                        html.Tr([html.Td(html.Strong("Count")), html.Td(f"{stats['count']:.0f}")]),
                        html.Tr([html.Td(html.Strong("Mean")), html.Td(f"{stats['mean']:.2f}")]),
                        html.Tr([html.Td(html.Strong("Std Dev")), html.Td(f"{stats['std']:.2f}")]),
                        html.Tr([html.Td(html.Strong("Min")), html.Td(f"{stats['min']:.2f}")]),
                        html.Tr([html.Td(html.Strong("Max")), html.Td(f"{stats['max']:.2f}")]),
                    ])
                ], bordered=True, hover=True, size='sm', className="mb-2")
            ])
        )

    return html.Div(stats_tables)


@callback(
    Output('download-dataframe-csv', 'data'),
    Input('download-btn', 'n_clicks'),
    State('filtered-data', 'data'),
    prevent_initial_call=True
)
def download_data(n_clicks, filtered_data):
    if not filtered_data:
        return None

    df = pd.read_json(io.StringIO(filtered_data['df']), orient='split')
    return dcc.send_data_frame(df.to_csv, "filtered_timeseries.csv", index=False)


@callback(
    Output('date-picker-range', 'start_date', allow_duplicate=True),
    Output('date-picker-range', 'end_date', allow_duplicate=True),
    Input('reset-zoom-btn', 'n_clicks'),
    State('stored-data', 'data'),
    prevent_initial_call=True
)
def reset_zoom(n_clicks, stored_data):
    if not stored_data:
        return None, None

    df = pd.read_json(io.StringIO(stored_data['df']), orient='split')
    date_col = stored_data['date_col']

    return df[date_col].min(), df[date_col].max()


if __name__ == '__main__':
    app.run_server(debug=True, host='0.0.0.0', port=8050)
