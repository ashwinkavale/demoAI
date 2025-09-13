import unittest
from unittest.mock import MagicMock, patch
from nifty_options_seller.strategy import Strategy
from nifty_options_seller.broker import PaperBroker
import datetime
import pandas as pd

class TestStrategy(unittest.TestCase):

    def setUp(self):
        self.broker = PaperBroker()

        # Create a dummy instruments dataframe and load it into the broker
        instruments_data = {
            'instrument_token': [256265, 13603074, 13603330, 13603586],
            'exchange_token': [1001, 53137, 53138, 53139],
            'tradingsymbol': ['NIFTY 50', 'NIFTY25SEP17000CE', 'NIFTY25SEP17100CE', 'NIFTY25SEP16900PE'],
            'name': ['NIFTY', 'NIFTY', 'NIFTY', 'NIFTY'],
            'last_price': [17000.0, 0.0, 0.0, 0.0],
            'expiry': [datetime.datetime(2025, 9, 25), datetime.datetime(2025, 9, 25), datetime.datetime(2025, 9, 25), datetime.datetime(2025, 9, 25)],
            'strike': [0, 17000, 17100, 16900],
            'tick_size': [0.05, 0.05, 0.05, 0.05],
            'lot_size': [50, 50, 50, 50],
            'instrument_type': ['EQ', 'CE', 'CE', 'PE'],
            'segment': ['NSE', 'NFO-OPT', 'NFO-OPT', 'NFO-OPT'],
            'exchange': ['NSE', 'NFO', 'NFO', 'NFO']
        }
        self.broker.instruments = pd.DataFrame(instruments_data).to_dict('records')


        self.config_path = 'config/config.dev.json'

        # In order to mock date and time, we need to patch the datetime module
        # in the module where it is used.
        self.mock_datetime = patch('nifty_options_seller.strategy.datetime')
        self.addCleanup(self.mock_datetime.stop)
        self.mock_datetime = self.mock_datetime.start()

        # We set the return value for today()
        self.mock_datetime.date.today.return_value = datetime.date(2025, 9, 15)

        # We also need to make sure that when datetime.date is called, it returns
        # a real date object. We can do this by assigning the real datetime.date
        # to the mock.
        self.mock_datetime.date = datetime.date


        self.strategy = Strategy(self.broker, self.config_path)


    def test_initialization(self):
        self.assertIsNotNone(self.strategy)
        self.assertEqual(self.strategy.broker, self.broker)
        self.assertIsNotNone(self.strategy.config)

    def test_find_tradable_options(self):
        nifty_spot = 17020
        ce_instrument, pe_instrument = self.strategy.find_tradable_options(nifty_spot)

        self.assertIsNotNone(ce_instrument)
        self.assertIsNotNone(pe_instrument)

        self.assertEqual(ce_instrument['strike'], 17100)
        self.assertEqual(pe_instrument['strike'], 16900)

if __name__ == '__main__':
    unittest.main()
