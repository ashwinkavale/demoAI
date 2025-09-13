# NIFTY Options Selling Strategy

This project implements an automated options-selling strategy for the NIFTY index. It connects to Zerodha Kite Connect for market data and order execution.

## About The Project

The strategy is designed to sell both Put (PE) and Call (CE) options when the underlying NIFTY index moves beyond configurable thresholds. The goal is to capture premium decay while managing risk through dynamic strike selection.

### Features

*   **Automated Trading:** Fully automated execution of the options selling strategy.
*   **Multiple Modes:** Supports live trading, paper trading, and backtesting.
*   **Configurable:** The strategy parameters can be easily configured through a JSON file.
*   **Risk Management:** Includes basic risk management features like trade limits and stop-loss.
*   **Zerodha Kite Connect Integration:** Connects to the Kite Connect API for live data and order execution.

## Getting Started

To get a local copy up and running follow these simple steps.

### Prerequisites

*   Python 3.8+
*   A Zerodha Kite Connect account with API access.

### Installation

1.  Clone the repo
    ```sh
    git clone https://github.com/your_username_/nifty-options-seller.git
    ```
2.  Install Python packages
    ```sh
    pip install -r requirements.txt
    ```

### Configuration

1.  Copy the example configuration file `config/config.dev.json` to `config/config.json`.
    ```sh
    cp config/config.dev.json config/config.json
    ```
2.  Edit `config/config.json` and enter your Kite Connect API key, secret, and access token.
    ```json
    {
      "kite_connect": {
        "api_key": "YOUR_API_KEY",
        "api_secret": "YOUR_API_SECRET",
        "access_token": "YOUR_ACCESS_TOKEN"
      },
      "strategy": {
        "instrument": "NIFTY",
        "lot_size": 50,
        "entry_threshold_percent": 0.5,
        "exit_threshold_percent": 0.25,
        "strike_gap": 100,
        "trade_limit_per_day": 5,
        "mode": "paper"
      }
    }
    ```
3.  Download the list of instruments from Kite Connect. You need to have a valid `access_token` in your config file for this step.
    ```sh
    python -m nifty_options_seller.download_instruments
    ```
    This will create an `instruments.csv` file in the `config` directory. Note that you may need to adjust the config path in the `download_instruments.py` script.

## Usage

You can run the application in three different modes: `live`, `paper`, or `backtest`.

### Live Trading

To run the strategy in live mode, use the following command:
```sh
python main.py --mode live --config config/config.prod.json
```
**Disclaimer:** Use live trading at your own risk. The author is not responsible for any financial losses.

### Paper Trading

To run the strategy in paper trading mode, use the following command:
```sh
python main.py --mode paper --config config/config.dev.json
```
Note: The paper trading mode is not fully implemented yet. It does not simulate time and will not execute trades realistically.

### Backtesting

To backtest the strategy on historical data, you need a CSV file with the historical data. The CSV file should have a `timestamp` column and columns for the NIFTY spot price and the option prices.

Example `data.csv`:
```csv
timestamp,nifty_spot,NIFTY25SEP17100CE,NIFTY25SEP16900PE
2025-09-15 09:30:00,17020,100,120
2025-09-15 09:31:00,17030,110,110
...
```

Run the backtester with the following command:
```sh
python main.py --mode backtest --data path/to/your/data.csv
```

## Development

### Running Tests

To run the unit tests, use the following command:
```sh
python -m unittest discover tests
```
