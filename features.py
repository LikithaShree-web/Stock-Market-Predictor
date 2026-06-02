"""
Feature engineering module for technical indicators.
Creates Moving Averages, RSI, Volatility, Momentum, and Target variable.
"""

import logging
from typing import Tuple
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


def compute_rsi(df: pd.DataFrame, window: int = 14) -> pd.DataFrame:
    """
    Calculate Relative Strength Index (RSI).

    Args:
        df: Input DataFrame with 'Close' column
        window: RSI calculation window (default: 14)

    Returns:
        DataFrame with RSI column added
    """
    delta = df["Close"].diff()

    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()

    rs = gain / loss
    df["RSI"] = 100 - (100 / (1 + rs))

    return df


def create_features(
    df: pd.DataFrame,
    ma_short: int = 5,
    ma_long: int = 10,
    rsi_window: int = 14,
    volatility_window: int = 5,
    momentum_window: int = 5,
) -> pd.DataFrame:
    """
    Create technical indicator features.

    Args:
        df: Input DataFrame with OHLCV data
        ma_short: Short-term moving average window
        ma_long: Long-term moving average window
        rsi_window: RSI calculation window
        volatility_window: Volatility calculation window
        momentum_window: Momentum calculation window

    Returns:
        DataFrame with engineered features
    """
    logger.info("Creating technical indicators")

    df = df.copy()

    # Moving Averages
    df["MA_5"] = df["Close"].rolling(window=ma_short).mean()
    df["MA_10"] = df["Close"].rolling(window=ma_long).mean()

    # Returns and Volatility
    df["Return"] = df["Close"].pct_change()
    df["Volatility"] = df["Return"].rolling(window=volatility_window).std()

    # Momentum
    df["Momentum"] = df["Close"] - df["Close"].shift(momentum_window)

    # RSI
    df = compute_rsi(df, window=rsi_window)

    # Remove NaN values created by technical indicators
    initial_rows = len(df)
    df = df.dropna()
    dropped = initial_rows - len(df)

    logger.info(f"Features created. Dropped {dropped} rows with NaN values")
    logger.info(f"Available features: {list(df.columns)}")

    return df


def create_target(df: pd.DataFrame, lookahead: int = 1) -> Tuple[pd.DataFrame, int]:
    """
    Create target variable: 1 if price goes up, 0 if down.

    Args:
        df: Input DataFrame
        lookahead: Number of periods to look ahead (default: 1)

    Returns:
        Tuple of (DataFrame with Target column, number of dropped rows)
    """
    logger.info(f"Creating target variable (lookahead={lookahead} periods)")

    df = df.copy()
    df["Target"] = (df["Close"].shift(-lookahead) > df["Close"]).astype(int)

    initial_rows = len(df)
    df = df.dropna()
    dropped = initial_rows - len(df)

    logger.info(f"Target created. Dropped {dropped} rows with NaN values")
    logger.info(f"Class distribution: {df['Target'].value_counts().to_dict()}")

    return df, dropped