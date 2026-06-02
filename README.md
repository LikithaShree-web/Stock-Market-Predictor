# Stock Price Prediction using Machine Learning

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Scikit-learn](https://img.shields.io/badge/scikit--learn-1.3.2-orange.svg)](https://scikit-learn.org/)

A professional machine learning pipeline for predicting stock price movements and executing automated trading strategies using technical indicators and classification models.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Technical Architecture](#technical-architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Configuration](#configuration)
- [Model Performance](#model-performance)
- [Trading Simulation](#trading-simulation)
- [Project Structure](#project-structure)
- [Results & Visualizations](#results--visualizations)

## 🎯 Overview

This project implements a complete machine learning pipeline for stock price prediction that:

- **Analyzes** historical price data using Yahoo Finance API
- **Engineers** technical indicators (Moving Averages, RSI, Volatility, Momentum)
- **Trains** multiple classification models (Logistic Regression, Random Forest, SVM, Gradient Boosting)
- **Evaluates** models using comprehensive metrics (Accuracy, Precision, Recall, F1, AUC-ROC)
- **Simulates** trading strategies with realistic transaction costs
- **Visualizes** predictions and trading signals in professional charts

## ✨ Features

### Data Processing
- ✅ Automatic stock data download via Yahoo Finance
- ✅ Robust error handling and data validation
- ✅ Missing value detection and handling

### Feature Engineering
- 📊 **Moving Averages** (5-day, 10-day)
- 📈 **Relative Strength Index (RSI)** - Market momentum indicator
- 📉 **Volatility** - Price fluctuation measure
- 💹 **Momentum** - Rate of price change
- 📊 **Daily Returns** - Percentage price changes

### Machine Learning Models
- 🤖 **Logistic Regression** - Linear classifier
- 🌲 **Random Forest** - Ensemble method (100 trees)
- 📊 **Support Vector Machine (SVM)** - Non-linear classifier
- ⚡ **Gradient Boosting** - Advanced ensemble technique

### Evaluation Metrics
- Accuracy, Precision, Recall, F1-Score
- ROC-AUC Score
- Confusion Matrix & Classification Report

### Trading Simulation
- 💰 Realistic capital management
- 🔄 Transaction cost modeling (0.1% commission)
- 📊 Buy/Sell signal execution
- 📈 Performance metrics (Sharpe Ratio, Max Drawdown, ROI)

## 🏗️ Technical Architecture

```
Input (Stock Data)
    ↓
Data Loading & Validation
    ↓
Feature Engineering
    ↓
Train/Test Split (80/20)
    ↓
Model Training (4 models in parallel)
    ↓
Best Model Selection (F1-Score)
    ↓
Prediction Generation
    ↓
Trading Simulation
    ↓
Results Visualization & Export
```

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. **Clone the repository**
```bash
git clone <repository-url>
cd stock-predictor
```

2. **Create virtual environment** (recommended)
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

### Dependencies

- `yfinance==0.2.32` - Stock data download
- `pandas==2.1.4` - Data manipulation
- `numpy==1.24.3` - Numerical computing
- `scikit-learn==1.3.2` - Machine learning
- `matplotlib==3.8.2` - Plotting
- `seaborn==0.13.0` - Statistical visualization
- `pyyaml==6.0.1` - Configuration management

## 🚀 Quick Start

### Default Run (AAPL, 2015-2024)
```bash
python main.py
```

### Custom Stock & Date Range
```bash
python main.py --ticker MSFT --start 2020-01-01 --end 2024-01-01
```

### Using Custom Configuration
```bash
python main.py --config custom_config.yaml
```

## ⚙️ Usage

### Basic Python Usage
```python
from data import get_data, validate_data
from features import create_features, create_target
from model import train_models
from util import simulate_trading

# Load data
df = get_data("AAPL", "2015-01-01", "2024-01-01")
validate_data(df)

# Feature engineering
df = create_features(df)
df, _ = create_target(df)

# Train and predict
best_model, X_test, y_test, metrics = train_models(df)
predictions = best_model.predict(X_test)

# Trading simulation
results = simulate_trading(df, predictions)
```

### Command-Line Arguments
```bash
python main.py -h
# Options:
#   --ticker TICKER      Stock symbol (default: AAPL)
#   --start START_DATE   Start date YYYY-MM-DD (default: 2015-01-01)
#   --end END_DATE       End date YYYY-MM-DD (default: 2024-01-01)
#   --config CONFIG_PATH Path to config.yaml (default: config.yaml)
```

## 🔧 Configuration

Edit `config.yaml` to customize parameters:

```yaml
data:
  ticker: "AAPL"
  start_date: "2015-01-01"
  end_date: "2024-01-01"
  test_split: 0.2

features:
  ma_short_window: 5
  ma_long_window: 10
  rsi_window: 14
  volatility_window: 5
  momentum_window: 5

model:
  random_forest:
    n_estimators: 100
    max_depth: 5

trading:
  initial_capital: 10000
  commission_percent: 0.001
```

## 📊 Model Performance

### Metrics Explained

| Metric | Meaning | Target |
|--------|---------|--------|
| **Accuracy** | Correct predictions / Total predictions | > 50% |
| **Precision** | True positives / All positive predictions | > 50% |
| **Recall** | True positives / All actual positives | > 50% |
| **F1-Score** | Harmonic mean of Precision & Recall | > 50% |
| **AUC-ROC** | Area under ROC curve (0-1 scale) | > 0.5 |

### Expected Results (Historical Data)

```
Training on AAPL (2015-2024):
├── Train: ~2000 samples (80%)
├── Test:  ~500 samples (20%)
│
├── Random Forest F1: 0.52-0.58
├── Gradient Boosting F1: 0.50-0.56
├── SVM F1: 0.49-0.55
└── Logistic Regression F1: 0.48-0.53
```

## 💰 Trading Simulation

### Key Metrics

- **Total Return**: Percentage profit/loss on initial capital
- **Sharpe Ratio**: Risk-adjusted return (higher is better)
- **Max Drawdown**: Worst peak-to-trough decline
- **Win Rate**: Percentage of profitable trades

### Example Results
```
Initial Capital:        $10,000.00
Final Capital:          $12,850.00
Total Profit/Loss:      $2,850.00
Return:                 28.50%
Buy & Hold Return:      150.25%

Number of Trades:       45
Sharpe Ratio:           0.8234
Max Drawdown:           -15.32%
```

## 📁 Project Structure

```
stock-predictor/
├── main.py              # Main pipeline orchestrator
├── data.py              # Data loading & validation
├── features.py          # Technical indicator engineering
├── model.py             # Model training & evaluation
├── util.py              # Trading simulation
├── config.yaml          # Configuration parameters
├── requirements.txt     # Python dependencies
├── .gitignore           # Git ignore patterns
├── README.md            # Documentation (this file)
├── models/              # Saved trained models
│   └── best_model.pkl
└── predictions.png      # Output visualization
```

## 📈 Results & Visualizations

The project generates a 4-panel visualization:

1. **Stock Price Chart** with Buy/Sell signals (green/red)
2. **Signal Distribution** showing count of buy vs sell signals
3. **Performance Metrics** summary table
4. **Cumulative Returns** showing profit/loss over trades

### Output Files
- `predictions.png` - High-resolution (300 DPI) visualization
- `models/best_model.pkl` - Serialized trained model for future use
- Console logs with detailed metrics

## 🧪 Testing

Run individual modules:

```python
# Test data module
python -m data

# Test features module
python -m features

# Full pipeline test
python main.py --ticker GOOG --start 2023-01-01 --end 2024-01-01
```

## ⚠️ Important Notes

1. **Not Financial Advice**: This is a machine learning educational project. Do NOT use predictions for real trading without professional financial advice.

2. **Backtesting vs Live Trading**: This project backtests on historical data. Live trading involves additional risks and costs.

3. **Data Quality**: Accurate predictions depend on quality data. Always validate downloaded data before training.

4. **Model Limitations**:
   - Markets have complex, non-linear behavior
   - Past performance doesn't guarantee future results
   - Black swan events can invalidate models

5. **Commission Modeling**: Trading simulation includes 0.1% commission per trade (realistic for most brokers).

## 🔍 Troubleshooting

### Error: "No data retrieved for ticker"
- Verify ticker symbol is correct (e.g., AAPL, MSFT)
- Check internet connection
- Try different date range

### Error: "Missing required features"
- Ensure all feature engineering steps completed successfully
- Check for data quality issues (NaN values, zero prices)

### Model Performance Issues
- Use longer date ranges (at least 500+ data points)
- Verify feature engineering parameters in config.yaml
- Check train/test split ratio

## 🤝 Contributing

Improvements welcome! Consider:
- Adding more technical indicators (MACD, Bollinger Bands, etc.)
- Implementing neural network models (LSTM, etc.)
- Adding real-time prediction capabilities
- Integrating with trading APIs

## 📝 License

This project is licensed under the MIT License - see LICENSE file for details.

## 👨‍💻 Author

Created as a professional machine learning portfolio project.

## 📞 Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review configuration in config.yaml
3. Check console logs for detailed error messages

---

**Note**: This project is designed for educational purposes and portfolio demonstration. Always conduct thorough backtesting and risk assessment before applying any trading strategy in production.
