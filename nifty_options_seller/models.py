from dataclasses import dataclass
from datetime import datetime

@dataclass
class Instrument:
    instrument_token: int
    exchange_token: int
    tradingsymbol: str
    name: str
    last_price: float
    expiry: datetime
    strike: float
    tick_size: float
    lot_size: int
    instrument_type: str
    segment: str
    exchange: str

@dataclass
class Order:
    order_id: str
    order_timestamp: datetime
    instrument_token: int
    tradingsymbol: str
    exchange: str
    order_type: str
    transaction_type: str
    product: str
    quantity: int
    price: float
    status: str

@dataclass
class Position:
    instrument_token: int
    tradingsymbol: str
    exchange: str
    product: str
    quantity: int
    average_price: float
    last_price: float
    pnl: float

@dataclass
class Trade:
    entry_time: datetime
    exit_time: datetime
    instrument: Instrument
    entry_price: float
    exit_price: float
    pnl: float
    status: str
