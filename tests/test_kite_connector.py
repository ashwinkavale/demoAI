import unittest
from unittest.mock import patch
from nifty_options_seller.kite_connector import KiteConnector

class TestKiteConnector(unittest.TestCase):

    @patch('nifty_options_seller.kite_connector.KiteConnect')
    def test_initialization(self, mock_kite_connect):
        api_key = "test_api_key"
        api_secret = "test_api_secret"
        access_token = "test_access_token"

        connector = KiteConnector(api_key, api_secret, access_token)

        mock_kite_connect.assert_called_with(api_key=api_key)
        connector.kite.set_access_token.assert_called_with(access_token)
        self.assertIsNotNone(connector)

if __name__ == '__main__':
    unittest.main()
