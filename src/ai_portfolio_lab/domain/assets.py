"""Educational asset metadata shared across product surfaces."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AssetInfo:
    """Human-readable metadata for a supported educational asset."""

    symbol: str
    friendly_name: str
    asset_class: str
    region: str
    style: str
    purpose: str
    description: str
    risk_label: str


DEFAULT_ASSETS: tuple[str, ...] = (
    "SPY",
    "QQQ",
    "GLD",
    "TLT",
    "SHY",
    "BTC-USD",
    "ETH-USD",
)


DEFAULT_ASSET_CATALOG: dict[str, AssetInfo] = {
    "SPY": AssetInfo(
        symbol="SPY",
        friendly_name="Large US companies",
        asset_class="equity",
        region="US",
        style="broad market",
        purpose="US equities",
        description="Tracks a broad group of large American companies.",
        risk_label="Approximate risk: market-like stock swings",
    ),
    "QQQ": AssetInfo(
        symbol="QQQ",
        friendly_name="US technology and growth companies",
        asset_class="equity",
        region="US",
        style="technology",
        purpose="growth equities",
        description="Tracks many large technology-oriented US companies.",
        risk_label="Approximate risk: higher stock swings",
    ),
    "GLD": AssetInfo(
        symbol="GLD",
        friendly_name="Gold",
        asset_class="gold",
        region="global",
        style="commodity",
        purpose="precious metal exposure",
        description="Tracks gold prices through an exchange-traded fund.",
        risk_label="Approximate risk: commodity price swings",
    ),
    "TLT": AssetInfo(
        symbol="TLT",
        friendly_name="Long-term US government bonds",
        asset_class="bonds",
        region="US",
        style="long duration",
        purpose="longer-term bond exposure",
        description="Tracks long-maturity US Treasury bonds.",
        risk_label="Approximate risk: sensitive to interest-rate changes",
    ),
    "SHY": AssetInfo(
        symbol="SHY",
        friendly_name="Short-term US government bonds",
        asset_class="bonds",
        region="US",
        style="short duration",
        purpose="defensive bond exposure",
        description="Tracks short-maturity US Treasury bonds.",
        risk_label="Approximate risk: lower bond price swings",
    ),
    "BTC-USD": AssetInfo(
        symbol="BTC-USD",
        friendly_name="Bitcoin",
        asset_class="crypto",
        region="global",
        style="bitcoin",
        purpose="crypto exposure",
        description="Tracks the US dollar price of Bitcoin.",
        risk_label="Approximate risk: very high price swings",
    ),
    "ETH-USD": AssetInfo(
        symbol="ETH-USD",
        friendly_name="Ethereum",
        asset_class="crypto",
        region="global",
        style="ethereum",
        purpose="crypto exposure",
        description="Tracks the US dollar price of Ethereum.",
        risk_label="Approximate risk: very high price swings",
    ),
    "ACWI": AssetInfo(
        symbol="ACWI",
        friendly_name="Global stocks",
        asset_class="equity",
        region="global",
        style="broad market",
        purpose="global equity exposure",
        description="Tracks a broad group of stocks from many countries.",
        risk_label="Approximate risk: global stock swings",
    ),
    "URTH": AssetInfo(
        symbol="URTH",
        friendly_name="Developed-market stocks",
        asset_class="equity",
        region="global",
        style="broad market",
        purpose="developed-market equity exposure",
        description="Tracks stocks from developed markets around the world.",
        risk_label="Approximate risk: global stock swings",
    ),
}


def get_default_asset_infos() -> tuple[AssetInfo, ...]:
    """Return metadata for the default selectable assets in display order."""
    return tuple(DEFAULT_ASSET_CATALOG[symbol] for symbol in DEFAULT_ASSETS)
