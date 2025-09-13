import pandas as pd
from nifty_options_seller.portfolio import Portfolio

class PaperBroker:
    """
    A simulated broker for backtesting and paper trading.
    """
    def __init__(self, portfolio: Portfolio):
        self.portfolio = portfolio
        self.data = None
        self.current_timestamp = None
        self.instruments = None

    def get_positions(self):
        return {'net': list(self.portfolio.positions.values())}

    def place_order(self, variety, exchange, tradingsymbol, transaction_type,
                    quantity, product, order_type, price=None, validity=None,
                    disclosed_quantity=None, trigger_price=None,
                    squareoff=None, stoploss=None, trailing_stoploss=None,
                    tag=None):

        instrument_token = self.get_instrument_token(tradingsymbol)
        if not instrument_token:
            print(f"Could not find instrument for {tradingsymbol}. Order failed.")
            return {"order_id": "failed"}

        ltp_data = self.get_ltp(instrument_token)
        if not ltp_data:
            print(f"Could not get LTP for {tradingsymbol}. Order failed.")
            return {"order_id": "failed"}

        price = ltp_data[str(instrument_token)]['last_price']

        order_quantity = quantity if transaction_type == 'BUY' else -quantity
        self.portfolio.update_position(tradingsymbol, order_quantity, price)

        print(f"Placed {transaction_type} order for {quantity} of {tradingsymbol} at {price}")
        return {"order_id": "simulated_order_id"}

    def get_instrument_token(self, tradingsymbol):
        for inst in self.instruments:
            if inst['tradingsymbol'] == tradingsymbol:
                return inst['instrument_token']
        return None

    def get_ltp(self, instrument_token):
        if self.data is not None and self.current_timestamp is not None:
            tradingsymbol = None
            if instrument_token == 256265:  # NIFTY 50 instrument token
                tradingsymbol = 'nifty_spot'
            else:
                for inst in self.instruments:
                    if inst['instrument_token'] == instrument_token:
                        tradingsymbol = inst['tradingsymbol']
                        break

            if tradingsymbol and tradingsymbol in self.data.columns:
                price = self.data.loc[self.current_timestamp][tradingsymbol]
                return {str(instrument_token): {'last_price': price}}

        return {}

    def get_instruments(self, exchange=None):
        if self.instruments is None:
            try:
                self.instruments = pd.read_csv('config/instruments.csv').to_dict('records')
                self.instruments.append({
                    'instrument_token': 256265, 'tradingsymbol': 'NIFTY 50', 'name': 'NIFTY 50', 'exchange': 'NSE'
                })
            except FileNotFoundError:
                print("Warning: instruments.csv not found. PaperBroker will not be able to find options.")
                self.instruments = []

        if exchange:
            return [inst for inst in self.instruments if inst['exchange'] == exchange]
        return self.instruments
