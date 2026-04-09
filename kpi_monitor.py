import os
import json
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Import your own functions
from analysis import connect_db

def load_config():
    """Load threshold configuration from config.json."""
    with open('config.json', 'r') as f:
        return json.load(f)

def extract_data_for_monitor(engine):
    """
    Extract data specifically for the monitor. 
    Fixed unit_price reference to table 'p' (products).
    """
    query = """
    SELECT 
        o.order_id, o.order_date, o.status,
        oi.quantity, p.unit_price,  -- تم التعديل هنا من oi إلى p
        c.city, c.customer_id,
        p.category
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN products p ON oi.product_id = p.product_id
    WHERE o.status != 'cancelled' AND oi.quantity <= 100
    """
    df = pd.read_sql(query, engine)
    df['revenue'] = df['quantity'] * df['unit_price']
    df['order_date'] = pd.to_datetime(df['order_date'])
    return df

def compute_monitor_kpis(df):
    """Compute the 5 KPIs for monitoring."""
    # 1. Monthly Revenue Growth (MoM)
    monthly_rev = df.groupby(df['order_date'].dt.to_period('M'))['revenue'].sum().sort_index()
    if len(monthly_rev) >= 2:
        mom_growth = ((monthly_rev.iloc[-1] - monthly_rev.iloc[-2]) / monthly_rev.iloc[-2]) * 100
    else:
        mom_growth = 0

    # 2. Average Order Value (AOV)
    aov = df.groupby('order_id')['revenue'].sum().mean()

    # 3. Amman Market Share
    total_rev = df['revenue'].sum()
    amman_rev = df[df['city'] == 'Amman']['revenue'].sum()
    amman_share = (amman_rev / total_rev) * 100 if total_rev > 0 else 0

    # 4. Peak Day (By Order Count)
    df['day_name'] = df['order_date'].dt.day_name()
    peak_day = df.groupby('day_name')['order_id'].nunique().idxmax()

    # 5. Retention (Simple: Repeat Customers %)
    repeat_cust = df.groupby('customer_id')['order_id'].nunique()
    retention = (len(repeat_cust[repeat_cust > 1]) / len(repeat_cust)) * 100 if len(repeat_cust) > 0 else 0

    return {
        'mom_growth': mom_growth,
        'aov': aov,
        'amman_share': amman_share,
        'peak_day': peak_day,
        'retention': retention,
        'weekly_data': df.groupby('day_name')['order_id'].nunique()
    }

def get_status_color(value, threshold):
    """Determine color based on performance vs threshold."""
    if value >= threshold: return 'green'
    if value >= threshold * 0.8: return 'orange'
    return 'red'

def create_dashboard(kpis, config):
    """Build the Plotly Gauge Dashboard."""
    fig = make_subplots(
        rows=2, cols=3,
        specs=[[{"type": "indicator"}, {"type": "indicator"}, {"type": "indicator"}],
               [{"type": "indicator"}, {"type": "indicator"}, {"type": "bar"}]],
        subplot_titles=("MoM Growth", "Avg Order Value", "Amman Share", "Peak Day Status", "Retention Rate", "Orders by Day")
    )

    # Add Gauges
    thresh = config['thresholds']
    
    # MoM Growth Gauge
    fig.add_trace(go.Indicator(
        mode="gauge+number", value=kpis['mom_growth'],
        title={'text': "MoM %"},
        gauge={'bar': {'color': get_status_color(kpis['mom_growth'], thresh['mom_growth'])}},
        domain={'row': 0, 'column': 0}
    ), row=1, col=1)

    # AOV Gauge
    fig.add_trace(go.Indicator(
        mode="gauge+number", value=kpis['aov'],
        title={'text': "AOV (JOD)"},
        gauge={'bar': {'color': get_status_color(kpis['aov'], thresh['aov'])}},
        domain={'row': 0, 'column': 1}
    ), row=1, col=2)

    # Amman Share Gauge
    fig.add_trace(go.Indicator(
        mode="gauge+number", value=kpis['amman_share'],
        title={'text': "Share %"},
        gauge={'bar': {'color': get_status_color(kpis['amman_share'], thresh['amman_share'])}},
        domain={'row': 0, 'column': 2}
    ), row=1, col=3)

    # Peak Day Indicator
    fig.add_trace(go.Indicator(
        mode="number", value=kpis['weekly_data'].max(),
        title={'text': f"Orders on {kpis['peak_day']}"},
        domain={'row': 1, 'column': 0}
    ), row=2, col=1)

    # Retention Gauge
    fig.add_trace(go.Indicator(
        mode="gauge+number", value=kpis['retention'],
        title={'text': "Retention %"},
        gauge={'bar': {'color': get_status_color(kpis['retention'], thresh['retention'])}},
        domain={'row': 1, 'column': 1}
    ), row=2, col=2)

    # Weekly Bar Chart
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    weekly_ordered = kpis['weekly_data'].reindex(days).fillna(0)
    fig.add_trace(go.Bar(x=weekly_ordered.index, y=weekly_ordered.values, marker_color='teal'), row=2, col=3)

    fig.update_layout(title_text="Amman Market: Live KPI Monitor", height=800, showlegend=False)
    return fig

def main():
    os.makedirs("output", exist_ok=True)
    engine = connect_db()
    config = load_config()
    
    df = extract_data_for_monitor(engine)
    kpis = compute_monitor_kpis(df)
    
    print("\n--- MONITORING STATUS ---")
    for key, val in kpis.items():
        if key != 'weekly_data':
            print(f"{key.upper()}: {val}")
            
    fig = create_dashboard(kpis, config)
    fig.write_html("output/kpi_monitor_dashboard.html")
    print("\nDashboard generated: output/kpi_monitor_dashboard.html")

if __name__ == "__main__":
    main()