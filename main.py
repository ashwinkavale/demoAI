import argparse
from nifty_options_seller.kite_connector import KiteConnector
from nifty_options_seller.strategy import Strategy
from nifty_options_seller.backtester import Backtester
from nifty_options_seller.broker import PaperBroker
from nifty_options_seller.utils import load_config

def main():
    parser = argparse.ArgumentParser(description="NIFTY Options Selling Strategy")
    parser.add_argument('--mode', type=str, default='paper',
                        choices=['live', 'paper', 'backtest'],
                        help="The mode of operation (live, paper, or backtest)")
    parser.add_argument('--config', type=str, default='config/config.dev.json',
                        help="The path to the configuration file")
    parser.add_argument('--data', type=str,
                        help="The path to the historical data file (for backtesting)")

    args = parser.parse_args()

    if args.mode == 'live':
        print("Starting live trading...")
        config = load_config(args.config)
        broker = KiteConnector(
            api_key=config['kite_connect']['api_key'],
            api_secret=config['kite_connect']['api_secret'],
            access_token=config['kite_connect']['access_token']
        )
        strategy = Strategy(broker, args.config)
        strategy.start()

    elif args.mode == 'paper':
        print("Starting paper trading...")
        broker = PaperBroker()
        strategy = Strategy(broker, args.config)
        print("Paper trading mode is not fully implemented yet.")


    elif args.mode == 'backtest':
        if not args.data:
            print("Error: --data argument is required for backtest mode.")
            return

        print("Starting backtest...")
        backtester = Backtester(args.config, args.data)
        backtester.run()

if __name__ == '__main__':
    main()
