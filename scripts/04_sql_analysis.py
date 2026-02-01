"""
SQL Analysis Script
Extracts key business metrics and KPIs from the fuel sales database
"""

import pandas as pd
import sqlite3
import warnings
warnings.filterwarnings('ignore')

print("=" * 80)
print("SQL ANALYSIS & KPI EXTRACTION")
print("=" * 80)

# ============================================================================
# 1. CONNECT TO DATABASE
# ============================================================================
print("\n[1/8] Connecting to database...")

conn = sqlite3.connect('data/database/fuel_sales.db')
print("   ✓ Connected to fuel_sales.db")

# ============================================================================
# 2. AVERAGE FUEL SALES PER STATION
# ============================================================================
print("\n[2/8] Analyzing average fuel sales per station...")

query = """
SELECT 
    s.station_name,
    s.location,
    COUNT(f.transaction_id) as total_transactions,
    ROUND(SUM(f.gallons), 2) as total_gallons,
    ROUND(SUM(f.total_amount), 2) as total_revenue,
    ROUND(AVG(f.gallons), 2) as avg_gallons_per_txn,
    ROUND(AVG(f.total_amount), 2) as avg_revenue_per_txn
FROM stations s
LEFT JOIN fuel_transactions f ON s.station_id = f.station_id
GROUP BY s.station_id, s.station_name, s.location
ORDER BY total_revenue DESC
"""

station_performance = pd.read_sql_query(query, conn)
print("\nStation Performance:")
print(station_performance.to_string(index=False))

# Save to CSV
station_performance.to_csv('data/cleaned/kpi_station_performance.csv', index=False)

# ============================================================================
# 3. PEAK TRANSACTION HOURS
# ============================================================================
print("\n[3/8] Analyzing peak transaction hours...")

query = """
SELECT 
    CAST(strftime('%H', transaction_timestamp) AS INTEGER) as hour_of_day,
    COUNT(*) as transaction_count,
    ROUND(AVG(total_amount), 2) as avg_transaction_value
FROM fuel_transactions
GROUP BY hour_of_day
ORDER BY hour_of_day
"""

hourly_pattern = pd.read_sql_query(query, conn)
print("\nHourly Transaction Pattern:")
print(hourly_pattern.to_string(index=False))

hourly_pattern.to_csv('data/cleaned/kpi_hourly_pattern.csv', index=False)

# ============================================================================
# 4. CUSTOMER RETENTION RATE
# ============================================================================
print("\n[4/8] Calculating customer retention metrics...")

query = """
WITH customer_months AS (
    SELECT 
        customer_id,
        strftime('%Y-%m', transaction_date) as month,
        COUNT(*) as transactions
    FROM fuel_transactions
    GROUP BY customer_id, month
),
retention_analysis AS (
    SELECT 
        COUNT(DISTINCT customer_id) as total_customers,
        SUM(CASE WHEN transactions > 1 THEN 1 ELSE 0 END) as repeat_customers_in_month
    FROM customer_months
)
SELECT 
    total_customers,
    repeat_customers_in_month,
    ROUND(100.0 * repeat_customers_in_month / total_customers, 2) as repeat_rate_pct
FROM retention_analysis
"""

retention = pd.read_sql_query(query, conn)
print("\nCustomer Retention:")
print(retention.to_string(index=False))

# Overall retention
query = """
WITH customer_txn_count AS (
    SELECT 
        customer_id,
        COUNT(*) as total_transactions
    FROM fuel_transactions
    GROUP BY customer_id
)
SELECT 
    COUNT(*) as total_customers,
    SUM(CASE WHEN total_transactions > 1 THEN 1 ELSE 0 END) as repeat_customers,
    ROUND(100.0 * SUM(CASE WHEN total_transactions > 1 THEN 1 ELSE 0 END) / COUNT(*), 2) as retention_rate_pct
FROM customer_txn_count
"""

overall_retention = pd.read_sql_query(query, conn)
print("\nOverall Customer Retention:")
print(overall_retention.to_string(index=False))

overall_retention.to_csv('data/cleaned/kpi_customer_retention.csv', index=False)

# ============================================================================
# 5. REVENUE TRENDS BY MONTH
# ============================================================================
print("\n[5/8] Analyzing monthly revenue trends...")

query = """
SELECT 
    strftime('%Y-%m', transaction_date) as month,
    COUNT(*) as transactions,
    ROUND(SUM(gallons), 2) as total_gallons,
    ROUND(SUM(total_amount), 2) as total_revenue,
    ROUND(AVG(price_per_gallon), 3) as avg_price_per_gallon
FROM fuel_transactions
GROUP BY month
ORDER BY month
"""

monthly_trends = pd.read_sql_query(query, conn)
print(f"\nMonthly Revenue Trends (showing first 10 months):")
print(monthly_trends.head(10).to_string(index=False))

monthly_trends.to_csv('data/cleaned/kpi_monthly_trends.csv', index=False)

# ============================================================================
# 6. FUEL TYPE ANALYSIS
# ============================================================================
print("\n[6/8] Analyzing fuel type preferences...")

query = """
SELECT 
    fuel_type,
    COUNT(*) as transactions,
    ROUND(SUM(gallons), 2) as total_gallons,
    ROUND(SUM(total_amount), 2) as total_revenue,
    ROUND(AVG(price_per_gallon), 3) as avg_price,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM fuel_transactions), 2) as pct_of_transactions
FROM fuel_transactions
GROUP BY fuel_type
ORDER BY total_revenue DESC
"""

fuel_type_analysis = pd.read_sql_query(query, conn)
print("\nFuel Type Analysis:")
print(fuel_type_analysis.to_string(index=False))

fuel_type_analysis.to_csv('data/cleaned/kpi_fuel_type_analysis.csv', index=False)

# ============================================================================
# 7. CUSTOMER LIFETIME VALUE (CLV)
# ============================================================================
print("\n[7/8] Calculating Customer Lifetime Value...")

query = """
SELECT 
    c.loyalty_tier,
    COUNT(DISTINCT c.customer_id) as num_customers,
    ROUND(AVG(customer_stats.total_spent), 2) as avg_lifetime_value,
    ROUND(AVG(customer_stats.total_transactions), 2) as avg_transactions,
    ROUND(AVG(customer_stats.avg_transaction_value), 2) as avg_transaction_value
FROM customers c
LEFT JOIN (
    SELECT 
        customer_id,
        SUM(total_amount) as total_spent,
        COUNT(*) as total_transactions,
        AVG(total_amount) as avg_transaction_value
    FROM fuel_transactions
    GROUP BY customer_id
) customer_stats ON c.customer_id = customer_stats.customer_id
GROUP BY c.loyalty_tier
ORDER BY avg_lifetime_value DESC
"""

clv_analysis = pd.read_sql_query(query, conn)
print("\nCustomer Lifetime Value by Loyalty Tier:")
print(clv_analysis.to_string(index=False))

clv_analysis.to_csv('data/cleaned/kpi_customer_lifetime_value.csv', index=False)

# ============================================================================
# 8. CONVENIENCE STORE PERFORMANCE
# ============================================================================
print("\n[8/8] Analyzing convenience store performance...")

query = """
SELECT 
    category,
    COUNT(*) as transactions,
    SUM(quantity) as total_units_sold,
    ROUND(SUM(total_amount), 2) as total_revenue,
    ROUND(AVG(total_amount), 2) as avg_transaction_value
FROM retail_transactions
GROUP BY category
ORDER BY total_revenue DESC
"""

retail_performance = pd.read_sql_query(query, conn)
print("\nConvenience Store Performance by Category:")
print(retail_performance.to_string(index=False))

retail_performance.to_csv('data/cleaned/kpi_retail_performance.csv', index=False)

# Top products
query = """
SELECT 
    product_name,
    category,
    COUNT(*) as transactions,
    SUM(quantity) as total_units_sold,
    ROUND(SUM(total_amount), 2) as total_revenue
FROM retail_transactions
GROUP BY product_name, category
ORDER BY total_revenue DESC
LIMIT 10
"""

top_products = pd.read_sql_query(query, conn)
print("\nTop 10 Products:")
print(top_products.to_string(index=False))

top_products.to_csv('data/cleaned/kpi_top_products.csv', index=False)

conn.close()

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("SQL ANALYSIS SUMMARY")
print("=" * 80)
print("KPI Reports Generated:")
print("  1. Station Performance")
print("  2. Hourly Transaction Patterns")
print("  3. Customer Retention Metrics")
print("  4. Monthly Revenue Trends")
print("  5. Fuel Type Analysis")
print("  6. Customer Lifetime Value")
print("  7. Retail Performance by Category")
print("  8. Top Products")
print("\nAll reports saved to data/cleaned/")
print("=" * 80)
print("\n✓ SQL analysis complete!")
