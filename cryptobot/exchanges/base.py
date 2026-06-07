"""Base exchange interface."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Order:
    pair: str
    side: str  # "buy" or "sell"
    amount: float
    price: float | None = None  # None = market order
    order_type: str = "market"  # "market" or "limit"
    status: str = "pending"
    tx_hash: str = ""


@dataclass
class TokenInfo:
    address: str
    symbol: str
    name: str
    decimals: int
    price_usd: float = 0.0
    liquidity_usd: float = 0.0


class BaseExchange(ABC):
    """Abstract base class for exchange connectors."""

    def __init__(self, chain: str, rpc_url: str = ""):
        self.chain = chain
        self.rpc_url = rpc_url

    @abstractmethod
    def get_price(self, token_address: str) -> float:
        """Get current token price in USD."""
        pass

    @abstractmethod
    def get_liquidity(self, token_address: str) -> float:
        """Get token liquidity in USD."""
        pass

    @abstractmethod
    def buy(self, token_address: str, amount_eth: float, slippage: float = 0.05) -> Order:
        """Execute a buy order."""
        pass

    @abstractmethod
    def sell(self, token_address: str, amount_tokens: float, slippage: float = 0.05) -> Order:
        """Execute a sell order."""
        pass

    @abstractmethod
    def get_token_info(self, token_address: str) -> TokenInfo:
        """Get token metadata."""
        pass
