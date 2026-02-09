# Time Series Dashboard

A web-based interactive dashboard for visualizing time series data from Excel files.

## Features

- **Excel File Upload**: Drag and drop or select Excel files (.xlsx, .xls)
- **Multi-Column Support**: Automatically detects date columns and all numeric columns
- **Column Selection**: Choose which columns to visualize (supports multiple simultaneous columns)
- **Interactive Line Chart**: Zoom, pan, and explore your time series data with multiple series
- **Bar Chart View**: Alternative visualization with grouped bars for multiple series
- **Date Range Filtering**: Select specific time periods using date pickers
- **Quick Range Selectors**: 1 week, 1 month, 3 months, 1 year, or all data
- **Statistics Summary**: View key statistics for each selected column
- **Data Export**: Download filtered data as CSV
- **Responsive Design**: Works on desktop and mobile devices

## Installation

1. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Linux/Mac
# or
venv\Scripts\activate  # On Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the dashboard:
```bash
./run_dashboard.sh
```

Or manually:
```bash
source venv/bin/activate
python app.py
```

2. Open your browser and navigate to:
```
http://localhost:8050
```

3. Upload your Excel file (e.g., filter_ar2.xlsx):
   - The file should have at least one datetime column and one numeric column
   - Date columns are auto-detected (looks for datetime types or "date"/"time" in column names)
   - All numeric columns (like Sentiment, Sentiment_Source, Sentiment_Persona1, etc.) are available for visualization
   - Select which columns you want to display using the dropdown

4. Interact with your data:
   - Select columns from the dropdown to visualize multiple metrics simultaneously
   - Use the date range picker to filter specific time periods
   - Click and drag on charts to zoom into regions
   - Use the range selector buttons for quick time period selections
   - Download filtered data as CSV for further analysis

## Excel File Format

Your Excel file can have multiple columns. Example:

| seendate   | Sentiment | Sentiment_Source | Sentiment_Persona1 | ... |
|------------|-----------|------------------|-------------------|-----|
| 2024-01-01 | 1         | 2                | positive          | ... |
| 2024-01-02 | -1        | 1                | negative          | ... |
| 2024-01-03 | 0         | 0                | neutral           | ... |
| ...        | ...       | ...              | ...               | ... |

The dashboard will automatically:
- Detect date/datetime columns (looks for datetime types or columns with "date"/"time" in the name)
- Identify all numeric columns as potential value columns for visualization
- Exclude index-like columns (Unnamed, ID columns)
- Convert dates to proper datetime format
- Sort by date
- Allow you to select which numeric columns to visualize

## Interactivity

- **Zoom**: Click and drag on the chart to zoom into a specific region
- **Pan**: Double-click to reset zoom, or use the zoom controls
- **Date Filter**: Use the date picker to select a specific date range
- **Range Selectors**: Click preset buttons (1w, 1m, 3m, 1y, All) for quick filtering
- **Export**: Click "Download Filtered Data" to export the current view as CSV
- **Reset**: Click "Reset Zoom" to return to the full date range

## Technologies Used

- **Dash**: Python framework for building web applications
- **Plotly**: Interactive charting library
- **Pandas**: Data manipulation and analysis
- **Bootstrap**: UI components and styling

## Customization

You can customize the dashboard by modifying `app.py`:
- Change colors and themes
- Add more chart types
- Modify date formats
- Add additional statistics or analysis
- Support multiple value columns

## Troubleshooting

**Port already in use**: Change the port in `app.py`:
```python
app.run_server(debug=True, host='0.0.0.0', port=8051)  # Change to any available port
```

**Excel file not loading**: Ensure your file has:
- At least 2 columns
- Dates in the first column (any common date format)
- Numeric values in the second column
- No empty rows at the top

**Module not found errors**: Make sure you've activated your virtual environment and installed all requirements.
