"""Uniswap V3 exchange connector."""

from .base import BaseExchange, Order, TokenInfo


class UniswapExchange(BaseExchange):
    """Uniswap V3 on Ethereum/Arbitrum/Optimism/Base."""

    ROUTER_V3 = "0xE592427A0AEce92De3Edee1F18E0157C05861564"
    FACTORY_V3 = "0x1F98431c8aD98523631AE4a59f267346ea31F984"

    def __init__(self, chain: str = "ethereum", rpc_url: str = ""):
        super().__init__(chain, rpc_url)

    def get_price(self, token_address: str) -> float:
        # TODO: Query Uniswap V3 pool for price
        return 0.0

    def get_liquidity(self, token_address: str) -> float:
        # TODO: Query pool liquidity
        return 0.0

    def buy(self, token_address: str, amount_eth: float, slippage: float = 0.05) -> Order:
        # TODO: Execute swap ETH -> Token via router
        return Order(pair=f"{token_address}/ETH", side="buy", amount=amount_eth)

    def sell(self, token_address: str, amount_tokens: float, slippage: float = 0.05) -> Order:
        # TODO: Execute swap Token -> ETH via router
        return Order(pair=f"{token_address}/ETH", side="sell", amount=amount_tokens)

    def get_token_info(self, token_address: str) -> TokenInfo:
        return TokenInfo(address=token_address, symbol="?", name="?", decimals=18)
