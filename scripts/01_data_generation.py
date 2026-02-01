"""
Data Generation Script for Fuel Sales & Customer Behavior Analytics
This script generates synthetic customer and transaction data, and integrates
with existing fuel price datasets.
"""

import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random
import warnings
warnings.filterwarnings('ignore')

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)
fake = Faker()
Faker.seed(42)

print("=" * 80)
print("FUEL SALES & CUSTOMER BEHAVIOR DATA GENERATION")
print("=" * 80)

# ============================================================================
# 1. LOAD EXISTING FUEL PRICE DATA
# ============================================================================
print("\n[1/6] Loading existing fuel price data...")

# Load gas price data
gas_prices = pd.read_csv('GASREGW.csv')
gas_prices['observation_date'] = pd.to_datetime(gas_prices['observation_date'])
gas_prices = gas_prices.dropna()
print(f"   ✓ Loaded {len(gas_prices)} weekly gas price records from 1990-2025")

# Load petroleum pricing data (using openpyxl for .xls files)
try:
    pet_prices = pd.read_excel('PET_PRI_GND_DCUS_NUS_W.xls', engine='xlrd')
    print(f"   ✓ Loaded petroleum pricing data: {pet_prices.shape}")
except Exception as e:
    print(f"   ⚠ Could not load petroleum pricing data: {e}")
    pet_prices = None

# ============================================================================
# 2. GENERATE STATION DATA
# ============================================================================
print("\n[2/6] Generating station master data...")

stations = []
las_vegas_areas = [
    'Downtown', 'The Strip', 'Henderson', 'Summerlin', 
    'North Las Vegas', 'Paradise', 'Spring Valley', 'Enterprise'
]

for i in range(8):
    station = {
        'station_id': f'LVP-{i+1:03d}',
        'station_name': f'Las Vegas Petroleum - {las_vegas_areas[i]}',
        'location': las_vegas_areas[i],
        'address': fake.street_address(),
        'city': 'Las Vegas',
        'state': 'NV',
        'zip_code': fake.zipcode(),
        'latitude': round(36.1699 + random.uniform(-0.15, 0.15), 6),
        'longitude': round(-115.1398 + random.uniform(-0.15, 0.15), 6),
        'opening_date': fake.date_between(start_date='-10y', end_date='-2y'),
        'station_type': random.choice(['Standard', 'Premium', 'Express']),
        'has_convenience_store': random.choice([True, True, True, False]),
        'num_pumps': random.randint(8, 16)
    }
    stations.append(station)

stations_df = pd.DataFrame(stations)
print(f"   ✓ Generated {len(stations_df)} station records")

# ============================================================================
# 3. GENERATE CUSTOMER DATA
# ============================================================================
print("\n[3/6] Generating customer master data...")

num_customers = 5000
customers = []

for i in range(num_customers):
    signup_date = fake.date_between(start_date='-3y', end_date='-1m')
    customer = {
        'customer_id': f'CUST-{i+1:06d}',
        'first_name': fake.first_name(),
        'last_name': fake.last_name(),
        'email': fake.email(),
        'phone': fake.phone_number(),
        'signup_date': signup_date,
        'loyalty_tier': random.choices(
            ['Bronze', 'Silver', 'Gold', 'Platinum'],
            weights=[50, 30, 15, 5]
        )[0],
        'preferred_station': random.choice(stations_df['station_id'].tolist()),
        'age_group': random.choices(
            ['18-25', '26-35', '36-45', '46-55', '56-65', '65+'],
            weights=[10, 25, 25, 20, 15, 5]
        )[0],
        'vehicle_type': random.choice(['Sedan', 'SUV', 'Truck', 'Van', 'Compact'])
    }
    customers.append(customer)

customers_df = pd.DataFrame(customers)
print(f"   ✓ Generated {len(customers_df)} customer records")

# ============================================================================
# 4. GENERATE FUEL TRANSACTION DATA
# ============================================================================
print("\n[4/6] Generating fuel transaction data...")

# Generate transactions for last 2 years
start_date = datetime(2024, 1, 1)
end_date = datetime(2025, 12, 31)
date_range = pd.date_range(start=start_date, end=end_date, freq='D')

fuel_transactions = []
transaction_id = 1

# Map gas prices to daily prices (interpolate from weekly)
gas_prices_recent = gas_prices[gas_prices['observation_date'] >= '2024-01-01'].copy()
gas_prices_recent = gas_prices_recent.set_index('observation_date')
daily_prices = gas_prices_recent.resample('D').interpolate()

for date in date_range:
    # Number of transactions varies by day (more on weekends, summer months)
    is_weekend = date.weekday() >= 5
    is_summer = date.month in [6, 7, 8]
    
    base_transactions = 80
    if is_weekend:
        base_transactions *= 1.3
    if is_summer:
        base_transactions *= 1.2
    
    num_transactions = int(np.random.poisson(base_transactions))
    
    for _ in range(num_transactions):
        station = random.choice(stations_df['station_id'].tolist())
        customer = random.choice(customers_df['customer_id'].tolist())
        fuel_type = random.choices(
            ['Regular', 'Premium', 'Diesel'],
            weights=[60, 30, 10]
        )[0]
        
        # Get base price from real data
        try:
            base_price = daily_prices.loc[date.strftime('%Y-%m-%d'), 'GASREGW']
        except:
            base_price = 3.50  # fallback
        
        # Adjust price by fuel type
        if fuel_type == 'Premium':
            price_per_gallon = base_price * 1.15
        elif fuel_type == 'Diesel':
            price_per_gallon = base_price * 1.05
        else:
            price_per_gallon = base_price
        
        # Add some random variation
        price_per_gallon *= random.uniform(0.98, 1.02)
        
        # Gallons purchased
        gallons = round(random.uniform(5, 25), 2)
        
        # Transaction time (peak hours: 7-9am, 5-7pm)
        hour_weights = [2, 2, 2, 2, 3, 5, 10, 12, 8, 6, 5, 5, 5, 5, 6, 7, 10, 12, 8, 6, 5, 4, 3, 2]
        hour = random.choices(range(24), weights=hour_weights)[0]
        minute = random.randint(0, 59)
        timestamp = datetime.combine(date, datetime.min.time()) + timedelta(hours=hour, minutes=minute)
        
        transaction = {
            'transaction_id': f'TXN-{transaction_id:08d}',
            'transaction_date': date,
            'transaction_timestamp': timestamp,
            'station_id': station,
            'customer_id': customer,
            'fuel_type': fuel_type,
            'gallons': gallons,
            'price_per_gallon': round(price_per_gallon, 3),
            'total_amount': round(gallons * price_per_gallon, 2),
            'payment_method': random.choice(['Credit Card', 'Debit Card', 'Cash', 'Mobile Pay'])
        }
        fuel_transactions.append(transaction)
        transaction_id += 1

fuel_transactions_df = pd.DataFrame(fuel_transactions)
print(f"   ✓ Generated {len(fuel_transactions_df)} fuel transaction records")

# ============================================================================
# 5. GENERATE CONVENIENCE STORE TRANSACTION DATA
# ============================================================================
print("\n[5/6] Generating convenience store transaction data...")

convenience_products = [
    {'product_name': 'Coffee', 'category': 'Beverages', 'price': 2.99},
    {'product_name': 'Soda', 'category': 'Beverages', 'price': 1.99},
    {'product_name': 'Energy Drink', 'category': 'Beverages', 'price': 3.49},
    {'product_name': 'Water', 'category': 'Beverages', 'price': 1.49},
    {'product_name': 'Chips', 'category': 'Snacks', 'price': 2.49},
    {'product_name': 'Candy Bar', 'category': 'Snacks', 'price': 1.79},
    {'product_name': 'Sandwich', 'category': 'Food', 'price': 5.99},
    {'product_name': 'Hot Dog', 'category': 'Food', 'price': 2.99},
    {'product_name': 'Cigarettes', 'category': 'Tobacco', 'price': 8.99},
    {'product_name': 'Lottery Ticket', 'category': 'Other', 'price': 2.00},
]

retail_transactions = []
retail_txn_id = 1

# 40% of fuel customers also buy something from convenience store
fuel_with_retail = fuel_transactions_df.sample(frac=0.4)

for _, fuel_txn in fuel_with_retail.iterrows():
    # Each customer buys 1-3 items
    num_items = random.choices([1, 2, 3], weights=[60, 30, 10])[0]
    
    for _ in range(num_items):
        product = random.choice(convenience_products)
        quantity = random.choices([1, 2, 3], weights=[80, 15, 5])[0]
        
        retail_txn = {
            'retail_transaction_id': f'RTL-{retail_txn_id:08d}',
            'fuel_transaction_id': fuel_txn['transaction_id'],
            'transaction_date': fuel_txn['transaction_date'],
            'transaction_timestamp': fuel_txn['transaction_timestamp'],
            'station_id': fuel_txn['station_id'],
            'customer_id': fuel_txn['customer_id'],
            'product_name': product['product_name'],
            'category': product['category'],
            'quantity': quantity,
            'unit_price': product['price'],
            'total_amount': round(quantity * product['price'], 2)
        }
        retail_transactions.append(retail_txn)
        retail_txn_id += 1

retail_transactions_df = pd.DataFrame(retail_transactions)
print(f"   ✓ Generated {len(retail_transactions_df)} convenience store transaction records")

# ============================================================================
# 6. INTRODUCE DATA QUALITY ISSUES
# ============================================================================
print("\n[6/6] Introducing intentional data quality issues...")

# Make copies for dirty data
fuel_dirty = fuel_transactions_df.copy()
retail_dirty = retail_transactions_df.copy()
customers_dirty = customers_df.copy()

# Missing values (5%)
missing_indices = fuel_dirty.sample(frac=0.05).index
fuel_dirty.loc[missing_indices, 'payment_method'] = None

missing_indices = customers_dirty.sample(frac=0.03).index
customers_dirty.loc[missing_indices, 'email'] = None

# Duplicates (2%)
duplicates = fuel_dirty.sample(frac=0.02)
fuel_dirty = pd.concat([fuel_dirty, duplicates], ignore_index=True)

# Outliers (add some unrealistic prices)
outlier_indices = fuel_dirty.sample(frac=0.01).index
fuel_dirty.loc[outlier_indices, 'price_per_gallon'] *= random.uniform(2, 3)

print(f"   ✓ Added missing values, duplicates, and outliers")

# ============================================================================
# 7. SAVE ALL DATA
# ============================================================================
print("\n[7/7] Saving data to CSV files...")

# Save clean data
stations_df.to_csv('data/raw/stations.csv', index=False)
customers_df.to_csv('data/raw/customers_clean.csv', index=False)
fuel_transactions_df.to_csv('data/raw/fuel_transactions_clean.csv', index=False)
retail_transactions_df.to_csv('data/raw/retail_transactions_clean.csv', index=False)

# Save dirty data (for cleaning exercise)
customers_dirty.to_csv('data/raw/customers_dirty.csv', index=False)
fuel_dirty.to_csv('data/raw/fuel_transactions_dirty.csv', index=False)
retail_dirty.to_csv('data/raw/retail_transactions_dirty.csv', index=False)

print(f"   ✓ Saved all datasets to data/raw/")

# ============================================================================
# SUMMARY STATISTICS
# ============================================================================
print("\n" + "=" * 80)
print("DATA GENERATION SUMMARY")
print("=" * 80)
print(f"Stations:                    {len(stations_df):,}")
print(f"Customers:                   {len(customers_df):,}")
print(f"Fuel Transactions:           {len(fuel_transactions_df):,}")
print(f"Retail Transactions:         {len(retail_transactions_df):,}")
print(f"Date Range:                  {start_date.date()} to {end_date.date()}")
print(f"Total Revenue (Fuel):        ${fuel_transactions_df['total_amount'].sum():,.2f}")
print(f"Total Revenue (Retail):      ${retail_transactions_df['total_amount'].sum():,.2f}")
print(f"Avg Transaction (Fuel):      ${fuel_transactions_df['total_amount'].mean():.2f}")
print(f"Avg Gallons per Transaction: {fuel_transactions_df['gallons'].mean():.2f}")
print("=" * 80)
print("\n✓ Data generation complete!")
