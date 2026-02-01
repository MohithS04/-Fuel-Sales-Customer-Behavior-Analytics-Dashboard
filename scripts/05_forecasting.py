"""
Forecasting Script
Builds time-series forecasting model for fuel demand and revenue
"""

import pandas as pd
import numpy as np
from prophet import Prophet
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

print("=" * 80)
print("TIME-SERIES FORECASTING")
print("=" * 80)

# ============================================================================
# 1. LOAD AND PREPARE DATA
# ============================================================================
print("\n[1/5] Loading monthly trend data...")

monthly_data = pd.read_csv('data/cleaned/kpi_monthly_trends.csv')
monthly_data['month'] = pd.to_datetime(monthly_data['month'])

print(f"   ✓ Loaded {len(monthly_data)} months of data")
print(f"   ✓ Date range: {monthly_data['month'].min()} to {monthly_data['month'].max()}")

# ============================================================================
# 2. PREPARE DATA FOR PROPHET
# ============================================================================
print("\n[2/5] Preparing data for Prophet model...")

# Prophet requires columns named 'ds' (date) and 'y' (value)
# We'll forecast total revenue
forecast_data = monthly_data[['month', 'total_revenue']].copy()
forecast_data.columns = ['ds', 'y']

print(f"   ✓ Prepared {len(forecast_data)} data points for modeling")
print(f"   ✓ Target variable: Total Revenue")
print(f"   ✓ Average monthly revenue: ${forecast_data['y'].mean():,.2f}")

# ============================================================================
# 3. TRAIN PROPHET MODEL
# ============================================================================
print("\n[3/5] Training Prophet forecasting model...")

# Initialize and fit model
model = Prophet(
    yearly_seasonality=True,
    weekly_seasonality=False,
    daily_seasonality=False,
    seasonality_mode='multiplicative',
    changepoint_prior_scale=0.05
)

model.fit(forecast_data)
print("   ✓ Model training complete")

# ============================================================================
# 4. GENERATE FORECAST
# ============================================================================
print("\n[4/5] Generating 6-month forecast...")

# Create future dataframe for 6 months
future = model.make_future_dataframe(periods=6, freq='MS')
forecast = model.predict(future)

# Extract relevant columns
forecast_results = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].copy()
forecast_results.columns = ['month', 'predicted_revenue', 'lower_bound', 'upper_bound']

# Get only future predictions
future_forecast = forecast_results[forecast_results['month'] > monthly_data['month'].max()].copy()

print("\n6-Month Revenue Forecast:")
print(future_forecast.to_string(index=False))

# ============================================================================
# 5. MODEL EVALUATION
# ============================================================================
print("\n[5/5] Evaluating model performance...")

# Calculate metrics on historical data
historical_predictions = forecast_results[forecast_results['month'] <= monthly_data['month'].max()].copy()
historical_predictions = historical_predictions.merge(
    monthly_data[['month', 'total_revenue']], 
    on='month', 
    how='inner'
)

# Calculate MAPE (Mean Absolute Percentage Error)
historical_predictions['ape'] = np.abs(
    (historical_predictions['total_revenue'] - historical_predictions['predicted_revenue']) / 
    historical_predictions['total_revenue']
) * 100

mape = historical_predictions['ape'].mean()

# Calculate RMSE (Root Mean Squared Error)
rmse = np.sqrt(np.mean((historical_predictions['total_revenue'] - historical_predictions['predicted_revenue']) ** 2))

# Calculate MAE (Mean Absolute Error)
mae = np.mean(np.abs(historical_predictions['total_revenue'] - historical_predictions['predicted_revenue']))

print("\nModel Performance Metrics:")
print(f"   • MAPE (Mean Absolute Percentage Error): {mape:.2f}%")
print(f"   • RMSE (Root Mean Squared Error): ${rmse:,.2f}")
print(f"   • MAE (Mean Absolute Error): ${mae:,.2f}")

if mape < 10:
    print("   ✓ Excellent model performance (MAPE < 10%)")
elif mape < 20:
    print("   ✓ Good model performance (MAPE < 20%)")
else:
    print("   ⚠ Model could be improved (MAPE >= 20%)")

# ============================================================================
# 6. SAVE RESULTS
# ============================================================================
print("\n[6/6] Saving forecast results...")

# Save full forecast
forecast_results.to_csv('data/cleaned/forecast_results.csv', index=False)

# Save future forecast only
future_forecast.to_csv('data/cleaned/forecast_future.csv', index=False)

# Save model performance metrics
metrics_df = pd.DataFrame({
    'Metric': ['MAPE (%)', 'RMSE ($)', 'MAE ($)'],
    'Value': [round(mape, 2), round(rmse, 2), round(mae, 2)]
})
metrics_df.to_csv('data/cleaned/forecast_metrics.csv', index=False)

print("   ✓ Saved forecast results")
print("   ✓ Saved model metrics")

# Create visualization
print("\n[7/7] Creating forecast visualization...")

plt.figure(figsize=(14, 6))

# Plot historical data
plt.plot(monthly_data['month'], monthly_data['total_revenue'], 
         'o-', label='Historical Revenue', color='#2E86AB', linewidth=2, markersize=6)

# Plot forecast
forecast_plot = forecast_results[forecast_results['month'] > monthly_data['month'].max()]
plt.plot(forecast_plot['month'], forecast_plot['predicted_revenue'], 
         'o-', label='Forecasted Revenue', color='#A23B72', linewidth=2, markersize=6)

# Plot confidence interval
plt.fill_between(forecast_plot['month'], 
                 forecast_plot['lower_bound'], 
                 forecast_plot['upper_bound'],
                 alpha=0.3, color='#A23B72', label='Confidence Interval')

plt.xlabel('Month', fontsize=12, fontweight='bold')
plt.ylabel('Revenue ($)', fontsize=12, fontweight='bold')
plt.title('Fuel Sales Revenue Forecast - 6 Month Projection', fontsize=14, fontweight='bold')
plt.legend(loc='best', fontsize=10)
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig('data/cleaned/forecast_visualization.png', dpi=300, bbox_inches='tight')
print("   ✓ Saved forecast visualization")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 80)
print("FORECASTING SUMMARY")
print("=" * 80)
print(f"Historical Data Points: {len(monthly_data)}")
print(f"Forecast Horizon: 6 months")
print(f"Model Performance (MAPE): {mape:.2f}%")
print(f"Average Forecasted Revenue: ${future_forecast['predicted_revenue'].mean():,.2f}/month")
print(f"Total Forecasted Revenue (6 months): ${future_forecast['predicted_revenue'].sum():,.2f}")
print("=" * 80)
print("\n✓ Forecasting complete!")
