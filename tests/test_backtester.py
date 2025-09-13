import unittest
from unittest.mock import patch
from nifty_options_seller.backtester import Backtester
import os

class TestBacktester(unittest.TestCase):

    def setUp(self):
        self.config_path = 'config/config.dev.json'
        self.data_path = 'tests/sample_data.csv'
        # Create a dummy instruments file for the paper broker
        with open('config/instruments.csv', 'w') as f:
            f.write("instrument_token,exchange_token,tradingsymbol,name,last_price,expiry,strike,tick_size,lot_size,instrument_type,segment,exchange\n")

        self.backtester = Backtester(self.config_path, self.data_path)

    def test_initialization(self):
        self.assertIsNotNone(self.backtester)
        self.assertEqual(self.backtester.strategy.config['strategy']['mode'], 'paper')

    def test_load_data(self):
        self.backtester.load_data()
        self.assertIsNotNone(self.backtester.data)
        self.assertEqual(len(self.backtester.data), 3)

    def tearDown(self):
        os.remove('config/instruments.csv')


if __name__ == '__main__':
    unittest.main()
