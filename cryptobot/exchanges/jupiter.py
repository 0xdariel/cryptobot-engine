"""Jupiter exchange connector (Solana)."""

from .base import BaseExchange, Order, TokenInfo


class JupiterExchange(BaseExchange):
    """Jupiter aggregator on Solana."""

    API_URL = "https://quote-api.jup.ag/v6"

    def __init__(self, rpc_url: str = "https://api.mainnet-beta.solana.com"):
        super().__init__("solana", rpc_url)

    def get_price(self, token_address: str) -> float:
        # TODO: Query Jupiter price API
        return 0.0

    def get_liquidity(self, token_address: str) -> float:
        # TODO: Query pool liquidity
        return 0.0

    def buy(self, token_address: str, amount_sol: float, slippage: float = 0.05) -> Order:
        # TODO: Get quote from Jupiter, execute swap
        return Order(pair=f"{token_address}/SOL", side="buy", amount=amount_sol)

    def sell(self, token_address: str, amount_tokens: float, slippage: float = 0.05) -> Order:
        # TODO: Get quote from Jupiter, execute swap
        return Order(pair=f"{token_address}/SOL", side="sell", amount=amount_tokens)

    def get_token_info(self, token_address: str) -> TokenInfo:
        return TokenInfo(address=token_address, symbol="?", name="?", decimals=9)
