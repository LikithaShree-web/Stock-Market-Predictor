"""
Stock Price Prediction Main Pipeline.
Orchestrates data loading, feature engineering, model training, and trading simulation.
"""

import os
import logging
from typing import Optional
import yaml
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from data import get_data, validate_data
from features import create_features, create_target
from model import train_models, save_model
from util import simulate_trading

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def load_config(config_path: str = "config.yaml") -> dict:
    """
    Load configuration from YAML file.

    Args:
        config_path: Path to config file

    Returns:
        Configuration dictionary
    """
    try:
        with open(config_path, "r") as f:
            config = yaml.safe_load(f)
        logger.info(f"Configuration loaded from {config_path}")
        return config
    except FileNotFoundError:
        logger.warning(f"Config file not found. Using defaults.")
        return {}


def plot_results(
    df: pd.DataFrame,
    predictions: np.ndarray,
    metrics: dict,
    save_path: str = "predictions.png",
) -> None:
    """
    Create professional visualization of predictions and trading signals.

    Args:
        df: DataFrame with price data
        predictions: Array of predictions
        metrics: Trading metrics dictionary
        save_path: Path to save the plot
    """
    logger.info("Creating visualizations")

    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    fig.suptitle("Stock Price Prediction & Trading Strategy Analysis", fontsize=16, fontweight="bold")

    # Prepare data
    price = df["Close"][-len(predictions) :].reset_index(drop=True)

    # Plot 1: Price with Buy/Sell Signals
    ax = axes[0, 0]
    ax.plot(price, label="Stock Price", color="blue", linewidth=2)

    # Extract indices and values for buy/sell signals
    buy_indices = [i for i in range(len(predictions)) if predictions[i] == 1]
    buy_prices = [price.iloc[i] for i in buy_indices]
    
    sell_indices = [i for i in range(len(predictions)) if predictions[i] == 0]
    sell_prices = [price.iloc[i] for i in sell_indices]

    if buy_indices:
        ax.scatter(buy_indices, buy_prices, label="Buy Signal", marker="^", color="green", s=100)
    if sell_indices:
        ax.scatter(sell_indices, sell_prices, label="Sell Signal", marker="v", color="red", s=100)

    ax.set_title("Stock Price with Trading Signals", fontweight="bold")
    ax.set_xlabel("Time Period")
    ax.set_ylabel("Price ($)")
    ax.legend(loc="best")
    ax.grid(True, alpha=0.3)

    # Plot 2: Prediction Distribution
    ax = axes[0, 1]
    buy_count = np.sum(predictions == 1)
    sell_count = np.sum(predictions == 0)
    ax.bar(["Buy Signals", "Sell Signals"], [buy_count, sell_count], color=["green", "red"])
    ax.set_title("Buy/Sell Signal Distribution", fontweight="bold")
    ax.set_ylabel("Count")
    for i, v in enumerate([buy_count, sell_count]):
        ax.text(i, v + 5, str(v), ha="center", fontweight="bold")

    # Plot 3: Performance Metrics
    ax = axes[1, 0]
    ax.axis("off")
    metrics_text = f"""
    PERFORMANCE METRICS
    {'='*40}
    Initial Capital:     ${metrics.get('initial_capital', 0):,.2f}
    Final Capital:       ${metrics.get('final_capital', 0):,.2f}
    Total Profit/Loss:   ${metrics.get('total_profit', 0):,.2f}
    Return:              {metrics.get('total_return_percent', 0):.2f}%
    Buy & Hold Return:   {metrics.get('buy_and_hold_return', 0):.2f}%
    
    Number of Trades:    {metrics.get('num_trades', 0)}
    Sharpe Ratio:        {metrics.get('sharpe_ratio', 0):.4f}
    Max Drawdown:        {metrics.get('max_drawdown_percent', 0):.2f}%
    """
    ax.text(0.1, 0.5, metrics_text, fontsize=11, family="monospace", verticalalignment="center")

    # Plot 4: Cumulative Returns
    ax = axes[1, 1]
    if "trades" in metrics and metrics["trades"]:
        trades = metrics["trades"]
        profit_pcts = [trade["profit_pct"] for trade in trades]
        ax.plot(np.cumsum(profit_pcts), label="Cumulative Return", color="purple", linewidth=2, marker="o")
        ax.axhline(y=0, color="black", linestyle="--", alpha=0.5)
        ax.set_title("Cumulative Trade Returns", fontweight="bold")
        ax.set_xlabel("Trade Number")
        ax.set_ylabel("Cumulative Return (%)")
        ax.legend()
        ax.grid(True, alpha=0.3)
    else:
        ax.text(0.5, 0.5, "No trades executed", ha="center", va="center", fontsize=12)

    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    logger.info(f"Visualization saved to {save_path}")
    plt.show()


def main(
    ticker: str = "AAPL",
    start_date: str = "2015-01-01",
    end_date: str = "2024-01-01",
    config: Optional[dict] = None,
) -> None:
    """
    Main pipeline orchestrator.

    Args:
        ticker: Stock ticker symbol
        start_date: Start date for data
        end_date: End date for data
        config: Configuration dictionary
    """
    try:
        logger.info("="*60)
        logger.info("Starting Stock Price Prediction Pipeline")
        logger.info("="*60)

        # Load configuration
        if config is None:
            config = load_config()

        # Extract parameters from config
        data_cfg = config.get("data", {})
        ticker = ticker or data_cfg.get("ticker", "AAPL")
        start_date = start_date or data_cfg.get("start_date", "2015-01-01")
        end_date = end_date or data_cfg.get("end_date", "2024-01-01")

        # Step 1: Load and validate data
        logger.info("\nStep 1: Loading data...")
        df = get_data(ticker, start_date, end_date)
        validate_data(df)

        # Step 2: Create features
        logger.info("\nStep 2: Creating features...")
        feature_cfg = config.get("features", {})
        df = create_features(
            df,
            ma_short=feature_cfg.get("ma_short_window", 5),
            ma_long=feature_cfg.get("ma_long_window", 10),
            rsi_window=feature_cfg.get("rsi_window", 14),
            volatility_window=feature_cfg.get("volatility_window", 5),
            momentum_window=feature_cfg.get("momentum_window", 5),
        )

        # Step 3: Create target
        logger.info("\nStep 3: Creating target variable...")
        df, _ = create_target(df, lookahead=1)

        # Step 4: Train models
        logger.info("\nStep 4: Training models...")
        model_cfg = config.get("model", {})
        best_model, X_test, y_test, all_metrics = train_models(
            df, test_split=config.get("data", {}).get("test_split", 0.2)
        )

        # Step 5: Make predictions
        logger.info("\nStep 5: Making predictions...")
        predictions = best_model.predict(X_test)

        # Step 6: Simulate trading
        logger.info("\nStep 6: Simulating trading strategy...")
        trading_cfg = config.get("trading", {})
        trading_metrics = simulate_trading(
            df[-len(predictions) :],
            predictions,
            initial_capital=trading_cfg.get("initial_capital", 10000),
            commission_percent=trading_cfg.get("commission_percent", 0.001),
        )

        # Step 7: Visualize results
        logger.info("\nStep 7: Creating visualizations...")
        plot_results(df, predictions, trading_metrics)

        # Step 8: Save model
        logger.info("\nStep 8: Saving model...")
        os.makedirs("models", exist_ok=True)
        save_model(best_model, "models/best_model.pkl")

        logger.info("\n" + "="*60)
        logger.info("Pipeline completed successfully!")
        logger.info("="*60)

    except Exception as e:
        logger.error(f"Pipeline failed: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Stock Price Prediction using ML")
    parser.add_argument("--ticker", type=str, default="AAPL", help="Stock ticker symbol")
    parser.add_argument("--start", type=str, default="2015-01-01", help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", type=str, default="2024-01-01", help="End date (YYYY-MM-DD)")
    parser.add_argument("--config", type=str, default="config.yaml", help="Config file path")

    args = parser.parse_args()
    config = load_config(args.config)

    main(ticker=args.ticker, start_date=args.start, end_date=args.end, config=config)