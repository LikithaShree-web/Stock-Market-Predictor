"""
Data retrieval and validation module for stock price prediction.
Downloads historical stock data from Yahoo Finance with error handling.
"""

import logging
from typing import Optional
import pandas as pd
import yfinance as yf

logger = logging.getLogger(__name__)


def get_data(
    ticker: str = "AAPL",
    start_date: str = "2015-01-01",
    end_date: str = "2024-01-01",
) -> pd.DataFrame:
    """
    Download historical stock data from Yahoo Finance.

    Args:
        ticker: Stock ticker symbol (default: AAPL)
        start_date: Start date in format YYYY-MM-DD
        end_date: End date in format YYYY-MM-DD

    Returns:
        DataFrame with OHLCV data

    Raises:
        ValueError: If data download fails or returns empty DataFrame
    """
    try:
        logger.info(f"Downloading data for {ticker} from {start_date} to {end_date}")
        data = yf.download(ticker, start=start_date, end=end_date, progress=False)

        if data.empty:
            raise ValueError(f"No data retrieved for ticker {ticker}")

        if len(data) < 50:
            logger.warning(f"Only {len(data)} records retrieved. Consider longer date range.")

        logger.info(f"Successfully retrieved {len(data)} records")
        return data

    except Exception as e:
        logger.error(f"Error downloading data: {str(e)}")
        raise ValueError(f"Failed to download data for {ticker}: {str(e)}")


def validate_data(df: pd.DataFrame) -> bool:
    """
    Validate data integrity and quality.

    Args:
        df: Input DataFrame

    Returns:
        True if data is valid

    Raises:
        ValueError: If validation fails
    """
    required_columns = ["Open", "High", "Low", "Close", "Volume"]
    missing_cols = [col for col in required_columns if col not in df.columns]

    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    # Drop NaN values
    initial_len = len(df)
    df = df.dropna()
    if len(df) < initial_len:
        dropped = initial_len - len(df)
        logger.warning(f"Found and dropped {dropped} rows with NaN values")

    logger.info(f"Data validation passed. Working with {len(df)} records")
    return True


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    df = get_data()
    validate_data(df)
    print(df.head())