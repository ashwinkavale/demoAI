from nifty_options_seller.kite_connector import KiteConnector
from nifty_options_seller.models import Instrument, Order, Position, Trade
from nifty_options_seller.utils import load_config
import pandas as pd
import datetime
import time

class Strategy:
    """
    The options selling strategy.
    """
    def __init__(self, broker, config_path):
        """
        Initializes the Strategy.

        Args:
            broker: The broker object (KiteConnector or PaperBroker).
            config_path (str): The path to the configuration file.
        """
        self.broker = broker
        self.config = load_config(config_path)
        self.nifty_instrument_token = self._get_nifty_instrument_token()
        self.trades = []
        self.instruments = self.broker.get_instruments("NFO")
        self.entered_today = False
        self.day_open_price = None
        self.premium_received = None
        self.subscribed_tokens = set()
        self.last_nifty_spot = None
        self.stop_strategy = False


    def _get_nifty_instrument_token(self):
        """
        Gets the instrument token for the NIFTY index.

        Returns:
            int: The instrument token for NIFTY.
        """
        instruments = self.broker.get_instruments("NSE")
        for instrument in instruments:
            if instrument['tradingsymbol'] == 'NIFTY 50':
                return instrument['instrument_token']
        return None

    def get_nifty_spot(self):
        """
        Gets the current spot price of the NIFTY index.

        Returns:
            float: The NIFTY spot price.
        """
        if self.last_nifty_spot:
            return self.last_nifty_spot

        if self.nifty_instrument_token:
            ltp_data = self.broker.get_ltp(self.nifty_instrument_token)
            if str(self.nifty_instrument_token) in ltp_data:
                self.last_nifty_spot = ltp_data[str(self.nifty_instrument_token)]['last_price']
                return self.last_nifty_spot
        return None

    def find_tradable_options(self, nifty_spot):
        """
        Finds the tradable Call and Put options.

        Args:
            nifty_spot (float): The current NIFTY spot price.

        Returns:
            tuple: A tuple containing the CE and PE instrument objects.
        """
        strike_gap = self.config['strategy']['strike_gap']

        atm_strike = round(nifty_spot / 50) * 50

        ce_strike = atm_strike + strike_gap
        pe_strike = atm_strike - strike_gap

        nifty_options = []
        for inst in self.instruments:
            if inst['name'] == 'NIFTY' and inst['instrument_type'] in ['CE', 'PE']:
                nifty_options.append(inst)

        expiries = sorted(list(set([opt['expiry'] for opt in nifty_options])))

        today = datetime.date.today()
        next_expiry = None
        for expiry in expiries:
            if expiry.date() >= today:
                next_expiry = expiry.date()
                break

        if not next_expiry:
            return None, None


        ce_instrument = None
        pe_instrument = None

        for inst in nifty_options:
            if inst['expiry'].date() == next_expiry:
                if inst['strike'] == ce_strike and inst['instrument_type'] == 'CE':
                    ce_instrument = inst
                if inst['strike'] == pe_strike and inst['instrument_type'] == 'PE':
                    pe_instrument = inst

        return ce_instrument, pe_instrument


    def place_short_straddle(self, ce_instrument, pe_instrument):
        """
        Places a short straddle order.

        Args:
            ce_instrument (Instrument): The Call option instrument.
            pe_instrument (Instrument): The Put option instrument.
        """
        lot_size = self.config['strategy']['lot_size']

        self.broker.place_order(
            variety='regular', exchange='NFO', tradingsymbol=ce_instrument['tradingsymbol'],
            transaction_type='SELL', quantity=lot_size, product='MIS', order_type='MARKET'
        )
        self.broker.place_order(
            variety='regular', exchange='NFO', tradingsymbol=pe_instrument['tradingsymbol'],
            transaction_type='SELL', quantity=lot_size, product='MIS', order_type='MARKET'
        )

        ce_price = self.broker.get_ltp(ce_instrument['instrument_token'])[str(ce_instrument['instrument_token'])]['last_price']
        pe_price = self.broker.get_ltp(pe_instrument['instrument_token'])[str(pe_instrument['instrument_token'])]['last_price']
        self.premium_received = ce_price + pe_price

        # Subscribe to the options instruments
        tokens_to_subscribe = [ce_instrument['instrument_token'], pe_instrument['instrument_token']]
        new_tokens = [t for t in tokens_to_subscribe if t not in self.subscribed_tokens]
        if new_tokens:
            self.broker.ticker.subscribe(new_tokens)
            self.subscribed_tokens.update(new_tokens)

        print(f"Placed short straddle for {ce_instrument['tradingsymbol']} and {pe_instrument['tradingsymbol']}")

    def manage_positions(self):
        """
        Manages the open positions, checking for stop-loss or target profit.
        """
        positions = self.broker.get_positions()['net']
        if not positions or self.premium_received is None:
            return

        current_pnl = 0
        for pos in positions:
            ltp_data = self.broker.get_ltp(self.broker.get_instrument_token(pos['tradingsymbol']))
            if ltp_data:
                ltp = ltp_data[str(self.broker.get_instrument_token(pos['tradingsymbol']))]['last_price']
                current_pnl += (pos['average_price'] - ltp) * pos['quantity']

        stop_loss_pnl = - (self.premium_received * self.config['strategy']['exit_threshold_percent'] / 100) * self.config['strategy']['lot_size']

        if current_pnl < stop_loss_pnl:
            print(f"Stop loss hit! PNL: {current_pnl}, Threshold: {stop_loss_pnl}")
            for pos in positions:
                self.broker.place_order(
                    variety='regular', exchange='NFO', tradingsymbol=pos['tradingsymbol'],
                    transaction_type='BUY', quantity=abs(pos['quantity']), product='MIS', order_type='MARKET'
                )
            print("Exited all positions due to stop loss.")


    def on_ticks(self, ws, ticks):
        """
        Callback for handling ticks from the WebSocket.
        """
        for tick in ticks:
            if tick['instrument_token'] == self.nifty_instrument_token:
                self.last_nifty_spot = tick['last_price']
                if self.process_tick(datetime.datetime.now().time()):
                    self.stop_strategy = True
            # We can also process option ticks here to update P&L in real-time

    def start(self):
        """
        The main loop of the strategy for live trading.
        """
        self.broker.start_websocket(self.on_ticks, [self.nifty_instrument_token])
        self.subscribed_tokens.add(self.nifty_instrument_token)
        print("Waiting for ticks...")
        while not self.stop_strategy:
            time.sleep(1)

    def process_tick(self, current_time):
        entry_time = datetime.time(9, 30)
        exit_time = datetime.time(15, 00)

        if self.day_open_price is None and current_time >= datetime.time(9, 15):
            self.day_open_price = self.get_nifty_spot()

        if current_time > entry_time and not self.entered_today and self.day_open_price is not None:
            nifty_spot = self.get_nifty_spot()
            if nifty_spot:
                price_diff_percent = abs(nifty_spot - self.day_open_price) / self.day_open_price * 100
                if price_diff_percent > self.config['strategy']['entry_threshold_percent']:
                    ce_instrument, pe_instrument = self.find_tradable_options(nifty_spot)
                    if ce_instrument and pe_instrument:
                        self.place_short_straddle(ce_instrument, pe_instrument)
                        self.entered_today = True

        if current_time < exit_time:
            self.manage_positions()
        else:
            positions = self.broker.get_positions()['net']
            for pos in positions:
                if pos['quantity'] != 0:
                    self.broker.place_order(
                        variety='regular',
                        exchange='NFO',
                        tradingsymbol=pos['tradingsymbol'],
                        transaction_type='BUY' if pos['quantity'] < 0 else 'SELL',
                        quantity=abs(pos['quantity']),
                        product='MIS',
                        order_type='MARKET'
                    )
            print("End of day, all positions squared off.")
            self.entered_today = False # Reset for next day
            self.day_open_price = None
            self.premium_received = None
            self.broker.stop_websocket()
            return True # Signal to stop
        return False
