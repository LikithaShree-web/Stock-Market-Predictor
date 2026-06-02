"""
Trading simulation and performance analysis module.
Simulates trading strategy and calculates performance metrics.
"""

import logging
from typing import Dict, Tuple
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


def simulate_trading(
    df: pd.DataFrame,
    predictions: np.ndarray,
    initial_capital: float = 10000,
    commission_percent: float = 0.001,
) -> Dict:
    """
    Simulate trading strategy and calculate returns.

    Args:
        df: DataFrame with Close prices
        predictions: Array of buy/sell predictions (1=buy, 0=sell)
        initial_capital: Starting capital (default: 10000)
        commission_percent: Trading commission percentage (default: 0.1%)

    Returns:
        Dictionary with trading metrics
    """
    logger.info("Starting trading simulation")

    df = df[-len(predictions) :].copy().reset_index(drop=True)
    df["Prediction"] = predictions

    # Get Close column - handle multi-index columns from yfinance
    if isinstance(df.columns, pd.MultiIndex):
        close_col = df[("Close",)].iloc[:, 0] if ("Close",) in df.columns else df.iloc[:, 3]
    else:
        close_col = df["Close"] if "Close" in df.columns else df.iloc[:, 3]

    capital = initial_capital
    position = 0
    cash = initial_capital
    buy_price = None
    trades = []
    portfolio_values = []

    for i in range(len(df)):
        price = float(close_col.iloc[i].item()) if hasattr(close_col.iloc[i], 'item') else float(close_col.iloc[i])
        current_value = cash + (position * price if position > 0 else 0)
        portfolio_values.append(current_value)

        # BUY signal
        if int(df["Prediction"].iloc[i]) == 1 and position == 0:
            commission = cash * commission_percent
            position = (cash - commission) / price
            buy_price = price
            cash = 0
            logger.debug(f"BUY at ${price:.2f} | Shares: {position:.2f}")

        # SELL signal
        elif int(df["Prediction"].iloc[i]) == 0 and position > 0:
            commission = (position * price) * commission_percent
            cash = (position * price) - commission
            profit = cash - initial_capital
            profit_pct = (profit / initial_capital) * 100
            trades.append({"buy": buy_price, "sell": price, "profit": profit, "profit_pct": profit_pct})
            logger.debug(f"SELL at ${price:.2f} | Profit: ${profit:.2f} ({profit_pct:.2f}%)")
            position = 0

    # Close open position
    if position > 0:
        final_price = float(close_col.iloc[-1].item()) if hasattr(close_col.iloc[-1], 'item') else float(close_col.iloc[-1])
        final_value = position * final_price
        cash = final_value
        profit = final_value - initial_capital
        profit_pct = (profit / initial_capital) * 100

    # Calculate metrics
    final_capital = cash
    total_return = ((final_capital - initial_capital) / initial_capital) * 100

    # Sharpe Ratio calculation
    daily_returns = np.diff(portfolio_values) / np.array(portfolio_values[:-1])
    sharpe_ratio = (
        (np.mean(daily_returns) * 252) / (np.std(daily_returns) * np.sqrt(252))
        if np.std(daily_returns) > 0
        else 0
    )

    # Max Drawdown
    cumulative_max = np.maximum.accumulate(portfolio_values)
    drawdown = (np.array(portfolio_values) - cumulative_max) / cumulative_max
    max_drawdown = np.min(drawdown) * 100 if len(drawdown) > 0 else 0

    first_price = float(close_col.iloc[0].item()) if hasattr(close_col.iloc[0], 'item') else float(close_col.iloc[0])
    last_price = float(close_col.iloc[-1].item()) if hasattr(close_col.iloc[-1], 'item') else float(close_col.iloc[-1])

    metrics = {
        "initial_capital": initial_capital,
        "final_capital": final_capital,
        "total_profit": final_capital - initial_capital,
        "total_return_percent": total_return,
        "num_trades": len(trades),
        "buy_and_hold_return": ((last_price / first_price) - 1) * 100,
        "sharpe_ratio": sharpe_ratio,
        "max_drawdown_percent": max_drawdown,
        "trades": trades,
    }

    logger.info(f"\n{'='*60}")
    logger.info("Trading Simulation Results:")
    logger.info(f"{'='*60}")
    logger.info(f"Initial Capital:        ${initial_capital:,.2f}")
    logger.info(f"Final Capital:          ${final_capital:,.2f}")
    logger.info(f"Total Profit/Loss:      ${metrics['total_profit']:,.2f}")
    logger.info(f"Return:                 {total_return:.2f}%")
    logger.info(f"Buy & Hold Return:      {metrics['buy_and_hold_return']:.2f}%")
    logger.info(f"Number of Trades:       {len(trades)}")
    logger.info(f"Sharpe Ratio:           {sharpe_ratio:.4f}")
    logger.info(f"Max Drawdown:           {max_drawdown:.2f}%")
    logger.info(f"{'='*60}\n")

    return metrics


def calculate_win_rate(trades: list) -> float:
    """
    Calculate winning trade percentage.

    Args:
        trades: List of trade dictionaries

    Returns:
        Win rate percentage
    """
    if not trades:
        return 0.0
    winning_trades = sum(1 for trade in trades if trade["profit"] > 0)
    return (winning_trades / len(trades)) * 100