import pandas as pd

class Portfolio:
    def __init__(self, initial_capital=100000):
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.positions = {}
        self.trades = []

    def add_trade(self, trade):
        self.trades.append(trade)
        self.capital += trade['pnl']

    def update_position(self, tradingsymbol, quantity, price):
        if tradingsymbol not in self.positions:
            self.positions[tradingsymbol] = {'quantity': 0, 'average_price': 0}

        current_quantity = self.positions[tradingsymbol]['quantity']
        current_avg_price = self.positions[tradingsymbol]['average_price']

        new_quantity = current_quantity + quantity

        if new_quantity == 0:
            pnl = (price - current_avg_price) * -current_quantity
            self.add_trade({
                'tradingsymbol': tradingsymbol,
                'pnl': pnl,
                'exit_price': price,
                'entry_price': current_avg_price,
                'quantity': -current_quantity
            })
            del self.positions[tradingsymbol]
        else:
            if current_quantity * quantity >= 0: # New trade or adding to existing position
                new_avg_price = ((current_avg_price * current_quantity) + (price * quantity)) / new_quantity
                self.positions[tradingsymbol]['average_price'] = new_avg_price

            self.positions[tradingsymbol]['quantity'] = new_quantity

    def get_pnl(self):
        return self.capital - self.initial_capital

    def get_trades_df(self):
        return pd.DataFrame(self.trades)
