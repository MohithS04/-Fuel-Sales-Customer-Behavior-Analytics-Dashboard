"""
Database Setup Script
Creates SQLite database and loads cleaned data with proper schema
"""

import pandas as pd
import sqlite3
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

print("=" * 80)
print("DATABASE SETUP & DATA LOADING")
print("=" * 80)

# ============================================================================
# 1. CREATE DATABASE CONNECTION
# ============================================================================
print("\n[1/4] Creating database connection...")

db_path = 'data/database/fuel_sales.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print(f"   ✓ Connected to database: {db_path}")

# ============================================================================
# 2. CREATE SCHEMA
# ============================================================================
print("\n[2/4] Creating database schema...")

# Drop existing tables if they exist
tables = ['retail_transactions', 'fuel_transactions', 'customers', 'stations']
for table in tables:
    cursor.execute(f"DROP TABLE IF EXISTS {table}")

# Create Stations table
cursor.execute("""
CREATE TABLE stations (
    station_id TEXT PRIMARY KEY,
    station_name TEXT NOT NULL,
    location TEXT,
    address TEXT,
    city TEXT,
    state TEXT,
    zip_code TEXT,
    latitude REAL,
    longitude REAL,
    opening_date DATE,
    station_type TEXT,
    has_convenience_store INTEGER,
    num_pumps INTEGER
)
""")
print("   ✓ Created 'stations' table")

# Create Customers table
cursor.execute("""
CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    first_name TEXT,
    last_name TEXT,
    email TEXT,
    phone TEXT,
    signup_date DATE,
    loyalty_tier TEXT,
    preferred_station TEXT,
    age_group TEXT,
    vehicle_type TEXT,
    FOREIGN KEY (preferred_station) REFERENCES stations(station_id)
)
""")
print("   ✓ Created 'customers' table")

# Create Fuel Transactions table
cursor.execute("""
CREATE TABLE fuel_transactions (
    transaction_id TEXT PRIMARY KEY,
    transaction_date DATE NOT NULL,
    transaction_timestamp TIMESTAMP NOT NULL,
    station_id TEXT NOT NULL,
    customer_id TEXT NOT NULL,
    fuel_type TEXT NOT NULL,
    gallons REAL NOT NULL,
    price_per_gallon REAL NOT NULL,
    total_amount REAL NOT NULL,
    payment_method TEXT,
    FOREIGN KEY (station_id) REFERENCES stations(station_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
)
""")
print("   ✓ Created 'fuel_transactions' table")

# Create Retail Transactions table
cursor.execute("""
CREATE TABLE retail_transactions (
    retail_transaction_id TEXT PRIMARY KEY,
    fuel_transaction_id TEXT,
    transaction_date DATE NOT NULL,
    transaction_timestamp TIMESTAMP NOT NULL,
    station_id TEXT NOT NULL,
    customer_id TEXT NOT NULL,
    product_name TEXT NOT NULL,
    category TEXT,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    total_amount REAL NOT NULL,
    FOREIGN KEY (fuel_transaction_id) REFERENCES fuel_transactions(transaction_id),
    FOREIGN KEY (station_id) REFERENCES stations(station_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
)
""")
print("   ✓ Created 'retail_transactions' table")

conn.commit()

# ============================================================================
# 3. LOAD DATA
# ============================================================================
print("\n[3/4] Loading cleaned data into database...")

# Load stations
stations_df = pd.read_csv('data/cleaned/stations.csv')
stations_df.to_sql('stations', conn, if_exists='append', index=False)
print(f"   ✓ Loaded {len(stations_df):,} station records")

# Load customers
customers_df = pd.read_csv('data/cleaned/customers.csv')
customers_df.to_sql('customers', conn, if_exists='append', index=False)
print(f"   ✓ Loaded {len(customers_df):,} customer records")

# Load fuel transactions
fuel_df = pd.read_csv('data/cleaned/fuel_transactions.csv')
fuel_df.to_sql('fuel_transactions', conn, if_exists='append', index=False)
print(f"   ✓ Loaded {len(fuel_df):,} fuel transaction records")

# Load retail transactions
retail_df = pd.read_csv('data/cleaned/retail_transactions.csv')
retail_df.to_sql('retail_transactions', conn, if_exists='append', index=False)
print(f"   ✓ Loaded {len(retail_df):,} retail transaction records")

# ============================================================================
# 4. CREATE INDEXES FOR PERFORMANCE
# ============================================================================
print("\n[4/4] Creating indexes for query optimization...")

indexes = [
    "CREATE INDEX idx_fuel_date ON fuel_transactions(transaction_date)",
    "CREATE INDEX idx_fuel_station ON fuel_transactions(station_id)",
    "CREATE INDEX idx_fuel_customer ON fuel_transactions(customer_id)",
    "CREATE INDEX idx_retail_date ON retail_transactions(transaction_date)",
    "CREATE INDEX idx_retail_station ON retail_transactions(station_id)",
    "CREATE INDEX idx_retail_customer ON retail_transactions(customer_id)",
    "CREATE INDEX idx_customer_tier ON customers(loyalty_tier)"
]

for idx_sql in indexes:
    cursor.execute(idx_sql)
    print(f"   ✓ {idx_sql.split('CREATE INDEX ')[1].split(' ON')[0]}")

conn.commit()

# ============================================================================
# 5. VERIFY DATA LOAD
# ============================================================================
print("\n[5/5] Verifying data load...")

# Count records in each table
tables_info = []
for table in ['stations', 'customers', 'fuel_transactions', 'retail_transactions']:
    count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    tables_info.append({'Table': table, 'Record Count': f"{count:,}"})

verification_df = pd.DataFrame(tables_info)
print("\nDatabase Tables:")
print(verification_df.to_string(index=False))

# Sample query
print("\nSample Query - Top 5 Transactions:")
sample = pd.read_sql_query("""
    SELECT 
        transaction_id,
        transaction_date,
        station_id,
        fuel_type,
        gallons,
        total_amount
    FROM fuel_transactions
    ORDER BY total_amount DESC
    LIMIT 5
""", conn)
print(sample.to_string(index=False))

conn.close()

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("DATABASE SETUP SUMMARY")
print("=" * 80)
print(f"Database Location: {db_path}")
print(f"Tables Created: 4")
print(f"Indexes Created: 7")
print(f"Total Records: {len(stations_df) + len(customers_df) + len(fuel_df) + len(retail_df):,}")
print("=" * 80)
print("\n✓ Database setup complete!")
