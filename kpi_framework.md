# KPI Framework — Amman Digital Market

---

## KPI 1: Total Revenue
- **Name:** Total Revenue
- **Definition:** Total monetary value of all successful transactions.
- **Formula:** SUM(quantity * unit_price)
- **Data Source:** order_items, products, orders.
- **Baseline Value:** [Pending Code Execution]
- **Interpretation:** Overall market growth indicator.

---

## KPI 2: Monthly Revenue Trend (Time-based)
- **Name:** Monthly Revenue Trend
- **Definition:** Total revenue grouped by month.
- **Formula:** GROUP BY month, SUM(line_total)
- **Data Source:** orders (order_date), order_items.
- **Baseline Value:** [Pending Code Execution]
- **Interpretation:** Identifies seasonal growth and sales patterns.

---

## KPI 3: Daily Order Volume (Time-based)
- **Name:** Daily Order Volume
- **Definition:** Number of unique orders per day.
- **Formula:** COUNT(order_id) GROUP BY order_date
- **Data Source:** orders.
- **Baseline Value:** [Pending Code Execution]
- **Interpretation:** Helps in monitoring daily traffic and operational load.

---

## KPI 4: Revenue by City (Cohort-based)
- **Name:** Revenue by City
- **Definition:** Total revenue segmented by customer location.
- **Formula:** SUM(line_total) GROUP BY city
- **Data Source:** customers, orders, order_items.
- **Baseline Value:** [Pending Code Execution]
- **Interpretation:** Shows which cities are the most profitable for the market.

### Statistical Validation for KPI 4:
- **Hypothesis:** H₀: No difference in average order value between Amman and Irbid. H₁: Significant difference exists.
- **Test:** Independent Samples T-test.
- **Interpretation:** Validates if location truly affects spending behavior.

---

## KPI 5: Top 5 Best Selling Products
- **Name:** Top 5 Best Selling Products
- **Definition:** Products with the highest quantity sold.
- **Formula:** SUM(quantity) GROUP BY product_name (Top 5)
- **Data Source:** order_items, products.
- **Baseline Value:** [Pending Code Execution]
- **Interpretation:** Guides inventory management and stock priorities.
## Statistical Validation for KPI 4: Revenue Comparison (Amman vs. Irbid)
- **Hypothesis:** H₀: There is no significant difference in the average order value between customers in Amman and Irbid.
- **Hypothesis:** H₁: There is a significant difference in the average order value between Amman and Irbid.
- Test Used: Independent Samples T-test.
- Why: It is appropriate for comparing the means of two independent groups (Amman revenue vs. Irbid revenue) to see if the    observed difference is due to chance.
- **Results:**

- T-Statistic: -0.0791

- P-Value: 0.9370
- **Effect Size**: Cohen’s d = -0.0077 (Small/Negligible).
- **Interpretation:** Since the p-value ($0.9370$) is much greater than $0.05$, we fail to reject the null hypothesis. This means there is no statistically significant difference in revenue between the two cities. The effect size is also negligible, confirming that location does not impact spending behavior in this dataset.

## Statistical Validation for KPI 5: Association between City and Product Category
- **Hypothesis:H₀**: There is no association between the customer's city and the category of products they purchase (Independence).
- H₁: - There is a significant association between the customer's city and the category of products they purchase.
- **Test Used: Chi-Square -** Test of Independence.Why: It is appropriate for testing the relationship between two categorical variables (City and Product - Category).
- **Results**:Chi-Square Statistic: 20.3604P-Value: 0.7277
- **Effect Size:**  Cramér’s V = 0.0666 (Negligible).
- **Interpretation: **- Since the p-value ($0.7277$) is greater than $0.05$, we fail to reject the null hypothesis. There is no significant association - between the city and the types of products purchased. Customers in both cities tend to buy across categories in a similar - pattern.