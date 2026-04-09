import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sqlalchemy import create_engine

def connect_db():
    """Connect to the PostgreSQL database using SQLAlchemy and return the engine."""
    DB_URL="postgresql+psycopg://postgres:postgres@localhost:5432/amman_market"
    engine = create_engine(DB_URL)
    return engine

def extract(engine):
    """Extract data from the database and load it into pandas DataFrames."""
    tables = ["customers", "products", "orders", "order_items"]
    data_dict = {}
    for i in tables:
        data_dict[i] = pd.read_sql(f"select * from {i}", engine)
    return data_dict

def Filter_data(data_dict):
    """Filter the extracted data to remove cancelled orders and unrealistic quantities."""
    data_dict["orders"] = data_dict["orders"][data_dict["orders"]["status"].str.lower() != "cancelled"] 
    data_dict["order_items"] = data_dict["order_items"][data_dict["order_items"]["quantity"] <= 100]
    return data_dict

def transform(data_dict):
    """
    Transform the extracted data by merging it into a single DataFrame.
    """
    df = pd.merge(data_dict['order_items'], data_dict['products'], on='product_id')
    df = pd.merge(df, data_dict['orders'], on='order_id')
    df = pd.merge(df, data_dict['customers'], on='customer_id')
    data_dict['merged_data'] = df
    return data_dict

def compute_kpis(data_dict):
    """Compute key performance indicators (KPIs) such as total revenue, monthly revenue, daily orders, city-wise revenue, and top products."""
    df = data_dict['merged_data']
    df['order_date'] = pd.to_datetime(df['order_date'])
    df['line_total'] = df['quantity'] * df['unit_price']
    

    results = {}
    results['total_revenue'] = df['line_total'].sum()
    results['monthly_revenue'] = df.groupby(df['order_date'].dt.to_period('M'))['line_total'].sum()
    results['daily_orders'] = df.groupby(df['order_date'].dt.date)['order_id'].nunique()
    results['city_revenue'] = df.groupby('city')['line_total'].sum()
    results['top_products'] = df.groupby('product_name')['quantity'].sum().nlargest(5)
    print("KPIs Computed:")
    
    data_dict['merged_data'] = df
    return results, data_dict

def run_statistical_tests(data_dict):
    """Run statistical tests such as t-tests for revenue differences between cities and chi-square tests for category distribution across cities."""
    df = data_dict['merged_data']
    stat_results = {}

    amman_rev = df[df['city'] == 'Amman']['line_total']
    irbid_rev = df[df['city'] == 'Irbid']['line_total']
    t_stat, p_val_t = stats.ttest_ind(amman_rev, irbid_rev, nan_policy='omit')
    print(f"Amman Revenue: mean={amman_rev.mean():.2f}, std={amman_rev.std():.2f}, n={len(amman_rev)}")
    print(f"Irbid Revenue: mean={irbid_rev.mean():.2f}, std={irbid_rev.std():.2f}, n={len(irbid_rev)}")
    print(f"T-Test: t_stat={t_stat:.4f}, p_val={p_val_t:.4f}")
    print("T-Test Interpretation:", "Reject H0" if p_val_t < 0.05 else "Fail to reject H0")


    pooled_std = np.sqrt((amman_rev.std()**2 + irbid_rev.std()**2) / 2)
    cohen_d = (amman_rev.mean() - irbid_rev.mean()) / pooled_std
    print(f"Cohen's d: {cohen_d:.4f}")
    
    stat_results['t_test'] = {
        'stat': round(t_stat, 4),
        'p_value': round(p_val_t, 4),
        'interpretation': "Reject H0" if p_val_t < 0.05 else "Fail to reject H0"
    }

    contingency_table = pd.crosstab(df['city'], df['category'])
    chi2_stat, p_val_chi, dof, expected = stats.chi2_contingency(contingency_table)
    
    n = contingency_table.sum().sum() 
    min_dim = min(contingency_table.shape) - 1 
    cramers_v = np.sqrt(chi2_stat / (n * min_dim))
    print(f"Chi-Square Statistic: {chi2_stat:.4f}, P-Value: {p_val_chi:.4f}, Cramer's V: {cramers_v:.4f}")
    print("Chi-Square Interpretation:", "Significant Association" if p_val_chi < 0.05 else "No Association")
    
    
    stat_results['chi_square'] = {
        'stat': round(chi2_stat, 4),
        'p_value': round(p_val_chi, 4),
        'interpretation': "Significant Association" if p_val_chi < 0.05 else "No Association"
    }
    
    return stat_results

def create_visualizations(kpi_results, stat_results,data_dict):

    df = data_dict['merged_data']
    
    # Set colorblind-safe palette and style
    sns.set_palette('colorblind')
    sns.set_style("whitegrid")

    # 1. Multi-panel figure using plt.subplots() for Time and Geography
    fig, axes = plt.subplots(1, 2, figsize=(18, 7))
    
    # Left: Monthly Revenue Trend (KPI 2)
    monthly_rev = kpi_results['monthly_revenue'].copy()
    monthly_rev.index = monthly_rev.index.astype(str)
    sns.lineplot(x=monthly_rev.index, y=monthly_rev.values, marker='o', ax=axes[0], color='teal')
    axes[0].set_title('Monthly Revenue Trend: Stable Market Growth', fontsize=14)
    axes[0].set_xlabel('Month')
    axes[0].set_ylabel('Revenue (JOD)')
    axes[0].tick_params(axis='x', rotation=45)

    # Right: Revenue by City (KPI 4)
    city_rev = kpi_results['city_revenue']
    sns.barplot(x=city_rev.index, y=city_rev.values, ax=axes[1], hue=city_rev.index, legend=False)
    axes[1].set_title('Revenue by City: Geographic Performance Comparison', fontsize=14)
    axes[1].set_xlabel('City')
    axes[1].set_ylabel('Total Revenue (JOD)')
    
    plt.tight_layout()
    plt.savefig('output/kpi_revenue_overview.png')

    # 2. Seaborn Statistical Plot: Box Plot for Distribution (Requirement 2)
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x='city', y='line_total', hue='city', palette='viridis', showfliers=False)
    plt.title(f"Revenue Distribution: {stat_results['t_test']['interpretation']} (p={stat_results['t_test']['p_value']})", fontsize=14)
    plt.xlabel('City')
    plt.ylabel('Order Value (JOD)')
    plt.savefig('output/kpi_revenue_distribution.png')

    # 3. Bar Chart: Top 5 Best Selling Products (KPI 5)
    plt.figure(figsize=(10, 6))
    top_prods = kpi_results['top_products']
    sns.barplot(x=top_prods.values, y=top_prods.index, palette='rocket', hue=top_prods.index, legend=False)
    plt.title('Top 5 Products: Inventory Priority based on Volume', fontsize=14)
    plt.xlabel('Total Quantity Sold')
    plt.ylabel('Product Name')
    plt.savefig('output/kpi_top_products.png')

    # 4. Heatmap: Cross-tabulation Category x City Revenue (Requirement 2 - Heatmap)
    plt.figure(figsize=(12, 8))
    pivot_table = df.pivot_table(index='category', columns='city', values='line_total', aggfunc='sum')
    sns.heatmap(pivot_table, annot=True, fmt=".0f", cmap='YlGnBu', cbar_kws={'label': 'Total Revenue (JOD)'})
    plt.title('Heatmap: Product Category Performance by City', fontsize=14)
    plt.xlabel('City')
    plt.ylabel('Category')
    plt.savefig('output/kpi_category_city_heatmap.png')

    print("Charts generated and saved successfully in the 'output/' directory.")
    

def main():
    os.makedirs("output", exist_ok=True)
    
    engine = connect_db()
    data_dict = extract(engine)
    data_filtered = Filter_data(data_dict)
    data_dict = transform(data_filtered)
    kpi_results, data_dict = compute_kpis(data_dict)
    stat_results = run_statistical_tests(data_dict)
    create_visualizations(kpi_results, stat_results, data_dict)

    

if __name__ == "__main__":
    main()