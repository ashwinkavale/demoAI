from kiteconnect import KiteConnect, KiteTicker

class KiteConnector:
    """
    A wrapper for the Kite Connect API.
    """
    def __init__(self, api_key, api_secret, access_token):
        """
        Initializes the KiteConnector.

        Args:
            api_key (str): The Kite Connect API key.
            api_secret (str): The Kite Connect API secret.
            access_token (str): The Kite Connect access token.
        """
        self.kite = KiteConnect(api_key=api_key)
        self.kite.set_access_token(access_token)
        self.ticker = KiteTicker(api_key, access_token)

    def get_profile(self):
        """
        Gets the user's profile.

        Returns:
            dict: The user's profile.
        """
        return self.kite.profile()

    def get_instruments(self, exchange="NFO"):
        """
        Gets all instruments for a given exchange.

        Args:
            exchange (str): The exchange to get instruments for.

        Returns:
            list: A list of instruments.
        """
        return self.kite.instruments(exchange)

    def get_ltp(self, instrument_token):
        """
        Gets the last traded price for an instrument.

        Args:
            instrument_token (str): The instrument token.

        Returns:
            float: The last traded price.
        """
        return self.kite.ltp(instrument_token)

    def place_order(self, variety, exchange, tradingsymbol, transaction_type,
                    quantity, product, order_type, price=None, validity=None,
                    disclosed_quantity=None, trigger_price=None,
                    squareoff=None, stoploss=None, trailing_stoploss=None,
                    tag=None):
        """
        Places an order.

        Returns:
            dict: The order response.
        """
        return self.kite.place_order(
            variety=variety,
            exchange=exchange,
            tradingsymbol=tradingsymbol,
            transaction_type=transaction_type,
            quantity=quantity,
            product=product,
            order_type=order_type,
            price=price,
            validity=validity,
            disclosed_quantity=disclosed_quantity,
            trigger_price=trigger_price,
            squareoff=squareoff,
            stoploss=stoploss,
            trailing_stoploss=trailing_stoploss,
            tag=tag
        )

    def get_positions(self):
        """
        Gets the user's open positions.

        Returns:
            dict: The user's open positions.
        """
        return self.kite.positions()

    def get_orders(self):
        """
        Gets the user's orders.

        Returns:
            list: A list of orders.
        """
        return self.kite.orders()

    def start_websocket(self, on_ticks_callback, instrument_tokens):
        """
        Starts the WebSocket connection.
        """
        self.ticker.on_ticks = on_ticks_callback
        self.ticker.subscribe(instrument_tokens)
        self.ticker.connect(threaded=True)

    def stop_websocket(self):
        """
        Stops the WebSocket connection.
        """
        self.ticker.stop()
