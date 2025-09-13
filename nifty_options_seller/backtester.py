import pandas as pd
from nifty_options_seller.strategy import Strategy
from nifty_options_seller.broker import PaperBroker
from nifty_options_seller.portfolio import Portfolio

class Backtester:
    """
    The backtesting engine for the options selling strategy.
    """
    def __init__(self, config_path: str, data_path: str):
        """
        Initializes the Backtester.

        Args:
            config_path (str): The path to the configuration file.
            data_path (str): The path to the historical data file (CSV).
        """
        self.portfolio = Portfolio()
        self.broker = PaperBroker(self.portfolio)
        self.strategy = Strategy(self.broker, config_path)
        self.data_path = data_path
        self.data = None

    def load_data(self):
        """
        Loads the historical data from the CSV file.
        """
        self.data = pd.read_csv(self.data_path, index_col='timestamp', parse_dates=True)
        self.broker.data = self.data

    def run(self):
        """
        Runs the backtest.
        """
        self.load_data()

        current_day = None
        for timestamp, row in self.data.iterrows():
            if current_day is None or timestamp.date() != current_day:
                current_day = timestamp.date()
                self.strategy.entered_today = False

            self.broker.current_timestamp = timestamp
            self.strategy.process_tick(timestamp.time())

        print("Backtest finished.")

    def get_results(self):
        """
        Returns the results of the backtest.

        Returns:
            pd.DataFrame: A DataFrame with the backtesting results.
        """
        return self.portfolio.get_trades_df()
