"""
Data Cleaning & Quality Assessment Script
Detects and resolves data quality issues in the fuel sales datasets
"""

import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

print("=" * 80)
print("DATA CLEANING & QUALITY ASSESSMENT")
print("=" * 80)

# ============================================================================
# 1. LOAD DIRTY DATA
# ============================================================================
print("\n[1/5] Loading dirty datasets...")

customers_dirty = pd.read_csv('data/raw/customers_dirty.csv')
fuel_dirty = pd.read_csv('data/raw/fuel_transactions_dirty.csv')
retail_dirty = pd.read_csv('data/raw/retail_transactions_dirty.csv')

print(f"   ✓ Customers: {len(customers_dirty):,} records")
print(f"   ✓ Fuel Transactions: {len(fuel_dirty):,} records")
print(f"   ✓ Retail Transactions: {len(retail_dirty):,} records")

# ============================================================================
# 2. DATA QUALITY ASSESSMENT
# ============================================================================
print("\n[2/5] Assessing data quality issues...")

quality_report = []

def assess_quality(df, dataset_name):
    """Generate quality metrics for a dataset"""
    report = {
        'Dataset': dataset_name,
        'Total Records': len(df),
        'Duplicate Records': df.duplicated().sum(),
        'Duplicate %': round(df.duplicated().sum() / len(df) * 100, 2),
        'Columns with Missing': sum(df.isnull().any()),
        'Total Missing Values': df.isnull().sum().sum(),
        'Missing %': round(df.isnull().sum().sum() / (len(df) * len(df.columns)) * 100, 2)
    }
    return report

# Assess each dataset
quality_report.append(assess_quality(customers_dirty, 'Customers'))
quality_report.append(assess_quality(fuel_dirty, 'Fuel Transactions'))
quality_report.append(assess_quality(retail_dirty, 'Retail Transactions'))

quality_df = pd.DataFrame(quality_report)
print("\nData Quality Assessment:")
print(quality_df.to_string(index=False))

# Detailed missing value analysis
print("\n--- Missing Values by Column ---")
for dataset_name, df in [('Customers', customers_dirty), 
                          ('Fuel Transactions', fuel_dirty),
                          ('Retail Transactions', retail_dirty)]:
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    if len(missing) > 0:
        print(f"\n{dataset_name}:")
        for col, count in missing.items():
            print(f"  • {col}: {count} ({count/len(df)*100:.1f}%)")

# ============================================================================
# 3. OUTLIER DETECTION
# ============================================================================
print("\n[3/5] Detecting outliers...")

def detect_outliers_iqr(df, column):
    """Detect outliers using IQR method"""
    Q1 = df[column].quantile(0.25)
    Q3 = df[column].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)]
    return outliers, lower_bound, upper_bound

# Check fuel price outliers
price_outliers, lower, upper = detect_outliers_iqr(fuel_dirty, 'price_per_gallon')
print(f"\n   Price per Gallon Outliers:")
print(f"   • Normal range: ${lower:.2f} - ${upper:.2f}")
print(f"   • Outliers found: {len(price_outliers)} ({len(price_outliers)/len(fuel_dirty)*100:.2f}%)")
if len(price_outliers) > 0:
    print(f"   • Min outlier: ${price_outliers['price_per_gallon'].min():.2f}")
    print(f"   • Max outlier: ${price_outliers['price_per_gallon'].max():.2f}")

# Check gallons outliers
gallons_outliers, lower, upper = detect_outliers_iqr(fuel_dirty, 'gallons')
print(f"\n   Gallons Outliers:")
print(f"   • Normal range: {lower:.2f} - {upper:.2f} gallons")
print(f"   • Outliers found: {len(gallons_outliers)} ({len(gallons_outliers)/len(fuel_dirty)*100:.2f}%)")

# ============================================================================
# 4. DATA CLEANING
# ============================================================================
print("\n[4/5] Cleaning data...")

# --- Clean Customers ---
customers_clean = customers_dirty.copy()

# Remove duplicates
customers_clean = customers_clean.drop_duplicates()
print(f"   ✓ Removed {len(customers_dirty) - len(customers_clean)} duplicate customer records")

# Handle missing emails - use a placeholder for missing
customers_clean['email'] = customers_clean['email'].fillna('noemail@placeholder.com')
print(f"   ✓ Filled missing email addresses")

# --- Clean Fuel Transactions ---
fuel_clean = fuel_dirty.copy()

# Remove duplicates
fuel_clean = fuel_clean.drop_duplicates(subset=['transaction_id'])
print(f"   ✓ Removed {len(fuel_dirty) - len(fuel_clean)} duplicate fuel transactions")

# Handle missing payment methods - use mode
mode_payment = fuel_clean['payment_method'].mode()[0]
fuel_clean['payment_method'] = fuel_clean['payment_method'].fillna(mode_payment)
print(f"   ✓ Filled missing payment methods with '{mode_payment}'")

# Fix price outliers - cap at reasonable bounds
price_median = fuel_clean['price_per_gallon'].median()
price_std = fuel_clean['price_per_gallon'].std()
reasonable_max = price_median + 3 * price_std
reasonable_min = price_median - 3 * price_std

outlier_mask = (fuel_clean['price_per_gallon'] > reasonable_max) | (fuel_clean['price_per_gallon'] < reasonable_min)
num_outliers = outlier_mask.sum()
fuel_clean.loc[outlier_mask, 'price_per_gallon'] = price_median
fuel_clean.loc[outlier_mask, 'total_amount'] = fuel_clean.loc[outlier_mask, 'gallons'] * price_median
print(f"   ✓ Fixed {num_outliers} price outliers (capped to median)")

# --- Clean Retail Transactions ---
retail_clean = retail_dirty.copy()

# Remove duplicates
retail_clean = retail_clean.drop_duplicates(subset=['retail_transaction_id'])
print(f"   ✓ Removed {len(retail_dirty) - len(retail_clean)} duplicate retail transactions")

# ============================================================================
# 5. DATA VALIDATION
# ============================================================================
print("\n[5/5] Validating cleaned data...")

validation_results = []

# Check for remaining nulls
for name, df in [('Customers', customers_clean), 
                  ('Fuel', fuel_clean), 
                  ('Retail', retail_clean)]:
    null_count = df.isnull().sum().sum()
    validation_results.append(f"   ✓ {name}: {null_count} null values remaining")

for result in validation_results:
    print(result)

# Check data types
print("\n   Data Type Validation:")
print(f"   ✓ Fuel transaction dates: {fuel_clean['transaction_date'].dtype}")
print(f"   ✓ Price per gallon: {fuel_clean['price_per_gallon'].dtype}")
print(f"   ✓ Customer IDs: {customers_clean['customer_id'].dtype}")

# Check value ranges
print("\n   Value Range Validation:")
print(f"   ✓ Price range: ${fuel_clean['price_per_gallon'].min():.2f} - ${fuel_clean['price_per_gallon'].max():.2f}")
print(f"   ✓ Gallons range: {fuel_clean['gallons'].min():.2f} - {fuel_clean['gallons'].max():.2f}")
print(f"   ✓ Total amount range: ${fuel_clean['total_amount'].min():.2f} - ${fuel_clean['total_amount'].max():.2f}")

# ============================================================================
# 6. SAVE CLEANED DATA
# ============================================================================
print("\n[6/6] Saving cleaned datasets...")

customers_clean.to_csv('data/cleaned/customers.csv', index=False)
fuel_clean.to_csv('data/cleaned/fuel_transactions.csv', index=False)
retail_clean.to_csv('data/cleaned/retail_transactions.csv', index=False)

# Also copy stations (no cleaning needed)
stations = pd.read_csv('data/raw/stations.csv')
stations.to_csv('data/cleaned/stations.csv', index=False)

print(f"   ✓ Saved all cleaned datasets to data/cleaned/")

# Save quality report
quality_df.to_csv('data/cleaned/data_quality_report.csv', index=False)
print(f"   ✓ Saved quality report")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("DATA CLEANING SUMMARY")
print("=" * 80)
print(f"Customers:           {len(customers_dirty):,} → {len(customers_clean):,} records")
print(f"Fuel Transactions:   {len(fuel_dirty):,} → {len(fuel_clean):,} records")
print(f"Retail Transactions: {len(retail_dirty):,} → {len(retail_clean):,} records")
print(f"\nIssues Resolved:")
print(f"  • Duplicates removed: {(len(customers_dirty) - len(customers_clean)) + (len(fuel_dirty) - len(fuel_clean)) + (len(retail_dirty) - len(retail_clean)):,}")
print(f"  • Missing values filled: {customers_dirty.isnull().sum().sum() + fuel_dirty.isnull().sum().sum():,}")
print(f"  • Price outliers fixed: {num_outliers}")
print("=" * 80)
print("\n✓ Data cleaning complete!")
