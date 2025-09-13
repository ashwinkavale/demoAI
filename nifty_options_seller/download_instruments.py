import pandas as pd
from nifty_options_seller.kite_connector import KiteConnector
from nifty_options_seller.utils import load_config

def download_instruments(config_path, output_path):
    """
    Downloads the instruments from Kite Connect and saves them to a CSV file.
    """
    config = load_config(config_path)
    kite = KiteConnector(
        api_key=config['kite_connect']['api_key'],
        api_secret=config['kite_connect']['api_secret'],
        access_token=config['kite_connect']['access_token']
    )

    instruments = kite.get_instruments()
    df = pd.DataFrame(instruments)
    df.to_csv(output_path, index=False)
    print(f"Instruments downloaded and saved to {output_path}")

if __name__ == '__main__':
    # This script needs to be run with a valid config file
    # with a valid access token.
    # The user will need to run this manually after configuring the app.
    # I will add a note about this in the README.
    print("To download instruments, run this script with a valid config file.")
    # Example:
    # download_instruments('../config/config.dev.json', '../config/instruments.csv')
