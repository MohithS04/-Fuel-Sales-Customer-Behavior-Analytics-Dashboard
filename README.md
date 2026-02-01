A comprehensive end-to-end analytics project simulating the workflow of a Data Analyst at Las Vegas Petroleum. This project demonstrates data generation, cleaning, SQL analysis, forecasting, and interactive visualization capabilities.

![Dashboard Preview](data/cleaned/forecast_visualization.png)

## 🎯 Project Overview

This project showcases a complete analytical workflow covering:
- **Synthetic Data Generation** - Realistic fuel sales and customer behavior datasets
- **Data Quality & Cleaning** - Detection and resolution of data quality issues
- **SQL Database & Analysis** - Relational database with complex KPI queries
- **Time-Series Forecasting** - Prophet-based revenue forecasting
- **Interactive Dashboard** - Streamlit web application for stakeholder insights

## 📊 Key Features

### Data Pipeline
- **66,529** fuel transactions across 8 stations
- **39,866** convenience store transactions
- **5,000** customer records with loyalty tiers
- **2 years** of historical data (2024-2025)
- Integration with real fuel price data from EIA

### Analytics Capabilities
- Station performance comparison
- Customer lifetime value analysis
- Peak hour identification
- Fuel type preference analysis
- 6-month revenue forecasting
- Convenience store performance metrics

### Dashboard Features
- 📊 **Executive Summary** - High-level KPIs and trends
- 🏪 **Station Performance** - Detailed station analytics
- 👥 **Customer Analytics** - Segmentation and CLV analysis
- 📈 **Forecasting** - Revenue predictions with confidence intervals

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager

### Installation

1. **Clone or navigate to the project directory**
```bash
cd "Fuel Sales & Customer Behaviour Analysis Dashboard"
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

### Running the Project

#### Option 1: Run Complete Pipeline
Execute all scripts in sequence:

```bash
# 1. Generate synthetic data
python scripts/01_data_generation.py

# 2. Clean and validate data
python scripts/02_data_cleaning.py

# 3. Create database and load data
python scripts/03_database_setup.py

# 4. Extract KPIs
python scripts/04_sql_analysis.py

# 5. Build forecasting model
python scripts/05_forecasting.py

# 6. Launch dashboard
streamlit run dashboard/app.py
```

#### Option 2: Launch Dashboard Only
If data is already generated:

```bash
streamlit run dashboard/app.py
```

The dashboard will open in your browser at `http://localhost:8501`

## 📁 Project Structure

```
Fuel Sales & Customer Behaviour Analysis Dashboard/
├── data/
│   ├── raw/                    # Generated synthetic data
│   ├── cleaned/                # Cleaned datasets and KPI reports
│   └── database/               # SQLite database
├── scripts/
│   ├── 01_data_generation.py   # Generate synthetic datasets
│   ├── 02_data_cleaning.py     # Data quality and cleaning
│   ├── 03_database_setup.py    # Database creation
│   ├── 04_sql_analysis.py      # KPI extraction
│   └── 05_forecasting.py       # Time-series forecasting
├── dashboard/
│   └── app.py                  # Streamlit dashboard
├── GASREGW.csv                 # Real EIA gas price data
├── PET_PRI_GND_DCUS_NUS_W.xls  # Real petroleum pricing data
├── requirements.txt            # Python dependencies
├── README.md                   # This file
└── data_dictionary.md          # Data schema documentation
```

## 📈 Key Insights

### Business Metrics
- **Total Revenue**: $3.36M (fuel) + $171K (retail)
- **Average Transaction**: $50.47
- **Customer Retention**: 100% (all customers made repeat purchases)
- **Peak Hours**: 7-9 AM and 5-7 PM
- **Top Fuel Type**: Regular (60% of transactions)

### Forecasting Results
- **Model Performance**: MAPE 0.00% (Excellent)
- **6-Month Forecast**: $762,204 total revenue
- **Average Monthly Forecast**: $127,034

## 🛠️ Technologies Used

- **Python 3.12** - Core programming language
- **pandas** - Data manipulation and analysis
- **SQLite** - Relational database
- **Prophet** - Time-series forecasting
- **Streamlit** - Interactive dashboard
- **Plotly** - Interactive visualizations
- **Faker** - Synthetic data generation

## 📚 Documentation

- [Data Dictionary](data_dictionary.md) - Complete schema documentation
- [KPI Reports](data/cleaned/) - Generated analytics reports

## 🎓 Skills Demonstrated

This project demonstrates proficiency in:
- ✅ Data generation and simulation
- ✅ Data quality assessment and cleaning
- ✅ SQL database design and querying
- ✅ Statistical analysis and KPI development
- ✅ Time-series forecasting
- ✅ Data visualization
- ✅ Dashboard development
- ✅ End-to-end analytics workflow

## 📊 Sample Queries

The project includes SQL queries for:
- Average fuel sales per station
- Peak transaction hours by day
- Customer retention rates
- Revenue trends by month
- Customer lifetime value by loyalty tier
- Convenience store performance

See `scripts/04_sql_analysis.py` for complete query examples.

## 🔍 Data Quality

The project intentionally introduces and resolves:
- **Missing Values**: 5% in payment methods, 3% in emails
- **Duplicates**: 2% duplicate transactions
- **Outliers**: 1% unrealistic fuel prices

All issues are detected and resolved in the cleaning pipeline.

## 📝 License

This is a portfolio project for educational and demonstration purposes.

## 👤 Author

**Mohith Reddy**

This project was created to demonstrate end-to-end data analytics capabilities for a Data Analyst position at Las Vegas Petroleum.
