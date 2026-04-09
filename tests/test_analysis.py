import pytest
import pandas as pd
import numpy as np
import sys
import os

# Add parent directory to path so we can import analysis
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import functions from analysis.py
from analysis import connect_db, extract, compute_kpis, run_statistical_tests, transform, Filter_data

def test_extraction_returns_dataframes():
    """
    Connect to the database, extract data, and verify the result 
    is a dictionary containing pandas DataFrames for each table.
    """
    engine = connect_db()
    data = extract(engine)
    
    # Check if the returned object is a dictionary
    assert isinstance(data, dict)
    
    # Check if all expected tables are present and are DataFrames
    expected_tables = ["customers", "products", "orders", "order_items"]
    for table in expected_tables:
        assert table in data 
        assert isinstance(data[table], pd.DataFrame)
        # Ensure the tables are not empty
        assert len(data[table]) > 0

def test_kpi_computation_returns_expected_keys():
    """
    Run the full transformation pipeline and verify that compute_kpis 
    returns a dictionary containing all 5 required KPI names.
    """
    engine = connect_db()
    data = extract(engine)
    
    # Apply filtering and transformation to prepare the merged dataset
    data = Filter_data(data)
    data = transform(data)
    
    # compute_kpis returns (kpi_results, data_dict)
    kpi_results, _ = compute_kpis(data)
    
    # Verify the specific KPI keys defined in the analysis logic
    expected_kpi_names = [
        "total_revenue",
        "monthly_revenue", 
        "daily_orders", 
        "city_revenue", 
        "top_products"
    ]
    
    for kpi in expected_kpi_names:
        assert kpi in kpi_results, f"Missing KPI key: {kpi}"

def test_statistical_test_returns_pvalue():
    """
    Execute statistical tests and verify that the results 
    include valid p-values between 0 and 1.
    """
    engine = connect_db()
    data = extract(engine)
    data = Filter_data(data)
    data = transform(data)
    
    # Run compute_kpis to get the final data_dict required for testing
    _, data_dict = compute_kpis(data)
    
    # Execute the statistical tests
    stats_results = run_statistical_tests(data_dict)

    # Validate T-Test results for city comparison
    assert "t_test" in stats_results
    p_val_t = stats_results["t_test"]["p_value"]
    assert isinstance(p_val_t, (float, np.float64, int))
    assert 0 <= p_val_t <= 1

    # Validate Chi-Square results for city-category association
    assert "chi_square" in stats_results
    p_val_chi = stats_results["chi_square"]["p_value"]
    assert 0 <= p_val_chi <= 1