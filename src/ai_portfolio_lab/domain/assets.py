"""Educational legacy asset metadata projected from the instrument catalog."""

from dataclasses import dataclass

from ai_portfolio_lab.domain.catalog import (
    EXPOSURE_BY_ID,
    INSTRUMENT_BY_ID,
    LEGACY_SYMBOL_TO_INSTRUMENT_ID,
)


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


def _asset_info_from_instrument(symbol: str, instrument_id: str) -> AssetInfo:
    instrument = INSTRUMENT_BY_ID[instrument_id]
    exposure = EXPOSURE_BY_ID[instrument.exposure_id]
    return AssetInfo(
        symbol=symbol,
        friendly_name=_legacy_friendly_name(symbol, instrument.short_name),
        asset_class=_legacy_asset_class(exposure.asset_class),
        region=_legacy_region(exposure.geographic_scope),
        style=_legacy_style(symbol, exposure.subcategory),
        purpose=_legacy_purpose(
            symbol, ", ".join(exposure.typical_roles) or exposure.subcategory
        ),
        description=_legacy_description(symbol, exposure.short_description),
        risk_label="Approximate risk: " + ", ".join(exposure.main_risk_factors),
    )


def _legacy_friendly_name(symbol: str, fallback: str) -> str:
    names = {
        "SPY": "Large US companies",
        "QQQ": "US technology and growth companies",
        "GLD": "Gold",
        "TLT": "Long-term US government bonds",
        "SHY": "Short-term US government bonds",
        "BTC-USD": "Bitcoin",
        "ETH-USD": "Ethereum",
    }
    return names.get(symbol, fallback)


def _legacy_asset_class(asset_class: str) -> str:
    if asset_class == "fixed_income" or asset_class == "cash_like":
        return "bonds"
    if asset_class == "real_asset":
        return "gold"
    if asset_class == "cryptoasset":
        return "crypto"
    return asset_class


def _legacy_region(region: str) -> str:
    return "US" if region == "United States" else region.lower()


def _legacy_style(symbol: str, fallback: str) -> str:
    styles = {
        "SPY": "broad market",
        "QQQ": "technology",
        "GLD": "commodity",
        "TLT": "long duration",
        "SHY": "short duration",
        "BTC-USD": "bitcoin",
        "ETH-USD": "ethereum",
    }
    return styles.get(symbol, fallback)


def _legacy_purpose(symbol: str, fallback: str) -> str:
    purposes = {
        "SPY": "US equities",
        "QQQ": "growth equities",
        "GLD": "precious metal exposure",
        "TLT": "longer-term bond exposure",
        "SHY": "defensive bond exposure",
        "BTC-USD": "crypto exposure",
        "ETH-USD": "crypto exposure",
    }
    return purposes.get(symbol, fallback)


def _legacy_description(symbol: str, fallback: str) -> str:
    descriptions = {
        "SPY": "Tracks a broad group of large American companies.",
        "QQQ": "Tracks many large technology-oriented US companies.",
        "GLD": "Tracks gold prices through an exchange-traded fund.",
        "TLT": "Tracks long-maturity US Treasury bonds.",
        "SHY": "Tracks short-maturity US Treasury bonds.",
        "BTC-USD": "Tracks the US dollar price of Bitcoin.",
        "ETH-USD": "Tracks the US dollar price of Ethereum.",
    }
    return descriptions.get(symbol, fallback)


DEFAULT_ASSET_CATALOG: dict[str, AssetInfo] = {
    symbol: _asset_info_from_instrument(symbol, instrument_id)
    for symbol, instrument_id in LEGACY_SYMBOL_TO_INSTRUMENT_ID.items()
}
DEFAULT_ASSET_CATALOG.update(
    {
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
)


def get_default_asset_infos() -> tuple[AssetInfo, ...]:
    """Return metadata for the default selectable assets in display order."""
    return tuple(DEFAULT_ASSET_CATALOG[symbol] for symbol in DEFAULT_ASSETS)
